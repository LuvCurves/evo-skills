# EvoSkills Architecture & Design Overview

> *Treat your context window like RAM, not a hard drive — keep startup lean, hand off deliberately past `~75%`, and evolve verified team memory out-of-band.*
>
> **Video Walkthrough:** [Build AI Coding Skills That Learn While You Sleep (YouTube, 9 min)](https://youtu.be/a0NyAX8xT9M)

---

## 1. The Three Context Walls

Smarter models alone do not compound engineering knowledge across chats:

1. **Giant Startup Files (Context Bloat):** Monolithic `CLAUDE.md` / `AGENTS.md` / `GEMINI.md` files start clean and balloon to tens of thousands of tokens loaded before the agent reads a single line of code.
2. **Static Skills (Frozen in Time):** Progressive-disclosure skills fix startup bloat for runbooks, but without a maintenance loop they drift as builds, APIs, mocks, and CI jobs change.
3. **Full Windows & Auto-Compaction (The 75% Cliff):** Past `~75%` context utilization, recall degrades and automatic compaction quietly summarizes away subtle CLI flags, edge cases, and tool-retry fixes — trapping lessons inside closed chats.

---

## 2. What Is an EvoSkill?

`Standard Skill + Evolution Framework + Dreaming Loop = EvoSkill`

Every EvoSkill combines four operational assets in plain Markdown + Git:

| Asset | Purpose | Example |
| --- | --- | --- |
| **1. Map** | Where repos, builds, tests, and boundaries live | Active branches, CI entrypoints, test runners, owners |
| **2. Memory** | Verified, non-obvious lessons harvested from real work | Hidden CI path exclusions, mock patch-target pitfalls, OS/env traps |
| **3. Decision Rules** | Judgment at recurring forks — not just checklists | *"Confirm test bug vs. product bug before changing assertions"* |
| **4. Maintenance Loop** | Out-of-band verification, compaction, pruning, and versioning | Periodic Dreaming audits retire resolved workarounds and enforce budgets |

---

## 3. The Dual-Loop Engine & 3-Speed Cadence

EvoSkills separates **fast, read-only live work** from **human-gated memory consolidation** — decoupling the **task completion objective** (solve the ticket fast with zero hot-path latency) from the **memory quality objective** (verify, organize, deduplicate, and prune):

```text
LOOP 1: LIVE EXECUTION (In-Band — Fast & Read-Only Canon)
  Task -> Load tiny Tier 1 (+ Tier 2/3 & recent observations/ if continuing) -> Execute & Verify -> Closeout (~75% ctx) -> observations/

LOOP 2: OUT-OF-BAND DREAMING (Scheduled or On-Demand — Human-Gated)
  Collect observations/ + scoped logs -> Parallel Read-Only Analysts -> Synthesize, Verify & Budget Check -> Proposal -> Human Gate -> Git PR
```

| Speed | Trigger | Mode | What Happens |
| --- | --- | --- | --- |
| **1. Session Handoff & Same-Day Short-Circuit** | Before `/clear`, `/new`, or closing a chat near `~75%` context | `Mode A / A+` | Run fast self-forensics on the closing session's transcript and save a sanitized digest (`≤ 40` lines) into `observations/`. Follow-up sessions on the same task can scan recent `observations/*.md` immediately to short-circuit redundant investigations. |
| **2. Daily / Nightly Dreaming** | End of day, scheduled job, or on demand | `Mode B` | Cluster `observations/` digests (+ scope-matched transcripts) using deterministic code/workflow fan-out for `≥ 10` sessions, catch **cross-session / cross-agent systemic patterns**, graduate repeated ad-hoc scripts into Tier 3 `scripts/` (**"Code Over AI"**), run a **skeptic check** on Tier 1 candidates, refresh `Last Verified` dates (**positive verification backfill**), and emit a numbered **Dreaming Proposal**. |
| **3. Weekly / Sprint & Model-Upgrade Compaction** | End of week, sprint, or model upgrade | `Mode C` | Consolidate overlapping rules, demote narrow details from Tier 1 to Tiers 2–3, split oversized skills into composable focused skills, prune rules newer models no longer need (**Model-Upgrade Pruning**), archive resolved workarounds, and re-verify mutable facts. |

---

## 4. Four-Tier Selective Loading

| Tier | Location | Loaded When | Target Budget & Content |
| --- | --- | --- | --- |
| **Tier 1 — Core** | `SKILL.md` | Always on activation | **≤ 1,500 words.** Non-negotiable guardrails, baseline map, routing table. |
| **Tier 2 — Task-Relevant** | `references/*.md` | When the task touches that domain | Repo/CI maps, risk patterns, failure signatures, mock boundaries. |
| **Tier 3 — Conditional** | `workflows/*.md`, `scripts/*`, `resources/*` | Only after a branch/trigger activates | Step-by-step runbooks, templates, and deterministic helper scripts (**"Code Over AI"**). |
| **Tier 4 — Archive** | `archive/PROVENANCE.md` | Never auto-loaded (search on demand) | Concise 1-line origin ledger and retired history. |

> **The Provenance Test:** *If deleting an entry from `archive/PROVENANCE.md` removes the only copy of an operational instruction, promotion is incomplete.* `PROVENANCE.md` records **when, where, and why** (with session/author/harness attribution, searchable on demand); Tiers 1–3 hold **what to do next**.

> **Structure Principles ("Get Out of the Model's Way" & Composable Skills):** The 4-tier budgets and 4-part filter define **purpose and constraints**, not rigid micro-templates. Frontier Dreaming models can propose splitting or reorganizing Tier 2 `references/*.md` files whenever a subsystem outgrows one file, and teams should prefer **small, focused, composable skills** over one giant catch-all skill.

---

## 5. Quality Filter & Tool-Call Forensics

*Volume is not the metric — avoiding rediscovery is.* Promote a candidate rule **only** if it passes all four gates:

1. **Reusable:** Applies across future PRs, modules, or sessions — not a one-off typo.
2. **Non-Obvious:** Not trivially visible from reading code or generic engineering advice.
3. **Verified:** Backed by code, test/CI output, authoritative docs, or an explicit owner decision.
4. **Scoped:** States explicitly *when it applies* and *when it does not*.

**Tool-Call Forensics:** Inspect tool calls, exit codes, and retry loops — not just conversational summaries — to catch build/environment traps, CLI flag gotchas, repeated user overrides, and expensive lookup detours.

---

## 6. Six-Part Evolution Contract

> *A skill without an Evolution Contract can execute. It cannot reliably evolve.*

Every shared EvoSkill includes an `EVOLUTION_CONTRACT.md` answering six questions:

1. **Evidence** — Exact real-work inputs plus an explicit **Permission / Isolation Boundary**.
2. **Harvest** — 3-speed cadence (`Mode A/A+`, `Mode B`, `Mode C`).
3. **Verification** — Proof required before a candidate rule is promoted.
4. **Structure** — Explicit 4-tier context-loading budget.
5. **Ownership** — Named maintainer(s) approving proposals and pruning stale rules.
6. **Sharing** — Canonical Git location and harness registration path.

---

## 7. Production Guardrails & Model Routing

- **Git Versioning & Rollback:** Every approved Dreaming update lands via PR/commit with full diff, blame, and instant rollback.
- **Optimistic Concurrency:** Snapshot per-file SHA-256 hashes (or `git rev-parse HEAD` + clean `git status --porcelain -- <target-skill> ':!<target-skill>/observations'`) before drafting a proposal and re-verify before applying edits.
- **Defense-in-Depth Redaction:** Prompt guardrails + optional hooks/plugins (`hooks/claude-code/`, `hooks/opencode/`, and `hooks/antigravity/`) + PR review keep secrets, internal hostnames, private IPs, local paths, and PII out of `observations/` and Git.
- **Amortized Index Compute & Model Routing (Discovery → Execution):** Think of Dreaming like a search engine building an index — spending extra **frontier reasoning tokens** once offline during Discovery and Dreaming (`Mode B/C`) to build a crisp, verified index (`SKILL.md` + `references/`) amortizes across every downstream agent and engineer who reads it. Once maps, rules, and workflows stabilize, routine execution can safely downshift to a faster/lower-cost model with escalation on novelty or failures.

---

## 8. Industry Validation & Credits

*Better memory isn't saving more — it's reviewing what you saved.* Because $\text{Agent} = \text{Model} + \text{Harness}$, combining Markdown skills with harness-level hooks (`PreToolUse` / `tool.execute.before`) and an offline Dreaming loop compounds reliability on the exact same model:

- **Curation over accumulation (Anthropic Pokémon Red benchmark):** An agent writing **413 memory files** earned **1 badge**; a curating agent keeping **10 files** earned **4 badges** — while a single stale note up top (*"Mt. Moon ledge"*) misleads every future session until Dreaming corrects it.
- **Curated wiki + search (Anthropic 350k-doc benchmark):** Dreaming-built wikis climbed from **13% → 48%** (2 → 128 sessions); paired with search, accuracy reached **61%** vs. **53%** for search alone.
- **Model-upgrade pruning (Anthropic Claude Code engineering):** Upgrading to newer models allowed Anthropic to delete **>80% of Claude Code's system prompt** while passing 100% of coding tests — motivating `Mode C`'s **Model-Upgrade Pruning** pass.
- **Enterprise deployments (Code w/ Claude 2026, [*Memory and dreaming for self-learning agents*](https://youtu.be/RtywqDFBYnQ)):**
  - **Rakuten:** Reported an **~90% reduction** in first-pass mistakes across internal knowledge agents after deploying persistent filesystem memory (alongside better token efficiency and lower latency).
  - **Harvey:** Observed a **6× increase** in task completion rate on a realistic legal benchmark after enabling out-of-band Dreaming over recent sessions.

### Credits
- **Out-of-Band Dreaming** — inspired by **Lamis Mukta** (Anthropic Applied AI), [*Learning While You Sleep: Beyond Memory to Dreaming*](https://youtu.be/tTcxVv8HHNw) (AI Native DevCon London 2026), and **Mahesh** (Anthropic Platform Team), [*Memory and dreaming for self-learning agents*](https://youtu.be/RtywqDFBYnQ) (Code w/ Claude 2026); plus practical harness & Claude Code engineering insights from [*What Anthropic's Engineers Do That You Don't*](https://youtu.be/Gzwe5lgFwMw) (Duncan Rogoff), [*Claude Dreams to fix its own memory*](https://youtu.be/rsXUdQXCFK0) (Lorenze Jay), and [*Harness Engineering Is a Buzzword*](https://youtu.be/qGDtyR4ZSKE) (Tarz N.).
- **Evolution Frameworks & EvoSkills** — **Stan Duffy**.
