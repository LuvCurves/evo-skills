# Out-of-Band Dreaming Protocol (Session Closeout & Batch Consolidation)

Load this reference during **Mode A+ (Session-End Self-Forensics)** or **Mode B (Out-of-Band Dreaming Run)**.

---

## Phase 0 — Session-End Self-Forensics (`Mode A+`, Before `/clear`, `/new`, or Context Reset)
Because active coding and test sessions hit the `~75%` context cliff multiple times per day — and automatic compaction summarizes away subtle flags, mock gotchas, and tool fixes — **harvest each closing session before running `/clear` (Claude Code), `/new` (OpenCode), or switching chats**:
1. Locate the current session's JSONL/JSON transcript (or review live session history if the transcript is not yet flushed):
   - *In Claude Code:* `~/.claude/projects/<encoded-project-path>/<session-id>.jsonl` *(if subagents ran during the session, also check `<session-id>/subagents/agent-*.jsonl`)*
   - *In OpenCode:* Query the SQLite transcript database at `<opencode-data-dir>/opencode.db` (tables `session_v2`, `session_message`, `session_part`, using `json_extract(data, '$.name' / '$.state.status' / '$.state.error')` on `type='tool'` rows) — fall back to live history or `/export` / `opencode export [sessionID]` only where the CLI is installed on `PATH`.
   - *In Antigravity:* `<appDataDir>/brain/<current-conversation-id>/.system_generated/logs/transcript.jsonl`
2. Inspect it (or spawn a quick read-only subagent, e.g., `Explore` in Claude Code or `research` in Antigravity) for:
   - **Tool-call failures, non-zero exit codes, and retry loops** (e.g., broken scripts, missing flags, mock/env traps).
   - **Explicit user corrections or preference overrides** (naming, cadence, formatting, testing/architecture rules).
   - **Verified durable facts or workflow fixes** that would save the next session from rediscovery.
3. Write one concise digest (`≤ 40` lines, bulleted with citations and verification proof) to:
   `<target-skill>/observations/YYYY-MM-DD-session-<short-id>.md`
   - **Sanitize before writing:** Redact all secrets, credentials, API keys/tokens, private/internal hostnames or IPs, local user paths, and customer data/PII (replace with placeholders such as `<REDACTED>`, `<internal-host>`, `<private-ip>`, or `<project-slug>`) before saving — `observations/` lives inside the Git repository and feeds PR-promoted rules.
4. Do **not** mutate canonical Tier 1–3 files during closeout. Once saved, the user can safely run `/clear` / `/new` (or start a new chat), and subsequent sessions on the same task can read recent `observations/*.md` notes immediately to short-circuit repeated investigations before the next Mode B Dreaming pass.

---

## Step 1 — Load Target Contract & Snapshot Current Hashes
1. Read `<target-skill>/EVOLUTION_CONTRACT.md` to confirm:
   - Authorized evidence sources & permission/isolation boundary
   - Verification bar
   - Tier 1–4 structure & word-count targets
2. Compute a baseline snapshot of the target skill's canonical files (file list, word counts, and **per-file SHA-256 hashes** — or `git rev-parse HEAD` **plus** a verified-clean `git status --porcelain -- <target-skill> ':!<target-skill>/observations'`; if the canonical files already have uncommitted edits, per-file SHA-256 hashes are required) so you can detect both committed and uncommitted concurrent edits before applying any approved changes.

## Step 2 — Collect Scope-Matched Evidence
Gather only evidence matching the target skill's permission boundary via two complementary paths:
1. **Path 1 — Workspace `observations/` (Default, Sandbox-Safe & Team-Portable):**
   - Read all files under `<target-skill>/observations/*.md`, which aggregate both quick mid-session notes and **Phase 0 Session-End Self-Forensics** digests from closed sessions.
   - Because `observations/` lives inside the repository, Dreaming runs cleanly without needing cross-repo access.
2. **Path 2 — Scoped Project Transcripts (Optional Deep Scan):**
   - *In Claude Code:* Inspect recent JSONL logs strictly under this project's directory: `~/.claude/projects/<encoded-project-path>/*.jsonl` (plus `<session-id>/subagents/agent-*.jsonl` where relevant). Never read transcripts from unrelated `~/.claude/projects/<other-repo>/` directories.
   - *In OpenCode:* Query scoped sessions directly from `<opencode-data-dir>/opencode.db` (`session_v2` filtered by `directory`) or inspect session exports created via `opencode session list` and `opencode export [sessionID]` where the CLI is available.
   - *In Antigravity / other harnesses:* Read only scoped session logs, PR review comments, or CI failure logs declared in `EVOLUTION_CONTRACT.md` — strictly enforcing the isolation boundary.
3. **Authoritative repo/doc diffs (optional):** Recent Git commits, CI workflow updates (`.github/workflows/`, `.gitlab-ci.yml`), or baseline doc changes referenced by the skill to detect stale facts.

