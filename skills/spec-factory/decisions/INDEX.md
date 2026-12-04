# Decisions — spec-factory

Append-only architecture decision records for `spec-factory` (C-05). Every
divergence from another skill's doc contract or runtime invariant gets its
own numbered entry here rather than a silent edit.

| ID | Date | Title | Summary |
|---|---|---|---|
| D-001 | 2026-12-03 | [001-one-skill-factory.md](001-one-skill-factory.md) | One five-station skill for new work; seven existing skills untouched; distinct doc names (`tech.md`, `tasks.md`, `tests.md`, `ux.md`); SHA-256 fingerprint lock instead of SSH signature; human commit gate; 3-attempt review cap with same-signature breaker; builder disputes via digest deviations adjudicated by `factory-validator`. |
