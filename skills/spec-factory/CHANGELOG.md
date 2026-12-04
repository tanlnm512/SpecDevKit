# Changelog — spec-factory

Release history. The skill began life 2026-12-03 as a single five-station
doc-state factory taking new work from raw idea to one verified local
commit while leaving the seven existing SpecDevKit skills intact.

## 0.1.0 — 2026-12-03

- New skill and router command `/spec-factory [discover|spec|build|review|validate|status|next] [spec-name]`:
  a thin `SKILL.md` control panel, lazy-loaded per-station playbooks under
  `stations/`, contract templates under `templates/`, and canonical run
  contract at `contracts/run.md` (D-001).
- Five stations driven purely from doc state under `specs/<name>/`:
  `discover` (batched frontier grilling and `intent.md`), `spec`
  (`tiny` or `full` contract with blind test authoring and deterministic
  fingerprint lock `contract.lock.json`), `build` (non-overlapping wave
  planning up to width 5 with last-attempt builder step-up), `review`
  (up to four lens reviewers capped at 3 attempts with a same-signature
  circuit breaker), and `validate` (mechanical gates `contract`, `lock`,
  `checks`, `proofs`, `factory-validator` adjudication, and human commit
  gate).
- Deterministic engine (`scripts/factory.py`), contract validator
  (`scripts/check.py`), digest validator (`scripts/digest_schema.py`),
  and contract renderer (`scripts/contract.py`) backed by an append-only,
  hash-chained `runs/ledger.jsonl`.
- Nine harness-neutral role briefs under `agents/` with relative model
  steps (`references/model-assignment.md`) and explicit human stops at
  every grill round, spec confirmation, escalation, and commit.

Migration: none — initial release of a new skill; the seven existing
SpecDevKit skills stay shipped and untouched.
