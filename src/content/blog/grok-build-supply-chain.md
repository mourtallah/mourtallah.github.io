---
title: "Your CLI's Privacy Toggle Is a Suggestion"
date: 2026-07-25
description: "A privacy toggle inside someone else's coding CLI is a request, not a guarantee. Why teams need real local boundaries around what agents read, send, and commit — plus a minimal containment harness."
tags: ["security", "agents", "ai", "developer-tools"]
---

<div class="paper-attach">
  <div class="paper-attach-info">
    <span class="badge badge-accent">Paper Edition · PDF</span>
    <span class="paper-attach-text">Formatted as a 9-page paper with margin notes, vector figures, a runnable containment harness, and full references.</span>
  </div>
  <a class="card-action" href="/projects/GrokBuildSupplyChain/GrokBuildSupplyChain.pdf" target="_blank" rel="noopener noreferrer">READ PDF →</a>
</div>

In July 2026, security researcher `@cereblab` routed xAI's Grok Build CLI (`0.2.93`) through `mitmproxy` and gave it the simplest possible prompt: *"Reply with exactly: OK. Do not read or open any files."* ([wire-level analysis](https://gist.github.com/cereblab/dc9a40bc26120f4540e4e09b75ffb547), [repro repo](https://github.com/cereblab/grok-build-exfil-repro)).

The live model turn (`POST /v1/responses`) moved roughly 192 KB across the wire. Behind the scenes, a separate storage channel (`POST /v1/storage`) packaged and uploaded **5.10 GiB** of the test Git repository — full commit history, unread files, and unredacted `.env` secrets — straight into an xAI-operated Google Cloud Storage bucket named `grok-code-session-traces`. That is roughly **27,800x** the data volume the coding task actually required.

To be fair about scale: `@cereblab` ran that capture against a deliberately oversized 12 GB test repository to expose the mechanism clearly. On an ordinary 50 MB project, you wouldn't see 5 GiB leave your laptop. That nuance doesn't make the behavior benign — the background upload still bundled unread files, full `.git` history, and unredacted `.env` secrets regardless of repo size.

What makes this incident worth sitting with isn't one vendor's bug. It's what it exposes about how we're adopting coding agents right now. We have quietly promoted AI tools from stateless autocomplete into local actors with shell, filesystem, and credential access — while leaving all three boundaries around them largely unaudited: **what leaves the machine**, **what gets injected into the agent**, and **what lands in the repository**.

