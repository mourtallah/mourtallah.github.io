---
title: "The Un-AWS Onboarding: A DigitalOcean Primer"
date: 2026-07-12
description: "A twenty-minute mental model for renting a server without a platform team: day-one security, the five Droplet workload buckets, per-second billing mechanics, and a doctl bootstrap."
tags: ["infrastructure", "cloud", "digitalocean", "devops"]
---

<div class="paper-attach">
  <div class="paper-attach-info">
    <span class="badge badge-accent">Paper Edition · PDF</span>
    <span class="paper-attach-text">Formatted as a printable paper with vector architecture diagrams, verified pricing tiers, billing gotchas, and a runnable doctl + cloud-init bootstrap.</span>
  </div>
  <a class="card-action" href="/projects/DigitaloceanPrimer/DigitaloceanPrimer.pdf" target="_blank" rel="noopener noreferrer">READ PDF →</a>
</div>

<!-- cta-headline: The value is that DigitalOcean makes you learn four things before you can be dangerous, instead of forty. -->
<!-- cta-bullet: Full primer + 5 architecture, workload, and billing figures -->
<!-- cta-bullet: Downloadable Tufte-typeset PDF with verified DigitalOcean docs -->
<!-- cta-bullet: Copy-pasteable cloud-init + doctl day-one server bootstrap -->

I keep watching people talk themselves out of renting a server because the word "infrastructure" sounds like it requires a platform team. It does not. It needs about twenty minutes and a clean mental model, and DigitalOcean is the simplest place I know to build that model because it trims the decision tree down to the choices that actually matter.

