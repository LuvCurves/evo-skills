# Product Bug Triage Workflow *(Tier 3 — Conditional)*

> **Load Condition:** Load this workflow **only** after a test failure is suspected to be a genuine defect in production code rather than a test, mock, or environment error. Staging this workflow in Tier 3 keeps startup context lean during routine test authoring.

---

## Step 1 — Rule Out Test, Mock & Environment Causes

Before calling a failure a product defect, verify:
1. Check [../references/failure-signatures-and-mocks.md](../references/failure-signatures-and-mocks.md) for known mock-target, timing, or fixture-leak signatures.
2. Confirm local dependencies, environment variables, and branch/commit state match [../references/test-and-ci-map.md](../references/test-and-ci-map.md).
3. Verify the test's expected behavior directly against the authoritative spec, API contract, or requirement — not an assumption.

---

## Step 2 — Isolate a Minimal Reproducer

- Reduce the failing scenario to the smallest deterministic test case that reproduces the defect cleanly on its own.
- Confirm whether the failure reproduces on the base branch (`main` / `develop`) or was introduced by the current branch/PR.

---

## Step 3 — Capture Complete Evidence

Record the exact proof needed for a developer to act immediately without back-and-forth:
- **Commit SHA / Branch** and **Environment** (`local`, `ci`, `staging`, etc.)
- **Exact Reproduction Command**
- **Expected Behavior** (citing spec/contract/requirement) vs. **Actual Behavior**
- **Relevant Error Output / Stack Trace / Logs** (redacting any sensitive tokens, internal hosts, or PII)

---

## Step 4 — Protect the Assertion (Never Mask a Bug)

- **Do not** loosen assertions, silence errors, or delete the failing test just to make CI green.
- File or link a defect issue containing the Step 3 evidence and assign/route it to the owning component team.
- If the test must land before the product fix merges, follow your team's policy for marking expected failures (e.g., `xfail` / `skip` **only** with a mandatory linked bug ID and owner — never an unlinked skip).

---

## Step 5 — Log Reusable Signal

If triage uncovered a non-obvious diagnostic signature (e.g., an error message that reliably points to a specific upstream contract bug or environment misconfiguration), append a `≤ 10`-line sanitized observation to `../observations/YYYY-MM-DD-<topic>.md` for the next `learning` Dreaming pass.