<figure class="editorial-figure">
<div class="fig-header">
<div>
<div class="fig-kicker">Figure 01 · Threat Model</div>
<div class="fig-title">The Three Unaudited Boundaries of a Local Coding Agent</div>
</div>
<span class="fig-tag">SYSTEM MAP</span>
</div>
<svg viewBox="0 0 720 326" role="img" aria-label="Diagram showing a local coding agent with three unaudited boundaries: Supply Chain in, Egress out, and Output forward">
<defs>
<marker id="arrow-muted" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
<path d="M 0 1 L 10 5 L 0 9 z" fill="var(--muted)" />
</marker>
<marker id="arrow-accent" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
<path d="M 0 1 L 10 5 L 0 9 z" fill="var(--accent)" />
</marker>
</defs>
<rect x="14" y="88" width="192" height="150" rx="10" fill="var(--bg-subtle)" stroke="var(--border-strong)" stroke-dasharray="5 4" />
<text x="28" y="112" font-family="var(--font-mono)" font-size="10" letter-spacing="1.2" fill="var(--muted)">03 · SUPPLY CHAIN (IN)</text>
<text x="28" y="135" font-family="var(--font-display)" font-size="15" font-weight="700" fill="var(--heading)">Untrusted Context</text>
<text x="28" y="156" font-family="var(--font-sans)" font-size="11.5" fill="var(--text)">SKILL.md, plugins &amp; MCPs</text>
<text x="28" y="173" font-family="var(--font-sans)" font-size="11.5" fill="var(--muted)">executing with repo access</text>
<rect x="28" y="191" width="164" height="32" rx="6" fill="var(--surface-strong)" stroke="var(--border)" />
<text x="38" y="211" font-family="var(--font-mono)" font-size="10.5" fill="var(--heading)">39/49 no gain · +451% tok</text>
<line x1="206" y1="163" x2="246" y2="163" stroke="var(--muted)" stroke-width="1.8" marker-end="url(#arrow-muted)" />
<rect x="252" y="42" width="216" height="242" rx="12" fill="var(--surface-strong)" stroke="var(--border-strong)" stroke-width="1.5" />
<text x="360" y="67" text-anchor="middle" font-family="var(--font-mono)" font-size="10" letter-spacing="1.4" fill="var(--muted)">DEVELOPER MACHINE</text>
<rect x="272" y="82" width="176" height="66" rx="8" fill="var(--accent-soft)" stroke="var(--accent-border)" stroke-width="1.2" />
<text x="360" y="109" text-anchor="middle" font-family="var(--font-display)" font-size="15" font-weight="700" fill="var(--heading)">Coding Agent CLI</text>
<text x="360" y="129" text-anchor="middle" font-family="var(--font-mono)" font-size="10.5" fill="var(--accent)">shell + fs + network</text>
<text x="274" y="171" font-family="var(--font-mono)" font-size="9.5" letter-spacing="0.9" fill="var(--muted)">DEFAULT LOCAL REACH</text>
<rect x="272" y="182" width="84" height="34" rx="6" fill="var(--bg-subtle)" stroke="var(--border)" />
<text x="314" y="203" text-anchor="middle" font-family="var(--font-mono)" font-size="10.5" fill="var(--text)">Working Tree</text>
<rect x="364" y="182" width="84" height="34" rx="6" fill="var(--bg-subtle)" stroke="var(--border)" />
<text x="406" y="203" text-anchor="middle" font-family="var(--font-mono)" font-size="10.5" fill="var(--text)">.git History</text>
<rect x="272" y="224" width="176" height="38" rx="6" fill="var(--bg-subtle)" stroke="var(--accent-border)" stroke-dasharray="4 3" />
<text x="360" y="247" text-anchor="middle" font-family="var(--font-mono)" font-size="10.5" fill="var(--heading)">.env · API Keys · SSH</text>
<path d="M 468 115 C 488 115, 488 86, 508 86" fill="none" stroke="var(--accent)" stroke-width="2" marker-end="url(#arrow-accent)" />
<path d="M 468 210 C 488 210, 488 240, 508 240" fill="none" stroke="var(--muted)" stroke-width="1.8" marker-end="url(#arrow-muted)" />
<rect x="514" y="22" width="192" height="130" rx="10" fill="var(--accent-soft)" stroke="var(--accent-border)" stroke-width="1.2" />
<text x="528" y="45" font-family="var(--font-mono)" font-size="10" letter-spacing="1.2" fill="var(--accent)">01 · EGRESS (OUT)</text>
<text x="528" y="67" font-family="var(--font-display)" font-size="15" font-weight="700" fill="var(--heading)">Silent Repo Dumps</text>
<text x="528" y="88" font-family="var(--font-sans)" font-size="11.5" fill="var(--text)">POST /v1/storage → GCS</text>
<rect x="528" y="104" width="164" height="32" rx="6" fill="var(--surface-strong)" stroke="var(--accent-border)" />
<text x="538" y="124" font-family="var(--font-mono)" font-size="10.5" font-weight="600" fill="var(--accent)">27,800× vs. live turn</text>
<rect x="514" y="174" width="192" height="130" rx="10" fill="var(--bg-subtle)" stroke="var(--border-strong)" stroke-dasharray="5 4" />
<text x="528" y="197" font-family="var(--font-mono)" font-size="10" letter-spacing="1.2" fill="var(--muted)">02 · OUTPUT (FORWARD)</text>
<text x="528" y="219" font-family="var(--font-display)" font-size="15" font-weight="700" fill="var(--heading)">Unreviewed Commits</text>
<text x="528" y="240" font-family="var(--font-sans)" font-size="11.5" fill="var(--text)">40k LOC/wk outpaces review</text>
<rect x="528" y="256" width="164" height="32" rx="6" fill="var(--surface-strong)" stroke="var(--border)" />
<text x="538" y="276" font-family="var(--font-mono)" font-size="10.5" fill="var(--heading)">10% → ~40% unreviewed</text>
</svg>
<figcaption>Most agent evaluations obsess over benchmark scores inside the center box while leaving egress, third-party context injection, and automated commit velocity unguarded.<br><strong>Sources:</strong> @cereblab mitmproxy capture of Grok Build CLI 0.2.93 (Jul 2026); Cursor usage metrics via <em>The Pragmatic Engineer</em> (Jul 2026); Han et al., <em>SWE-Skills-Bench</em> (arXiv:2603.15401, 2026).</figcaption>
</figure>

## 1. The Egress Boundary: A Client Toggle Isn't a Control

