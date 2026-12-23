#!/usr/bin/env python3
"""
build_paper.py — Single-source generator from site/src/content/blog/<slug>.md to:
  1. Tufte-handout academic PDF:  site/public/projects/<PaperSlug>/<PaperSlug>.pdf
  2. LinkedIn 4:5 carousel PDF:   site/public/projects/<PaperSlug>/<PaperSlug>-linkedin.pdf

Edit ONLY site/src/content/blog/<slug>.md, then run:
    cd site && npm run build:paper -- <slug>

Requirements:
  - Playwright Chromium (via ../campaigns-hq/.venv/bin/python)
  - pdflatex with tufte-handout.cls, booktabs, fancyvrb, xcolor, hyperref
"""
from __future__ import annotations

import argparse
import base64
import html as html_lib
import mimetypes
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Any

from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

SITE_DIR = Path(__file__).resolve().parent.parent
BLOG_DIR = SITE_DIR / "src" / "content" / "blog"
PROJECTS_PUBLIC_DIR = SITE_DIR / "public" / "projects"
GLOBAL_CSS_PATH = SITE_DIR / "src" / "styles" / "global.css"

AUTHOR_NAME = "Serigne Mourtallah M'backe Faye"
SITE_DOMAIN = "www.mourtallah.com"


# ---------------------------------------------------------------------------
# Helpers: slug, frontmatter, dates
# ---------------------------------------------------------------------------
def slug_to_pascal(slug: str) -> str:
    return "".join(part.capitalize() for part in re.split(r"[-_]+", slug) if part)


def parse_frontmatter(raw: str) -> tuple[dict[str, Any], str]:
    meta: dict[str, Any] = {}
    body = raw
    if raw.startswith("---"):
        m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", raw, re.S)
        if m:
            fm_text, body = m.group(1), m.group(2)
            for line in fm_text.splitlines():
                if ":" not in line:
                    continue
                k, _, v = line.partition(":")
                v = v.strip()
                if v.startswith("[") and v.endswith("]"):
                    items = [x.strip().strip('"').strip("'") for x in v[1:-1].split(",") if x.strip()]
                    meta[k.strip()] = items
                else:
                    meta[k.strip()] = v.strip('"').strip("'")
    return meta, body


def format_date_tufte(date_str: str) -> str:
    try:
        dt = datetime.strptime(date_str[:10], "%Y-%m-%d")
        return dt.strftime("%-d %B %Y")
    except Exception:
        return date_str


def format_date_short(date_str: str) -> str:
    try:
        dt = datetime.strptime(date_str[:10], "%Y-%m-%d")
        return dt.strftime("%b %Y").upper()
    except Exception:
        return date_str


# ---------------------------------------------------------------------------
# Extract global editorial-figure CSS slice for Playwright rendering
# ---------------------------------------------------------------------------
def extract_editorial_css() -> str:
    css = GLOBAL_CSS_PATH.read_text(encoding="utf-8")
    marker = "/* ==========================================\n   EDITORIAL DATA FIGURES & DIAGRAMS"
    idx = css.find(marker)
    if idx == -1:
        return ""
    resp_idx = css.find("/* ==========================================\n   RESPONSIVE", idx)
    return css[idx:resp_idx] if resp_idx != -1 else css[idx:]


# ---------------------------------------------------------------------------
# Parse Markdown body into structured blocks
# ---------------------------------------------------------------------------
def parse_blocks(body: str) -> list[dict[str, Any]]:
    # Strip top web-only .paper-attach banner cleanly by tracking nested <div> depth
    start = body.find('<div class="paper-attach">')
    if start != -1:
        depth = 0
        pos = start
        end_pos = start
        for m in re.finditer(r"<div\b|</div>", body[start:]):
            if m.group(0).startswith("<div"):
                depth += 1
            else:
                depth -= 1
                if depth == 0:
                    end_pos = start + m.end()
                    break
        if end_pos > start:
            body = body[:start] + body[end_pos:]

    blocks: list[dict[str, Any]] = []
    lines = body.splitlines()
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped or (stripped.startswith("<!--") and stripped.endswith("-->")):
            i += 1
            continue

        # Raw <figure class="editorial-figure">...</figure>
        if stripped.startswith("<figure"):
            buf = [line]
            while i + 1 < n and "</figure>" not in lines[i]:
                i += 1
                buf.append(lines[i])
            i += 1
            blocks.append({"type": "figure", "html": "\n".join(buf)})
            continue

        # Fenced code block ```lang
        if stripped.startswith("```"):
            lang = stripped[3:].strip()
            buf = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1
            blocks.append({"type": "code", "lang": lang, "code": "\n".join(buf)})
            continue

        # Headings
        hm = re.match(r"^(#{2,3})\s+(.*)$", stripped)
        if hm:
            blocks.append({"type": "heading", "level": len(hm.group(1)), "text": hm.group(2).strip()})
            i += 1
            continue

        # Unordered list
        if re.match(r"^-\s+", stripped):
            items = []
            while i < n and re.match(r"^-\s+", lines[i].strip()):
                items.append(re.sub(r"^-\s+", "", lines[i].strip()))
                i += 1
            blocks.append({"type": "ul", "items": items})
            continue

        # Ordered list
        if re.match(r"^\d+\.\s+", stripped):
            items = []
            while i < n and re.match(r"^\d+\.\s+", lines[i].strip()):
                items.append(re.sub(r"^\d+\.\s+", "", lines[i].strip()))
                i += 1
            blocks.append({"type": "ol", "items": items})
            continue

        # Paragraph
        pbuf = [stripped]
        i += 1
        while i < n:
            nxt = lines[i].strip()
            if (
                not nxt
                or nxt.startswith("<figure")
                or nxt.startswith("```")
                or re.match(r"^#{2,3}\s+", nxt)
                or re.match(r"^-\s+", nxt)
                or re.match(r"^\d+\.\s+", nxt)
            ):
                break
            pbuf.append(nxt)
            i += 1
        blocks.append({"type": "paragraph", "text": " ".join(pbuf)})

    return blocks