## Step 3 — Fan Out Parallel Subagent Analysts
Do **not** cram 10 full transcripts into a single context window. Partition transcripts and observations into manageable batches (e.g., 2–4 sessions per batch) and fan out parallel read-only subagents (e.g., built-in `Explore` / read-only `Agent` subagents in Claude Code, or `research` subagents in Antigravity). For large backlogs (`≥ 10` sessions), prefer **deterministic code orchestration** (e.g., a batch script or workflow loop) so no session is skipped.

Give every analyst subagent this **Steering Brief**:
- Target skill name, current `SKILL.md` + `references/` index, and `EVOLUTION_CONTRACT.md` verification bar.
- Instruct it to apply the **4-Part EF Filter** (`Reusable`, `Non-obvious`, `Verified`, `Scoped`) and **Tool-Call Forensics** to extract:
  1. **Missing durable facts or procedures** that forced unnecessary exploration.
  2. **Repeated user corrections** (explicit preference, governance, naming, or workflow overrides).
  3. **Tool-call failure signatures & workarounds** (env bugs, mock/harness traps, CLI/API quirks).
  4. **Repeated ad-hoc scripts ("Code Over AI"):** Helper Python/Bash scripts rewritten across sessions that should graduate into deterministic Tier 3 `<target-skill>/scripts/`.
  5. **Cross-session / cross-agent systemic patterns** that no single session could spot in isolation (e.g., repeated retry delays, shared upstream failures, recurring multi-agent friction).
  6. **Stale/contradicted claims AND positive re-verifications:** Flag existing rules that are outdated or contradicted, **and** note existing mutable facts explicitly re-confirmed as still accurate during recent work (for freshness stamping).
  7. For EVERY finding, return: exact **session ID / file & line citation**, **verified evidence**, **recommended target tier/file** (including proposing a new Tier 2 split or Tier 3 `scripts/` module), and **confidence**.

## Step 4 — Orchestrator Synthesis, Skeptic Check & Context-Budget Check
Combine all analyst outputs in the coordinator:
1. **Cluster & count prevalence:** Merge duplicate findings across sessions (including cross-agent systemic patterns) and compute prevalence (e.g., *"Observed in 3 of 5 sessions"* or *"1 explicit user rule override"*).
2. **Filter ruthlessly & skeptic-check Tier 1:** Drop anything failing the 4-part filter, anything unverified, or anything already covered accurately in the skill. For every **Tier 1 (`SKILL.md`)** candidate, run an **adversarial / skeptic check** against live code and existing rules — one stale rule up top misleads every session (*"Mt. Moon ledge"*).
3. **Check staleness, contradictions & positive verification backfill:** Flag existing rules that should be **updated** or **archived** rather than appended to, and stamp still-accurate mutable facts with refreshed `Last Verified: YYYY-MM-DD` citations so `Mode C` can distinguish freshly confirmed rules from unverified ones.
4. **Enforce Tier 1 budget & Tier 2/3 organization:** Measure the projected word count of `SKILL.md`. If adding a rule pushes Tier 1 over budget, include a **tier demotion** (move older/narrower details into `references/`, `workflows/`, or deterministic `scripts/`) in the same proposal; propose splitting overgrown Tier 2 `references/` files when a subsystem warrants its own file.
5. **Pass the Provenance Test:** Ensure every proposed rule puts full operational guidance in Tier 1–3 and only a concise 1-line origin entry (date, rule summary, source session/author/harness) in `archive/PROVENANCE.md`.

## Step 5 — Emit Dreaming Proposal & Wait for Human Gate
Present the proposal to the user using [../resources/DREAMING_PROPOSAL_TEMPLATE.md](../resources/DREAMING_PROPOSAL_TEMPLATE.md):
- Number each proposed change (`P1`, `P2`, ...) so the user can easily reply e.g. *"Approve P1–P3, edit P4, reject P5"*.
- Include prevalence counts, cited session/file evidence, exact diffs, and projected Tier 1–4 word-count delta.
- **Stop and wait for explicit user approval.**

## Step 6 — Apply Approved Changes Safely
Once approved:
1. **Concurrency check:** Re-compute per-file SHA-256 hashes for the target skill's canonical files (or verify both `git rev-parse HEAD` is unchanged and `git status --porcelain -- <target-skill> ':!<target-skill>/observations'` is still clean, matching Step 1). If any canonical file changed in the meantime, re-read and rebase before editing.
2. Apply only the approved edits to Tier 1–3 files (`SKILL.md`, `references/`, `workflows/`, `scripts/`).
3. Append one concise ledger entry per promoted/retired rule to `<target-skill>/archive/PROVENANCE.md` (date, rule summary, source sessions/commits).
4. **Commit before clearing (mandatory):** `observations/` notes are typically **untracked** working artifacts — running `rm` or `git rm` on them before committing destroys the raw evidence permanently (`git log` and `git fsck` cannot recover untracked files). **Sequence:** (a) confirm promoted content is present in canonical Tier 1–3 files, (b) commit the promoted notes first (`git add <target-skill>/observations/ && git commit`), (c) only then clear them. If clearing in the same pass without a commit, copy processed notes to `archive/` instead of deleting. Never delete an untracked observation note whose content is not preserved elsewhere.
5. Report final word counts per tier and confirm clean Git diff (commit only if requested).
