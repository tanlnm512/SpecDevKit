# Tasks: <name>

**Spec**: [spec.md](spec.md)
<!-- Full-tier status holder (burndown-free per contracts/run.md).
     - IDs are assigned once and never renumbered; dropped tasks are struck
       with the D-### decision that removed them.
     - Every task cites an existing FR-### or NFR-### and carries Touches:.
     - Every TC-### in tests.md has exactly one owning task via Proves:.
     - Only scripts/factory.py writes (in-progress), (implemented),
       (blocked), (fix n/3), and (fixed n/3).
     - Only the session ticks [x] and writes the header delivery record
       (**Delivered**: commit @ sha) at the commit gate. -->

## Tasks
<!-- Example task entry:
- [ ] T001 Enforce login rate limit per account (FR-001) (after T000)
  Touches: `src/auth/login.py`, `src/auth/*.py`
  Proves: TC-001, TC-002
-->
- [ ] T001 <verb phrase> (FR-001)
  Touches: `<path-a>`
  Proves: TC-001
- [ ] T002 <verb phrase> (NFR-001) (after T001)
  Touches: `<path-b>`
  Proves: TC-002
