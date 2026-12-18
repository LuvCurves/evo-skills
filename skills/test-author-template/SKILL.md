---
name: test-author-template
description: >-
  Starter EvoSkill template for authoring, debugging, and verifying automated
  tests (unit, integration, and E2E) across any language or framework. Copy and
  rename this folder for your team (e.g., `<team>-test-author`), then activate
  when writing new tests, fixing flaky suites, auditing CI test wiring, or
  triaging test failures.
---

# Test Author EvoSkill *(Starter Template)*

> **First-Time Team Setup:** Copy `skills/test-author-template/` into your repository at `.claude/skills/<your-team>-test-author/` (or `skills/<your-team>-test-author/`), update `name` (matching the folder name) and `description` in YAML frontmatter above, fill in `<placeholders>` in [./EVOLUTION_CONTRACT.md](./EVOLUTION_CONTRACT.md) and [./references/test-and-ci-map.md](./references/test-and-ci-map.md), then delete this callout.

This **EvoSkill** encodes your team's operating memory, non-negotiable testing rules, repository/CI map, and recurring failure signatures so engineers, SDETs, and new teammates stop rediscovering test harness quirks one chat at a time.

> **Maintenance:** Canonical files in this skill (`SKILL.md`, `references/`, `workflows/`, `scripts/`) are **read-only during live tasks**. Drop new raw findings and session closeout digests (`~75%` context window) into `./observations/YYYY-MM-DD-<topic>.md`, and promote them out-of-band via the sibling [`learning`](../learning/SKILL.md) skill under [./EVOLUTION_CONTRACT.md](./EVOLUTION_CONTRACT.md).

---

## Non-Negotiable Testing Guardrails

1. **Confirm Test Bug vs. Product Bug First:** Never weaken, skip, or rewrite an assertion just to turn a suite green. Check [./references/failure-signatures-and-mocks.md](./references/failure-signatures-and-mocks.md) first; if evidence points to a real defect in the system under test, switch immediately to [./workflows/product-bug-triage.md](./workflows/product-bug-triage.md).
2. **Prove Real Execution & CI Discovery:** Run every new or modified test locally and verify it fails when the target behavior is broken and passes when fixed. Confirm the test file's directory is actually executed and merge-blocking in CI (check for path exclusions, skipped tags, or `allow_failure` / `continue-on-error`).
3. **Hermetic & Deterministic by Default:** Unit and component tests must not rely on fixed wall-clock `sleep()` calls, unseeded randomness, test execution order, shared mutable globals, or undeclared external network access.
4. **Behavior-First & Clean Mock Boundaries:** Assert observable behavior and contracts at public interfaces rather than private implementation details. Mock or stub only at external I/O or explicit dependency boundaries, and verify patch targets match where the symbol is resolved.
5. **Zero Secrets or Real PII in Tests:** Never commit API keys, tokens, passwords, or production customer data into test code or fixtures. Use synthetic/anonymized data and protected/masked CI environment variables only.
6. **Optional Requirement / Issue Traceability:** If your team links automated tests to issue or requirement IDs, apply the exact tag/annotation format documented in [./references/test-and-ci-map.md](./references/test-and-ci-map.md) only after the target issue exists.

---

## Team Test Baseline *(Fill In On Onboarding)*

| Dimension | Team Baseline *(Replace Placeholders)* |
| --- | --- |
| **Repositories / Scope** | `<org/repo-1>`, `<org/repo-2>` |
| **Default Tracked Branch** | `<main or develop>` |
| **Languages & Test Runners** | `<e.g., Go (go test), Python (pytest), TypeScript (vitest / playwright)>` |
| **CI Test Entrypoints** | `<e.g., .github/workflows/test.yml or .gitlab-ci.yml jobs: unit-test, integration-test, e2e-smoke>` |
| **Target Test Environments** | `<e.g., local / ci-container / staging / lab>` |
| **Traceability & Reporting *(Optional)*** | `<e.g., JUnit XML -> CI artifacts / test management tool, or N/A>` |

---

## Progressive Disclosure Routing Map

Load **only** the reference or workflow matching your current task:

| Task / Trigger | Load File | Tier |
| --- | --- | --- |
| Need repo layout, local run commands, CI jobs, blind spots, or traceability tags | [./references/test-and-ci-map.md](./references/test-and-ci-map.md) | Tier 2 (Task-Relevant) |
| Debugging flaky tests, mock/patch errors, or recurring harness failure signatures | [./references/failure-signatures-and-mocks.md](./references/failure-signatures-and-mocks.md) | Tier 2 (Task-Relevant) |
| Authoring new unit, integration, or E2E tests from a ticket, PR, or requirement | [./workflows/test-authoring-workflow.md](./workflows/test-authoring-workflow.md) | Tier 3 (Conditional) |
| Test failure looks like a **real product defect** rather than a test/mock issue | [./workflows/product-bug-triage.md](./workflows/product-bug-triage.md) | Tier 3 (Conditional) |
| Checking historical origin of promoted rules or retired workarounds | [./archive/PROVENANCE.md](./archive/PROVENANCE.md) | Tier 4 (Archive) |

---

## Session Handoff Discipline (`~75%` Context Rule)

Before running `/clear` or closing a long test-writing or debugging chat (`~75%` context utilization), trigger `/learning` **Mode A+** to scan the current session for tool traps, mock gotchas, CI blind spots, and user corrections and write one sanitized digest into `./observations/YYYY-MM-DD-session-<short-id>.md`.
