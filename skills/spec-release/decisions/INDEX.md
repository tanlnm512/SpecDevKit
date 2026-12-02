# Decision index — spec-release

ADRs are append-only; new decisions continue from the highest number.

| ID | File | Decides |
|----|------|---------|
| D-001 | `001-the-release-node.md` | the release phase is its own skill, starting from merged delivered work; never deploys |
| D-002 | `002-released-record-placement.md` | `Released:` lives in the status holder, in a record commit after the tag |
| D-003 | `003-two-yeses-and-confirm-echo.md` | the local cut and the publish are separate yeses; `--confirm <tag>` re-checks the gate |
| D-004 | `004-facts-first-notes.md` | the script writes the notes from facts; the release manager edits wording only |
| D-005 | `005-bump-rules.md` | SemVer bump from work types and breaking markers; every version source reported |
| D-006 | `006-validate-the-release-managers-digest-before-reading-it.md` | every returned digest is validated against its grammar before anything is read from it; a malformed digest is a fix and run again (spec-design D-074) |
| D-007 | `007-require-the-release-managers-tools-report.md` | the release manager's reply opens with a `tools:` report; `validate release-manager --require-tools` exits 3 without Read — a failed spawn, never a fix round |
| D-008 | `008-the-tools-report-is-the-first-line-and-holds-no-separator.md` | the report is the reply's first line alone and a reported name holds no ` · `; the brief's digest block and the schema are pinned together (spec-design D-095) |
| D-009 | `009-quality-first-release-manager-assignment-and-payload-pair.md` | `agents/release-manager.md` gains `model-step: step-up` and `effort: high`, and `contracts/run.md` + `## Inputs` carry the header pair first (spec-design D-100) |