Here is the whole catalog in one sentence: a [Droplet](https://docs.digitalocean.com/products/droplets/) is a Linux VM, and everything else DigitalOcean sells is either **how you protect it** or **how you grow past it**.

<figure class="editorial-figure">
<div class="fig-header">
<div>
<div class="fig-kicker">Figure 01 · Mental Model</div>
<div class="fig-title">One Linux VM in the Center, Two Rings Around It</div>
</div>
<span class="fig-tag">CATALOG MAP</span>
</div>
<svg viewBox="0 0 720 330" role="img" aria-label="Diagram showing a DigitalOcean Droplet VM in the center flanked by four day-one protection controls on the left and four scale-out primitives on the right">
<defs>
<marker id="d-arrow-muted" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
<path d="M 0 1 L 10 5 L 0 9 z" fill="var(--muted)" />
</marker>
<marker id="d-arrow-accent" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
<path d="M 0 1 L 10 5 L 0 9 z" fill="var(--accent)" />
</marker>
</defs>
<rect x="14" y="34" width="194" height="262" rx="10" fill="var(--bg-subtle)" stroke="var(--border-strong)" stroke-dasharray="5 4" />
<text x="28" y="58" font-family="var(--font-mono)" font-size="9.5" letter-spacing="1.1" fill="var(--accent)">01 · PROTECT IT (DAY 1)</text>
<rect x="28" y="72" width="166" height="44" rx="7" fill="var(--surface-strong)" stroke="var(--border)" />
<text x="38" y="91" font-family="var(--font-display)" font-size="12.5" font-weight="700" fill="var(--heading)">SSH Key Auth</text>
<text x="38" y="107" font-family="var(--font-mono)" font-size="9" fill="var(--muted)">Disable root passwords</text>
<rect x="28" y="126" width="166" height="44" rx="7" fill="var(--surface-strong)" stroke="var(--border)" />
<text x="38" y="145" font-family="var(--font-display)" font-size="12.5" font-weight="700" fill="var(--heading)">Cloud Firewall</text>
<text x="38" y="161" font-family="var(--font-mono)" font-size="9" fill="var(--muted)">Free · Ports 22, 80, 443</text>
<rect x="28" y="180" width="166" height="44" rx="7" fill="var(--surface-strong)" stroke="var(--border)" />
<text x="38" y="199" font-family="var(--font-display)" font-size="12.5" font-weight="700" fill="var(--heading)">Domain + TLS</text>
<text x="38" y="215" font-family="var(--font-mono)" font-size="9" fill="var(--muted)">Point DNS before launch</text>
<rect x="28" y="234" width="166" height="44" rx="7" fill="var(--surface-strong)" stroke="var(--border)" />
<text x="38" y="253" font-family="var(--font-display)" font-size="12.5" font-weight="700" fill="var(--heading)">Auto Backups</text>
<text x="38" y="269" font-family="var(--font-mono)" font-size="9" fill="var(--muted)">+20% weekly snapshot</text>
<line x1="208" y1="165" x2="250" y2="165" stroke="var(--accent)" stroke-width="1.8" marker-end="url(#d-arrow-accent)" />
<rect x="258" y="64" width="204" height="202" rx="12" fill="var(--surface-strong)" stroke="var(--border-strong)" stroke-width="1.5" />
<text x="360" y="90" text-anchor="middle" font-family="var(--font-mono)" font-size="10" letter-spacing="1.3" fill="var(--muted)">CORE COMPUTE</text>
<rect x="278" y="106" width="164" height="72" rx="8" fill="var(--accent-soft)" stroke="var(--accent-border)" stroke-width="1.2" />
<text x="360" y="135" text-anchor="middle" font-family="var(--font-display)" font-size="16" font-weight="700" fill="var(--heading)">The Droplet</text>
<text x="360" y="156" text-anchor="middle" font-family="var(--font-mono)" font-size="9.5" fill="var(--accent)">Linux VM · From $4/mo</text>
<rect x="278" y="192" width="164" height="54" rx="7" fill="var(--bg-subtle)" stroke="var(--border)" />
<text x="360" y="214" text-anchor="middle" font-family="var(--font-mono)" font-size="9.2" fill="var(--heading)">Per-Second Billing</text>
<text x="360" y="232" text-anchor="middle" font-family="var(--font-mono)" font-size="8.8" fill="var(--muted)">60s min CPU · 5m min GPU</text>
<line x1="462" y1="165" x2="504" y2="165" stroke="var(--muted)" stroke-width="1.8" marker-end="url(#d-arrow-muted)" />
<rect x="512" y="34" width="194" height="262" rx="10" fill="var(--bg-subtle)" stroke="var(--border-strong)" stroke-dasharray="5 4" />
<text x="526" y="58" font-family="var(--font-mono)" font-size="9.5" letter-spacing="1.1" fill="var(--muted)">02 · GROW PAST IT</text>
<rect x="526" y="72" width="166" height="44" rx="7" fill="var(--surface-strong)" stroke="var(--border)" />
<text x="536" y="91" font-family="var(--font-display)" font-size="12.5" font-weight="700" fill="var(--heading)">Spaces + CDN</text>
<text x="536" y="107" font-family="var(--font-mono)" font-size="9" fill="var(--muted)">S3 object store · $5/mo</text>
<rect x="526" y="126" width="166" height="44" rx="7" fill="var(--surface-strong)" stroke="var(--border)" />
<text x="536" y="145" font-family="var(--font-display)" font-size="12.5" font-weight="700" fill="var(--heading)">Volumes</text>
<text x="536" y="161" font-family="var(--font-mono)" font-size="9" fill="var(--muted)">Block disk · $0.10/GiB</text>
<rect x="526" y="180" width="166" height="44" rx="7" fill="var(--surface-strong)" stroke="var(--border)" />
<text x="536" y="199" font-family="var(--font-display)" font-size="12.5" font-weight="700" fill="var(--heading)">Managed DBs</text>
<text x="536" y="215" font-family="var(--font-mono)" font-size="9" fill="var(--muted)">Postgres/Redis · $15/mo</text>
<rect x="526" y="234" width="166" height="44" rx="7" fill="var(--surface-strong)" stroke="var(--border)" />
<text x="536" y="253" font-family="var(--font-display)" font-size="12.5" font-weight="700" fill="var(--heading)">LB + Private VPC</text>
<text x="536" y="269" font-family="var(--font-mono)" font-size="9" fill="var(--muted)">$12/mo LB · Free VPC</text>
</svg>
<figcaption><strong>Note:</strong> Baseline prices reflect DigitalOcean entry tiers as of July 2026; Cloud Firewalls and VPC networking carry no additional charge. <strong>Sources:</strong> DigitalOcean Droplets, Networking, Storage, and Managed Databases documentation (2026).</figcaption>
</figure>

## 1. Day One Is Smaller Than It Looks

Most solo builders fall into one of two traps: they skip basic security and hope nobody scans their IP address, or they open an AWS IAM and VPC whitepaper and never ship their app at all.

The day-one checklist that actually separates responsible from reckless has four items:

1. **An SSH key** so you never type a password over the open internet (and turn off password logins in `sshd_config`).
2. **A [Cloud Firewall](https://docs.digitalocean.com/products/networking/firewalls/)** (free on DigitalOcean) so every inbound port is closed by default except the ones your app explicitly serves, usually 22, 80, and 443.
3. **A domain pointed at the box** with automated TLS (Caddy or Let's Encrypt), so you stop pasting raw IP addresses into webhook configs.
4. **Automated backups turned on before you need them** (weekly backups add 20% to a Droplet's base price; daily backups add roughly 30%).

That is the entire "am I running a server responsibly" bar. You can automate all four items in a single script before deploying line one of application code.

<figure class="editorial-figure">
<div class="fig-header">
<div>
<div class="fig-kicker">Figure 02 · Day-One Floor</div>
<div class="fig-title">Four Controls That Cover 95% of Solo-Server Risk</div>
</div>
<span class="fig-tag">20-MINUTE SETUP</span>
</div>
<div class="control-split" style="margin-top:0; padding-top:0; border-top:none;">
<div class="control-card">
<div class="control-card-head"><span class="control-card-title">01 · SSH Key Only</span><span class="status-pill is-ok">Free</span></div>
<p>Upload your Ed25519 key at creation and disable password authentication via cloud-init on first boot.</p>
</div>
<div class="control-card">
<div class="control-card-head"><span class="control-card-title">02 · Cloud Firewall</span><span class="status-pill is-ok">Free</span></div>
<p>Drop all unsolicited inbound traffic at the network edge; allow only SSH (22) plus HTTP/HTTPS (80/443).</p>
</div>
<div class="control-card">
<div class="control-card-head"><span class="control-card-title">03 · Domain + TLS</span><span class="status-pill is-ok">Free (TLS)</span></div>
<p>Bind an A record to your Droplet IP (or Reserved IP) and terminate HTTPS automatically with Caddy or Certbot.</p>
</div>
<div class="control-card">
<div class="control-card-head"><span class="control-card-title">04 · Auto Backups</span><span class="status-pill is-warn">+20% Base</span></div>
<p>Enable weekly disk images at launch (e.g., $1.20/mo on a $6 Droplet) so a bad migration is a 2-minute rollback.</p>
</div>
</div>
<figcaption><strong>Note:</strong> Backups add 20% (weekly) or ~30% (daily) to the base Droplet rate; Cloud Firewalls and Let's Encrypt TLS certificates are free. <strong>Sources:</strong> DigitalOcean Cloud Firewalls &amp; Droplet Pricing Docs (2026).</figcaption>
</figure>

## 2. Picking a Droplet Is an Architecture Question

DigitalOcean's own onboarding emails undersell instance selection by presenting it like a shopping grid. Choosing a [Droplet plan](https://docs.digitalocean.com/products/droplets/concepts/choosing-a-plan/) is simply naming your workload's primary bottleneck:

- **Basic (Shared CPU) and General Purpose (Dedicated CPU):** Balanced CPU and RAM. Start on Basic (from **$4/month** for 512 MiB / 1 vCPU or **$6/month** for 1 GiB / 1 vCPU) for side projects, staging boxes, and low-traffic APIs; move to Dedicated General Purpose (starting around **$63/month** for 8 GiB / 2 vCPUs) once steady production traffic cannot tolerate noisy neighbors.
- **CPU-Optimized (Dedicated, 2:1 RAM-to-vCPU):** Fast dedicated cores (starting around **$42/month** for 4 GiB / 2 vCPUs) built for batch processing, CI builds, media encoding, and compute-bound pipelines that finish in minutes.
- **Memory-Optimized:** High RAM-to-vCPU ratios for large in-memory caches (Redis/Valkey), analytics engines, and JVM apps with big heaps where fighting garbage collection costs more than the RAM.
- **Storage-Optimized:** High local NVMe/SSD throughput for MongoDB, Elasticsearch, TimescaleDB, or any datastore where disk I/O saturates long before CPU does.
- **[GPU Droplets](https://docs.digitalocean.com/products/gpu-droplets/):** Training, fine-tuning, and model inference, full stop. Do not pay for attached accelerators unless a model is actively running on them.

If you can name your workload in one of those five buckets, you have made the decision. That is a much shorter conversation than scrolling through 700 EC2 instance permutations.

<figure class="editorial-figure">
<div class="fig-header">
<div>
<div class="fig-kicker">Figure 03 · Workload Mapping</div>
<div class="fig-title">Name Your Bottleneck and Pick One of Five Buckets</div>
</div>
<span class="fig-tag">DROPLET SELECTION</span>
</div>
<div class="bar-group">
<div>
<div class="bar-row-head"><span class="bar-label">Basic / General Purpose <span class="bar-sub">Web apps, APIs, default choice</span></span><span class="status-pill is-ok">$4 → $63+/mo</span></div>
<div class="bar-note">Shared CPU starts at $4/mo (512 MiB) or $6/mo (1 GiB); Dedicated General Purpose starts ~$63/mo (8 GiB / 2 vCPU).</div>
</div>
<div>
<div class="bar-row-head"><span class="bar-label">CPU-Optimized <span class="bar-sub">CI builds, video encoding, batch jobs</span></span><span class="status-pill is-ok">From ~$42/mo</span></div>
<div class="bar-note">2:1 RAM-to-vCPU ratio with fast dedicated threads for bursty, compute-bound work.</div>
</div>
<div>
<div class="bar-row-head"><span class="bar-label">Memory-Optimized <span class="bar-sub">Redis/Valkey caches, big JVM heaps</span></span><span class="status-pill is-warn">RAM-Bound</span></div>
<div class="bar-note">High memory-to-core ratio built for workloads where heap pressure bottlenecks throughput.</div>
</div>
<div>
<div class="bar-row-head"><span class="bar-label">Storage-Optimized <span class="bar-sub">MongoDB, Elasticsearch, high-IOPS DBs</span></span><span class="status-pill is-warn">Disk-Bound</span></div>
<div class="bar-note">Large local NVMe allocation when random I/O saturates before CPU cores do.</div>
</div>
<div>
<div class="bar-row-head"><span class="bar-label">GPU Droplets <span class="bar-sub">Model training, fine-tuning, inference</span></span><span class="status-pill is-fail">5-Min Min Bill</span></div>
<div class="bar-note">Dedicated NVIDIA/AMD GPU instances billed per second (5-minute minimum); destroy when idle.</div>
</div>
</div>
<figcaption><strong>Note:</strong> Entry rates reflect published DigitalOcean pricing tiers (Jul 2026); GPU rates vary by accelerator model and availability. <strong>Sources:</strong> DigitalOcean Choosing a Droplet Plan &amp; Pricing Docs (2026).</figcaption>
</figure>

## 3. Per-Second Billing and Two Traps to Know Up Front

One underappreciated detail for solo builders is how [per-second billing](https://docs.digitalocean.com/platform/billing/) changes how you treat short-lived compute.

Standard CPU Droplets bill per second with a **60-second minimum** (or **$0.01**, whichever is higher) and cap out at a predictable flat monthly ceiling if left running all month. GPU Droplets also bill per second, with a **5-minute (300-second) minimum**. Pairing per-second billing with Autoscale pools or scripted `doctl` runs makes ephemeral compute (heavy CI builds, data backfills, one-off scraping jobs, or model evals that spin up and exit in ten minutes) cheap enough that you stop hesitating over whether a job deserves its own box.

Two billing details catch newcomers off guard, and both take ten seconds to internalize:

1. **Powered off does not stop billing.** Shutting down a Droplet (CPU or GPU) still reserves its underlying host CPU, RAM, and IP address, so the meter keeps running. To stop paying for an idle machine, take a snapshot (if you need its disk) and **destroy** the Droplet.
2. **Bandwidth is generously bundled, and private VPC traffic is free.** Every Basic Droplet includes **500 GiB to 6,000 GiB/month** of outbound transfer (inbound is free; excess outbound is **$0.01/GiB**), and traffic between servers inside the same [VPC](https://docs.digitalocean.com/products/networking/vpc/) costs nothing.

<figure class="editorial-figure">
<div class="fig-header">
<div>
<div class="fig-kicker">Figure 04 · Billing Mechanics</div>
<div class="fig-title">Predictable Monthly Caps, Per-Second Bursts, and Two Gotchas</div>
</div>
<span class="fig-tag">BILLING RULES</span>
</div>
<div class="dual-panel">
<div class="chart-panel">
<div class="chart-panel-label">Published Billing Primitives</div>
<div class="kpi-stack">
<div class="kpi-box">
<div class="kpi-num">60s <span style="font-size:0.75rem;font-weight:500;color:var(--muted);">/ $0.01 min</span></div>
<div class="kpi-desc">Per-second billing on CPU Droplets, capped at flat monthly tier</div>
</div>
<div class="kpi-box">
<div class="kpi-num is-accent">5 min <span style="font-size:0.75rem;font-weight:500;color:var(--muted);">minimum</span></div>
<div class="kpi-desc">Per-second billing floor for ephemeral GPU Droplet runs</div>
</div>
<div class="kpi-box">
<div class="kpi-num is-gain">$0.01 <span style="font-size:0.75rem;font-weight:500;color:var(--muted);">/ GiB overage</span></div>
<div class="kpi-desc">After 500–6,000+ GiB included transfer; intra-VPC traffic is $0</div>
</div>
</div>
</div>
<div class="chart-panel">
<div class="chart-panel-label">Two Operational Rules That Prevent Surprise Bills</div>
<div class="control-card" style="margin-bottom:0.75rem;">
<div class="control-card-head"><span class="control-card-title">Destroy, Do Not Just Power Off</span><span class="status-pill is-fail">Key Rule</span></div>
<p>A powered-off Droplet or GPU still holds reserved host hardware and bills normally. Snapshot and destroy idle boxes.</p>
</div>
<div class="control-card">
<div class="control-card-head"><span class="control-card-title">Keep DB &amp; App Traffic Inside VPC</span><span class="status-pill is-ok">$0 Transfer</span></div>
<p>Create a free regional VPC so app servers talk to Managed Databases over private IPs without touching public bandwidth.</p>
</div>
</div>
</div>
<figcaption><strong>Note:</strong> Standard Droplet monthly caps assume continuous 672-hour billing cycles; snapshots incur separate per-GB storage charges. <strong>Sources:</strong> DigitalOcean Billing &amp; Droplet Pricing Docs (2026).</figcaption>
</figure>

## 4. The Layer Above the VM

Eventually a single server stops being enough for global assets, database patching, or zero-downtime deploys. That is the second ring of the catalog, and each primitive maps cleanly to one job:

<figure class="editorial-figure">
<div class="fig-header">
<div>
<div class="fig-kicker">Figure 05 · Scale-Out Playbook</div>
<div class="fig-title">When to Graduate from "One Server" to "A System"</div>
</div>
<span class="fig-tag">GROWTH TRIGGERS</span>
</div>
<table class="boundary-matrix">
<thead>
<tr>
<th>Need</th>
<th>DO Primitive &amp; Entry Price</th>
<th>When to Adopt It</th>
</tr>
</thead>
<tbody>
<tr>
<td>Static Media</td>
<td>Spaces + CDN ($5/mo)</td>
<td>The moment you store user uploads or serve assets outside your app binary (S3-compatible API)</td>
</tr>
<tr>
<td>Resizable Disk</td>
<td>Volumes ($0.10/GiB-mo)</td>
<td>When data outgrows your root SSD and needs live resizing or reattachment across Droplets</td>
</tr>
<tr>
<td>Database Ops</td>
<td>Managed DBs ($15/mo)</td>
<td>When automated point-in-time recovery, failover, and OS patching beat saving $15/mo</td>
</tr>
<tr>
<td>Multi-Node</td>
<td>Load Balancer ($12/mo) + VPC (Free)</td>
<td>When zero-downtime deploys or horizontal scaling require traffic distribution over a private network</td>
</tr>
</tbody>
</table>
<figcaption><strong>Note:</strong> Spaces base tier includes storage and outbound transfer allowances; Managed Databases cover PostgreSQL, MySQL, Valkey/Redis, MongoDB, and Kafka. <strong>Sources:</strong> DigitalOcean Spaces, Volumes, Databases, Load Balancers, and VPC Docs (2026).</figcaption>
</figure>

## Appendix: A Twenty-Minute Day-One Bootstrap

You do not need Terraform modules or a 400-line Ansible playbook to launch a hardened box repeatably. Two small files (~30 lines total) using `cloud-init` and DigitalOcean's official [`doctl`](https://docs.digitalocean.com/reference/doctl/) CLI automate the entire day-one checklist.

### A.1 First-Boot Hardening (`cloud-init.yaml`)

Create a non-root `deploy` user, turn off SSH password authentication and root login, and enable unattended OS security patches automatically on first boot:

```yaml
#cloud-config
package_update: true
package_upgrade: true
packages: [unattended-upgrades]
users:
  - name: deploy
    groups: sudo
    shell: /bin/bash
    sudo: ["ALL=(ALL) NOPASSWD:ALL"]
    ssh_authorized_keys:
      - ssh-ed25519 AAAA...replace-with-your-public-key...
runcmd:
  - sed -i 's/^#\?PasswordAuthentication.*/PasswordAuthentication no/' /etc/ssh/sshd_config
  - sed -i 's/^#\?PermitRootLogin.*/PermitRootLogin no/' /etc/ssh/sshd_config
  - systemctl reload ssh
  - dpkg-reconfigure -f noninteractive unattended-upgrades
```

### A.2 Provision + Edge Firewall (`bootstrap-droplet.sh`)

Spin up a tagged Ubuntu Droplet with your SSH key, weekly backups, and `cloud-init.yaml`, then lock inbound ports at the network edge with a free Cloud Firewall:

```bash
#!/usr/bin/env bash
set -euo pipefail

SSH_KEY_ID="${DO_SSH_KEY_ID:?export DO_SSH_KEY_ID from doctl compute ssh-key list}"
INBOUND="protocol:tcp,ports:22,sources:addresses:0.0.0.0/0 \
protocol:tcp,ports:80,sources:addresses:0.0.0.0/0 \
protocol:tcp,ports:443,sources:addresses:0.0.0.0/0"
OUTBOUND="protocol:tcp,ports:all,destinations:addresses:0.0.0.0/0 \
protocol:udp,ports:all,destinations:addresses:0.0.0.0/0"

doctl compute droplet create app-01 \
  --region nyc3 --size s-1vcpu-1gb --image ubuntu-24-04-x64 \
  --ssh-keys "$SSH_KEY_ID" --enable-backups --tag-names web-prod \
  --user-data-file cloud-init.yaml --wait

doctl compute firewall create --name web-prod-fw --tag-names web-prod \
  --inbound-rules "$INBOUND" --outbound-rules "$OUTBOUND"
```

None of this is exotic. That is the point. The value is that DigitalOcean makes you learn four things before you can be dangerous, instead of forty.

## References

1. DigitalOcean Onboarding Series (June–July 2026). *Getting Started with DigitalOcean* (Parts 1–4: Droplets, security basics, workload sizing, and scaling primitives).
2. DigitalOcean Documentation (2026). *Droplets Overview, Choosing a Plan, & Pricing* (Basic, General Purpose, CPU/Memory/Storage-Optimized tiers). [Droplets Docs](https://docs.digitalocean.com/products/droplets/) · [Choosing a Plan](https://docs.digitalocean.com/products/droplets/concepts/choosing-a-plan/) · [Droplet Pricing](https://docs.digitalocean.com/products/droplets/details/pricing/).
3. DigitalOcean Documentation (2026). *Billing & GPU Droplets* (per-second billing, 60-second CPU minimum, 5-minute GPU minimum, and powered-off billing rules). [Billing Docs](https://docs.digitalocean.com/platform/billing/) · [GPU Droplets](https://docs.digitalocean.com/products/gpu-droplets/).
4. DigitalOcean Documentation (2026). *Cloud Firewalls, VPC, & Load Balancers*. [Firewalls](https://docs.digitalocean.com/products/networking/firewalls/) · [VPC](https://docs.digitalocean.com/products/networking/vpc/) · [Load Balancers](https://docs.digitalocean.com/products/networking/load-balancers/).
5. DigitalOcean Documentation (2026). *Spaces Object Storage, Volumes Block Storage, & Managed Databases*. [Spaces](https://docs.digitalocean.com/products/spaces/) · [Volumes](https://docs.digitalocean.com/products/volumes/) · [Managed Databases](https://docs.digitalocean.com/products/databases/).
6. DigitalOcean CLI Reference (2026). *`doctl` Command-Line Interface*. [doctl Reference](https://docs.digitalocean.com/reference/doctl/).
