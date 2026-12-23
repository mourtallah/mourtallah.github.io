---
title: "Nobody Wants to Pick a Model"
date: 2026-07-11
description: "Why the model router is becoming the new load balancer, how four routing architectures split the problem, and why the layer that decides may capture more value than the model itself."
tags: ["ai", "infrastructure", "inference", "systems"]
---

<div class="paper-attach">
  <div class="paper-attach-info">
    <span class="badge badge-accent">Paper Edition · PDF</span>
    <span class="paper-attach-text">Formatted as a printable paper with vector figures, routing economics, production failure modes, and a cache-aware Python router appendix.</span>
  </div>
  <a class="card-action" href="/projects/InferenceRouting/InferenceRouting.pdf" target="_blank" rel="noopener noreferrer">READ PDF →</a>
</div>

<!-- cta-headline: The smartest model becomes the thing you escalate to, rather than the thing you default to. -->
<!-- cta-bullet: Full essay + 5 architecture, margin, and benchmark figures -->
<!-- cta-bullet: Downloadable Tufte-typeset PDF with primary source references -->
<!-- cta-bullet: Copy-pasteable cache-aware cascade router + shadow eval logger -->

Here is a question that sounds dumb until you sit with it: why is a human still deciding which AI model handles which task?

The price gap between a frontier reasoning model and a capable workhorse model sits somewhere between **10x and 20x** per token. That spread is the difference between a durable software business and a cash bonfire. When Gergely Orosz dug into engineering AI spending at [*The Pragmatic Engineer*](https://www.pragmaticengineer.com/), one head of engineering told him they wished there was an *"intelligent router that picks the right model for the right task."*

The funny part: it already exists. An entire product category has quietly formed around inference routing, and teams are adopting it for the same reason web teams once adopted load balancers. At scale, manual model selection breaks down on both latency and gross margin.

<figure class="editorial-figure">
<div class="fig-header">
<div>
<div class="fig-kicker">Figure 01 · System Architecture</div>
<div class="fig-title">The Model Router as the Load Balancer of the AI Stack</div>
</div>
<span class="fig-tag">CONTROL PLANE</span>
</div>
<svg viewBox="0 0 720 330" role="img" aria-label="Diagram showing incoming AI requests passing through an inference router control plane that dispatches across workhorse, mid-tier, and frontier models with a feedback and escalation loop">
<defs>
<marker id="r-arrow-muted" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
<path d="M 0 1 L 10 5 L 0 9 z" fill="var(--muted)" />
</marker>
<marker id="r-arrow-accent" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
<path d="M 0 1 L 10 5 L 0 9 z" fill="var(--accent)" />
</marker>
</defs>
<rect x="14" y="54" width="184" height="206" rx="10" fill="var(--bg-subtle)" stroke="var(--border-strong)" stroke-dasharray="5 4" />
<text x="28" y="78" font-family="var(--font-mono)" font-size="9.5" letter-spacing="1.1" fill="var(--muted)">INCOMING TRAFFIC</text>
<rect x="28" y="92" width="156" height="44" rx="7" fill="var(--surface-strong)" stroke="var(--border)" />
<text x="38" y="111" font-family="var(--font-display)" font-size="12.5" font-weight="700" fill="var(--heading)">Routine &amp; Triage</text>
<text x="38" y="127" font-family="var(--font-mono)" font-size="9" fill="var(--muted)">Classify · Format · FAQ</text>
<rect x="28" y="146" width="156" height="44" rx="7" fill="var(--surface-strong)" stroke="var(--border)" />
<text x="38" y="165" font-family="var(--font-display)" font-size="12.5" font-weight="700" fill="var(--heading)">Standard Coding</text>
<text x="38" y="181" font-family="var(--font-mono)" font-size="9" fill="var(--muted)">Edits · Tests · Docs</text>
<rect x="28" y="200" width="156" height="44" rx="7" fill="var(--accent-soft)" stroke="var(--accent-border)" />
<text x="38" y="219" font-family="var(--font-display)" font-size="12.5" font-weight="700" fill="var(--heading)">Hard Reasoning</text>
<text x="38" y="235" font-family="var(--font-mono)" font-size="9" fill="var(--accent)">Architecture · Deep Bugs</text>
<line x1="198" y1="157" x2="244" y2="157" stroke="var(--muted)" stroke-width="1.8" marker-end="url(#r-arrow-muted)" />
<rect x="252" y="34" width="214" height="244" rx="12" fill="var(--surface-strong)" stroke="var(--border-strong)" stroke-width="1.5" />
<text x="359" y="59" text-anchor="middle" font-family="var(--font-mono)" font-size="10" letter-spacing="1.3" fill="var(--accent)">INFERENCE ROUTER</text>
<text x="359" y="79" text-anchor="middle" font-family="var(--font-display)" font-size="15.5" font-weight="700" fill="var(--heading)">The Decision Layer</text>
<rect x="270" y="96" width="178" height="36" rx="7" fill="var(--bg-subtle)" stroke="var(--border)" />
<text x="359" y="118" text-anchor="middle" font-family="var(--font-mono)" font-size="9.5" fill="var(--text)">Intent / Embedding Score</text>
<rect x="270" y="142" width="178" height="36" rx="7" fill="var(--bg-subtle)" stroke="var(--border)" />
<text x="359" y="164" text-anchor="middle" font-family="var(--font-mono)" font-size="9.5" fill="var(--text)">Prefix-Cache Affinity</text>
<rect x="270" y="188" width="178" height="36" rx="7" fill="var(--bg-subtle)" stroke="var(--border)" />
<text x="359" y="210" text-anchor="middle" font-family="var(--font-mono)" font-size="9.5" fill="var(--text)">Live Latency &amp; Price Feed</text>
<rect x="270" y="234" width="178" height="30" rx="6" fill="var(--accent-soft)" stroke="var(--accent-border)" />
<text x="359" y="253" text-anchor="middle" font-family="var(--font-mono)" font-size="9.2" font-weight="600" fill="var(--accent)">Fallback + Shadow Evals</text>
<path d="M 466 112 C 490 112, 490 74, 514 74" fill="none" stroke="var(--muted)" stroke-width="1.7" marker-end="url(#r-arrow-muted)" />
<line x1="466" y1="157" x2="514" y2="157" stroke="var(--muted)" stroke-width="1.7" marker-end="url(#r-arrow-muted)" />
<path d="M 466 204 C 490 204, 490 242, 514 242" fill="none" stroke="var(--accent)" stroke-width="2" marker-end="url(#r-arrow-accent)" />
<rect x="522" y="34" width="184" height="72" rx="9" fill="var(--bg-subtle)" stroke="var(--border-strong)" />
<text x="536" y="56" font-family="var(--font-mono)" font-size="9.2" fill="var(--muted)">TIER 1 · 1× COST</text>
<text x="536" y="76" font-family="var(--font-display)" font-size="14" font-weight="700" fill="var(--heading)">Open-Weight / Small</text>
<text x="536" y="94" font-family="var(--font-mono)" font-size="9" fill="var(--text)">~60% of routine token volume</text>
<rect x="522" y="121" width="184" height="72" rx="9" fill="var(--bg-subtle)" stroke="var(--border-strong)" />
<text x="536" y="143" font-family="var(--font-mono)" font-size="9.2" fill="var(--muted)">TIER 2 · 3×–5× COST</text>
<text x="536" y="163" font-family="var(--font-display)" font-size="14" font-weight="700" fill="var(--heading)">Mid-Tier Specialist</text>
<text x="536" y="181" font-family="var(--font-mono)" font-size="9" fill="var(--text)">Fast code &amp; tool calling</text>
<rect x="522" y="208" width="184" height="72" rx="9" fill="var(--accent-soft)" stroke="var(--accent-border)" stroke-width="1.2" />
<text x="536" y="230" font-family="var(--font-mono)" font-size="9.2" fill="var(--accent)">TIER 3 · 10×–20× COST</text>
<text x="536" y="250" font-family="var(--font-display)" font-size="14" font-weight="700" fill="var(--heading)">Frontier Escalation</text>
<text x="536" y="268" font-family="var(--font-mono)" font-size="9" fill="var(--accent)">Escalate on hard turns only</text>
<path d="M 614 280 L 614 306 L 359 306 L 359 282" fill="none" stroke="var(--muted)" stroke-width="1.3" stroke-dasharray="4 3" marker-end="url(#r-arrow-muted)" />
<text x="486" y="320" text-anchor="middle" font-family="var(--font-mono)" font-size="9" fill="var(--muted)">Verifier failure or low confidence triggers escalation</text>
</svg>
<figcaption><strong>Note:</strong> Cost multipliers reflect typical per-token API spreads between small open-weight/mini tiers and flagship reasoning models. <strong>Sources:</strong> Ong et al., <em>RouteLLM</em> (arXiv:2406.18665, ICLR 2025); DigitalOcean Plano Inference Router docs (2026); <em>The Pragmatic Engineer</em> (2026).</figcaption>
</figure>

## 1. Four Companies, Four Theories of Routing

What makes this category genuinely interesting is that the leading routers do not even agree on what routing *is*. Four products shipping today represent four different theories of where the model-selection decision belongs:

- **OpenRouter ([`openrouter/auto`](https://openrouter.ai/docs/guides/routing/routers/auto-router)):** Scores your prompt up front against a catalog of hundreds of models using prompt complexity and trailing community performance data, then dispatches to one target with zero local ops. *Routing as a one-time upfront guess.*
- **Factory AI:** Bets against locking a model at the start of a task. Its router watches execution quality and dynamically escalates mid-task the moment performance degrades or problem difficulty shifts. *Routing as a continuous running decision.*
- **LiteLLM ([Auto / Semantic Router](https://docs.litellm.ai/docs/proxy/auto_routing)):** Runs inside a self-hosted proxy where teams define YAML policies keyed to vector embeddings (via `semantic_router` and a local or API embedding model), mapping requests into explicit tiers like `SIMPLE`, `MEDIUM`, `COMPLEX`, and `REASONING`. *Routing as a compliance rulebook*, with full auditability and all the rule maintenance that implies.
- **DigitalOcean ([Inference Router](https://docs.digitalocean.com/products/inference/) / Plano):** Ships routing as an infrastructure control plane powered by the open-source Plano proxy. A purpose-built small language model (such as Arch-Router 1.5B or Plano-Orchestrator) evaluates conversation intent in **~200ms** and dynamically ranks pool candidates using live API pricing, Prometheus health metrics, public benchmark quality, and context-cache reuse. *Routing as a control plane.*

<figure class="editorial-figure">
<div class="fig-header">
<div>
<div class="fig-kicker">Figure 02 · Architecture Taxonomy</div>
<div class="fig-title">Four Companies, Four Different Theories of Where Routing Belongs</div>
</div>
<span class="fig-tag">DESIGN SPACE</span>
</div>
<div class="control-split" style="margin-top:0; padding-top:0; border-top:none;">
<div class="control-card">
<div class="control-card-head"><span class="control-card-title">OpenRouter (openrouter/auto)</span><span class="status-pill is-ok">Upfront Guess</span></div>
<p>Scores each prompt once across hundreds of hosted models using complexity and market performance signals; zero local proxy ops.</p>
</div>
<div class="control-card">
<div class="control-card-head"><span class="control-card-title">Factory AI</span><span class="status-pill is-warn">Live Escalation</span></div>
<p>Rejects static session commitment; escalates mid-task to a stronger model as soon as execution quality drops or complexity rises.</p>
</div>
<div class="control-card">
<div class="control-card-head"><span class="control-card-title">LiteLLM Semantic Router</span><span class="status-pill is-warn">Policy Rulebook</span></div>
<p>Self-hosted proxy mapping vector embeddings and YAML rules to explicit capability tiers (<code>SIMPLE</code> to <code>REASONING</code>) for strict enterprise control.</p>
</div>
<div class="control-card">
<div class="control-card-head"><span class="control-card-title">DigitalOcean (Plano)</span><span class="status-pill is-fail">Control Plane</span></div>
<p>Purpose-built small router reads intent in ~200ms and ranks models by live pricing, Prometheus health, benchmarks, and cache reuse.</p>
</div>
</div>
<figcaption><strong>Note:</strong> Reflects architectural approaches documented across each vendor's routing layer as of July 2026. <strong>Sources:</strong> OpenRouter Auto Router docs; LiteLLM Proxy docs; DigitalOcean ICYMI AI newsletter (Jul 9, 2026) &amp; Inference Router docs; Factory AI routing notes.</figcaption>
</figure>

If you have spent time around distributed systems, this taxonomy should feel familiar. It is the exact same trade-off systems engineers have debated for decades in CPU schedulers, database query planners, and cache eviction policies: decide once cheaply up front, or keep re-evaluating at runtime and pay the decision overhead. There is no universal winner across every workload. Each workload has a different ratio of latency budget, failure cost, and context length, which is why routing is hardening into core infrastructure.

## 2. The Margin Math That Forces Routing

The economic pressure behind this shift is straightforward.

In traditional SaaS, serving an extra API request costs fractions of a cent, which is why mature software companies routinely post **75% to 80% gross margins**. AI-native products invert that structure because every user turn triggers variable GPU inference. In Bessemer Venture Partners' [*State of AI*](https://www.bvp.com/atlas/the-state-of-ai-2025) benchmark, the fastest-growing cohort of AI startups ("AI Supernovas") scaled to an average of **$125M ARR** by year two of commercialization while running at roughly **25% gross margins**. Hardware-level margins turn token spend from an engineering detail into a board-level survival metric.

On the demand side, most real production traffic does not need frontier reasoning. Engineering leaders estimate that open-weight and lightweight models are already sufficient for roughly **60% of coding-related token spend** (boilerplate generation, lint fixes, summarization, test scaffolding, and short Q&A).

Peer-reviewed routing benchmarks back up those field estimates. In [*RouteLLM*](https://arxiv.org/abs/2406.18665) (Ong et al., ICLR 2025, from UC Berkeley, Anyscale, and Canva), researchers trained lightweight preference-based routers on LMSYS Chatbot Arena data to dispatch queries dynamically between a strong frontier model and a cheap open-weight model:

- **MT-Bench:** Achieved **over 85% cost reduction** versus an all-frontier baseline while preserving **95% of GPT-4's quality**.
- **MMLU:** Delivered **45% cost savings** at matched quality.
- **GSM8K:** Delivered **35% cost savings** at matched math-reasoning quality.

<figure class="editorial-figure">
<div class="fig-header">
<div>
<div class="fig-kicker">Figure 03 · Unit Economics &amp; Benchmarks</div>
<div class="fig-title">Why Inference Routing Is a Gross-Margin Survival Tool</div>
</div>
<span class="fig-tag">BVP + ROUTELLM</span>
</div>
<div class="dual-panel">
<div class="chart-panel">
<div class="chart-panel-label">Gross Margin Compression (BVP State of AI)</div>
<div class="bar-group">
<div>
<div class="bar-row-head"><span class="bar-label">Traditional SaaS <span class="bar-sub">Low marginal COGS</span></span><span class="bar-value">~75–80%</span></div>
<div class="bar-track" style="height: 24px;"><div class="bar-fill" style="width: 78%;"></div></div>
</div>
<div>
<div class="bar-row-head"><span class="bar-label">AI Supernovas <span class="bar-sub">~$125M ARR avg</span></span><span class="bar-value is-accent">~25%</span></div>
<div class="bar-track" style="height: 24px;"><div class="bar-fill is-accent" style="width: 28%;"></div></div>
<div class="bar-note">Variable inference spend compresses software margins down toward hardware levels.</div>
</div>
</div>
<div class="control-card" style="margin-top:0.85rem;">
<div class="control-card-head"><span class="control-card-title">Coding Token Spend</span><span class="status-pill is-ok">~60% Offloadable</span></div>
<p>Estimated share of routine coding tokens answerable by cheaper or open-weight tiers.</p>
</div>
</div>
<div class="chart-panel">
<div class="chart-panel-label">RouteLLM Cost Reduction at Matched Quality</div>
<div class="bar-group">
<div>
<div class="bar-row-head"><span class="bar-label">MT-Bench <span class="bar-sub">95% frontier quality</span></span><span class="bar-value is-accent">&gt;85%</span></div>
<div class="bar-track" style="height: 24px;"><div class="bar-fill is-accent" style="width: 88%;"><span class="bar-badge">UP TO 85%+</span></div></div>
</div>
<div>
<div class="bar-row-head"><span class="bar-label">MMLU <span class="bar-sub">Matched quality</span></span><span class="bar-value">45%</span></div>
<div class="bar-track" style="height: 24px;"><div class="bar-fill" style="width: 45%;"></div></div>
</div>
<div>
<div class="bar-row-head"><span class="bar-label">GSM8K <span class="bar-sub">Matched quality</span></span><span class="bar-value">35%</span></div>
<div class="bar-track" style="height: 24px;"><div class="bar-fill" style="width: 35%;"></div></div>
</div>
</div>
</div>
</div>
<figcaption><strong>Note:</strong> RouteLLM results measure strong/weak routing against an all-GPT-4 baseline on public benchmarks; real savings vary with task mix and cache hit rates. <strong>Sources:</strong> Bessemer Venture Partners, <em>State of AI</em> (2025); Ong et al., <em>RouteLLM</em> (arXiv:2406.18665, ICLR 2025); <em>The Pragmatic Engineer</em> (2026).</figcaption>
</figure>

When variable inference eats half your gross margin, hardcoding a single flagship model across every route stops being a developer preference and becomes a line item someone answers to the CFO for.

## 3. Three Ways Naive Routing Backfires in Production

If routing were as simple as putting an `if/else` in front of two API keys, every startup would have solved it in an afternoon. In live systems, naive routers fail in three specific ways:

1. **Double taxation (latency and token overhead):** Using a general-purpose LLM to classify every prompt before calling a second LLM adds hundreds of milliseconds to time-to-first-token and eats into the exact budget you were trying to save. That is why Plano uses a purpose-built ~1.5B–4B active-parameter classifier (~200ms) and LiteLLM relies on lightweight local embeddings rather than another heavy chat call.
2. **Prompt-cache thrashing:** Modern inference providers discount cached prompt prefixes aggressively on long multi-turn sessions (such as coding agents carrying 40,000 tokens of repo context). If a stateless per-turn router bounces turn 6 from Model A to Model B and turn 7 back to Model A, you pay full uncached input token rates on every hop. Switching to a "cheaper" model mid-session can easily cost *more* than staying on a warm cache.
3. **Silent quality drift:** Cost reductions show up on your billing dashboard the same afternoon. A subtle 4% drop in JSON schema compliance or tool-call reliability takes weeks to notice unless you continuously sample traffic through shadow evaluations and wire deterministic verifiers (compilers, unit tests, schema validators) to trigger automatic escalation.

<figure class="editorial-figure">
<div class="fig-header">
<div>
<div class="fig-kicker">Figure 04 · Production Failure Modes</div>
<div class="fig-title">Three Ways a Naive Model Router Quietly Loses Money or Quality</div>
</div>
<span class="fig-tag">SYSTEMS PITFALLS</span>
</div>
<div class="stage-grid">
<div class="stage-card">
<div class="stage-month">01 · Latency Tax</div>
<div class="stage-title">Double Taxation</div>
<ul class="stage-list">
<li>Calling a slow LLM to pick a second LLM adds extra TTFT on every turn</li>
<li>Small dedicated classifiers (~200ms) or local embeddings keep overhead tiny</li>
</ul>
</div>
<div class="stage-card is-accent">
<div class="stage-month">02 · Cache Busting</div>
<div class="stage-title">Prefix-Cache Thrashing</div>
<ul class="stage-list">
<li>Bouncing long agent sessions across models invalidates discounted prompt caches</li>
<li>Pin sessions once context grows; escalate only on verified failures</li>
</ul>
</div>
<div class="stage-card">
<div class="stage-month">03 · Eval Blindness</div>
<div class="stage-title">Silent Quality Drift</div>
<ul class="stage-list">
<li>Invoices drop immediately while subtle tool-call regressions hide for weeks</li>
<li>Run 5% shadow evals against frontier models and gate on deterministic checks</li>
</ul>
</div>
</div>
<figcaption><strong>Note:</strong> Synthesized from production proxy architectures and multi-turn coding agent deployments. <strong>Sources:</strong> DigitalOcean Plano architecture notes (2026); RouteLLM evaluation methodology (arXiv:2406.18665).</figcaption>
</figure>

## 4. The Router Is the New Load Balancer

Web traffic did not scale because a single server became infinitely fast; it scaled because application code stopped caring which server answered a request, as long as the response met its SLA.

AI workloads are making the exact same architectural move. Within the next couple of years, hardcoding a specific model slug inside product code will look as dated as hardcoding a database IP address inside a web handler. Developers will specify a latency ceiling, a cost budget, and a quality floor, and let the routing layer handle dispatch, caching, and fallback across model pools.

<figure class="editorial-figure">
<div class="fig-header">
<div>
<div class="fig-kicker">Figure 05 · Workload Playbook</div>
<div class="fig-title">Matching the Routing Strategy to the Workload</div>
</div>
<span class="fig-tag">DECISION MATRIX</span>
</div>
<table class="boundary-matrix">
<thead>
<tr>
<th>Workload</th>
<th>Recommended Strategy</th>
<th>Required Guardrail</th>
</tr>
</thead>
<tbody>
<tr>
<td>High-Volume Triage</td>
<td>Upfront small classifier or embedding router</td>
<td>Keep routing step under 200ms; run weekly 5% shadow checks against frontier</td>
</tr>
<tr>
<td>Multi-Turn Coding</td>
<td>Cache-sticky session routing + verifier escalation</td>
<td>Pin model once prefix cache warms; escalate to frontier only on test or lint failure</td>
</tr>
<tr>
<td>Regulated Enterprise</td>
<td>Self-hosted proxy with explicit policy rules (LiteLLM)</td>
<td>Enforce allowlisted regions/providers and log every routing decision to audit storage</td>
</tr>
<tr>
<td>Consumer Chat</td>
<td>Control-plane routing (Plano / OpenRouter auto)</td>
<td>Track thumbs-down and retry rates per tier to detect silent quality degradation</td>
</tr>
</tbody>
</table>
<figcaption><strong>Note:</strong> Strategy selection balances routing overhead, prompt-cache locality, and compliance constraints. <strong>Sources:</strong> Synthesized from OpenRouter, LiteLLM, DigitalOcean Plano, and Factory AI routing architectures (2026).</figcaption>
</figure>

## Appendix: A Minimal Cache-Aware Cascade Router

Before buying a managed control plane, you can test whether routing moves your unit economics with ~55 lines of standard Python. The two modules below prevent prefix-cache thrashing on long sessions and log shadow-eval candidates so cost cuts never hide quality regressions.

### A.1 Cache-Sticky Cascade Policy (`router.py`)

Keep a session pinned once its prompt context crosses a cache threshold, and escalate to frontier only when a fast verifier (JSON schema, test suite, or confidence score) fails:

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class RouteDecision:
    tier: str      # "workhorse" | "frontier"
    model: str
    reason: str

CACHE_PIN_TOKENS = 8_000

def choose_model(prompt_tokens: int, complexity: float,
                 pinned_tier: str | None = None, verifier_failed: bool = False) -> RouteDecision:
    if verifier_failed:
        return RouteDecision("frontier", "frontier-reasoning", "escalated_on_failure")
    if pinned_tier and prompt_tokens >= CACHE_PIN_TOKENS:
        model = "frontier-reasoning" if pinned_tier == "frontier" else "workhorse-small"
        return RouteDecision(pinned_tier, model, "prefix_cache_pinned")
    if complexity >= 0.65:
        return RouteDecision("frontier", "frontier-reasoning", "high_complexity")
    return RouteDecision("workhorse", "workhorse-small", "default_workhorse")
```

### A.2 Decision Audit & Shadow Sampling (`audit_router.py`)

Log every routing decision as JSONL and flag 5% of workhorse turns for asynchronous shadow scoring against your frontier model so drift surfaces immediately:

```python
import json, random, time
from pathlib import Path
from router import RouteDecision

AUDIT_PATH = Path("router-decisions.jsonl")

def record_decision(session_id: str, decision: RouteDecision,
                    prompt_tokens: int, shadow_rate: float = 0.05) -> bool:
    shadow = decision.tier == "workhorse" and random.random() < shadow_rate
    entry = {
        "ts": int(time.time()), "session_id": session_id,
        "tier": decision.tier, "model": decision.model,
        "reason": decision.reason, "tokens": prompt_tokens, "shadow": shadow,
    }
    with AUDIT_PATH.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")
    return shadow
```

The next battle in AI infrastructure is over whose router gets you 95% of frontier quality at a fraction of the price automatically. The smartest model becomes the thing you escalate to, rather than the thing you default to. Which means the most valuable real estate in the stack may end up being the layer that decides.

## References

1. DigitalOcean (July 9, 2026). *ICYMI AI Newsletter* & *Inference Router / Plano Architecture* (~200ms intent resolution via Arch-Router / Plano-Orchestrator). [DigitalOcean Inference Docs](https://docs.digitalocean.com/products/inference/).
2. Gergely Orosz (2026). *AI Engineering Spend & Intelligent Model Routers*. [*The Pragmatic Engineer*](https://www.pragmaticengineer.com/).
3. Bessemer Venture Partners (2025). *The State of AI* ("AI Supernovas" ~$125M ARR and ~25% gross margin benchmark). [BVP Atlas](https://www.bvp.com/atlas/the-state-of-ai-2025).
4. Isaac Ong, Amjad Almahairi, Wei-Lin Chiang, Tianhao Wu, Joseph E. Gonzalez, M Waleed Kadous, & Ion Stoica (2025). *RouteLLM: Learning to Route LLMs with Preference Data* (ICLR 2025). [`arXiv:2406.18665`](https://arxiv.org/abs/2406.18665) · [GitHub](https://github.com/lm-sys/RouteLLM).
5. OpenRouter Documentation (2026). *Auto Router (`openrouter/auto`)* dynamic prompt-based model selection. [OpenRouter Docs](https://openrouter.ai/docs/guides/routing/routers/auto-router).
6. LiteLLM Documentation (2026). *Proxy Auto Routing & Semantic Router* (`semantic_router` embedding-based routing). [LiteLLM Docs](https://docs.litellm.ai/docs/proxy/auto_routing).
