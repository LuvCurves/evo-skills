# Evolution Contract — `learning` Skill

> *A skill without an evolution contract can execute. It cannot reliably evolve.*

1. **Evidence (What real work feeds this framework?):**
   - Completed Dreaming runs across target EvoSkills adopted by engineering teams.
   - User accept/edit/reject decisions on Dreaming Proposals (which candidate rules got rejected as noise vs. promoted).
   - Measured context-budget deltas before and after compaction passes.
   - Tool-call failure patterns observed while inspecting session transcripts across supported agent harnesses (Claude Code, Antigravity, etc.) and observation digests.
   - **Permission / Isolation Boundary:** Meta-maintenance evidence about the EvoSkills protocol only. Never ingest project-specific proprietary details, credentials, internal hostnames, or customer data into this shared meta-skill.

2. **Harvest (When and how is reusable learning extracted?):**
   - **In-band:** Drop short failure/friction notes into `./observations/` whenever a Dreaming run hits noise, false positives, or parser issues.
   - **Out-of-band:** Run a meta-Dreaming pass on `./learning/` quarterly (or after every 5 target-skill Dreaming cycles).

3. **Verification (What proof is required before a rule is trusted?):**
   - Demonstrated across at least 2 real Dreaming runs (or verified directly against the Agent Skills / harness customization specification) and explicitly approved by the maintainer.

4. **Structure (4-Tier Loading Budget):**
   - **Tier 1 (`SKILL.md` — Core):** `≤ 1,200` words. Guardrails, 3-speed cadence, 4 operating modes, and routing table only.
   - **Tier 2 (`references/` — Task-Relevant):** Editorial filter, steering prompt, and Dreaming subagent protocol.
   - **Tier 3 (`resources/` — Conditional):** Templates loaded only when drafting a proposal or onboarding a new skill.
   - **Tier 4 (`archive/` — Archive):** `PROVENANCE.md` and retired protocol drafts; never auto-loaded.

5. **Ownership:**
   - **Maintainer:** Stan Duffy (and repository maintainers) — approves canonical updates, prunes stale heuristics, verifies model-agnostic portability.

6. **Sharing (Canonical Versioned Source):**
   - **Canonical Location:** `<https://github.com/<your-username>/evo-skills>` (`skills/learning/`; install in team repos at `.claude/skills/learning/`, `~/.claude/skills/learning/`, or via `.agents/skills.json`).
