# Test, Repository & CI Map *(Tier 2 — Task-Relevant)*

Load this file when determining where tests live, how to run them locally, how CI executes them, or how to tag tests for traceability. Replace all `<placeholders>` during team onboarding and keep them accurate through Dreaming.

---

## 1. Repositories, Test Suites & Local Commands

| Repo / Module | Test Level | Framework / Runner | Local Run Command | CI Job Name | Blocks Merge? |
| --- | --- | --- | --- | --- | --- |
| `<service-a>` | Unit | `<e.g., pytest / go test / vitest>` | `<exact command>` | `<ci-unit-job>` | `<Yes / No>` |
| `<service-a>` | Integration | `<e.g., testcontainers / docker compose>` | `<exact command>` | `<ci-int-job>` | `<Yes / No>` |
| `<web-or-api>` | E2E / Smoke | `<e.g., Playwright / Cucumber / Newman>` | `<exact command>` | `<ci-e2e-job>` | `<Yes / No>` |

---

## 2. Local Prerequisites & Test Environments

- **Runtime / Toolchain Versions:** `<e.g., Go 1.23, Python 3.12, Node 22, Docker>`
- **Required Env Vars (Non-Secret Defaults):** `<e.g., TEST_ENV=local, LOG_LEVEL=debug>`
- **Local Dependencies / Simulators:** `<e.g., make test-deps-up or docker compose -f docker-compose.test.yml up -d>`
- **Shared Test Environments:**
  - `<ci-container>`: Ephemeral per-PR runner environment
  - `<staging / integration>`: `<URL or cluster context; note reset/cleanup rules>`
  - `<lab / hardware>`: `<booking or access procedure, if applicable>`

---

## 3. Known CI Blind Spots & Traps

Track verified gaps where tests exist on disk but are skipped, filtered out, or non-blocking in CI (so new tests do not silently go unexecuted).

| Repo / Suite | Verified CI Behavior / Blind Spot | Workaround / Required Action | Verified Date |
| --- | --- | --- | --- |
| *`<Example — delete or replace>`* | *CI runs `./pkg/...` only, silently skipping `./cmd/...` and `./test/integration`.* | *Verify new test paths match the CI job pattern or update the CI workflow in the same PR.* | *`<YYYY-MM-DD>`* |

---

## 4. Optional Traceability & Test Reporting Hooks

*(Remove or simplify this section if your team does not integrate automated tests with a test-management tool.)*

- **Report Artifacts:** `<e.g., JUnit XML -> reports/junit.xml, Cucumber JSON -> reports/cucumber.json>`
- **Requirement / Ticket Tagging Convention:** `<e.g., @REQ-1234, pytest mark @pytest.mark.requirement("PROJ-123"), or Go test metadata>`
- **Canonical Test Environment Tags:** `<e.g., ci-unit, staging, lab>`
- **Requirement Ownership Boundary:** `<e.g., Product / Systems Engineering owns creating requirement issues; engineers link tests once requirement keys exist.>`
