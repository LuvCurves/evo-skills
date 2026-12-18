---
name: learning
description: >-
  Out-of-band Dreaming and Evolution Framework maintenance engine for EvoSkills.
  Use when the user asks to run a session-end closeout / self-forensics harvest
  before resetting context, harvest learnings, run a daily/nightly Dreaming pass
  over past sessions or observations, compact a growing EvoSkill, audit stale
  rules, or onboard a new EvoSkill with an Evolution Contract.
---

# Learning Skill (EvoSkills Dreaming Engine)

This meta-skill maintains **EvoSkills** — skills that unite an **Evolution Framework (4-tier selective loading + 6-part Evolution Contract)** with **out-of-band Dreaming (batch analysis of session transcripts, tool-call failures, and scratchpad observations)**.

It is model-agnostic and operates on any target EvoSkill directory containing an `EVOLUTION_CONTRACT.md`.

---

## Core Guardrails (Always Enforced)

1. **Canonical Skill Files Are Read-Only During Live Tasks:** During normal work, never silently rewrite a target skill's `SKILL.md`, `references/`, `workflows/`, or `scripts/`. Capture raw notes or session-end digests in `<target-skill>/observations/YYYY-MM-DD-<slug>.md` instead — and check recent `observations/` notes when continuing a task or debugging a repeat failure to short-circuit redundant investigation.
2. **Human-Gated Promotion:** A Dreaming run NEVER mutates canonical skill files without first presenting a structured **Dreaming Proposal** (diffs, prevalence stats, cited sessions/files, and token-budget delta) and receiving explicit user approval.
3. **Optimistic Concurrency & Version Control:** Before applying an approved proposal, verify the target skill's current per-file SHA-256 hashes (or unchanged `HEAD` + clean `git status` for its canonical files, excluding `observations/`) match the Step 1 snapshot. If modified concurrently, re-read and rebase the edit before applying.
4. **Permission-Matched Scoping & Redaction:** Only ingest transcripts, logs, and observations matching the target skill's permission scope in `EVOLUTION_CONTRACT.md`, and never cross-contaminate restricted/customer contexts into shared org skills. Always redact secrets, tokens, internal hostnames/IPs, local user paths, and customer data/PII before writing to `observations/` or canonical skill files.
5. **The Editorial Rule:** *Volume is not the metric — avoiding rediscovery is.* Every Dreaming pass must keep Tier 1 (`SKILL.md`) lean and check whether old rules should be corrected, merged, demoted, or archived.

---

## Three-Speed Cadence (Never Trap Learnings in Closed Chats)

| Speed | Trigger | Mode | What Happens |
| --- | --- | --- | --- |
| **1. Session Handoff** | Before running `/clear` (Claude Code), `/new` (OpenCode), or resetting context (`~75%`) | Mode A / A+ | Run fast self-forensics on the current session's transcript and write a concise, sanitized digest into `<target-skill>/observations/`. |
| **2. Daily / Nightly Dreaming** | End of day, overnight automation, or on-demand | Mode B | Cluster today's `observations/` digests (+ any scope-matched transcripts), check prevalence, and emit a 60-second morning **Dreaming Proposal**. |
| **3. Weekly / Sprint Compaction** | End of week or sprint/increment | Mode C | Merge overlapping rules across PRs, enforce Tier 1 word caps, archive resolved workarounds, and re-verify mutable facts. |

---

## Operating Modes (Pick One Based on User Intent)

### Mode A — Observation Capture & Session-End Self-Forensics
- **Quick Mid-Session Note & Short-Circuit Read:** When a surprising failure, user correction, or verified repo fact occurs during live work, append ≤ 10 lines to `<target-skill>/observations/YYYY-MM-DD-<topic>.md` (**Observed event**, **Evidence/proof**, **Candidate rule**, **Source session/file**) and return immediately to the main task. When resuming related work or hitting a repeat error, scan recent `observations/*.md` first to inherit same-day diagnoses without repeating exploration.
- **Session-End Closeout (`Mode A+` — Before `/clear`, `/new`, or Context Reset):** When the context window approaches `~75%` and the user is about to reset or start a fresh session, scan the current session's transcript (Claude Code `~/.claude/projects/<encoded-project-path>/<session-id>.jsonl`, OpenCode live history or `opencode export`, Antigravity `<appDataDir>/brain/<conversation-id>/.system_generated/logs/transcript.jsonl` — see [./references/dreaming-protocol.md](./references/dreaming-protocol.md)) for tool-call failures/retries, user corrections, and verified durable fixes. Write one structured digest to `<target-skill>/observations/YYYY-MM-DD-session-<short-id>.md` so learnings transfer cleanly to the next session and the next Dreaming run.
- **Mandatory Redaction (Before Writing to `observations/`):** Never copy raw secrets, credentials, API tokens, private/internal hostnames or IPs, local user paths, or customer data/PII from tool output or session transcripts into `observations/` (which lives inside the repository and feeds Git PRs); replace sensitive values with placeholders (e.g., `<REDACTED>`, `<internal-host>`, `<private-ip>`, `<project-slug>`).

