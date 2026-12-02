# Design Token & Spec Hygiene Rules

## 1. Semantic Over Primitive Tokens
- **Do:** Reference semantic tokens (`color.text.primary`, `color.surface.danger`, `space.inset.md`) that adapt to light/dark themes.
- **Don't:** Reference raw hex values (`#1A1A1A`) or primitive palette steps (`blue-600`) directly in feature specs unless defining a new system component.

## 2. Spacing & Typography Scale
- **Spacing:** All margins, paddings, and gaps must align to the **4px / 8px** base grid (`4, 8, 12, 16, 24, 32, 48, 64`). Flag off-grid values (e.g., `10px`, `15px`, `22px`).
- **Typography:** Must map to named type styles (`heading.lg`, `body.md`, `caption.sm`) with explicit line-height and truncation rules (`truncate` vs. `wrap`).

## 3. Required Interactive State Matrix
Every interactive element handed off to engineering must document:
1. `Default` (resting state)
2. `Hover` & `Pressed/Active`
3. `Focus-Visible` (keyboard focus ring)
4. `Disabled` (visual treatment + tooltip/reason if applicable)
5. `Loading / Skeleton` (async state)
6. `Empty` (zero-data state with clear CTA)
7. `Error` (inline validation or system failure message)