# ---------------------------------------------------------------------------
# Inline Markdown → LaTeX conversion
# ---------------------------------------------------------------------------
def escape_latex_plain(text: str) -> str:
    # Handle common Unicode symbols cleanly before escaping
    repl = [
        ("\\", r"\textbackslash{}"),
        ("&", r"\&"),
        ("%", r"\%"),
        ("$", r"\$"),
        ("#", r"\#"),
        ("_", r"\_"),
        ("{", r"\{"),
        ("}", r"\}"),
        ("~", r"\textasciitilde{}"),
        ("^", r"\textasciicircum{}"),
        ("—", "---"),
        ("–", "--"),
        ("−", r"$-$"),
        ("×", r"$\times$"),
        ("→", r"$\rightarrow$"),
        ("←", r"$\leftarrow$"),
        ("≈", r"$\approx$"),
        ("“", "``"),
        ("”", "''"),
        ("‘", "`"),
        ("’", "'"),
        ("₁", "$_1$"),
        ("₀", "$_0$"),
    ]
    for old, new in repl:
        text = text.replace(old, new)
    # Straight double quotes to LaTeX quotes
    out = []
    open_q = True
    for ch in text:
        if ch == '"':
            out.append("``" if open_q else "''")
            open_q = not open_q
        else:
            out.append(ch)
    return "".join(out)


def escape_texttt(code: str) -> str:
    code = (
        code.replace("\\", r"\textbackslash{}")
        .replace("{", r"\{")
        .replace("}", r"\}")
        .replace("_", r"\_")
        .replace("%", r"\%")
        .replace("#", r"\#")
        .replace("$", r"\$")
        .replace("&", r"\&")
        .replace("~", r"\textasciitilde{}")
        .replace("^", r"\textasciicircum{}")
        .replace("--", r"-{}-")
    )
    return rf"\texttt{{{code}}}"


def md_inline_to_latex(text: str, *, allow_urls: bool = True) -> str:
    """Convert inline markdown (`code`, [label](url), **bold**, *italic*) to LaTeX."""
    tokens: list[str] = []

    def stash(latex_snip: str) -> str:
        idx = len(tokens)
        tokens.append(latex_snip)
        return f"@@TOK{idx}@@"

    # 1. Inline code
    text = re.sub(r"`([^`]+)`", lambda m: stash(escape_texttt(m.group(1))), text)

    # 2. Markdown links [label](url)
    def handle_link(m: re.Match[str]) -> str:
        label_raw = m.group(1)
        url = m.group(2)
        label_tex = md_inline_to_latex(label_raw, allow_urls=False)
        if allow_urls and url.startswith("http"):
            return stash(rf"\href{{{url}}}{{{label_tex}}}")
        return stash(label_tex)

    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", handle_link, text)

    # 3. Bold **...** (non-greedy so nested *italic* inside **bold** parses cleanly)
    text = re.sub(
        r"\*\*(.+?)\*\*",
        lambda m: stash(rf"\textbf{{{md_inline_to_latex(m.group(1), allow_urls=allow_urls)}}}"),
        text,
    )

    # 4. Italic *...*
    text = re.sub(
        r"\*([^*]+)\*",
        lambda m: stash(rf"\emph{{{md_inline_to_latex(m.group(1), allow_urls=allow_urls)}}}"),
        text,
    )

    # 5. Escape remaining plain text
    escaped = escape_latex_plain(text)

    # Restore tokens in reverse order so nested tokens (e.g. **`code`**) expand cleanly
    for idx in range(len(tokens) - 1, -1, -1):
        escaped = escaped.replace(f"@@TOK{idx}@@", tokens[idx])

    return escaped


def md_reference_to_latex(text: str) -> str:
    """Convert a reference item, preserving clickable URLs explicitly for print."""
    # Expand [label](https://...) into label (\url{https://...}) for print clarity
    def repl(m: re.Match[str]) -> str:
        label, url = m.group(1), m.group(2)
        if label.startswith("http") or "arXiv" in label:
            return f"{label} ({url})"
        return f"{label} ({url})"

    expanded = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", repl, text)
    tokens: list[str] = []

    def stash(s: str) -> str:
        tokens.append(s)
        return f"@@URL{len(tokens)-1}@@"

    expanded = re.sub(r"https?://[^\s)\]]+", lambda m: stash(rf"\url{{{m.group(0)}}}"), expanded)
    tex = md_inline_to_latex(expanded, allow_urls=False)
    for idx, snip in enumerate(tokens):
        tex = tex.replace(f"@@URL{idx}@@", snip)
    return tex