### Mode B — Out-of-Band Dreaming Run *(Daily / Nightly / On-Demand Consolidation)*
Use when the user (or a scheduled automation) asks to "dream", "learn from recent sessions", or update a target skill from accumulated evidence:
1. Read `<target-skill>/EVOLUTION_CONTRACT.md` and `<target-skill>/SKILL.md` to load scope, verification bar, and context budget.
2. Load [./references/dreaming-protocol.md](./references/dreaming-protocol.md) and [./references/editorial-filter-and-steering.md](./references/editorial-filter-and-steering.md).
3. Collect scope-matched evidence: all workspace `<target-skill>/observations/*.md` digests (default) plus any authorized project transcripts or recent repo diffs.
4. Fan out parallel read-only subagents (or deterministic workflow/script loops for `≥ 10` sessions) steered by the **4-Part EF Filter** to extract candidate learnings, tool-call failure signatures, repeated ad-hoc scripts to graduate into `scripts/`, cross-session systemic patterns, staleness alerts, and positive re-verifications.
5. Synthesize across batches, compute **prevalence stats**, run a **skeptic check** on any Tier 1 candidate (preventing stale "Mt. Moon ledges"), refresh `Verified` dates on re-confirmed facts, propose Tier 2 splits if needed, and present [./resources/DREAMING_PROPOSAL_TEMPLATE.md](./resources/DREAMING_PROPOSAL_TEMPLATE.md).
6. **Wait for explicit user approval** (accept / edit / reject per item). Only after approval: re-check concurrency, apply changes, append concise origins to `<target-skill>/archive/PROVENANCE.md`, commit (or copy to `archive/`) and only then clear promoted `observations/` notes (never delete untracked notes first), and verify Tier 1 word/token count.

### Mode C — Context Compaction, Model-Upgrade Pruning & Staleness Audit
Use when a skill's `SKILL.md` feels bloated, contradicts code/docs, or after a model upgrade:
1. Measure word/line counts across `SKILL.md`, `references/`, `workflows/`, `scripts/`, and `archive/`.
2. Load [./references/editorial-filter-and-steering.md](./references/editorial-filter-and-steering.md) and run the **7-Point Editorial Maintenance Pass** (including **Model-Upgrade Pruning** — challenging legacy Tier 1 rules newer models no longer need — and **Composable Split Check**) + **Provenance Test**.
3. Propose moving task-specific procedures out of `SKILL.md` into `references/`, `workflows/`, or deterministic `scripts/`, merging overlapping rules, splitting oversized skills, and archiving completed phases.

### Mode D — Onboard a New EvoSkill
Use when creating a new EvoSkill or retrofitting an existing static skill:
1. Create the 4-tier folder structure (e.g., `.claude/skills/<skill-name>/` or `skills/<skill-name>/` with `SKILL.md`, `EVOLUTION_CONTRACT.md`, `references/`, `workflows/`, `scripts/`, `archive/PROVENANCE.md`, `observations/`).
2. Populate `EVOLUTION_CONTRACT.md` from [./resources/EVOLUTION_CONTRACT_TEMPLATE.md](./resources/EVOLUTION_CONTRACT_TEMPLATE.md).

---

## Routing Map (Progressive Disclosure)

| Need | File to Load | Tier |
| --- | --- | --- |
| Keep/Reject criteria, 4-tier budget, Provenance Test, tool-call forensics | [./references/editorial-filter-and-steering.md](./references/editorial-filter-and-steering.md) | Tier 2 (Task-Relevant) |
| Step-by-step subagent fan-out, transcript parsing & proposal assembly | [./references/dreaming-protocol.md](./references/dreaming-protocol.md) | Tier 2 (Task-Relevant) |
| Starter template for any new skill's Evolution Contract | [./resources/EVOLUTION_CONTRACT_TEMPLATE.md](./resources/EVOLUTION_CONTRACT_TEMPLATE.md) | Tier 3 (Conditional) |
| Output format for human-reviewed Dreaming Proposals | [./resources/DREAMING_PROPOSAL_TEMPLATE.md](./resources/DREAMING_PROPOSAL_TEMPLATE.md) | Tier 3 (Conditional) |
| Historical origins of this skill's own rules | [./archive/PROVENANCE.md](./archive/PROVENANCE.md) | Tier 4 (Archive) |
