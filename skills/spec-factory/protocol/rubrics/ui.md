# UI review rubric (`UI-01` .. `UI-10`)

Lens: `ui`. Judge visual hierarchy, layout and responsiveness, design
tokens and system consistency, component reuse, spacing/alignment, and
match to `ux.md` screens **strictly from the code and any screenshot
file the payload explicitly names** (inspected with `Read`). Never
invent findings about a rendered appearance you cannot see. Cite the
exact rule id (`UI-01` .. `UI-10`) in every finding line and quote the
deciding lines (or name the screenshot region alongside the causing
code) under `## Evidence`.

## UI-01 — Screen and visual-state match to `ux.md`
- **Trace**: Compare every implemented screen, region, component slot,
  and visual state in templates/components (and any named screenshot)
  against `ux.md`.
- **Demonstrate**: Quote the `ux.md` specification and the component or
  style code (plus named screenshot observation if provided) showing a
  missing region, wrong structure, or omitted visual state.
- **Out of scope**: Visual details left unspecified in `ux.md` when no
  named screenshot shows a defect.

## UI-02 — Visual hierarchy and typographic scale
- **Trace**: Inspect heading levels, font-size/weight tokens, primary
  versus secondary action styling, and emphasis cues across the changed
  views.
- **Demonstrate**: Show competing primary actions in one control group,
  inverted heading/body scale, or unstyled elements that flatten the
  intended focal point.
- **Out of scope**: Subjective typographic preferences where `ux.md`
  and the design system impose no rule.

## UI-03 — Layout integrity, overflow, and layering
- **Trace**: Inspect flex/grid containers, fixed widths/heights,
  `position: absolute/fixed`, `overflow`, text wrapping/truncation, and
  `z-index` values in changed styles (and named screenshots).
- **Demonstrate**: Show a fixed dimension that clips content, missing
  wrapping/truncation on dynamic strings, or overlapping layers caused
  by explicit positioning or `z-index` values.
- **Out of scope**: Speculative clipping you cannot trace from explicit
  CSS/layout code or observe in a named screenshot.

## UI-04 — Responsiveness and viewport adaptation
- **Trace**: Inspect breakpoints, media/container queries, fluid sizing,
  and multi-column grids in changed stylesheets and components (plus
  any named viewport screenshots).
- **Demonstrate**: Show fixed desktop-only widths forcing horizontal
  overflow on narrow viewports, missing breakpoint rules required by
  `ux.md`, or rigid columns that collapse unacceptably.
- **Out of scope**: Viewports explicitly marked unsupported in `spec.md`
  or `ux.md`.

## UI-05 — Design tokens and system consistency
- **Trace**: Grep the repo for existing theme variables, CSS custom
  properties, and design tokens, then compare changed styles against
  them and `ux.md`.
- **Demonstrate**: Quote hardcoded hex/rgb colors, ad-hoc radii,
  arbitrary font sizes, or one-off shadows where the codebase already
  defines a canonical token for that role.
- **Out of scope**: Codebases with no design-token system (unless
  `ux.md` defines one) or intentional data-visualization palettes.

## UI-06 — Component reuse versus UI duplication
- **Trace**: Search the repo's UI/component directory (`Glob`/`Grep`)
  for existing primitives (buttons, inputs, badges, cards, modals,
  tables) matching newly created markup or stylesheets.
- **Demonstrate**: Cite both the newly duplicated component/styles and
  the existing shared component that already serves the same role.
- **Out of scope**: Thin domain wrappers around shared primitives or
  genuinely distinct visuals that do not fit an existing component.

## UI-07 — Spacing, rhythm, and alignment
- **Trace**: Inspect padding, margins, gaps, alignment rules, and
  interactive target sizes in changed styles and utility classes (and
  named screenshots).
- **Demonstrate**: Show arbitrary pixel offsets mixed into an
  established spacing scale, misaligned sibling controls/labels, or
  cramped adjacent interactive targets.
- **Out of scope**: Minor 1–2 px nuances neither specified by tokens
  nor visible in a named screenshot.

## UI-08 — Interactive and theme state styling
- **Trace**: Inspect `:hover`, `:focus-visible`, `:active`,
  `:disabled`, selected/checked, invalid/error, and theme-mode (e.g.
  dark mode) styles where the codebase supports them.
- **Demonstrate**: Show a control missing distinct disabled/error/
  selected styling, hardcoded light/dark colors that break a supported
  theme, or removed `:focus-visible` outlines with no replacement.
- **Out of scope**: Theme modes the repo does not support and the
  contract does not require.

## UI-09 — Media, icons, and asset hygiene
- **Trace**: Inspect `<img>`, `<svg>`, icon imports, aspect ratios, and
  asset paths in the diff.
- **Demonstrate**: Show broken/missing asset references, missing
  sizing/aspect-ratio rules that distort or shift layout, or mismatched
  icon libraries/sizes compared to surrounding UI.
- **Out of scope**: Temporary placeholders explicitly accepted in
  `spec.md` or `ux.md`.

## UI-10 — Style scoping, cascade leaks, and dead CSS
- **Trace**: Inspect global selectors, unscoped class names,
  `!important` overrides, and redundant/conflicting declarations added
  in the diff.
- **Demonstrate**: Show an unscoped rule that bleeds onto unrelated
  elements, an unjustified `!important` overriding system tokens, or
  dead/contradictory declarations in the same rule block.
- **Out of scope**: Intentional root token files or global reset rules
  when the contract explicitly targets them.