# ---------------------------------------------------------------------------
# Render figures from Markdown HTML into crisp Tufte print vector PDFs
# ---------------------------------------------------------------------------
TUFTE_PRINT_CSS = """
@page { margin: 0; }
:root {
  --font-display: Palatino, "Palatino Linotype", Georgia, serif;
  --font-serif: Palatino, "Palatino Linotype", Georgia, serif;
  --font-sans: -apple-system, BlinkMacSystemFont, "Helvetica Neue", Helvetica, Arial, sans-serif;
  --font-mono: "SF Mono", Menlo, Monaco, Consolas, monospace;

  --bg: #ffffff;
  --surface: #f8faf9;
  --surface-strong: #ffffff;
  --bg-subtle: #f4f6f5;
  --code-bg: #ffffff;
  --border: #d8dee3;
  --border-strong: #4b5563;

  --text: #272b33;
  --heading: #111827;
  --muted: #5b6472;
  --accent: #b91c1c;
  --accent-soft: #fef2f2;
  --accent-border: #fca5a5;
  --shadow-sm: none;
  --radius-md: 6px;
}
* { box-sizing: border-box; }
html, body {
  margin: 0;
  padding: 0;
  background: #ffffff;
  color: var(--text);
  font-family: var(--font-sans);
  -webkit-font-smoothing: antialiased;
}
#fig-root {
  background: #ffffff;
  padding: 2px 2px 4px;
}
figure.editorial-figure {
  margin: 0 !important;
  padding: 12px 0 10px !important;
  background: #ffffff !important;
  border: none !important;
  border-top: 1.5px solid #1f2937 !important;
  border-bottom: 1.5px solid #1f2937 !important;
  border-radius: 0 !important;
  box-shadow: none !important;
}
.fig-header { display: none !important; }
.bar-fill { background: #5b8c85 !important; }
.bar-fill.is-accent { background: #b91c1c !important; }
.waffle-layout { gap: 18px !important; }
.waffle-grid { grid-template-columns: repeat(7, 22px) !important; gap: 4px !important; }
.waffle-cell { width: 22px !important; height: 22px !important; border-radius: 4px !important; background: #e5e7eb !important; border-color: #d1d5db !important; }
.waffle-cell.is-gain { background: #5b8c85 !important; border-color: #46716b !important; }
.waffle-cell.is-harm { background: #b91c1c !important; border-color: #991b1b !important; }
.waffle-legend { flex-direction: column !important; gap: 4px !important; font-size: 9.5px !important; }
.kpi-box { padding: 8px 11px !important; }
.kpi-num { font-size: 19px !important; }
.kpi-desc { font-family: var(--font-sans) !important; font-size: 10.5px !important; line-height: 1.38 !important; }
.legend-dot { background: #e5e7eb !important; border-color: #cbd5e1 !important; }
.legend-dot.is-gain { background: #5b8c85 !important; border-color: #46716b !important; }
.legend-dot.is-harm { background: #b91c1c !important; border-color: #991b1b !important; }
.kpi-num.is-gain { color: #3d6b64 !important; }
.status-pill.is-ok { background: #ecfdf5 !important; color: #15803d !important; border-color: #86efac !important; }
.status-pill.is-warn { background: #fffbeb !important; color: #b45309 !important; border-color: #fcd34d !important; }
.status-pill.is-fail { background: #fef2f2 !important; color: #b91c1c !important; border-color: #fca5a5 !important; }
.stage-grid { gap: 10px !important; }
.stage-card { padding: 10px 11px !important; }
.stage-title { font-size: 12px !important; }
.stage-list { font-size: 10.5px !important; line-height: 1.42 !important; }
.chart-panel { justify-content: flex-start !important; }
.lookbook-grid { gap: 10px !important; }
.lookbook-card { padding: 8px !important; background: #f8faf9 !important; border-color: #d8dee3 !important; }
.lookbook-img-wrap { height: 158px !important; background: #ffffff !important; border-color: #e5e7eb !important; overflow: hidden !important; }
.lookbook-rank { font-size: 9px !important; }
.lookbook-name { font-size: 11px !important; }
.lookbook-film { font-size: 9.5px !important; }
.editorial-figure figcaption {
  margin-top: 10px !important;
  padding-top: 7px !important;
  border-top: 1px dashed #d1d5db !important;
  font-family: var(--font-sans) !important;
  font-size: 9.5px !important;
  line-height: 1.42 !important;
  color: #5b6472 !important;
}
"""


def inline_local_images(html_str: str) -> str:
    """Replace root-relative /images/... URLs with base64 data URIs for Playwright PDF rendering."""
    def repl(m: re.Match[str]) -> str:
        rel_url = m.group(1)
        local_path = SITE_DIR / "public" / rel_url.lstrip("/")
        if not local_path.exists():
            return m.group(0)
        mime, _ = mimetypes.guess_type(str(local_path))
        mime = mime or "image/png"
        b64 = base64.b64encode(local_path.read_bytes()).decode("ascii")
        return f'src="data:{mime};base64,{b64}"'

    return re.sub(r'src="(/images/[^"]+)"', repl, html_str)


