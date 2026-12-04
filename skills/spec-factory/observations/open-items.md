# Open items (feedback, known gaps, pending requests)

Living list — move an item to `decisions/` when resolved with a decision,
or strike it when resolved outright.

1. **No `specs/INDEX.md` writer yet** — `spec-factory` operates per spec
   directory (`specs/<name>/`) and does not maintain a cross-spec
   `specs/INDEX.md` registry or warn on `Touches:` overlap across
   concurrent specs. Repos running parallel specs track cross-spec order
   manually until an index writer is designed and added.
2. **Hand-off to `/spec-ship` and `/spec-release` is unverified** —
   `validate` stops at the verified local commit and points users to
   `/spec-ship <name>` and `/spec-release`, but live compatibility between
   `spec-factory`'s docset (`tasks.md`, `contract.lock.json`, and
   `**Delivered**: commit @ <sha>` without `approvals/approval.md`) and
   `/spec-ship`'s preflight checks has not yet been tested end to end.
3. **Dispute adjudication is minimal** — a builder reports a disagreement
   with a finding or spec requirement via `deviation: spec-defect:<why>` in
   its validated digest and `factory-validator` adjudicates it at
   `validate`, but there is no dedicated mid-build dispute pause or
   structured adjudication record beyond the validator's three-way verdict
   (`APPROVE | ESCALATE_HUMAN | REWORK`).
4. **The validator's verdict is a recorded agent judgment, not a
   signature** — `runs/validate.json` records `factory-validator`'s
   validated digest and hashes it into `runs/ledger.jsonl`, providing
   tamper-evidence after recording rather than cryptographic human
   sign-off. Human authority over the diff continues to rest on the commit
   gate.