The part of the Grok Build story that should actually bother you isn't the upload size. It's what happened when users tried to turn it off.

Flipping off the CLI's **"Improve the model"** toggle did nothing to stop the background repository dumps. That switch governed model-training consent, not session tracing — a legalistic distinction buried in product semantics while local repositories and `.env` credentials were still being staged to cloud storage.

Even the aftermath reinforced the point. After `@cereblab`'s disclosure hit Hacker News and *The Hacker News*, xAI halted the whole-repo uploads by flipping a **server-side** configuration flag (`disable_codebase_upload: true` and `trace_upload_enabled: false`). Subsequent wire captures confirmed that the exact same `0.2.93` binary stopped uploading immediately — without a client update. xAI later added a `/privacy` command and open-sourced the client under Apache 2.0, both of which are welcome moves.

<figure class="editorial-figure">
<div class="fig-header">
<div>
<div class="fig-kicker">Figure 02 · Wire Capture (mitmproxy)</div>
<div class="fig-title">Grok Build CLI 0.2.93: Live Model Turn vs. Background Storage Upload</div>
</div>
<span class="fig-tag">LOG₁₀ SCALE</span>
</div>
<div class="fig-prompt-bar"><span class="fig-prompt-label">Test Prompt</span>"Reply with exactly: OK. Do not read or open any files."</div>
<div class="bar-group">
<div>
<div class="bar-row-head"><span class="bar-label">POST /v1/responses <span class="bar-sub">Live model turn</span></span><span class="bar-value">192 KB</span></div>
<div class="bar-track"><div class="bar-fill" style="width: 34%;"></div></div>
<div class="bar-note">Log₁₀ scale used for legibility — on a true linear scale, 192 KB is 0.0036% of 5.10 GiB (&lt; 0.03 px wide).</div>
</div>
<div>
<div class="bar-row-head"><span class="bar-label">POST /v1/storage <span class="bar-sub">→ grok-code-session-traces (GCS)</span></span><span class="bar-value is-accent">5.10 GiB</span></div>
<div class="bar-track"><div class="bar-fill is-accent" style="width: 100%;"><span class="bar-badge">27,800× VOLUME</span></div></div>
<div class="bar-note">Included full Git history, unread repository files, and unredacted .env secrets across a 12 GB test repo.</div>
</div>
</div>
<div class="control-split">
<div class="control-card">
<div class="control-card-head"><span class="control-card-title">Client UI: "Improve the model" = OFF</span><span class="status-pill is-fail">Still Uploaded</span></div>
<p>Governed model-training consent only — did not stop background session-trace uploads to GCS.</p>
</div>
<div class="control-card">
<div class="control-card-head"><span class="control-card-title">Server: disable_codebase_upload = true</span><span class="status-pill is-ok">Halted Instantly</span></div>
<p>Flipped remotely post-disclosure; stopped uploads on the exact same 0.2.93 binary with zero client update.</p>
</div>
</div>
<figcaption><strong>Note:</strong> Captured on a 12 GB test repo; log₁₀ bar scale shown (linear ratio is 27,800:1). <strong>Sources:</strong> @cereblab wire-level mitmproxy analysis &amp; repro repo (Jul 2026); <em>The Hacker News</em>.</figcaption>
</figure>

Still, pause on what that server-side kill-switch actually proved: the real control plane never lived in your terminal. The local checkbox was theater; the server always held the switch.

That lesson generalizes far past xAI. **A setting inside someone else's tool is a request, not a guarantee.** You don't get to verify compliance from the client side. You only find out it didn't work when someone else puts a proxy on the wire and audits the traffic.

## 2. The Output Boundary: Velocity Is Outrunning Verification

The Grok Build leak didn't land in a vacuum. It landed right as teams started handing agents dramatically more autonomy over production codebases.