def render_tufte_figures(
    blocks: list[dict[str, Any]], fig_dir: Path, editorial_css: str
) -> dict[int, dict[str, Any]]:
    """Render each non-table <figure> block to a cropped vector PDF and parse metadata."""
    fig_dir.mkdir(parents=True, exist_ok=True)
    rendered: dict[int, dict[str, Any]] = {}

    with sync_playwright() as p:
        browser = p.chromium.launch()
        fig_num = 0
        for idx, blk in enumerate(blocks):
            if blk["type"] != "figure":
                continue
            soup = BeautifulSoup(blk["html"], "html.parser")
            title_el = soup.select_one(".fig-title")
            kicker_el = soup.select_one(".fig-kicker")
            cap_el = soup.select_one("figcaption")
            title = title_el.get_text(" ", strip=True) if title_el else ""
            kicker = kicker_el.get_text(" ", strip=True) if kicker_el else ""
            caption = cap_el.get_text(" ", strip=True) if cap_el else title

            table_el = soup.select_one("table")
            if table_el is not None:
                headers = [th.get_text(" ", strip=True) for th in table_el.select("thead th")]
                rows = []
                for tr in table_el.select("tbody tr"):
                    rows.append([td.get_text(" ", strip=True) for td in tr.select("td")])
                rendered[idx] = {
                    "kind": "table",
                    "title": title,
                    "kicker": kicker,
                    "caption": caption,
                    "headers": headers,
                    "rows": rows,
                }
                continue

            fig_num += 1
            # Wide figure (SVG system map or 3-column lookbook grid) uses fullwidth figure*
            is_wide = bool(soup.select_one("svg[viewBox^='0 0 7'], .lookbook-grid"))
            w_px = 740 if is_wide else 560

            # Keep fine-print figcaption inside the chart graphic
            page = browser.new_page(viewport={"width": w_px, "height": 1100})
            fig_html_inlined = inline_local_images(blk["html"])
            html_doc = (
                "<!doctype html><html><head><meta charset='utf-8'>"
                f"<style>{editorial_css}\n{TUFTE_PRINT_CSS}</style>"
                f"</head><body><div id='fig-root' style='width:{w_px}px'>{fig_html_inlined}</div></body></html>"
            )
            page.set_content(html_doc, wait_until="load")
            box = page.locator("#fig-root").bounding_box()
            h_px = int(box["height"]) + 6
            pdf_path = fig_dir / f"fig_{fig_num:02d}.pdf"
            page.pdf(
                path=str(pdf_path),
                width=f"{w_px}px",
                height=f"{h_px}px",
                print_background=True,
                margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
            )
            page.close()
            rendered[idx] = {
                "kind": "figure",
                "num": fig_num,
                "wide": is_wide,
                "path": pdf_path,
                "title": title,
                "kicker": kicker,
                "caption": caption,
            }
        browser.close()

    return rendered


# ---------------------------------------------------------------------------
# Generate Tufte-handout LaTeX & compile PDF
# ---------------------------------------------------------------------------
def build_tufte_pdf(
    meta: dict[str, Any],
    blocks: list[dict[str, Any]],
    rendered_figs: dict[int, dict[str, Any]],
    work_dir: Path,
    out_pdf: Path,
) -> None:
    title = meta.get("title", "Untitled Paper")
    short_title = title.split(":")[0].strip()
    date_fmt = format_date_tufte(str(meta.get("date", "")))
    abstract = meta.get("description", "")

    tex_parts: list[str] = [
        r"\documentclass{tufte-handout}",
        r"\usepackage{graphicx}",
        r"\usepackage{booktabs}",
        r"\usepackage{xcolor}",
        r"\usepackage{amsmath}",
        r"\usepackage{fancyvrb}",
        r"\PassOptionsToPackage{hyphens}{url}",
        r"\usepackage{hyperref}",
        r"\expandafter\def\expandafter\UrlBreaks\expandafter{\UrlBreaks\do-\do_\do\/\do.}",
        r"\definecolor{tufteteal}{HTML}{5B8C85}",
        r"\definecolor{tuftered}{HTML}{B91C1C}",
        rf"\hypersetup{{colorlinks=true,linkcolor=black,urlcolor=black,citecolor=black,pdftitle={{{escape_latex_plain(title)}}},pdfauthor={{{AUTHOR_NAME}}}}}",
        rf"\title[{escape_latex_plain(short_title)}]{{{escape_latex_plain(title)}}}",
        rf"\author{{{AUTHOR_NAME}}}",
        rf"\date{{{escape_latex_plain(date_fmt)}}}",
        r"\begin{document}",
        r"\maketitle",
    ]

    if abstract:
        tex_parts.append(r"\begin{abstract}\noindent " + md_inline_to_latex(abstract) + r"\end{abstract}")

    tex_parts.append(r"\section{Overview}")

    in_references = False
    for idx, blk in enumerate(blocks):
        btype = blk["type"]

        if btype == "heading":
            htext = blk["text"]
            # Strip leading numbering like "1. " for clean Tufte italic section headers
            clean_h = re.sub(r"^\d+\.\s+", "", htext)
            if clean_h.lower() == "references":
                in_references = True
                tex_parts.append(r"\newpage")
                tex_parts.append(r"\section{References}")
            elif clean_h.lower().startswith("appendix"):
                in_references = False
                tex_parts.append(r"\newpage")
                tex_parts.append(rf"\section{{{md_inline_to_latex(clean_h)}}}")
            elif blk["level"] == 2:
                in_references = False
                tex_parts.append(rf"\section{{{md_inline_to_latex(clean_h)}}}")
            else:
                tex_parts.append(rf"\subsection{{{md_inline_to_latex(clean_h)}}}")
            continue

        if btype == "paragraph":
            tex_parts.append(md_inline_to_latex(blk["text"]) + "\n")
            continue

        if btype == "ul":
            tex_parts.append(r"\begin{itemize}")
            for item in blk["items"]:
                tex_parts.append(r"  \item " + md_inline_to_latex(item))
            tex_parts.append(r"\end{itemize}")
            continue

        if btype == "ol":
            tex_parts.append(r"\begin{enumerate}")
            for item in blk["items"]:
                if in_references:
                    tex_parts.append(r"  \item " + md_reference_to_latex(item))
                else:
                    tex_parts.append(r"  \item " + md_inline_to_latex(item))
            tex_parts.append(r"\end{enumerate}")
            continue

        if btype == "code":
            code_txt = blk["code"]
            lang = blk.get("lang", "").lower()
            max_len = max((len(l) for l in code_txt.splitlines()), default=0)
            rule_color = "tuftered" if lang == "json" else "tufteteal"
            use_fullwidth = max_len > 78
            if use_fullwidth:
                tex_parts.append(r"\begin{fullwidth}")
            tex_parts.append(
                rf"\begin{{Verbatim}}[fontsize=\scriptsize,baselinestretch=0.94,frame=leftline,framesep=8pt,framerule=1.2pt,rulecolor=\color{{{rule_color}}}]"
            )
            tex_parts.append(code_txt)
            tex_parts.append(r"\end{Verbatim}")
            if use_fullwidth:
                tex_parts.append(r"\end{fullwidth}")
            continue

        if btype == "figure" and idx in rendered_figs:
            info = rendered_figs[idx]
            if info["kind"] == "figure":
                env = "figure*" if info["wide"] else "figure"
                rel_path = info["path"].relative_to(work_dir)
                cap_title = escape_latex_plain(info["title"])
                tex_parts.append(rf"\begin{{{env}}}[htbp]")
                tex_parts.append(r"  \centering")
                tex_parts.append(rf"  \includegraphics[width=\linewidth]{{{rel_path}}}")
                tex_parts.append(rf"  \caption{{{cap_title}.}}")
                tex_parts.append(rf"\end{{{env}}}")
            elif info["kind"] == "table":
                headers = info["headers"]
                rows = info["rows"]
                col_spec = r"@{}p{2.3cm}p{4.5cm}p{8.4cm}@{}" if len(headers) == 3 else ("l" * len(headers))
                tex_parts.append(r"\begin{table*}[htbp]")
                tex_parts.append(r"  \centering")
                tex_parts.append(rf"  \begin{{tabular}}{{{col_spec}}}")
                tex_parts.append(r"    \toprule")
                tex_parts.append(
                    "    " + " & ".join(rf"\textbf{{{escape_latex_plain(h)}}}" for h in headers) + r" \\"
                )
                tex_parts.append(r"    \midrule")
                for r_i, row in enumerate(rows):
                    tex_parts.append("    " + " & ".join(escape_latex_plain(c) for c in row) + r" \\")
                    if r_i < len(rows) - 1:
                        tex_parts.append(r"    \addlinespace[4pt]")
                tex_parts.append(r"    \bottomrule")
                tex_parts.append(r"  \end{tabular}")
                tex_parts.append(r"  \par\vspace{10pt}")
                cap = escape_latex_plain(info["title"] + (". " + info["caption"] if info["caption"] else "."))
                tex_parts.append(rf"  \caption{{{cap}}}")
                tex_parts.append(r"\end{table*}")

    tex_parts.append(r"\end{document}")
    tex_path = work_dir / "paper.tex"
    tex_path.write_text("\n".join(tex_parts) + "\n", encoding="utf-8")

    # Compile twice for stable cross-references & headers
    for pass_num in (1, 2):
        res = subprocess.run(
            ["pdflatex", "-interaction=nonstopmode", "paper.tex"],
            cwd=work_dir,
            capture_output=True,
            text=True,
        )
        if res.returncode != 0 and pass_num == 2:
            print("pdflatex reported warnings/errors; tail of output:", file=sys.stderr)
            print(res.stdout[-1500:], file=sys.stderr)

    compiled = work_dir / "paper.pdf"
    if not compiled.exists():
        raise RuntimeError("pdflatex failed to produce paper.pdf")
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(compiled, out_pdf)


