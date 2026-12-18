# Evolution Contract — `test-author-template` *(Rename to `<your-team>-test-author`)*

> *A skill without an evolution contract can execute. It cannot reliably evolve.*

1. **Evidence (What real work feeds this framework?):**
   - Test-authoring and test-debugging sessions in this team's workspace (scoped session transcripts, tool-call failures, flaky-test diagnoses, and user corrections).
   - Pull Request / Merge Request review feedback on test code, fixtures, mocks, and coverage.
   - CI pipeline test logs, workflow/job configuration changes (`.github/workflows/`, `.gitlab-ci.yml`), and discovered CI blind spots.
   - Confirmed product-bug vs. test-bug triage outcomes and environment/harness updates.
   - **Permission / Isolation Boundary:** `<Team / Product Name>` repositories and internal test environments only. Never ingest unrelated team repositories, secrets/credentials, production customer PII, or external restricted data.

2. **Harvest (Three-Speed Cadence — When and how is reusable learning extracted?):**
   - **Session Handoff (`Mode A / A+`):** During live work, drop brief notes (`≤ 10` lines) into `./observations/`; before running `/clear` or closing a full context window (`~75%`), run `/learning` Mode A+ self-forensics into `./observations/YYYY-MM-DD-session-<id>.md`.
   - **Daily / Nightly Dreaming (`Mode B`):** Run the sibling `learning` skill daily (scheduled or on demand) to consolidate `./observations/` digests into a numbered, human-reviewed **Dreaming Proposal**.
   - **Weekly / Sprint Compaction (`Mode C`):** At the end of each sprint or release cycle, run `learning` Mode C to merge overlapping rules, retire resolved harness workarounds, re-verify CI job names/commands, and enforce the Tier 1 word cap.

3. **Verification (What proof is required before a rule is trusted?):**
   - Verified directly against live repository code, reproducible local/CI test execution output, authoritative CI config/docs, or explicit maintainer/tech-lead approval. Never promote unverified speculation or generic testing advice.

4. **Structure (4-Tier Context Loading Budget):**
   - **Tier 1 (`SKILL.md` — Core):** `≤ 1,500` words. Non-negotiable guardrails, baseline summary table, and progressive disclosure routing map only.
   - **Tier 2 (`references/` — Task-Relevant):** Repo/CI command map, known CI blind spots, optional traceability tags, and verified failure-signature / mock libraries.
   - **Tier 3 (`workflows/` & `scripts/` — Conditional):** Step-by-step test authoring runbook, product-bug triage workflow, and deterministic helper scripts executed only when triggered.
   - **Tier 4 (`archive/` — Archive):** `PROVENANCE.md` and retired/resolved history; never auto-loaded at startup.

5. **Ownership:**
   - **Maintainer:** `<Full Name or Rotating Team Reviewer>` — approves Dreaming Proposals via Git PR, resolves contradictions, and runs sprint compaction.

6. **Sharing (Canonical Versioned Source):**
   - **Canonical Location:** `<https://github.com/<org>/<repo>/.claude/skills/<your-team>-test-author/>` *(starter template: `evo-skills`)*
   - **Distribution / Registration:** Committed in Git under `.claude/skills/<your-team>-test-author/` (or registered via `.agents/skills.json` for other Agent Skills-compatible tools).