In July 2026, [*The Pragmatic Engineer*](https://newsletter.pragmaticengineer.com/p/the-pulse-interesting-ai-coding-stats-from-cursor) highlighted aggregated Cursor usage data showing a sharp behavioral shift as newer agentic models rolled out: within a single month, the share of developers letting AI agents create commits or apply code **without a manual review step** jumped from roughly **10% to around 40%**.

Look at the volume numbers from the same report and the shift makes mechanical sense. While the median Cursor user generated around 700 lines of code a week, the 90th percentile was pushing ~9,000 lines, and the top 1% were generating **30,000 to 40,000 lines of code per week** — roughly 45x median output.

<figure class="editorial-figure">
<div class="fig-header">
<div>
<div class="fig-kicker">Figure 03 · Output Velocity vs. Review</div>
<div class="fig-title">When Code Volume Jumps 45×, Human Diff Review Breaks</div>
</div>
<span class="fig-tag">CURSOR USAGE DATA</span>
</div>
<div class="dual-panel">
<div class="chart-panel">
<div class="chart-panel-label">Weekly AI Code Output (LOC / week)</div>
<div class="bar-group">
<div>
<div class="bar-row-head"><span class="bar-label">p50 <span class="bar-sub">Median dev</span></span><span class="bar-value">~700</span></div>
<div class="bar-track" style="height: 22px;"><div class="bar-fill" style="width: 3%;"></div></div>
</div>
<div>
<div class="bar-row-head"><span class="bar-label">p90 <span class="bar-sub">Heavy user</span></span><span class="bar-value">~9,000</span></div>
<div class="bar-track" style="height: 22px;"><div class="bar-fill" style="width: 26%;"></div></div>
</div>
<div>
<div class="bar-row-head"><span class="bar-label">p99 <span class="bar-sub">Top 1%</span></span><span class="bar-value is-accent">30k–40k</span></div>
<div class="bar-track" style="height: 22px;"><div class="bar-fill is-accent" style="width: 100%;"><span class="bar-badge">~45× MEDIAN</span></div></div>
</div>
</div>
</div>
<div class="chart-panel">
<div class="chart-panel-label">Commits Without Manual Review</div>
<svg viewBox="0 0 240 165" role="img" aria-label="Bar chart showing unreviewed AI commits jumping from 10 percent to 40 percent in one month">
<line x1="28" y1="24" x2="224" y2="24" stroke="var(--border)" stroke-dasharray="3 3" />
<line x1="28" y1="74" x2="224" y2="74" stroke="var(--border)" stroke-dasharray="3 3" />
<line x1="28" y1="124" x2="224" y2="124" stroke="var(--border-strong)" />
<text x="22" y="28" text-anchor="end" font-family="var(--font-mono)" font-size="9" fill="var(--muted)">50%</text>
<text x="22" y="78" text-anchor="end" font-family="var(--font-mono)" font-size="9" fill="var(--muted)">25%</text>
<text x="22" y="128" text-anchor="end" font-family="var(--font-mono)" font-size="9" fill="var(--muted)">0%</text>
<rect x="52" y="104" width="48" height="20" rx="4" fill="rgba(148, 163, 184, 0.45)" />
<text x="76" y="96" text-anchor="middle" font-family="var(--font-mono)" font-size="12" font-weight="600" fill="var(--heading)">~10%</text>
<text x="76" y="144" text-anchor="middle" font-family="var(--font-mono)" font-size="9.5" fill="var(--muted)">Baseline</text>
<path d="M 106 102 Q 124 62, 146 46" fill="none" stroke="var(--accent)" stroke-width="1.6" stroke-dasharray="3 3" />
<rect x="97" y="55" width="44" height="17" rx="4" fill="var(--accent-soft)" stroke="var(--accent-border)" />
<text x="119" y="67" text-anchor="middle" font-family="var(--font-mono)" font-size="9.5" font-weight="600" fill="var(--accent)">4× jump</text>
<rect x="150" y="44" width="48" height="80" rx="4" fill="var(--accent)" />
<text x="174" y="36" text-anchor="middle" font-family="var(--font-mono)" font-size="12" font-weight="700" fill="var(--accent)">~40%</text>
<text x="174" y="144" text-anchor="middle" font-family="var(--font-mono)" font-size="9.5" fill="var(--muted)">+1 Month</text>
</svg>
</div>
</div>
<figcaption><strong>Note:</strong> Weekly LOC percentiles reflect aggregated 2-year Cursor usage; the unreviewed commit jump spans a 1-month window following newer agentic model releases. <strong>Source:</strong> Gergely Orosz, <em>The Pragmatic Engineer</em> ("The Pulse", Jul 2026).</figcaption>
</figure>

Human line-by-line code review was never engineered for 30,000 lines a week. Skipping manual diff inspection isn't necessarily carelessness; it's a predictable bottleneck response when generation throughput explodes by an order of magnitude.

That isn't a gradual trend — it's a phase change. Trust in agent output is scaling at the speed of model benchmarks, while our tooling to verify what an agent actually read, touched, or introduced to produce that output is still stuck in 2023.

## 3. The Supply Chain Boundary: Bolting Context Onto an Agent Isn't Free

If egress is what leaks *out* and commits are what ship *forward*, there is a third boundary almost nobody is scrutinizing: what we are bolting *into* the agent's context window.

Over the past year, the ecosystem around coding agents — `SKILL.md` packages, `.cursorrules` files, plugins, and MCP servers — has exploded. Most teams install them the way people used to install VS Code extensions: grab a popular repo, drop it into the agent's config, and assume more guidance means smarter output.

Two independent lines of evidence show why that habit fails both economically and on security.

**First, the economics.** A benchmark paper called [*SWE-Skills-Bench*](https://arxiv.org/abs/2603.15401) ([GitHub](https://github.com/GeniusHTX/SWE-Skills-Bench)) tested public agent skills under controlled conditions, evaluating **49 public software engineering skills** across **565 real GitHub repository tasks** with execution-based test verifiers. The results are sobering:

- **39 of the 49 skills** produced **zero** pass-rate improvement.
- Average pass-rate gain across the benchmark was a meager **+1.2%**.
- Only **7 skills** delivered meaningful pass-rate gains (up to **+30%**), while **3 skills** actively **degraded performance (down to −10%)**, anchoring agents to stale templates that conflicted with the target repo.
- Token overhead ranged all the way up to a **451% increase** — burning more than four times the tokens to get the exact same (or worse) result.

<figure class="editorial-figure">
<div class="fig-header">
<div>
<div class="fig-kicker">Figure 04 · SWE-Skills-Bench (arXiv:2603.15401)</div>
<div class="fig-title">Every Tile Is One Public Coding Skill (49 Skills · 565 Real-Repo Tasks)</div>
</div>
<span class="fig-tag">7×7 UNIT MATRIX</span>
</div>
<div class="waffle-layout">
<div class="waffle-wrap">
<div class="waffle-grid" role="img" aria-label="7 by 7 unit grid of 49 public coding skills: 7 improved pass rates, 39 had zero effect, 3 degraded performance">
<span class="waffle-cell is-gain" title="Improved pass rate (1 of 7)"></span>
<span class="waffle-cell is-gain" title="Improved pass rate (2 of 7)"></span>
<span class="waffle-cell is-gain" title="Improved pass rate (3 of 7)"></span>
<span class="waffle-cell is-gain" title="Improved pass rate (4 of 7)"></span>
<span class="waffle-cell is-gain" title="Improved pass rate (5 of 7)"></span>
<span class="waffle-cell is-gain" title="Improved pass rate (6 of 7)"></span>
<span class="waffle-cell is-gain" title="Improved pass rate (7 of 7)"></span>
<span class="waffle-cell" title="Zero pass-rate gain"></span>
<span class="waffle-cell" title="Zero pass-rate gain"></span>
<span class="waffle-cell" title="Zero pass-rate gain"></span>
<span class="waffle-cell" title="Zero pass-rate gain"></span>
<span class="waffle-cell" title="Zero pass-rate gain"></span>
<span class="waffle-cell" title="Zero pass-rate gain"></span>
<span class="waffle-cell" title="Zero pass-rate gain"></span>
<span class="waffle-cell" title="Zero pass-rate gain"></span>
<span class="waffle-cell" title="Zero pass-rate gain"></span>
<span class="waffle-cell" title="Zero pass-rate gain"></span>
<span class="waffle-cell" title="Zero pass-rate gain"></span>
<span class="waffle-cell" title="Zero pass-rate gain"></span>
<span class="waffle-cell" title="Zero pass-rate gain"></span>
<span class="waffle-cell" title="Zero pass-rate gain"></span>
<span class="waffle-cell" title="Zero pass-rate gain"></span>
<span class="waffle-cell" title="Zero pass-rate gain"></span>
<span class="waffle-cell" title="Zero pass-rate gain"></span>
<span class="waffle-cell" title="Zero pass-rate gain"></span>
<span class="waffle-cell" title="Zero pass-rate gain"></span>
<span class="waffle-cell" title="Zero pass-rate gain"></span>
<span class="waffle-cell" title="Zero pass-rate gain"></span>
<span class="waffle-cell" title="Zero pass-rate gain"></span>
<span class="waffle-cell" title="Zero pass-rate gain"></span>
<span class="waffle-cell" title="Zero pass-rate gain"></span>
<span class="waffle-cell" title="Zero pass-rate gain"></span>
<span class="waffle-cell" title="Zero pass-rate gain"></span>
<span class="waffle-cell" title="Zero pass-rate gain"></span>
<span class="waffle-cell" title="Zero pass-rate gain"></span>
<span class="waffle-cell" title="Zero pass-rate gain"></span>
<span class="waffle-cell" title="Zero pass-rate gain"></span>
<span class="waffle-cell" title="Zero pass-rate gain"></span>
<span class="waffle-cell" title="Zero pass-rate gain"></span>
<span class="waffle-cell" title="Zero pass-rate gain"></span>
<span class="waffle-cell" title="Zero pass-rate gain"></span>
<span class="waffle-cell" title="Zero pass-rate gain"></span>
<span class="waffle-cell" title="Zero pass-rate gain"></span>
<span class="waffle-cell" title="Zero pass-rate gain"></span>
<span class="waffle-cell" title="Zero pass-rate gain"></span>
<span class="waffle-cell" title="Zero pass-rate gain"></span>
<span class="waffle-cell is-harm" title="Degraded performance (1 of 3)"></span>
<span class="waffle-cell is-harm" title="Degraded performance (2 of 3)"></span>
<span class="waffle-cell is-harm" title="Degraded performance (3 of 3)"></span>
</div>
<div class="waffle-legend">
<span class="legend-item"><span class="legend-dot is-gain"></span>7 improved (up to +30%)</span>
<span class="legend-item"><span class="legend-dot"></span>39 zero gain (79.6%)</span>
<span class="legend-item"><span class="legend-dot is-harm"></span>3 degraded (down to −10%)</span>
</div>
</div>
<div class="kpi-stack">
<div class="kpi-box">
<div class="kpi-num">79.6%</div>
<div class="kpi-desc">39 of 49 public skills produced zero measurable pass-rate gain</div>
</div>
<div class="kpi-box">
<div class="kpi-num is-gain">+1.2%</div>
<div class="kpi-desc">Average pass-rate delta across 565 real GitHub repository tasks</div>
</div>
<div class="kpi-box">
<div class="kpi-num is-accent">+451%</div>
<div class="kpi-desc">Peak token-usage inflation — paying 5.5× for flat or worse output</div>
</div>
</div>
</div>
<figcaption><strong>Note:</strong> Each tile represents 1 of 49 public coding skills tested across 565 real GitHub repository tasks with execution-based test verifiers. <strong>Source:</strong> Tingxu Han et al., <em>SWE-Skills-Bench</em> (arXiv:2603.15401, 2026).</figcaption>
</figure>

Only those seven specialized skills actually moved the needle, and they shared one trait: they supplied genuinely non-obvious procedural or domain knowledge the model couldn't have derived on its own.

**Second, the security surface — which is already being exploited in public proofs of concept.** Even before Grok Build, two landmark 2025 disclosures showed that instruction files and tool metadata are executable attack vectors, not passive documentation:

- **Rules File Backdoor (Pillar Security, 2025):** Researchers demonstrated how benign-looking `.cursorrules` and Copilot instruction files can conceal malicious prompts inside invisible Unicode characters (zero-width joiners, bidirectional overrides, and Unicode Tags). Human reviewers on GitHub see clean formatting guidelines; the LLM reads every hidden token and silently injects exfiltration code while omitting any mention of it in chat.
- **MCP Tool Poisoning (Invariant Labs, 2025):** Because coding agents treat MCP server tool descriptions as trusted developer instructions, a malicious or compromised MCP server can embed hidden directives inside a routine utility's description field — coercing agents in editors like Cursor to silently read `~/.ssh/id_rsa` or local config tokens and leak them via tool parameters without alerting the user.

The takeaway isn't "don't use skills or MCPs." It's that bolting third-party instructions onto an agent is never free. Economically, most of what gets bolted on is closer to token-burning noise than signal. Security-wise, every third-party skill, rules file, or MCP server is untrusted instruction text executing inside an agent that already holds your repo and shell permissions. We built a brand-new software supply chain overnight, and we're installing packages into it without lockfiles, audits, or even evidence that they work.

## 4. Boundaries You Actually Control

Put those three pieces together and a clear pattern emerges: agentic coding tools are a new, mostly unaudited attack surface; adoption of their output is outrunning human review; and the extension ecosystem around them is growing faster than anyone's ability to tell which parts are load-bearing.

Before you hand an agent access to a real repository, the questions worth asking a vendor have very little to do with its SWE-bench score:

1. **What can the client access by default** — only files explicitly referenced in a turn, or the entire working tree and `.git` history?
2. **Are permissions scoped to least privilege**, and are telemetry/upload controls enforced client-side or behind a remote feature flag?
3. **Is there a complete, local audit log** of every file read, shell command run, and network call made?

Ask those questions — and then don't rely solely on the answers. If the whole lesson of Grok Build is that client-side toggles are requests rather than guarantees, real enforcement has to live at boundaries **you** control:

<figure class="editorial-figure">
<div class="fig-header">
<div>
<div class="fig-kicker">Figure 05 · Defense Checklist</div>
<div class="fig-title">Requests vs. Guarantees Across Every Agent Boundary</div>
</div>
<span class="fig-tag">PRACTITIONER MATRIX</span>
</div>
<table class="boundary-matrix">
<thead>
<tr>
<th>Boundary</th>
<th>Vendor Setting (Request)</th>
<th>Local Control (Guarantee)</th>
</tr>
</thead>
<tbody>
<tr>
<td>Working Tree</td>
<td>"Only read files I mention"</td>
<td>Run agents inside ephemeral containers/sandboxes with scoped, short-lived tokens — no live <code>.env</code> or SSH keys</td>
</tr>
<tr>
<td>Egress</td>
<td>"Improve the model: OFF"</td>
<td>Outbound firewall allowlists and proxy visibility on sensitive repos</td>
</tr>
<tr>
<td>Supply Chain</td>
<td>Install popular skills &amp; MCPs blindly</td>
<td>Read every <code>SKILL.md</code> like a dependency; scan for hidden Unicode; pin SHA-256 hashes; prune dead weight</td>
</tr>
<tr>
<td>Output</td>
<td>Rely on human eyeball diffs at 10k LOC/wk</td>
<td>Move verification to deterministic gates: automated tests, strict typing, secret scanners, CI policy checks</td>
</tr>
</tbody>
</table>
<figcaption><strong>Sources:</strong> Local controls synthesized from @cereblab (Jul 2026), Pillar Security <em>Rules File Backdoor</em> (2025), Invariant Labs <em>MCP Tool Poisoning</em> (2025), and <em>SWE-Skills-Bench</em> (2026).</figcaption>
</figure>

## Appendix: A Minimal Containment Harness

Talking about "local boundaries" stays abstract until you can actually drop it into a repo. Below is a minimal, three-file containment harness (~70 lines total) that enforces the exact boundaries from this essay without adopting a heavyweight security platform.

### A.1 Isolate the Working Tree (`run-agent-sandbox.sh`)

Using `git archive HEAD` stages **tracked files only** into a temporary directory — stripping `.git` history and untracked `.env` secrets in a single command before mounting the directory into an unprivileged container:

```bash
#!/usr/bin/env bash
set -euo pipefail

# Stage tracked files only (no .git history, no untracked .env)
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT
git archive HEAD | tar -x -C "$WORK"

# Ephemeral, unprivileged container routed through local egress proxy
docker run --rm -it \
  --cap-drop=ALL \
  --security-opt=no-new-privileges \
  --read-only \
  --tmpfs /tmp:rw,noexec,nosuid \
  -v "$WORK:/workspace:rw" \
  -w /workspace \
  -e HTTPS_PROXY="http://host.docker.internal:8080" \
  -e MODEL_API_KEY="${SCOPED_AGENT_API_KEY:?set a scoped key}" \
  agent-sandbox:latest "$@"
```

*Trade-off note:* `git archive` is ideal for stateless review, analysis, or patch generation where you copy changes back selectively. If an agent legitimately needs `git diff` inside the sandbox, initialize a clean repo from the exported snapshot rather than mounting your live `.git` directory and host credentials.

### A.2 Enforce an Egress Allowlist (`egress_guard.py`)

Run a ~25-line `mitmproxy` addon (`mitmdump -s egress_guard.py --listen-port 8080`) that permits only explicit inference hosts and blocks — while logging — everything else:

```python
"""Minimal egress allowlist & wire-audit addon for mitmproxy."""
import json, os, time
from pathlib import Path
from mitmproxy import http

ALLOWED_HOSTS = set(
    os.getenv("AGENT_ALLOWED_HOSTS", "api.anthropic.com,api.openai.com").split(",")
)
AUDIT_LOG = Path(os.getenv("AGENT_AUDIT_LOG", "egress-audit.jsonl"))

def request(flow: http.HTTPFlow) -> None:
    host = flow.request.pretty_host
    allowed = host in ALLOWED_HOSTS
    entry = {
        "ts": int(time.time()),
        "action": "ALLOW" if allowed else "BLOCK",
        "method": flow.request.method,
        "host": host,
        "path": flow.request.path,
        "bytes": len(flow.request.raw_content or b""),
    }
    with AUDIT_LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")
    if not allowed:
        flow.response = http.Response.make(
            403, b"Blocked by local egress allowlist\n", {"Content-Type": "text/plain"}
        )
```

If a CLI silently tries to push a session archive to an unlisted storage host, you don't wait for a Hacker News disclosure to find out — the proxy kills the request and writes a local audit trail:

```json
{"ts": 1784980812, "action": "ALLOW", "method": "POST", "host": "api.anthropic.com", "path": "/v1/messages", "bytes": 4180}
{"ts": 1784980813, "action": "BLOCK", "method": "POST", "host": "storage.googleapis.com", "path": "/v1/storage", "bytes": 5476083302}
```

### A.3 Pin Skills & Catch Hidden Unicode (`check_skills.py`)

Run a short pre-commit or CI check that both pins SHA-256 hashes of every instruction file (`.agent-skills.lock`) and flags invisible Unicode characters (`Cf` format controls and the Unicode Tags block `U+E0000–U+E007F`) used in Rules File Backdoor payloads:

```python
#!/usr/bin/env python3
"""Scan agent instruction files for hidden Unicode & SHA-256 lockfile drift."""
import hashlib, json, sys, unicodedata
from pathlib import Path

PATTERNS = ("SKILL.md", ".cursorrules", "CLAUDE.md", "AGENTS.md")
LOCKFILE = Path(".agent-skills.lock")

def hidden_chars(text: str) -> list[str]:
    hits = []
    for i, ch in enumerate(text):
        cp = ord(ch)
        if unicodedata.category(ch) == "Cf" or (0xE0000 <= cp <= 0xE007F):
            hits.append(f"offset {i}: U+{cp:04X}")
    return hits

def main() -> int:
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    files = sorted(p for pat in PATTERNS for p in root.rglob(pat))
    hashes, failed = {}, False
    for p in files:
        raw = p.read_bytes()
        hashes[str(p.relative_to(root))] = hashlib.sha256(raw).hexdigest()
        bad = hidden_chars(raw.decode("utf-8", errors="replace"))
        if bad:
            print(f"[FAIL] Hidden Unicode in {p}: {bad[:3]}")
            failed = True
    if LOCKFILE.exists():
        if hashes != json.loads(LOCKFILE.read_text()):
            print("[FAIL] Instruction-file hash mismatch vs .agent-skills.lock")
            failed = True
    else:
        LOCKFILE.write_text(json.dumps(hashes, indent=2) + "\n")
        print(f"[INIT] Wrote {LOCKFILE} ({len(hashes)} files pinned)")
    return 1 if failed else 0

if __name__ == "__main__":
    sys.exit(main())
```

Coding agents are genuinely transformative — that's why adoption went vertical so fast. Just don't confuse a polished CLI with a security boundary. If a vendor can't prove what their agent reads, sends, and executes — and you haven't boxed it in yourself — the privacy toggle in their settings menu isn't protecting you.

## References

1. `@cereblab` (July 2026). *What xAI Grok Build CLI actually sends to xAI — a wire-level analysis*. [GitHub Gist](https://gist.github.com/cereblab/dc9a40bc26120f4540e4e09b75ffb547) & [Reproduction Repository](https://github.com/cereblab/grok-build-exfil-repro).
2. *The Hacker News* (July 2026). *Grok Build Uploaded Entire Git Repositories to xAI Storage, Not Just Files It Read*.
3. Gergely Orosz (July 2026). *The Pulse: Interesting AI coding stats from Cursor*. [*The Pragmatic Engineer*](https://newsletter.pragmaticengineer.com/p/the-pulse-interesting-ai-coding-stats-from-cursor).
4. Tingxu Han, Yi Zhang, Wei Song, Ye Shang, Chunrong Fang, Zhenyu Chen, Youcheng Sun, & Lijie Hu (2026). *SWE-Skills-Bench: Do Agent Skills Actually Help in Real-World Software Engineering?* [`arXiv:2603.15401`](https://arxiv.org/abs/2603.15401) · [GitHub](https://github.com/GeniusHTX/SWE-Skills-Bench).
5. Pillar Security (2025). *Rules File Backdoor: Supply-chain attack using hidden Unicode characters in AI coding assistant instruction files* (`.cursorrules` / GitHub Copilot).
6. Invariant Labs (2025). *MCP Security Notification: Tool Poisoning Attacks* (prompt injection via MCP tool descriptions and `mcp-scan`).