# ---------------------------------------------------------------------------
# Generate LinkedIn 4:5 (1080×1350) swipeable carousel PDF directly from Markdown
# ---------------------------------------------------------------------------
LINKEDIN_CSS = """
@page { size: 1080px 1350px; margin: 0; }
:root {
  --font-display: "Space Grotesk", -apple-system, BlinkMacSystemFont, "Helvetica Neue", sans-serif;
  --font-serif: "Instrument Serif", Georgia, serif;
  --font-sans: "Plus Jakarta Sans", -apple-system, BlinkMacSystemFont, "Helvetica Neue", sans-serif;
  --font-mono: "JetBrains Mono", "SF Mono", Menlo, monospace;

  --bg: #07080b;
  --surface: #0e1118;
  --surface-strong: #111520;
  --bg-subtle: rgba(255, 255, 255, 0.06);
  --code-bg: #0c0f16;
  --border: rgba(255, 255, 255, 0.14);
  --border-strong: rgba(255, 255, 255, 0.28);

  --text: #e2e6ef;
  --heading: #ffffff;
  --muted: #a6b0c3;
  --accent: #ff4545;
  --accent-soft: rgba(255, 69, 69, 0.16);
  --accent-border: rgba(255, 69, 69, 0.45);
  --radius-md: 16px;
  --shadow-sm: none;
}
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body {
  width: 1080px;
  background: var(--bg);
  color: var(--text);
  font-family: var(--font-sans);
  -webkit-font-smoothing: antialiased;
}
.slide {
  width: 1080px;
  height: 1350px;
  padding: 68px 72px 58px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  background: radial-gradient(circle at 85% 12%, rgba(255, 69, 69, 0.11), transparent 42%), var(--bg);
  page-break-after: always;
  break-after: page;
  position: relative;
  overflow: hidden;
}
.slide:last-child { page-break-after: auto; break-after: auto; }
.slide-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding-bottom: 22px;
  border-bottom: 1px solid var(--border);
  font-family: var(--font-mono);
  font-size: 16px;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--muted);
}
.slide-top .kicker { color: var(--accent); font-weight: 600; }
.slide-body {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 28px;
  padding: 28px 0;
}
.cover-eyebrow {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  font-family: var(--font-mono);
  font-size: 17px;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--accent);
  background: var(--accent-soft);
  border: 1px solid var(--accent-border);
  padding: 10px 18px;
  border-radius: 999px;
  width: fit-content;
}
.cover-title {
  font-family: var(--font-display);
  font-size: 74px;
  line-height: 1.05;
  letter-spacing: -0.03em;
  font-weight: 700;
  color: var(--heading);
}
.cover-desc {
  font-size: 28px;
  line-height: 1.48;
  color: var(--muted);
  max-width: 92%;
}
.cover-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 8px;
}
.cover-tag {
  font-family: var(--font-mono);
  font-size: 16px;
  color: var(--text);
  background: var(--bg-subtle);
  border: 1px solid var(--border);
  padding: 7px 14px;
  border-radius: 8px;
}
.slide-h2 {
  font-family: var(--font-display);
  font-size: 46px;
  line-height: 1.12;
  letter-spacing: -0.025em;
  font-weight: 700;
  color: var(--heading);
}
.slide-lead {
  font-size: 25px;
  line-height: 1.5;
  color: var(--text);
}
.slide-lead strong { color: var(--heading); }
.slide-fig-wrap figure.editorial-figure {
  margin: 0 !important;
  padding: 24px 26px 20px !important;
  background: var(--surface) !important;
  border: 1px solid var(--border-strong) !important;
  border-radius: 16px !important;
}
.slide-fig-wrap .fig-kicker { font-size: 14px !important; }
.slide-fig-wrap .fig-title { font-size: 22px !important; }
.slide-fig-wrap .fig-tag { font-size: 13px !important; }
.slide-fig-wrap .fig-prompt-bar { font-size: 16px !important; padding: 12px 16px !important; }
.slide-fig-wrap .bar-row-head { font-size: 18px !important; }
.slide-fig-wrap .bar-sub { font-size: 15px !important; }
.slide-fig-wrap .bar-value { font-size: 18px !important; }
.slide-fig-wrap .bar-track { height: 34px !important; }
.slide-fig-wrap .bar-note { font-size: 14px !important; }
.slide-fig-wrap .control-card-title { font-size: 15px !important; }
.slide-fig-wrap .control-card p { font-size: 15px !important; }
.slide-fig-wrap .status-pill { font-size: 13px !important; }
.slide-fig-wrap .stage-grid { gap: 16px !important; }
.slide-fig-wrap .stage-card { padding: 18px 18px !important; }
.slide-fig-wrap .stage-month { font-size: 13px !important; }
.slide-fig-wrap .stage-title { font-size: 19px !important; }
.slide-fig-wrap .stage-list { font-size: 15.5px !important; line-height: 1.48 !important; }
.slide-fig-wrap .lookbook-grid { gap: 14px !important; }
.slide-fig-wrap .lookbook-card { padding: 12px !important; }
.slide-fig-wrap .lookbook-img-wrap { height: 195px !important; overflow: hidden !important; }
.slide-fig-wrap .lookbook-rank { font-size: 12px !important; }
.slide-fig-wrap .lookbook-name { font-size: 15px !important; }
.slide-fig-wrap .lookbook-film { font-size: 13px !important; }
.slide-fig-wrap .kpi-num { font-size: 32px !important; }
.slide-fig-wrap .kpi-desc { font-size: 15px !important; }
.slide-fig-wrap .waffle-grid { grid-template-columns: repeat(7, 36px) !important; gap: 7px !important; }
.slide-fig-wrap .waffle-cell { width: 36px !important; height: 36px !important; border-radius: 7px !important; }
.slide-fig-wrap .waffle-legend { font-size: 14px !important; }
.slide-fig-wrap .boundary-matrix { font-size: 17px !important; }
.slide-fig-wrap .boundary-matrix th { font-size: 13px !important; padding: 10px 12px !important; }
.slide-fig-wrap .boundary-matrix td { padding: 13px 12px !important; line-height: 1.42 !important; }
.slide-fig-wrap .boundary-matrix td:first-child { font-size: 15px !important; }
.slide-fig-wrap figcaption { font-size: 14px !important; line-height: 1.48 !important; }
.slide-fig-wrap code {
  font-family: var(--font-mono);
  font-size: 0.88em;
  background: rgba(255,255,255,0.08);
  padding: 2px 6px;
  border-radius: 4px;
}
.code-card {
  background: var(--surface);
  border: 1px solid var(--border-strong);
  border-left: 4px solid var(--accent);
  border-radius: 14px;
  padding: 22px 26px;
}
.code-card-title {
  font-family: var(--font-mono);
  font-size: 15px;
  text-transform: uppercase;
  letter-spacing: 0.09em;
  color: var(--accent);
  margin-bottom: 12px;
}
.code-card pre {
  font-family: var(--font-mono);
  font-size: 15.5px;
  line-height: 1.48;
  color: #e6ebf5;
  white-space: pre-wrap;
  word-break: break-word;
}
.cta-box {
  background: var(--surface);
  border: 1px solid var(--accent-border);
  border-radius: 18px;
  padding: 34px 36px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}
.cta-url {
  font-family: var(--font-mono);
  font-size: 22px;
  color: var(--accent);
  font-weight: 600;
}
.cta-list {
  list-style: none;
  display: flex;
  flex-direction: column;
  gap: 12px;
  font-size: 22px;
  color: var(--text);
}
.cta-list li::before { content: "→ "; color: var(--accent); font-family: var(--font-mono); }
.slide-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding-top: 20px;
  border-top: 1px solid var(--border);
  font-family: var(--font-mono);
  font-size: 15px;
  color: var(--muted);
}
"""


