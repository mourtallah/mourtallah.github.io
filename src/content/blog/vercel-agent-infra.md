---
title: "Vercel Is Quietly Deleting the Boring Part of Building an Agent"
date: 2026-06-05
description: "Stack three months of Vercel changelogs and a clear platform bet emerges: removing agent setup tax and making runtime state durable, while quietly raising switching costs."
tags: ["agents", "infrastructure", "vercel", "cloud"]
---

<div class="paper-attach">
  <div class="paper-attach-info">
    <span class="badge badge-accent">Paper Edition · PDF</span>
    <span class="paper-attach-text">Formatted as a printable paper with vector figures, Sandbox unit economics, a lock-in gradient, and a TypeScript portability layer.</span>
  </div>
  <a class="card-action" href="/projects/VercelAgentInfra/VercelAgentInfra.pdf" target="_blank" rel="noopener noreferrer">READ PDF →</a>
</div>

<!-- cta-headline: “We removed your setup tax” and “we increased your switching cost” are, structurally, the same sentence. -->
<!-- cta-bullet: Full essay + 5 interactive architecture and unit-economics figures -->
<!-- cta-bullet: Downloadable Tufte-typeset PDF with primary source references -->
<!-- cta-bullet: Copy-pasteable TypeScript portability boundary for Sandboxes & Workflows -->

Somewhere in March 2026, Vercel product manager Dan Fein was building an internal agent and ran into the same friction every team hits on day one. Before an agent can do anything useful, someone has to wire up a database, connect Slack, configure integrations, and click through dashboards doing plumbing that has nothing to do with the actual product. He called it the **"setup tax"** and framed Vercel's March 31 product update around paying it down.

Read the next two months of Vercel's product emails back to back (March 31, May 5, and June 5) and March stops looking like an isolated cleanup pass. Across ninety days, Vercel shipped a coordinated set of primitives aimed at two concrete problems: removing manual setup steps an agent used to need a human for, and letting agent state survive restarts, deploys, and session boundaries that used to reset it back to zero.

Vercel never published a manifesto announcing an agent platform strategy. Still, stacking the three releases reveals the bet: make "spin up an agent" feel as disposable as "spin up a web app" felt a decade ago.

