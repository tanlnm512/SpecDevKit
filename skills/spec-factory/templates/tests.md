# Tests: <name>

**Spec**: [spec.md](spec.md)
<!-- Full-tier black-box test contract authored blind to tech.md and
     tasks.md. Every Given/When/Then is business language — no file paths,
     no code symbols. Every TC proves an existing FR-### or NFR-### and has
     exactly one owning task via tasks.md Proves:. Proof is either a
     backticked command executed by gate run or MANUAL — reason. -->

## Test cases
<!-- Example test case entry:
### TC-001 — Locked account rejects further login attempts
- **Proves**: FR-001
- **Given** an account that has reached the consecutive failed-login threshold **When** another login is attempted within the lockout window **Then** the request is rejected with a lockout notice and no session is issued
- **Proof**: `pytest tests/test_login.py -k test_lockout`
-->
### TC-001 — <case name>
- **Proves**: FR-001
- **Given** <initial state> **When** <user or system action> **Then** <observable outcome>
- **Proof**: `<command>`

### TC-002 — <quality case name>
- **Proves**: NFR-001
- **Given** <initial state> **When** <condition> **Then** <observable outcome>
- **Proof**: `<command>`