def md_inline_to_html(text: str) -> str:
    text = html_lib.escape(text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", text)
    return text


def extract_cta_overrides(raw: str) -> tuple[str | None, list[str]]:
    hl_m = re.search(r"<!--\s*cta-headline:\s*(.*?)\s*-->", raw)
    headline = hl_m.group(1).strip() if hl_m else None
    bullets = [m.group(1).strip() for m in re.finditer(r"<!--\s*cta-bullet:\s*(.*?)\s*-->", raw)]
    return headline, bullets


def build_linkedin_pdf(
    slug: str,
    meta: dict[str, Any],
    blocks: list[dict[str, Any]],
    editorial_css: str,
    out_pdf: Path,
    raw_md: str = "",
) -> int:
    title = meta.get("title", "Untitled")
    desc = meta.get("description", "")
    date_short = format_date_short(str(meta.get("date", "")))
    tags = meta.get("tags", [])
    cta_headline_override, cta_bullets_override = extract_cta_overrides(raw_md)

    # Collect sections paired with their figures + lead paragraphs
    slides_data: list[dict[str, Any]] = []

    # Slide 1: Cover
    slides_data.append({"kind": "cover"})

    # Group blocks by top-level ## section (before References)
    current_sec = "Overview"
    sec_paras: dict[str, list[str]] = {"Overview": []}
    sec_figs: dict[str, list[str]] = {"Overview": []}
    sec_codes: dict[str, list[tuple[str, str]]] = {}
    sec_order: list[str] = ["Overview"]
    current_sub = ""

    for blk in blocks:
        if blk["type"] == "heading":
            clean_h = re.sub(r"^\d+\.\s+", "", blk["text"])
            if clean_h.lower() == "references":
                break
            if blk["level"] == 2:
                current_sec = clean_h
                current_sub = ""
                if current_sec not in sec_order:
                    sec_order.append(current_sec)
                    sec_paras[current_sec] = []
                    sec_figs[current_sec] = []
                    sec_codes[current_sec] = []
            else:
                current_sub = clean_h
        elif blk["type"] == "paragraph":
            sec_paras.setdefault(current_sec, []).append(blk["text"])
        elif blk["type"] == "figure":
            sec_figs.setdefault(current_sec, []).append(blk["html"])
        elif blk["type"] == "code" and current_sec.lower().startswith("appendix"):
            sec_codes.setdefault(current_sec, []).append((current_sub or blk.get("lang", "code"), blk["code"]))

    # Create one focused slide per visual section
    for sec in sec_order:
        figs = sec_figs.get(sec, [])
        paras = sec_paras.get(sec, [])
        codes = sec_codes.get(sec, [])

        if figs:
            # Pick the sharpest concise takeaway paragraph (first non-empty <= 280 chars, or trimmed first)
            lead_raw = next((p for p in paras if 80 <= len(p) <= 280), paras[0] if paras else "")
            # Strip parenthetical markdown-link citations before truncating for clean slide copy
            lead = re.sub(r"\s*\(\[[^\]]+\]\([^)]+\)(?:,\s*\[[^\]]+\]\([^)]+\))*\)", "", lead_raw)
            lead = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", lead)
            if len(lead) > 260:
                lead = lead[:255].rsplit(" ", 1)[0] + "…"
            for fig_html in figs:
                slides_data.append({
                    "kind": "figure_slide",
                    "section": sec,
                    "lead": lead,
                    "fig_html": fig_html,
                })
        elif codes:
            # Show the first two compact harness snippets (sandbox + egress guard)
            slides_data.append({
                "kind": "code_slide",
                "section": sec,
                "lead": paras[0] if paras else "",
                "snippets": codes[:2],
            })

    # Final Slide: CTA + Read Full Paper
    slides_data.append({"kind": "cta"})

    total = len(slides_data)
    slide_htmls: list[str] = []

    for i, sd in enumerate(slides_data, start=1):
        num_str = f"{i:02d} / {total:02d}"
        top_bar = (
            f'<div class="slide-top">'
            f'<span class="kicker">THE MIND OF MOURTALLAH · {date_short}</span>'
            f'<span>{num_str}</span>'
            f'</div>'
        )
        foot_bar = (
            f'<div class="slide-foot">'
            f'<span>{AUTHOR_NAME}</span>'
            f'<span>{SITE_DOMAIN}/blog/{slug}/</span>'
            f'</div>'
        )

        if sd["kind"] == "cover":
            tag_pills = "".join(f'<span class="cover-tag">#{html_lib.escape(str(t))}</span>' for t in tags)
            tag_set = {str(t).lower() for t in tags}
            cover_eyebrow = "TASTE LOG · SWIPE →" if ("taste-log" in tag_set or "culture" in tag_set) else "TECHNICAL BRIEF · SWIPE →"
            body_html = (
                f'<div class="slide-body">'
                f'<div class="cover-eyebrow">{cover_eyebrow}</div>'
                f'<h1 class="cover-title">{html_lib.escape(title)}</h1>'
                f'<p class="cover-desc">{md_inline_to_html(desc)}</p>'
                f'<div class="cover-tags">{tag_pills}</div>'
                f'</div>'
            )
        elif sd["kind"] == "figure_slide":
            sec_title = html_lib.escape(sd["section"])
            lead_html = f'<p class="slide-lead">{md_inline_to_html(sd["lead"])}</p>' if sd["lead"] else ""
            fig_inlined = inline_local_images(sd["fig_html"])
            body_html = (
                f'<div class="slide-body">'
                f'<h2 class="slide-h2">{sec_title}</h2>'
                f'{lead_html}'
                f'<div class="slide-fig-wrap">{fig_inlined}</div>'
                f'</div>'
            )
        elif sd["kind"] == "code_slide":
            cards = []
            for label, code in sd["snippets"]:
                clean_label = label.replace("`", "")
                lines = [l for l in code.splitlines() if not l.startswith('"""')][:17]
                if len(code.splitlines()) > 17:
                    is_ts = any(k in code for k in ("export ", "interface ", "const ", "function "))
                    prefix = "//" if is_ts else "#"
                    lines.append(f"{prefix} … full snippet in blog post & PDF appendix")
                snippet = html_lib.escape("\n".join(lines))
                cards.append(
                    f'<div class="code-card">'
                    f'<div class="code-card-title">{html_lib.escape(clean_label)}</div>'
                    f'<pre>{snippet}</pre>'
                    f'</div>'
                )
            body_html = (
                f'<div class="slide-body">'
                f'<h2 class="slide-h2">{html_lib.escape(sd["section"])}</h2>'
                f'{"".join(cards)}'
                f'</div>'
            )
        else:
            appendix_sec = next((s for s in sec_order if s.lower().startswith("appendix")), None)
            if cta_headline_override:
                cta_headline = cta_headline_override
            else:
                all_paras = [p for s in sec_order for p in sec_paras.get(s, [])]
                last_p = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", all_paras[-1]) if all_paras else title
                last_p = re.sub(r"[*_`]", "", last_p).strip()
                sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", last_p) if s.strip()]
                candidate = sentences[-1] if sentences else title
                cta_headline = candidate if 20 <= len(candidate) <= 130 else title

            if cta_bullets_override:
                cta_items = cta_bullets_override
            else:
                cta_items = [
                    "Full essay + interactive figures on the blog",
                    "Downloadable Tufte-typeset PDF with full references",
                ]
                if appendix_sec:
                    clean_app = re.sub(r"^Appendix:\s*", "", appendix_sec, flags=re.I)
                    cta_items.append(f"Copy-pasteable code appendix ({clean_app})")

            eyebrow = "FULL PAPER + CODE" if appendix_sec else "FULL PAPER"
            li_html = "".join(f"<li>{html_lib.escape(b)}</li>" for b in cta_items)
            h2_size = "52px" if len(cta_headline) > 75 else "60px"
            body_html = (
                f'<div class="slide-body">'
                f'<div class="cover-eyebrow">{eyebrow}</div>'
                f'<h2 class="cover-title" style="font-size:{h2_size};">{html_lib.escape(cta_headline)}</h2>'
                f'<div class="cta-box">'
                f'<ul class="cta-list">{li_html}</ul>'
                f'<div class="cta-url">https://{SITE_DOMAIN}/blog/{slug}/</div>'
                f'</div>'
                f'</div>'
            )

        slide_htmls.append(f'<section class="slide">{top_bar}{body_html}{foot_bar}</section>')

    full_html = (
        "<!doctype html><html><head><meta charset='utf-8'>"
        '<link rel="preconnect" href="https://fonts.googleapis.com">'
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
        '<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=JetBrains+Mono:wght@400;500;600&family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@600;700&display=swap" rel="stylesheet">'
        f"<style>{editorial_css}\n{LINKEDIN_CSS}</style>"
        f"</head><body>{''.join(slide_htmls)}</body></html>"
    )

    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1080, "height": 1350})
        page.set_content(full_html, wait_until="networkidle")
        page.pdf(
            path=str(out_pdf),
            width="1080px",
            height="1350px",
            print_background=True,
            margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
        )
        browser.close()
    return total


