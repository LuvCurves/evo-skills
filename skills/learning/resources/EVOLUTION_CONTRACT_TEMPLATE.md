# Evolution Contract — `<skill-name>`

> *A skill without an evolution contract can execute. It cannot reliably evolve.*

1. **Evidence (What real work feeds this framework?):**
   - *(List exact inputs: e.g., session transcripts in this workspace, PR/MR reviews, CI failures, architecture doc audits, user corrections.)*
   - **Permission / Isolation Boundary:** *(State what contexts may and may NOT be mixed into this skill.)*

2. **Harvest (Three-Speed Cadence — When and how is reusable learning extracted?):**
   - **Session Handoff (`Mode A / A+`):** During live work, drop brief notes in `./observations/`; before running `/clear` or resetting a full context window (`~75%`), run Session-End Self-Forensics into `./observations/YYYY-MM-DD-session-<id>.md`.
   - **Daily / Nightly Dreaming (`Mode B`):** Run the `learning` skill nightly (scheduled automation) or end-of-day/on-demand to consolidate today's `observations/` digests (+ any scope-matched transcripts) into a human-reviewed **Dreaming Proposal**.
   - **Weekly / Sprint Compaction (`Mode C`):** Merge overlapping team rules, enforce Tier 1 word caps, archive resolved workarounds, and re-verify mutable facts.

3. **Verification (What proof is required before a rule is trusted?):**
   - *(e.g., Verified by live repo code, passing test/CI output, authoritative specs/docs, or explicit owner approval.)*

4. **Structure (4-Tier Context Loading Budget):**
   - **Tier 1 (`SKILL.md` — Core):** `≤ 1,500` words. Non-negotiable rules, high-level map, and routing table.
   - **Tier 2 (`references/` — Task-Relevant):** Domain maps, owners, inventories, specs loaded on demand.
   - **Tier 3 (`workflows/`, `scripts/` & `resources/` — Conditional):** Multi-step procedures, deterministic helper scripts, and templates loaded/executed only when triggered.
   - **Tier 4 (`archive/` — Archive):** `PROVENANCE.md` and retired history; never loaded at startup.

5. **Ownership:**
   - **Maintainer:** `<Full Name>` (approves Dreaming Proposals, resolves contradictions, runs periodic compaction).

6. **Sharing (Canonical Versioned Source):**
   - **Canonical Location:** `<Git repo URL or workspace path>`
   - **Distribution / Registration:** Committed in Git at `.claude/skills/<skill-name>/` (or registered via `.agents/skills.json` / `~/.claude/skills/` for Agent Skills-compatible tools).