<figure class="editorial-figure">
<div class="fig-header">
<div>
<div class="fig-kicker">Figure 01 · Platform Arc</div>
<div class="fig-title">Three Months of Vercel Releases Mapped onto the Agent Runtime Stack</div>
</div>
<span class="fig-tag">SYSTEM MAP</span>
</div>
<svg viewBox="0 0 720 330" role="img" aria-label="Diagram mapping Vercel's March, May, and June 2026 releases onto two platform axes: zero-click provisioning and durable state survival, with rising switching cost">
<defs>
<marker id="v-arrow-muted" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
<path d="M 0 1 L 10 5 L 0 9 z" fill="var(--muted)" />
</marker>
<marker id="v-arrow-accent" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
<path d="M 0 1 L 10 5 L 0 9 z" fill="var(--accent)" />
</marker>
</defs>
<rect x="14" y="20" width="218" height="84" rx="10" fill="var(--bg-subtle)" stroke="var(--border-strong)" />
<text x="28" y="42" font-family="var(--font-mono)" font-size="10" letter-spacing="1.1" fill="var(--muted)">MAR 31 · UTILITIES</text>
<text x="28" y="63" font-family="var(--font-display)" font-size="14.5" font-weight="700" fill="var(--heading)">Cut Setup Tax</text>
<text x="28" y="83" font-family="var(--font-mono)" font-size="9.2" fill="var(--text)">CLI · Chat · Flags · Snapshots</text>
<rect x="14" y="122" width="218" height="84" rx="10" fill="var(--bg-subtle)" stroke="var(--border-strong)" />
<text x="28" y="144" font-family="var(--font-mono)" font-size="10" letter-spacing="1.1" fill="var(--muted)">MAY 05 · ORCHESTRATION</text>
<text x="28" y="165" font-family="var(--font-display)" font-size="14.5" font-weight="700" fill="var(--heading)">Open Agents + 3 GAs</text>
<text x="28" y="185" font-family="var(--font-mono)" font-size="9.2" fill="var(--text)">Workflows · Flags · Elastic Builds</text>
<rect x="14" y="224" width="218" height="84" rx="10" fill="var(--accent-soft)" stroke="var(--accent-border)" stroke-width="1.2" />
<text x="28" y="246" font-family="var(--font-mono)" font-size="10" letter-spacing="1.1" fill="var(--accent)">JUN 05 · PERSISTENT COMPUTE</text>
<text x="28" y="267" font-family="var(--font-display)" font-size="14.5" font-weight="700" fill="var(--heading)">Durable MicroVMs</text>
<text x="28" y="287" font-family="var(--font-mono)" font-size="9.2" fill="var(--text)">Persistent VM · Docker · Flat CDN</text>
<line x1="232" y1="62" x2="270" y2="108" stroke="var(--muted)" stroke-width="1.6" marker-end="url(#v-arrow-muted)" />
<line x1="232" y1="164" x2="270" y2="164" stroke="var(--muted)" stroke-width="1.6" marker-end="url(#v-arrow-muted)" />
<line x1="232" y1="266" x2="270" y2="218" stroke="var(--accent)" stroke-width="1.8" marker-end="url(#v-arrow-accent)" />
<rect x="276" y="42" width="204" height="244" rx="12" fill="var(--surface-strong)" stroke="var(--border-strong)" stroke-width="1.5" />
<text x="378" y="67" text-anchor="middle" font-family="var(--font-mono)" font-size="10" letter-spacing="1.3" fill="var(--muted)">PLATFORM CONVERGENCE</text>
<rect x="294" y="84" width="168" height="80" rx="8" fill="var(--bg-subtle)" stroke="var(--border)" />
<text x="378" y="109" text-anchor="middle" font-family="var(--font-display)" font-size="14" font-weight="700" fill="var(--heading)">1. Zero-Click Setup</text>
<text x="378" y="129" text-anchor="middle" font-family="var(--font-sans)" font-size="11" fill="var(--text)">CLI installs, adapters,</text>
<text x="378" y="146" text-anchor="middle" font-family="var(--font-sans)" font-size="11" fill="var(--muted)">agent-managed flags</text>
<rect x="294" y="178" width="168" height="88" rx="8" fill="var(--accent-soft)" stroke="var(--accent-border)" stroke-width="1.2" />
<text x="378" y="203" text-anchor="middle" font-family="var(--font-display)" font-size="14" font-weight="700" fill="var(--heading)">2. State Survival</text>
<text x="378" y="223" text-anchor="middle" font-family="var(--font-sans)" font-size="11" fill="var(--text)">Survives restarts, deploys,</text>
<text x="378" y="240" text-anchor="middle" font-family="var(--font-sans)" font-size="11" fill="var(--accent)">and session boundaries</text>
<path d="M 480 124 C 500 124, 500 94, 520 94" fill="none" stroke="var(--muted)" stroke-width="1.7" marker-end="url(#v-arrow-muted)" />
<path d="M 480 222 C 500 222, 500 242, 520 242" fill="none" stroke="var(--accent)" stroke-width="1.9" marker-end="url(#v-arrow-accent)" />
<rect x="526" y="34" width="180" height="122" rx="10" fill="var(--bg-subtle)" stroke="var(--border-strong)" />
<text x="540" y="57" font-family="var(--font-mono)" font-size="9.8" letter-spacing="1.1" fill="var(--muted)">DEVELOPER UPSIDE</text>
<text x="540" y="79" font-family="var(--font-display)" font-size="14.5" font-weight="700" fill="var(--heading)">Faster Day-One Ship</text>
<text x="540" y="100" font-family="var(--font-sans)" font-size="11.2" fill="var(--text)">No hand-rolled queues,</text>
<text x="540" y="117" font-family="var(--font-sans)" font-size="11.2" fill="var(--muted)">cold installs, or glue bots</text>
<rect x="540" y="128" width="152" height="18" rx="4" fill="var(--surface-strong)" stroke="var(--border)" />
<text x="616" y="140" text-anchor="middle" font-family="var(--font-mono)" font-size="9.2" fill="var(--heading)">Lower setup tax</text>
<rect x="526" y="176" width="180" height="122" rx="10" fill="var(--accent-soft)" stroke="var(--accent-border)" stroke-width="1.2" />
<text x="540" y="199" font-family="var(--font-mono)" font-size="9.8" letter-spacing="1.1" fill="var(--accent)">STRUCTURAL COST</text>
<text x="540" y="221" font-family="var(--font-display)" font-size="14.5" font-weight="700" fill="var(--heading)">Deeper Gravity</text>
<text x="540" y="242" font-family="var(--font-sans)" font-size="11.2" fill="var(--text)">Durable state &amp; snapshots</text>
<text x="540" y="259" font-family="var(--font-sans)" font-size="11.2" fill="var(--muted)">bind runtime to Vercel</text>
<rect x="540" y="270" width="152" height="18" rx="4" fill="var(--surface-strong)" stroke="var(--accent-border)" />
<text x="616" y="282" text-anchor="middle" font-family="var(--font-mono)" font-size="9.2" font-weight="600" fill="var(--accent)">Higher switching cost</text>
</svg>
<figcaption><strong>Note:</strong> Synthesizes three consecutive monthly Vercel product updates (Mar 31, May 5, and Jun 5, 2026). <strong>Sources:</strong> Vercel product updates (Mar–Jun 2026); Vercel Sandbox, Workflows, and Flags documentation.</figcaption>
</figure>