# ---------------------------------------------------------------------------
# Main CLI
# ---------------------------------------------------------------------------
def main() -> int:
    parser = argparse.ArgumentParser(
        description="Regenerate Tufte PDF paper + LinkedIn 4:5 carousel PDF from a blog post Markdown file."
    )
    parser.add_argument("slug", help="Blog post slug (e.g. grok-build-supply-chain)")
    parser.add_argument("--paper-slug", help="Override output folder/file PascalCase name")
    parser.add_argument("--skip-tufte", action="store_true", help="Skip Tufte LaTeX PDF")
    parser.add_argument("--skip-linkedin", action="store_true", help="Skip LinkedIn carousel PDF")
    args = parser.parse_args()

    slug = args.slug.removesuffix(".md")
    md_path = BLOG_DIR / f"{slug}.md"
    if not md_path.exists():
        print(f"Error: blog post not found at {md_path}", file=sys.stderr)
        return 1

    raw = md_path.read_text(encoding="utf-8")
    meta, body = parse_frontmatter(raw)
    paper_slug = args.paper_slug or meta.get("paperSlug") or slug_to_pascal(slug)
    out_dir = PROJECTS_PUBLIC_DIR / paper_slug
    tufte_pdf = out_dir / f"{paper_slug}.pdf"
    linkedin_pdf = out_dir / f"{paper_slug}-linkedin.pdf"

    blocks = parse_blocks(body)
    editorial_css = extract_editorial_css()

    with tempfile.TemporaryDirectory(prefix=f"paper-{slug}-") as tmp:
        work_dir = Path(tmp)
        if not args.skip_tufte:
            rendered_figs = render_tufte_figures(blocks, work_dir / "figures", editorial_css)
            build_tufte_pdf(meta, blocks, rendered_figs, work_dir, tufte_pdf)
            print(f"[OK] Tufte PDF:    {tufte_pdf}")

        if not args.skip_linkedin:
            slides = build_linkedin_pdf(slug, meta, blocks, editorial_css, linkedin_pdf, raw_md=raw)
            print(f"[OK] LinkedIn PDF: {linkedin_pdf} ({slides} slides, 1080x1350)")

    return 0


if __name__ == "__main__":
    sys.exit(main())
