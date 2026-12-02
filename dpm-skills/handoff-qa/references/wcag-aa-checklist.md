# WCAG 2.2 Level AA Handoff Checklist

Every UI feature must satisfy these criteria before engineering handoff is marked complete:

## 1. Color & Contrast
- [ ] **Normal Text (< 18pt / < 14pt bold):** Minimum contrast ratio of **4.5:1** against background.
- [ ] **Large Text (≥ 18pt / ≥ 14pt bold):** Minimum contrast ratio of **3.0:1**.
- [ ] **Non-Text UI Components & Focus Rings:** Input borders, icons, toggles, and focus indicators meet **3.0:1** against adjacent colors.
- [ ] **Color Independence:** Errors, statuses, and chart series never rely on color alone (paired with icons, text labels, or patterns).

## 2. Keyboard & Focus Management
- [ ] **Visible Focus Indicator:** Custom focus rings are explicitly styled (never `outline: none` without a high-contrast replacement).
- [ ] **Logical Tab Order:** Reading and keyboard navigation order matches visual layout; modals trap focus and return it on close.
- [ ] **Escape & Dismiss:** Popovers, drawers, and dialogs can be dismissed via `Esc`.

## 3. Target Size & Layout
- [ ] **Minimum Target Size (WCAG 2.2 SC 2.5.8):** Interactive controls are at least **24×24 CSS pixels** (44×44px recommended for touch/mobile).
- [ ] **Text Zoom & Reflow:** Layout supports 200% browser text zoom without overlapping text or clipped controls.
- [ ] **Reduced Motion:** Animations respect `prefers-reduced-motion` with instant or cross-fade fallbacks.