## 1. Ninety Days of Primitives: From Utilities to Persistent Compute

Each release arrived in a standard monthly changelog email, focused on its own launches. Put side by side, they move cleanly down the stack from developer ergonomics to durable execution to stateful microVM compute.

**March (Utilities and Snapshots):** The March 31 release targeted day-one friction directly. `vercel install [product]` lets a developer or an agent provision marketplace databases, CMSs, and storage from the terminal instead of clicking through a dashboard. The open-source [Chat SDK](https://chat-sdk.dev/) (`npm i chat`) collapses multi-platform bot maintenance (Slack, Microsoft Teams, Google Chat, Discord, GitHub, and Linear) into one TypeScript codebase with an adapter directory. The [Flags SDK](https://flags-sdk.dev/) lets agents create, evaluate, and clean up feature flags programmatically rather than waiting for a human to toggle them in a web UI. Underneath those SDKs, [Vercel Sandbox](https://vercel.com/docs/sandbox) (Firecracker-backed isolated Linux microVMs) gained filesystem snapshots so new tasks could boot from pre-installed dependencies instead of running fresh installs every run.

**May (Reference Architecture and Three GAs):** By May 5, the pieces started connecting into a full platform loop. Vercel open-sourced [Open Agents](https://github.com/vercel-labs/open-agents) as a working reference implementation for background cloud coding agents: chat UI, agent runtime, isolated Sandbox orchestration, multi-model routing via AI Gateway, and GitHub PR integration, laptop optional. In the same cycle, three infrastructure pieces graduated to general availability: [Vercel Workflows](https://vercel.com/docs/workflows) (durable execution via `"use workflow"` and `"use step"` directives so multi-step loops survive restarts and deploys without hand-rolled queues), [Vercel Flags](https://vercel.com/docs/flags) (native targeting rules, segments, and global replication), and [Elastic Builds](https://vercel.com/docs/builds/configure-a-build) (automatically sizing build machines between 4 and 30 vCPUs per project rather than assigning fixed capacity).

**June (Stateful Compute and Cost Predictability):** The June 5 release pushed down into the microVM layer itself. **Persistent sandboxes** reached GA: sandboxes now get durable names (`Sandbox.get({ name })`), automatically snapshot their filesystem when stopped, and resume with installed packages and workspace edits intact rather than rebuilding from zero. **Docker support** landed inside Sandbox, letting an agent start the Docker daemon, spin up Postgres or Redis as test dependencies, or build and validate container images inside the microVM with pulled layers preserved across resumes. Alongside the compute upgrades, **Flat Rate CDN** entered limited beta with fixed monthly traffic tiers and spike protection, directly addressing the viral usage-bill-shock stories that have dogged serverless platforms for years.

<figure class="editorial-figure">
<div class="fig-header">
<div>
<div class="fig-kicker">Figure 02 · Release Cadence (Mar–Jun 2026)</div>
<div class="fig-title">Every Release Removed Either a Human Click or a State Reset</div>
</div>
<span class="fig-tag">3-MONTH ROLLOUT</span>
</div>
<div class="stage-grid">
<div class="stage-card">
<div class="stage-month">March 31 · Utilities</div>
<div class="stage-title">Automate Day-One Plumbing</div>
<ul class="stage-list">
<li><code>vercel install</code> provisions storage &amp; DBs from the CLI</li>
<li><strong>Chat SDK</strong> unifies Slack, Teams, Discord, GitHub &amp; Linear</li>
<li><strong>Flags SDK</strong> lets agents manage feature rollouts via code</li>
<li><strong>Sandbox snapshots</strong> cache dependencies across runs</li>
</ul>
</div>
<div class="stage-card">
<div class="stage-month">May 05 · Platform Loop</div>
<div class="stage-title">Reference App + Three GAs</div>
<ul class="stage-list">
<li><strong>Open Agents</strong> OSS template (UI + Sandbox + GitHub loop)</li>
<li><strong>Workflows GA</strong> keeps multi-step runs alive across deploys</li>
<li><strong>Flags GA</strong> adds native targeting rules &amp; global segments</li>
<li><strong>Elastic Builds GA</strong> auto-sizes 4–30 vCPUs per repo</li>
</ul>
</div>
<div class="stage-card is-accent">
<div class="stage-month">June 05 · Stateful Compute</div>
<div class="stage-title">MicroVMs That Remember</div>
<ul class="stage-list">
<li><strong>Persistent Sandbox GA</strong> auto-snapshots &amp; resumes by name</li>
<li><strong>Docker in Sandbox</strong> runs Postgres, Redis &amp; image builds</li>
<li><strong>Image layer carry-over</strong> skips re-pulling on resume</li>
<li><strong>Flat Rate CDN (beta)</strong> caps surprise traffic overages</li>
</ul>
</div>
</div>
<figcaption><strong>Note:</strong> Release statuses reflect availability as of June 5, 2026 (Elastic Builds reached GA April 14 and rolled into the May 5 summary; Flat Rate CDN was in limited beta). <strong>Sources:</strong> Vercel product updates (Mar 31, May 5, Jun 5, 2026); Vercel Changelog and Docs.</figcaption>
</figure>

## 2. What "Setup Tax" Actually Costs in Agent Compute

"Setup tax" sounds like a developer-experience slogan until you look at how agent sandboxes are billed and why stateless serverless breaks down under agent loops.

Traditional web apps spend milliseconds per request and discard state when the response flushes. Coding and operations agents behave in the opposite way. A single task clones a repository, installs dependencies, runs a test suite, pauses for twenty seconds while an LLM reasons over a stack trace, edits three files, and re-runs tests. On an ephemeral container that wipes itself between turns or sessions, you pay the initialization penalty over and over before the model executes a single useful tool call.

Vercel's published [Sandbox pricing](https://vercel.com/docs/sandbox/pricing) (for the default `iad1` region on Pro and Enterprise plans) shows the economic trade-off clearly:

- **Active CPU:** **$0.128 per vCPU-hour**, billed only while code is executing (CPU billing pauses while the agent blocks on an external LLM API response).
- **Provisioned Memory:** **$0.0212 per GB-hour** while the microVM session stays alive.
- **Snapshot Storage:** **$0.08 per GB-month** (calculated on daily average usage, with snapshots expiring 30 days after last use by default).

That pricing ratio explains why persistent sandboxes and snapshots sit at the center of the March and June updates. Keeping a 2 GB workspace image warm in snapshot storage costs roughly **$0.16 per month**. Re-installing `node_modules`, Python wheels, and Docker base images from scratch across dozens of ephemeral sessions burns active CPU, network transfer, and human wall-clock latency every single time. Snapshots convert repeated active-compute tax into cheap cold storage.

The same cost-shaping logic shows up in **Elastic Builds** (which reached GA on April 14 and featured in the May update). Rather than forcing every repo onto one fixed machine tier, Vercel profiles each project dynamically across 4 to 30 vCPUs. According to Vercel's GA release notes, roughly **80% of projects saw lower build costs** by stepping down to smaller machines, while roughly **20% scaled up automatically** for faster builds.

<figure class="editorial-figure">
<div class="fig-header">
<div>
<div class="fig-kicker">Figure 03 · Infrastructure Economics</div>
<div class="fig-title">Trading Repeated Active-CPU Setup for Penny Storage and Right-Sized Builds</div>
</div>
<span class="fig-tag">PUBLISHED UNIT RATES</span>
</div>
<div class="dual-panel">
<div class="chart-panel">
<div class="chart-panel-label">Vercel Sandbox Rates (iad1 · Pro/Ent)</div>
<div class="kpi-stack">
<div class="kpi-box">
<div class="kpi-num">$0.128 <span style="font-size:0.75rem;font-weight:500;color:var(--muted);">/ vCPU-hr</span></div>
<div class="kpi-desc">Active CPU execution (pauses while waiting on LLM APIs)</div>
</div>
<div class="kpi-box">
<div class="kpi-num">$0.0212 <span style="font-size:0.75rem;font-weight:500;color:var(--muted);">/ GB-hr</span></div>
<div class="kpi-desc">Provisioned RAM billed while the Firecracker VM stays running</div>
</div>
<div class="kpi-box">
<div class="kpi-num is-gain">$0.08 <span style="font-size:0.75rem;font-weight:500;color:var(--muted);">/ GB-mo</span></div>
<div class="kpi-desc">Snapshot storage (auto-saved on stop; 30-day default TTL)</div>
</div>
</div>
</div>
<div class="chart-panel">
<div class="chart-panel-label">Elastic Builds GA Outcome Split</div>
<div class="bar-group">
<div>
<div class="bar-row-head"><span class="bar-label">Lower Cost <span class="bar-sub">Auto-sized smaller</span></span><span class="bar-value">~80%</span></div>
<div class="bar-track" style="height: 24px;"><div class="bar-fill" style="width: 80%;"></div></div>
<div class="bar-note">Majority of projects no longer overpay for idle build vCPUs.</div>
</div>
<div>
<div class="bar-row-head"><span class="bar-label">Faster Builds <span class="bar-sub">Scaled up to 30 vCPU</span></span><span class="bar-value is-accent">~20%</span></div>
<div class="bar-track" style="height: 24px;"><div class="bar-fill is-accent" style="width: 24%;"></div></div>
<div class="bar-note">Heavier monorepos scale up automatically without manual tuning.</div>
</div>
</div>
<div class="control-card" style="margin-top:0.85rem;">
<div class="control-card-head"><span class="control-card-title">Persistence Trade-off</span><span class="status-pill is-ok">~$0.16 / mo</span></div>
<p>Holding a 2 GB pre-warmed workspace snapshot avoids repeated cold installs and Docker pulls.</p>
</div>
</div>
</div>
<figcaption><strong>Note:</strong> Sandbox rates reflect standard <code>iad1</code> Pro/Enterprise pricing; Hobby includes a capped monthly free tier (5 active CPU hrs, 420 GB-hrs memory, 15 GB lifetime snapshots). <strong>Sources:</strong> Vercel Sandbox Pricing Docs (2026); Vercel Elastic Builds GA Changelog (Apr 14, 2026).</figcaption>
</figure>

## 3. Where Convenience Turns into Gravity

Now for the skeptical half of the story: every primitive that absorbs setup tax also deepens platform lock-in.

That critique gets lazy if you treat the entire Vercel stack as equally sticky. In practice, the eight primitives Vercel shipped across March, May, and June fall along a clear **switching-cost gradient**. Treating them as one undifferentiated bundle leads teams either to over-engineer everything from scratch or to wire proprietary runtime state straight into core business logic.

- **Low switching cost (open adapters and portable standards):** The **Chat SDK**, **Flags SDK**, **Open Agents** template, and **Dockerfiles running inside Sandbox** are genuinely portable. Chat SDK and Flags SDK are open-source TypeScript packages built around pluggable adapters; standard Docker images run anywhere a container runtime exists. Adopting these saves weeks with minimal regret.
- **Medium switching cost (platform plumbing and billing):** **`vercel install`**, **Elastic Builds**, and **Flat Rate CDN** sit at the deployment and billing boundary. Moving away requires swapping CI build configuration, marketplace environment bindings, and CDN rules, annoying work that stays localized to ops config rather than application code.
- **High switching cost (stateful execution and snapshot control plane):** **Vercel Workflows** and **Persistent Sandboxes** are where real gravity lives. Directives like `"use workflow"` and `"use step"` weave durable replay semantics directly into application functions, backed by Vercel's managed event log. Similarly, naming and resuming Firecracker microVMs through `Sandbox.get({ name })` ties long-lived agent workspace identity and snapshot retention to Vercel's control plane. Moving off those two layers later means re-architecting how your agents persist state and recover from failure (for instance, migrating onto Temporal or Inngest for durable execution, and Fly Machines, E2B, or Modal for microVM sandboxes).

<figure class="editorial-figure">
<div class="fig-header">
<div>
<div class="fig-kicker">Figure 04 · Switching-Cost Gradient</div>
<div class="fig-title">Not Every Vercel Agent Primitive Carries the Same Lock-In</div>
</div>
<span class="fig-tag">PORTABILITY AUDIT</span>
</div>
<div class="bar-group">
<div>
<div class="bar-row-head"><span class="bar-label">Chat SDK · Flags SDK · Dockerfiles <span class="bar-sub">OSS adapters &amp; OCI images</span></span><span class="status-pill is-ok">Low Gravity</span></div>
<div class="bar-track" style="height: 22px;"><div class="bar-fill" style="width: 24%;"></div></div>
<div class="bar-note">Pluggable adapters (Slack/Teams/OpenFeature) and standard container images migrate cleanly.</div>
</div>
<div>
<div class="bar-row-head"><span class="bar-label">vercel install · Elastic Builds · Flat Rate CDN <span class="bar-sub">Deploy &amp; billing glue</span></span><span class="status-pill is-warn">Medium Gravity</span></div>
<div class="bar-track" style="height: 22px;"><div class="bar-fill" style="width: 56%;"></div></div>
<div class="bar-note">Switching requires replacing CI config, marketplace env bindings, and edge caching rules.</div>
</div>
<div>
<div class="bar-row-head"><span class="bar-label">Vercel Workflows · Persistent Sandboxes <span class="bar-sub">Stateful control plane</span></span><span class="status-pill is-fail">High Gravity</span></div>
<div class="bar-track" style="height: 22px;"><div class="bar-fill is-accent" style="width: 94%;"><span class="bar-badge">CORE RUNTIME LOCK-IN</span></div></div>
<div class="bar-note">Compiler directives (<code>"use workflow"</code>) &amp; named VM snapshots couple agent state to Vercel; alternatives include Temporal/Inngest and Fly/E2B/Modal.</div>
</div>
</div>
<figcaption><strong>Note:</strong> Qualitative portability assessment based on code surface touched during migration (adapter swap vs. ops config vs. stateful orchestration rewrite). <strong>Sources:</strong> Vercel Workflows, Sandbox, Chat SDK, and Flags SDK documentation (2026).</figcaption>
</figure>

None of this makes Vercel's bet wrong. Vertical integration is the entire point of a PaaS: you trade portability for shipping speed. The mistake is taking that trade accidentally while telling yourself the SDKs are just thin utilities.

## 4. Taking the Speed Without Surrendering the Exit

If you are building a production agent on Vercel today, you do not need to reject managed primitives to stay sane. You just need to draw a deliberate boundary where lock-in turns from operational annoyance into an architectural rewrite.

In practice, that comes down to two rules:

1. **Adopt stateless and adapter-backed primitives directly.** Use Chat SDK, Flags SDK, Elastic Builds, and container images inside Sandbox without wrapping them in premature abstractions. Their exit costs are already bounded.
2. **Isolate the two stateful layers behind thin interfaces you own.** Keep your agent's tool loop, prompt state, and domain steps written as plain, idempotent TypeScript functions. Let Vercel Workflows act as a thin orchestration wrapper at the edge of those functions, and hide `Sandbox.get({ name })` behind a small four-method workspace interface.

<figure class="editorial-figure">
<div class="fig-header">
<div>
<div class="fig-kicker">Figure 05 · Architecture Decision Matrix</div>
<div class="fig-title">Where to Accept Managed Convenience vs. Where to Hold a Clean Seam</div>
</div>
<span class="fig-tag">ADOPT VS. ABSTRACT</span>
</div>
<table class="boundary-matrix">
<thead>
<tr>
<th>Layer</th>
<th>Vercel Primitive &amp; Risk</th>
<th>Portable Boundary (Exit Ramp)</th>
</tr>
</thead>
<tbody>
<tr>
<td>Chat &amp; Flags</td>
<td>Chat SDK, Flags SDK (Low)</td>
<td>Adopt directly; keep custom webhook handlers and flag providers behind existing SDK adapters</td>
</tr>
<tr>
<td>Builds &amp; CDN</td>
<td>Elastic Builds, Flat Rate CDN (Medium)</td>
<td>Adopt directly; keep build commands in standard <code>package.json</code> scripts and cache headers standard</td>
</tr>
<tr>
<td>Sandboxes</td>
<td>Persistent Sandbox + Docker (High)</td>
<td>Define workspace base images via standard <code>Dockerfile</code> and wrap lifecycle behind an <code>AgentSandbox</code> port</td>
</tr>
<tr>
<td>Workflows</td>
<td><code>"use workflow"</code> / <code>"use step"</code> (High)</td>
<td>Keep domain steps as pure idempotent functions; restrict workflow directives to a single orchestration file</td>
</tr>
</tbody>
</table>
<figcaption><strong>Note:</strong> Decision matrix separates low-regret ergonomics from stateful runtime surfaces that require a clean seam. <strong>Sources:</strong> Synthesized from Vercel 2026 platform documentation and standard hexagonal architecture boundaries.</figcaption>
</figure>

## Appendix: A Thin Portability Boundary

Keeping an exit ramp does not require an enterprise abstraction framework. Two small TypeScript files (~60 lines total) keep your core agent logic decoupled from Vercel's two highest-gravity primitives while letting you ship on them today.

### A.1 Sandbox Port (`sandbox-port.ts`)

Wrap sandbox lifecycle behind a four-method interface so your agent loop never imports `@vercel/sandbox` directly. Swapping to Fly Machines, E2B, Modal, or local Docker touches one adapter file:

```typescript
export interface ExecResult {
  exitCode: number;
  stdout: string;
  stderr: string;
}

export interface AgentSandbox {
  exec(cmd: string, args?: string[]): Promise<ExecResult>;
  checkpoint(): Promise<string>; // returns snapshot or image ID
  close(): Promise<void>;
}

export interface SandboxProvider {
  open(opts: { name: string; image?: string }): Promise<AgentSandbox>;
}
// Adapter (adapters/vercel-sandbox.ts): Sandbox.get({ name }) + snapshot()
```

### A.2 Pure Step Functions (`agent-steps.ts`)

Keep durable workflow directives out of domain modules. Write each side-effecting step as a plain, idempotent function accepting explicit dependencies, then wire `"use workflow"` and `"use step"` in one thin entrypoint:

```typescript
import type { SandboxProvider } from "./sandbox-port";

export interface PatchTask { repo: string; issueId: string; prompt: string; }

export async function runPatchStep(
  provider: SandboxProvider,
  task: PatchTask,
): Promise<{ snapshotId: string; passed: boolean }> {
  const box = await provider.open({ name: `agent-${task.repo}-${task.issueId}` });
  try {
    const res = await box.exec("npm", ["test"]);
    return { snapshotId: await box.checkpoint(), passed: res.exitCode === 0 };
  } finally {
    await box.close();
  }
}
// Entrypoint (workflows/patch-agent.ts): wrap runPatchStep with "use workflow"
```

Vercel's spring rollout is cohesive engineering: removing cold-start plumbing and making agent state durable solves real pain that slows teams down. Just keep the structural trade-off in plain view while adopting it. "We removed your setup tax" and "we increased your switching cost" are, structurally, the same sentence.

## References

1. Vercel Product Update (March 31, 2026). *Reducing the setup tax on agents* (Dan Fein; `vercel install`, Chat SDK, Flags SDK, Sandbox snapshots).
2. Vercel Product Update (May 5, 2026). *Open Agents is now open sourced, plus three GAs* (Open Agents, Workflows GA, Flags GA, Elastic Builds GA). [vercel-labs/open-agents](https://github.com/vercel-labs/open-agents).
3. Vercel Product Update (June 5, 2026). *Persistent sandboxes and Docker support, now in Vercel Sandbox* (Persistent Sandboxes GA, Docker inside Sandbox, Flat Rate CDN limited beta).
4. Vercel Documentation (2026). *Vercel Sandbox & Pricing* (`iad1` Active CPU, Provisioned Memory, Snapshot Storage rates and 30-day snapshot retention). [Sandbox Docs](https://vercel.com/docs/sandbox) · [Sandbox Pricing](https://vercel.com/docs/sandbox/pricing).
5. Vercel Documentation (2026). *Vercel Workflows & Workflow SDK* (`"use workflow"` / `"use step"` durable execution) and *Vercel Elastic Builds*. [Workflows Docs](https://vercel.com/docs/workflows) · [Workflow SDK](https://workflow-sdk.dev/) · [Build Configuration](https://vercel.com/docs/builds/configure-a-build).
6. Vercel Open-Source SDKs (2026). *Chat SDK* (`npm i chat`) and *Flags SDK*. [chat-sdk.dev](https://chat-sdk.dev/) · [flags-sdk.dev](https://flags-sdk.dev/) · [Vercel Flags Docs](https://vercel.com/docs/flags).
