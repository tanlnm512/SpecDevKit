# Tech: <name>

**Spec**: [spec.md](spec.md)
**Baseline**: <version @ sha>
<!-- Full-tier design contract. Every file path and symbol cited below must
     come verbatim from § Code state or a live read/grep in the authoring
     session — never from memory. -->

## Code state
<!-- Grounding per requirement: where the codebase stands at Baseline.
     Status values: DONE | PARTIAL | NOT_STARTED. Run every verify command;
     if a symbol cannot be found, record unknown and verify rather than
     guessing. -->
```text
item 1: "<FR-001 short description>"
  evidence:   <file:symbol:line copied verbatim from grep/read output>
  status:     <status>
  verify:     <exact command proving current state>
  gap:        <precise missing piece>
```

## Architecture
<Components, boundaries, and data flow showing how this change fits into
the existing codebase grounded in § Code state.>

## Solution
### Chosen approach
<What is being built, why this design was chosen, and how it covers each
FR-### and NFR-###.>

### Alternatives rejected
| Alternative | Why rejected |
|---|---|
| <alternative> | <one-line reason> |

## Interfaces & data
<!-- Required — write "none — reason" when no interface or schema changes. -->
- **Interfaces**: <Changed APIs, CLI flags, events, or file formats.>
- **Data and migrations**: <Storage changes, migration order, idempotency.>
- **Compatibility**: <Breaking changes and caller migration path.>

## Quality, threats, and rollback
<!-- Map every applicable NFR-### to its concrete design consequence. Add
     threat rows and a rollback plan whenever auth, secrets, untrusted
     input, personal data, migrations, or privileged paths are touched. -->
| Requirement | Design consequence / mitigation | Rollback or verification |
|---|---|---|
| NFR-001 | <design consequence or threat mitigation> | <rollback or check> |

## Code guide
### <Area>
- **Touches**: `<file or symbol verified in § Code state>`
- **Approach**: <Implementation guidance and invariants.>
- **Verify**: `<exact command>`
- **Pitfalls**: <Known couplings or traps from § Code state.>

## Decisions
<!-- Append-only spec-local decisions; implementation disputes and design
     shifts land here as D-### entries. -->
### D-001: <decision title>
- **Context**: <Why this needed deciding.>
- **Decision**: <What was chosen.>
- **Consequences**: <What this commits to or rules out.>
