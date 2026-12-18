# Recurring Failure Signatures & Mock Discipline *(Tier 2 — Task-Relevant)*

Load this file when diagnosing test failures, eliminating flakiness, or designing mocks and fixtures. Grow this table strictly via verified Dreaming observations (4-Part Filter: *Reusable, Non-obvious, Verified, Scoped*).

---

## 1. Known Failure Signatures

| Symptom / Error Signature | Likely Root Cause | Verified Fix | Scope / Applies When |
| --- | --- | --- | --- |
| *`(Starter Example)`* Test passes locally with real impl or fails with `AttributeError` / uncalled mock even though the helper was patched | Patched the original definition module instead of the imported reference bound in the module under test | Patch the symbol at the consuming module's namespace (or inject the dependency via constructor/interface) | Any test using dynamic patching/monkeypatching |
| *`(Starter Example)`* Test passes locally and fails intermittently in CI under load (timeout / race / stale value) | Fixed wall-clock `sleep()` or unawaited async callback instead of deterministic synchronization | Replace fixed sleeps with condition polling (bounded timeout), fake clocks, or explicit completion signals | Async, concurrent, UI, and integration tests |
| *`(Starter Example)`* Test passes when run alone (`-k` / `-run`) but fails during full suite or parallel execution | Shared mutable global state, reused temp directory/port, or uncleaned database/fixture side effect | Isolate per-test state (unique temp dirs, ephemeral ports, DB transactions/rollbacks, reset singletons in teardown) | Parallel and full-suite test runs |

*(Replace or expand these starter rows with your team's real, verified failure signatures through Dreaming.)*

---

## 2. Mock & Test Double Boundary Rules

- **Prefer Real Collaborators or In-Memory Fakes Over Deep Mocks:** Mock only external boundaries (network/HTTP clients, clocks, filesystems, message brokers, hardware drivers) — never mock the module under test or mirror internal call order unnecessarily.
- **Keep Contract Parity:** Whenever a mocked upstream API or schema changes, update the fake/stub contract and verify against at least one contract or integration test.
- **Avoid Over-Specifying Call Counts:** Assert resulting state, emitted events, or returned values rather than brittle exact call counts unless idempotency/deduplication is the requirement under test.

---

## 3. Fixture & Test Data Hygiene

- **Minimal Relevant Setup:** Build fixtures with helper factories that override only the fields relevant to the scenario under test so test intent stays readable.
- **Deterministic Inputs:** Fix random seeds, timestamps, and UUID generators when testing sorting, pagination, hashing, or time-window logic.
- **Cleanup Guarantees:** Register teardown hooks (`defer`, `t.Cleanup`, `try/finally`, `yield` fixtures) so failed tests still release ports, temp files, containers, and mock overrides.
