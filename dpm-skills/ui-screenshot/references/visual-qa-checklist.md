# Visual QA Inspection Checklist

Inspect every generated PNG directly—never rely solely on a `0` exit code.

## 1. Loading & Data Integrity
- [ ] **No lingering loaders:** Zero spinners, skeleton shimmer blocks, or "Loading..." text visible.
- [ ] **Real content rendered:** Tables, cards, charts, and lists show populated data (or intentional empty states).
- [ ] **No error banners:** No unexpected 404/500 toasts, uncaught error boundaries, or "Failed to load" messages.

## 2. Layout & Orientation (`landscape`, `portrait`, and `mobile`)
- [ ] **No horizontal overflow:** Content fits cleanly within `1440px` (landscape), `1200px` (portrait), and `390px` (mobile) without unintended horizontal scrollbars.
- [ ] **No clipped or overlapping text:** Headers, badges, buttons, and table cells do not collide or truncate mid-word.
- [ ] **Responsive adaptation:** In `portrait` (`1200x1600`) and `mobile` (`390x844`), sidebars, grids, and toolbars wrap or stack cleanly.
- [ ] **Mobile-specific checks (`390x844`):** Touch targets are not clipped, collapsed nav/hamburger menus render cleanly, and sticky footers/headers do not overlap safe areas or primary content.

## 3. Media, Typography & Motion
- [ ] **Images loaded:** No broken image icons (`alt` text fallbacks) or `0x0` placeholders.
- [ ] **Web fonts applied:** Custom/brand fonts are rendered (no FOUT/FOIT fallback to system serif/sans).
- [ ] **Animations settled:** Modals, drawers, and tooltips are at full opacity and final position—not mid-fade or mid-slide.
