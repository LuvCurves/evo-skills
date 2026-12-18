# Test Authoring Workflow *(Tier 3 — Conditional)*

Load this runbook when creating new automated tests or expanding coverage for a feature, bug fix, or requirement.

---

## Step 1 — Clarify Scope & Behavior Matrix

Before writing test code, inspect the code under test, spec, or ticket and outline a concise behavior matrix:
- **Happy Path:** Expected inputs and nominal state transitions.
- **Boundary & Edge Cases:** Empty/null inputs, min/max limits, zero/one/many collections, timezone/encoding/rounding edges.
- **Error & Negative Paths:** Invalid payloads, timeouts, upstream failures, permission denials, partial failures, and rollback behavior.
- **Concurrency / State (when applicable):** Retries, idempotency, cancellation, and out-of-order events.

Choose the lowest test level that gives high confidence (unit/component for pure logic and edge cases; integration/contract for cross-boundary wiring; focused E2E for critical user journeys).

---

## Step 2 — Check Repo Conventions & Existing Harness

1. Read [../references/test-and-ci-map.md](../references/test-and-ci-map.md) for the target repo's runner, directory layout, and local commands.
2. Inspect 1–2 neighboring test files in the same package/service to match naming conventions, assertion helpers, and fixture factories.
3. Check [../references/failure-signatures-and-mocks.md](../references/failure-signatures-and-mocks.md) for known harness or mock pitfalls before designing test doubles.

---

## Step 3 — Implement Atomic, Readable Tests

- Structure each test clearly (**Arrange → Act → Assert** or **Given → When → Then**).
- Give every test a descriptive name stating the **scenario** and **expected outcome** (avoid vague names like `test_case_1`).
- Keep one behavioral expectation per test (or use clean table-driven / parameterized cases for input matrices).
- Avoid sleeping on wall-clock timers, relying on previous test state, or hardcoding environment-specific paths.
- If the team tracks requirement/ticket traceability, add the canonical tag/annotation defined in [../references/test-and-ci-map.md](../references/test-and-ci-map.md).

---

## Step 4 — Prove Test Signal (Verify Red & Green)

1. Run the new/updated test suite locally using the exact command from `test-and-ci-map.md`.
2. **Signal Check:** For bug-fix regression tests, verify the test **fails** before the fix (or against a temporary mutation) and **passes** with the fix — never trust a test you have never seen fail for the right reason.
3. **Stability Check:** Re-run in randomized/parallel mode or multiple iterations if the test touches async, concurrency, or shared fixtures.
4. If an unexpected failure occurs during verification and appears to be a defect in production code rather than your test, stop and switch to [./product-bug-triage.md](./product-bug-triage.md).

---

## Step 5 — Audit CI Execution Wiring

Confirm your new tests will actually run and protect future changes:
- Verify the file name and directory match CI discovery patterns (e.g., `.github/workflows/`, `.gitlab-ci.yml`, test runner globs, build targets).
- Verify the owning CI job is merge-blocking (not disabled, manual-only, or masked by `continue-on-error` / `allow_failure: true` without approval).
- If your team consumes machine-readable reports (JUnit XML / Cucumber JSON / coverage), confirm the job exports them.
- **Dry-run CLI & upload commands before quoting or committing them:** Execute `--dry-run` / `--help` against the live repository to confirm required flags, actual test directory paths, and container/runtime versions match the repo manifest (never copy an older CI snippet unverified).
- **Check private CI template permissions:** When a pipeline uses a cross-project private template include, confirm the pipeline creator holds read/reporter access on the included project so the pipeline does not silently assemble zero jobs.

---

## Step 6 — Capture Non-Obvious Findings

If you hit a surprising harness trap, mock pitfall, missing prerequisite, or CI blind spot, drop a `≤ 10`-line sanitized note into `../observations/YYYY-MM-DD-<topic>.md` (**Observed event**, **Evidence/proof**, **Candidate rule**, **Source file/ticket**) so the next Dreaming pass can promote it for the whole team.
