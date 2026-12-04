# UX: <name>

**Spec**: [spec.md](spec.md)
<!-- Optional artifact for UI or user-facing interactive specs (see
     references/sizing.md). Describes user flows, screens, all UI states,
     accessibility, and user-facing copy — grounded in spec.md requirements
     so factory-reviewer-ux and factory-reviewer-ui can check the built
     experience against explicit expectations. -->

## Flows
### <Flow 1> (FR-001)
1. <Entry point and initial state.>
2. <Primary user action and immediate feedback.>
3. <Completion state and recovery path on error.>

## Screens & surfaces
### <Screen or surface name>
- **Purpose**: <What the user accomplishes here.>
- **Primary action**: <Main control, label, and placement.>
- **Layout & hierarchy**: <Key visual grouping and information priority.>

## States
| Screen / flow | Empty | Loading | Populated | Error | Disabled / unauthorized |
|---|---|---|---|---|---|
| <Screen 1> | <empty state> | <loading indicator> | <normal display> | <error handling and retry> | <disabled or denied state> |

## Accessibility & responsiveness
- **Keyboard & focus**: <Tab order, focus traps, escape handling, focus return.>
- **Semantics & contrast**: <ARIA roles/labels, status announcements, contrast bounds.>
- **Layout bounds**: <Supported viewports or terminal widths and narrow-screen behavior.>

## Copy & feedback
- **Labels & actions**: <Exact wording for primary buttons, headings, or CLI prompts.>
- **Validation & errors**: <Actionable error copy stating what failed and how to recover.>
- **Destructive confirmations**: <Explicit confirmation wording, or none if no destructive action exists.>
