# EvoSkills — *Skills That Learn While You Sleep*

An open, plain-Markdown + Git starter kit for **EvoSkills** — uniting **4-tier Evolution Frameworks** with **out-of-band Dreaming** so coding agents (**Claude Code**, **Codex**, **Augment Code**, **OpenCode**, **Antigravity**, and other [Agent Skills](https://agentskills.io)-compatible tools) compound verified team memory across sessions instead of starting from scratch in every chat.

> **New to EvoSkills?** Watch the [9-minute architecture & hands-on walkthrough on YouTube](https://youtu.be/a0NyAX8xT9M), read [`docs/OVERVIEW.md`](./docs/OVERVIEW.md), or browse the 15-slide presentation deck in [`docs/EvoSkills_Overview.pptx`](./docs/EvoSkills_Overview.pptx).

---

## Why EvoSkills?

1. **Giant startup files bloat context:** Monolithic `CLAUDE.md` / `AGENTS.md` / `GEMINI.md` files grow to tens of thousands of tokens before the agent writes a single line of code.
2. **Static skills drift:** Build flags, CI jobs, mock boundaries, and architecture conventions change — manually edited skills go stale, forcing every engineer to re-teach the same gotchas one chat at a time.
3. **Auto-compaction loses subtle fixes:** Once a chat passes `~75%` context utilization, automatic summarization quietly drops tricky CLI flags, harness traps, and user corrections — trapping lessons inside closed conversations.

**EvoSkills** solves all three with a **dual-loop design**:
- **Loop 1 (Live Execution — Fast & Read-Only):** Canonical skill files stay read-only while you code or test, keeping the **task completion objective** decoupled from memory maintenance (zero hot-path latency). A tiny Tier 1 `SKILL.md` loads at activation, while deep references and conditional runbooks load only on demand. Before resetting context (`~75%`), a 30-second self-forensics closeout (`Mode A+`) writes a sanitized digest into `observations/` — which follow-up sessions can also read immediately to short-circuit repeated investigations.
- **Loop 2 (Out-of-Band Dreaming — Human-Gated):** On demand or on a daily schedule (ideally in a CI runner, VM, or hosted container so closing your laptop doesn't interrupt nightly runs), `Mode B` fans out read-only analysts (or deterministic code loops for `≥ 10` sessions), catches **cross-session / cross-agent systemic patterns**, graduates repeated ad-hoc scripts into deterministic Tier 3 `scripts/` (**"Code Over AI"**), runs a **skeptic check** on Tier 1 candidates, refreshes `Last Verified` dates (**positive verification backfill**), and emits a numbered **Dreaming Proposal** (`P1`, `P2`, …) for 60-second human review and Git PR promotion.

---

## Repository Structure

```text
evo-skills/
├── LICENSE                                          # MIT License
├── README.md
├── docs/
│   ├── EvoSkills_Overview.pptx                      # 15-slide presentation deck (Context Engineering & 3-speed cadence)
│   └── OVERVIEW.md                                  # Architecture, 4-tier loading, 3-speed cadence & guardrails
├── agents/
│   ├── dreamer.md                                   # Claude Code Mode B/C agent pinned to a frontier reasoning model
│   └── opencode/
│       └── dreamer.md                               # OpenCode Mode B/C agent (`mode: all`, configurable provider/model)
├── hooks/
│   ├── claude-code/
│   │   ├── redact-observations.py                   # Optional Claude Code PreToolUse redaction hook
│   │   └── test_redact_observations.py              # Zero-dependency unittest suite
│   ├── opencode/
│   │   ├── redact-observations.js                   # Optional OpenCode `tool.execute.before` redaction plugin
│   │   └── test_redact_observations.mjs             # Zero-dependency `node --test` suite
│   └── antigravity/
│       ├── hooks.json                               # Copy-ready `.agents/hooks.json` registration
│       ├── redact-observations.py                   # Optional Antigravity PreToolUse redaction hook
│       └── test_redact_observations.py              # Zero-dependency unittest suite
└── skills/
    ├── learning/                                    # Reusable EvoSkills Dreaming & Maintenance meta-skill
    │   ├── SKILL.md                                 # Guardrails, 3-speed cadence, 4 modes (A/B/C/D), routing
    │   ├── EVOLUTION_CONTRACT.md                    # 6-part contract for the learning skill itself
    │   ├── references/
    │   │   ├── dreaming-protocol.md                 # Session closeout (A+) & batch Dreaming (B)
    │   │   └── editorial-filter-and-steering.md     # 4-part Keep/Reject filter, tool forensics & 4-tier budget
    │   ├── resources/
    │   │   ├── DREAMING_PROPOSAL_TEMPLATE.md        # Human-in-the-loop proposal diff format
    │   │   └── EVOLUTION_CONTRACT_TEMPLATE.md       # Copy-ready 6-part Evolution Contract
    │   ├── observations/.gitkeep                    # Writable scratchpad for meta-Dreaming notes
    │   └── archive/PROVENANCE.md                    # Origin ledger (never auto-loaded)
    └── test-author-template/                        # Starter 4-tier EvoSkill template for authoring tests
        ├── SKILL.md                                 # Tier 1: Core guardrails, baseline, routing (≤ 1,500 words)
        ├── EVOLUTION_CONTRACT.md                    # 6-part team contract (fill in placeholders)
        ├── references/                              # Tier 2: Loaded on demand for matching tasks
        │   ├── test-and-ci-map.md                   # Repos, local commands, CI blind spots, traceability
        │   └── failure-signatures-and-mocks.md      # Verified failure signatures & mock discipline
        ├── workflows/                               # Tier 3: Loaded only when triggered
        │   ├── test-authoring-workflow.md           # Step-by-step test design, proof & CI audit
        │   └── product-bug-triage.md                # Staged bug-triage flow (loaded only on defects)
        ├── scripts/.gitkeep                         # Tier 3: Deterministic helper scripts ("Code Over AI")
        ├── observations/.gitkeep                    # Writable scratchpad for session handoffs
        └── archive/PROVENANCE.md                    # Tier 4: Origin ledger (never auto-loaded)
```

---

## 5-Minute Quick-Start (Claude Code)

Claude Code natively discovers project skills in `.claude/skills/<skill-name>/SKILL.md` (shared via Git) and personal skills in `~/.claude/skills/<skill-name>/SKILL.md`. Only YAML frontmatter loads initially, and every skill folder becomes a `/<skill-name>` slash command.

### 1. Copy the Starter Skills, Dreamer Agent, and Redaction Hook Into Your Repo

From a clone of this repository, copy the skills, `dreamer` agent, and optional redaction hook into your project's `.claude/` directory (renaming `test-author-template` for your team):

```bash
TARGET_REPO="/path/to/your-repo"
TEAM_SKILL="myteam-test-author"  # replace `myteam` with your team name

mkdir -p "$TARGET_REPO/.claude/skills" "$TARGET_REPO/.claude/agents" "$TARGET_REPO/.claude/hooks"
cp -R skills/learning "$TARGET_REPO/.claude/skills/learning"
cp -R skills/test-author-template "$TARGET_REPO/.claude/skills/$TEAM_SKILL"
cp agents/dreamer.md "$TARGET_REPO/.claude/agents/dreamer.md"
cp hooks/claude-code/redact-observations.py "$TARGET_REPO/.claude/hooks/redact-observations.py"
chmod +x "$TARGET_REPO/.claude/hooks/redact-observations.py"
```

*(Optional: also copy `skills/learning` to `~/.claude/skills/learning` and `agents/dreamer.md` to `~/.claude/agents/dreamer.md` to make `/learning` and `dreamer` available across all repos on your machine.)*

### 2. Enable the Optional `PreToolUse` Redaction Hook in `.claude/settings.json`

This zero-dependency Python 3 hook checks `Write`, `Edit`, and `MultiEdit` calls targeting `skills/**/observations/**` and blocks them if an internal hostname, local user path, private RFC1918 IP, or common credential/token pattern slips through (with zero overhead on other files):

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Edit|MultiEdit|Write",
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"${CLAUDE_PROJECT_DIR}/.claude/hooks/redact-observations.py\""
          }
        ]
      }
    ]
  }
}
```

Set `EVOSKILLS_INTERNAL_DOMAINS="mycorp.internal,acme.local"` in your shell or hook environment to add organization-specific domain suffixes without editing the script.

> **Scope note:** This hook intercepts Claude Code's `Write`, `Edit`, and `MultiEdit` file tools only — shell writes via `Bash` (for example, `cat >> observations/...`) and unrecognized secret formats bypass it. Treat it as defense-in-depth alongside prompt guardrails, human PR review, and repository secret scanning.

### 3. Customize Your Team's Test-Author EvoSkill (3 Minutes)
1. In `.claude/skills/<your-team>-test-author/SKILL.md`:
   - Update `name:` (lowercase, hyphenated — matches the folder name and `/<your-team>-test-author` slash command) and `description:` in YAML frontmatter.
   - Fill in the **Team Test Baseline** table and remove the top *First-Time Team Setup* callout.
2. In `.claude/skills/<your-team>-test-author/EVOLUTION_CONTRACT.md`:
   - Fill in **Permission / Isolation Boundary** first, then **Maintainer** and **Canonical Location**.
3. In `.claude/skills/<your-team>-test-author/references/test-and-ci-map.md`:
   - Add your repos, exact local test commands, CI job names, known CI blind spots, and optional requirement-traceability conventions.

### 4. Use Live & Hand Off Before `~75%` Context
During live coding and testing, **canonical skill files stay read-only**. Monitor context usage with **`/context`** — before auto-compaction kicks in past `~75%`, run a quick session closeout before **`/clear`**:

```text
/learning Mode A+ closeout for <your-team>-test-author into observations/ before I /clear this chat.
```

The agent scans the session's tool errors, retries, mock/harness traps, and user corrections and writes one sanitized digest to `.claude/skills/<your-team>-test-author/observations/YYYY-MM-DD-session-<id>.md`. Then run **`/clear`** to start fresh with full context headroom.

### 5. Dream Daily & Commit Approved Upgrades
Run **Mode B Dreaming** using the **`dreamer`** agent (pinned to a frontier reasoning model in `agents/dreamer.md`) or directly via `/learning`:

- **Inside an interactive Claude Code session:**
  ```text
  Use the dreamer agent to run Mode B on .claude/skills/<your-team>-test-author
  ```
  *(Or directly: `/learning Mode B on .claude/skills/<your-team>-test-author`.)*
- **Headless / terminal / scheduled script:** *(use a plain-language prompt — user-invoked `/slash` shortcuts are interactive-only in Claude Code `-p` mode)*
  ```bash
  claude --agent dreamer -p "Use the learning skill to run Mode B on .claude/skills/<your-team>-test-author and output the Dreaming Proposal."
  ```

Review the numbered **Dreaming Proposal** (`P1`, `P2`, …), reply e.g. *"Approve P1 & P2, tweak P3"*, and commit the updated skill via Pull Request so every developer, SDET, and new teammate starts ahead on Day 1.

*(Tip: For scheduled nightly runs, run `claude --agent dreamer -p ...` from a CI workflow or hosted VM rather than a laptop so closing the lid doesn't halt Dreaming mid-run. Run `/doctor` weekly in Claude Code to catch bloated `CLAUDE.md` files, unused skills, or duplicate rules early.)*

---

## Using EvoSkills with OpenCode

[OpenCode](https://opencode.ai/) natively implements the open Agent Skills standard and works seamlessly alongside Claude Code:

1. **Zero-Duplication Skill Discovery:** OpenCode automatically discovers `SKILL.md` files in **`.opencode/skills/`**, **`.claude/skills/`**, and **`.agents/skills/`** (plus `~/.config/opencode/skills/`, `~/.claude/skills/`, and `~/.agents/skills/` globally) and exposes them via its built-in `skill` tool.
   - Teams running both Claude Code and OpenCode can keep a single copy of `learning` and `<your-team>-test-author` in `.claude/skills/` — OpenCode loads it automatically.
   - For OpenCode-only repositories, copy `skills/learning` and `skills/test-author-template` into `.opencode/skills/`.
2. **Copy the OpenCode `dreamer` Agent & Optional Redaction Plugin:**
   ```bash
   TARGET_REPO="/path/to/your-repo"

   mkdir -p "$TARGET_REPO/.opencode/agents" "$TARGET_REPO/.opencode/plugins"
   cp agents/opencode/dreamer.md "$TARGET_REPO/.opencode/agents/dreamer.md"
   cp hooks/opencode/redact-observations.js "$TARGET_REPO/.opencode/plugins/redact-observations.js"
   ```
   - In `.opencode/agents/dreamer.md`, optionally uncomment `model:` and pin your preferred `<provider>/<model>` from `opencode.json`.
   - Set `EVOSKILLS_INTERNAL_DOMAINS="mycorp.internal,acme.local"` to extend the plugin's built-in internal domain suffixes without editing the script.
   - **Scope note:** The OpenCode `tool.execute.before` plugin intercepts `write`, `edit`, `multiedit`, and `apply_patch` calls targeting `skills/**/observations/**` only — shell writes via `bash` bypass it. Treat it as defense-in-depth alongside prompt guardrails, PR review, and secret scanning.
3. **Shared Project Instructions (`AGENTS.md` / `CLAUDE.md`):** OpenCode reads `AGENTS.md` natively (falling back to `CLAUDE.md` if absent). Teams using both tools can keep shared guidelines in `AGENTS.md` and import `@AGENTS.md` from `CLAUDE.md`.
4. **Daily Workflow in OpenCode:**
   - **Session Closeout (`Mode A+`):** Before resetting context with **`/new`** (OpenCode's equivalent of `/clear`), ask OpenCode to run `Mode A+` closeout for `<your-team>-test-author` into `observations/`. *(Export transcripts anytime via `opencode session list` and `opencode export [sessionID]`, or `/export` in-session.)*
   - **Dreaming (`Mode B` / `Mode C`):** Mention **`@dreamer`** interactively, or run headlessly from a script/cron job:
     ```bash
     opencode run --agent dreamer "Use the learning skill to run Mode B on .opencode/skills/<your-team>-test-author and output the Dreaming Proposal."
     ```

---

## Using EvoSkills with Antigravity (or Other Agent Skills Harnesses)

Because EvoSkills use plain Markdown + the open Agent Skills `SKILL.md` format, the same `skills/learning/` and `skills/test-author-template/` folders work cleanly in **Antigravity** and other compatible tools:

1. Copy `skills/learning/` and `skills/test-author-template/` into your workspace's `skills/` directory and register it in `.agents/skills.json`:
   ```json
   {
     "entries": [{ "path": "skills" }]
   }
   ```
2. *(Optional)* Copy `hooks/antigravity/hooks.json` to `.agents/hooks.json` and `hooks/antigravity/redact-observations.py` to `.agents/hooks/redact-observations.py` to enable the Antigravity-native `PreToolUse` redaction hook (`write_file`, `edit_file`, `write_to_file`, `replace_file_content`, `multi_replace_file_content`).

---

## Prompts Cheat Sheet

| Goal | Prompt / Command |
| --- | --- |
| **Write or expand tests** | `/<your-team>-test-author Write unit and integration tests for <ticket / file> and verify CI runs them.` |
| **Check context window %** | `/context` *(trigger closeout around `~75%`, then `/clear`)* |
| **Session closeout (`Mode A+`)** | `/learning Mode A+ closeout for <your-team>-test-author into observations/` |
| **Daily / on-demand Dreaming (`Mode B`)** | `Use the dreamer agent to run Mode B on .claude/skills/<your-team>-test-author` |
| **Sprint compaction & audit (`Mode C`)** | `Use the dreamer agent to run Mode C on .claude/skills/<your-team>-test-author` |
| **Create another EvoSkill (`Mode D`)** | `/learning Mode D: scaffold a new 4-tier EvoSkill at .claude/skills/<team>-pr-review` |

---

## Core EvoSkills Guardrails

1. **Read-Only Canon During Live Tasks:** Never mutate `SKILL.md`, `references/`, or `workflows/` mid-task; capture raw learnings in `observations/` first.
2. **Human-Gated Promotion:** Dreaming always presents a numbered **Dreaming Proposal** (diffs, prevalence counts, citations, and word-count delta) and waits for explicit approval before editing canonical files.
3. **Optimistic Concurrency:** Snapshot per-file SHA-256 hashes (or `git rev-parse HEAD` + clean `git status` excluding `observations/`) before drafting a proposal, and re-verify before applying approved edits.
4. **Defense-in-Depth Redaction:** Pair `learning`'s redaction guardrail with the `PreToolUse` hook and normal PR review / secret scanning so secrets, tokens, internal hostnames, private IPs, and local paths stay out of Git.
5. **4-Part Keep / Reject Filter & Tier 1 Skeptic Check:** Promote a rule only if it is **Reusable**, **Non-Obvious**, **Verified**, and **Scoped**, and skeptic-check Tier 1 additions against live code to prevent stale instructions from misleading every session.
6. **4-Tier Selective Loading, Code Over AI & Composable Skills:** Keep `SKILL.md` lean (`≤ 1,500` words) and build small, focused skills; stage subsystem maps in `references/`, conditional runbooks & deterministic `scripts/` in Tier 3, and origin history in `archive/PROVENANCE.md` (deleting `PROVENANCE.md` must never lose an operational rule).
7. **Model-Upgrade Pruning (`Mode C`):** Whenever moving to a stronger model generation, challenge legacy Tier 1 rules so obsolete scaffolding gets retired instead of piling up.

---

## Running Hook & Plugin Tests

```bash
python3 -m unittest -v hooks/claude-code/test_redact_observations.py
python3 -m unittest -v hooks/antigravity/test_redact_observations.py
node --test hooks/opencode/test_redact_observations.mjs
```

---

## Credits & Origins

- **Out-of-Band Dreaming** (dual-loop offline transcript & tool-call forensics, parallel subagent clustering, cross-agent systemic pattern detection, positive verification backfill, hash concurrency, and permission-matched scoping) — inspired by:
  - **Lamis Mukta** (Anthropic Applied AI): [*Learning While You Sleep: Beyond Memory to Dreaming*](https://youtu.be/tTcxVv8HHNw) (AI Native DevCon London 2026)
  - **Mahesh** (Anthropic Platform Team): [*Memory and dreaming for self-learning agents*](https://youtu.be/RtywqDFBYnQ) (Code w/ Claude 2026)
- **Harness & Skill Engineering Practices** (`Agent = Model + Harness`, Tier 3 `scripts/` / "Code Over AI", deterministic code fan-out, `/doctor` & >80% model-upgrade pruning, composable skills, and curating > saving) — informed by:
  - [*What Anthropic's Engineers Do That You Don't*](https://youtu.be/Gzwe5lgFwMw) (Duncan Rogoff, AI Code Summit / Claude Code Roundtable)
  - [*Claude Dreams to fix its own memory*](https://youtu.be/rsXUdQXCFK0) (Lorenze Jay)
  - [*Harness Engineering Is a Buzzword*](https://youtu.be/qGDtyR4ZSKE) (Tarz N.)
- **Evolution Frameworks** (4-tier selective loading, 4-part Keep/Reject filter, 6-part Evolution Contract, Provenance Test, and Discovery → Execution model routing) & **EvoSkills** synthesis — **Stan Duffy**.

---

## Contributing

1. Fork or create a feature branch (e.g., `feat/<template-name>`).
2. Keep shared skills free of local machine paths, credentials, internal hostnames, and proprietary data.
3. Run the hook unit tests if modifying anything under `hooks/`.
4. Open a Pull Request for review.

---

## License

Released under the [MIT License](./LICENSE).
