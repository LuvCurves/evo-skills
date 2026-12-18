# Editorial Filter, Steering Criteria & Context Architecture

Load this reference during **Mode B (Dreaming)** and **Mode C (Compaction)** to steer subagents and judge which candidate learnings earn a place in a canonical skill.

---

## 1. The 4-Part Keep / Reject Filter

Not every observation deserves context. Promote a candidate rule **only** if it passes all four gates:

1. **Reusable:** Applies across future tasks or multiple repositories/sessions — not a one-off typo or ephemeral ticket status.
2. **Non-Obvious:** Cannot be read trivially from the code or general engineering intuition alone (e.g., hidden CI blind spots, unintuitive tool bugs, org-specific governance rules, non-obvious architecture discrepancies).
3. **Verified:** Backed by concrete evidence — code, test output, live API/CI behavior, authoritative docs, or an explicit human decision. Never promote plausible speculation or unverified folklore.
4. **Scoped:** States explicitly *when it applies* and *when it does not*.

| KEEP (Promote) | REJECT (Discard or Keep in Scratchpad Only) |
| --- | --- |
| *"Revalidate generation or authority after every `await` before mutating or publishing shared state."* | *"Fixed typo on line 42."* |
| *"Service CI runs `go test ./pkg/...` only — `cmd/*` and `test/integration` suites require explicit CI job wiring."* | *"Module `auth.py` defines a function called `verify_token`."* |
| *"Never patch an import alias when the function is bound directly inside the module under test; patch the consuming module's reference."* | *"Write clean, well-tested code and handle errors."* (generic advice) |

---

## 2. Tool-Call Forensics

When scanning session transcripts, inspect **tool calls and tool errors** as carefully as conversational turns:
- **Repeated command/tool failures:** Same command failing across turns or sessions (missing package, sandbox block, wrong path, stale venv, bad CLI flag).
- **Repeated user corrections:** User overriding tone, workflow order, naming, cadence, or output format (high-signal candidate for Tier 1 Core or Tier 3 Workflow).
- **Silent drift:** Facts in the skill that contradict newly inspected repos, CI configs, or architecture docs.
- **High-token detours:** Multi-step searches that could become a 1-line link or lookup table in Tier 2 `references/`.

---

## 3. Four-Tier Selective Loading Architecture

Every **EvoSkill** protects its context budget using four strict tiers:

| Tier | Folder / File | Loaded When | Target Budget & Content |
| --- | --- | --- | --- |
| **1. Core** | `SKILL.md` | Always when skill activates | **≤ 1,500–2,000 words.** Role, non-negotiable guardrails, high-level system map, and routing table. |
| **2. Task-Relevant** | `references/*.md` | Loaded when the task touches that subsystem or domain | Subsystem maps, owner rosters, verified inventories, API/test specs, active discrepancies. |
| **3. Conditional** | `workflows/*.md`, `scripts/*`, `resources/*` | Loaded or executed **only** after a decision or trigger sends work down that branch | Heavy step-by-step runbooks (e.g., release checklists, repo CI audits, bug triage, templates) and deterministic helper scripts (**"Code Over AI"** — graduate repeated ad-hoc scripts here so agents invoke them without rewriting or drifting). |
| **4. Archive** | `archive/*.md` | Never auto-loaded; searched on demand for provenance or history | `PROVENANCE.md`, retired draft snapshots, resolved discrepancies. Add an index once an archive exceeds ~300 lines. Agents may inspect `PROVENANCE.md` or `git log` on demand when investigating why a rule exists. |

> **Structure Principle ("Get Out of the Model's Way") & Composable Skills:** The 4-tier budgets and 4-part filter define **purpose and constraints**, not rigid micro-templates. Let frontier Dreaming models propose splitting, merging, or reorganizing Tier 2 `references/*.md` files whenever a domain outgrows one file — and prefer **small, focused, composable skills** over one giant catch-all skill so bugs isolate cleanly and improvements upgrade every workflow that calls them.

---

## 4. Seven-Point Editorial Maintenance Checklist & Provenance Test

Treat every Dreaming pass like tightening a video edit — aim to make the skill **sharper**, not just longer:

1. **Correct disproven guidance** directly in place (never stack "actually ignore the previous paragraph" caveats).
2. **Promote recurring observations** from `observations/` or transcripts into their proper tier (`SKILL.md`, `references/`, or `workflows/`).
3. **Consolidate overlapping rules** into a single canonical statement.
4. **Archive finished history** (resolved discrepancies, superseded release cycles, completed handoffs).
5. **Index long archives** so deep history stays searchable without loading it into context.
6. **Re-verify & freshness-stamp mutable facts** (active branch names, repo counts, CI status, dates, owners) — positively stamp still-accurate rules (`Last Verified: YYYY-MM-DD`) confirmed in recent sessions so compaction separates live facts from unverified ones.
7. **Model-upgrade & hygiene pruning:** When upgrading to a stronger model generation (or during weekly hygiene such as Claude Code `/doctor`), challenge legacy Tier 1 rules (*"Does the newer model still fail without this?"*) to prune obsolete scaffolding, sharpen `description:` triggers, and split oversized multi-domain skills.

> **The Provenance Test:** *If deleting an entry from `archive/PROVENANCE.md` removes the only copy of an operational instruction, promotion is incomplete.* `PROVENANCE.md` records **when, where, and why** a rule was learned; Tier 1–3 files hold **what to do next**.

---

## 5. Model Routing, Objective Separation & Amortized Compute

- **Separate Objectives (Zero Hot-Path Latency):** Keep the **task completion objective** (live execution) decoupled from the **memory quality objective** (out-of-band Dreaming) so live sessions stay fast and focused.
- **Discovery & Dreaming Mode (Frontier Model — Amortized Index Compute):** Use the strongest reasoning model while discovering patterns, resolving conflicts, and running Dreaming editorial passes. Spending extra compute once offline to curate a crisp index (`SKILL.md` + `references/`) amortizes across every downstream agent and engineer who reads it.
- **Execution Mode (Downshift Safely with Explicit Task Boundaries):** Once a domain skill's map, rules, and workflows stabilize, routine execution can route to a faster/lower-cost model to save frontier tokens — **provided you bound what gets downshifted**:
  - *Safe to downshift:* narrow, single-concern tasks — single-repo read-only checks, CLI `--dry-run` validation, focused single-file edits with explicit targets, and raw Mode A+ transcript harvesting into `observations/`.
  - *Keep on frontier models:* multi-document numeric or cross-reference sweeps (smaller models exhibit partial-sweep bias — updating one table/slide while leaving totals, dates, or companion configs out of sync), executive/stakeholder rollup reports, authoring new Tier 3 deterministic counting/governance scripts (smaller models tend to overfit heuristics to match historical denominators), and direct canonical `SKILL.md` / `references/` mutations.
  - *Verification gate (`scripts/audit_<skill>.py`):* Whenever a lower-cost model edits docs, scripts, or templates, run a deterministic verification check or brief frontier review pass before publishing or committing. For mature skills, graduate a lightweight Tier 3 consistency linter (`scripts/audit_<skill>.py`) to enforce invariants in code — Tier 1 word ceilings, cross-file numeric/date reconciliation, banned/stale strings, and system-clock pre-publish gates — rather than relying on prompts alone.
