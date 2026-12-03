# WCAG 2.2 Audit Rules: Alerts vs. Warnings Matrix

## 1. Color Contrast Thresholds (WCAG 1.4.3 & 1.4.6)

*Large text is defined as `>= 18pt` (`24px`) regular weight, or `>= 14pt` (`18.66px`) bold (`>= 700`).*

| Target Level | Normal Text Alert Threshold | Large Text Alert Threshold | Non-Text UI / Icons (1.4.11) | Warning Behavior |
| :--- | :--- | :--- | :--- | :--- |
| **Level A** | No numeric contrast requirement | No numeric contrast requirement | No numeric requirement | Warn if contrast `< 4.5:1` (fails AA). |
| **Level AA** | **ALERT** if `< 4.5:1` | **ALERT** if `< 3.0:1` | **ALERT** if `< 3.0:1` | **WARNING** if normal text is `4.5:1 – 6.99:1` (passes AA, misses AAA). |
| **Level AAA** | **ALERT** if `< 7.0:1` | **ALERT** if `< 4.5:1` | **ALERT** if `< 3.0:1` | **WARNING** if line height `< 1.5x` font size (1.4.8). |

---

## 2. Typography & Font Family Rules (Figma & Web)

* **ALERTS:**
  * Text layer/element smaller than `10px` (unreadable micro-text; fails usability/reflow 1.4.4).
  * Text rendered with icon/symbol fonts without accessible text alternatives (1.1.1).
* **WARNINGS (Recommended):**
  * Body copy smaller than `16px` (`12pt`) on web or `14px` on dense desktop UI.
  * Decorative, script, or ultra-condensed display font families used on paragraphs `> 40` characters.
  * Line height `< 1.35x` font size (or `< 1.5x` for long-form paragraphs per WCAG 1.4.8).

---

## 3. Web HTML & ARIA Semantics (Levels A / AA / AAA)

* **ALERTS (Must Fix):**
  * Missing `lang` attribute on `<html>` (WCAG 3.1.1 - Level A).
  * Missing or empty `<title>` tag (WCAG 2.4.2 - Level A).
  * `<img>` missing an `alt` attribute (use `alt=""` for decorative images) (WCAG 1.1.1 - Level A).
  * Form controls (`<input>`, `<select>`, `<textarea>`) missing an associated `<label for="...">`, `aria-label`, or `aria-labelledby` (WCAG 1.3.1 / 4.1.2 - Level A).
  * Empty `<button>` or `<a>` without accessible text or `aria-label` (WCAG 2.4.4 / 4.1.2 - Level A).
  * Invalid or empty `aria-labelledby` / `aria-describedby` ID references, or `aria-hidden="true"` placed on a focusable element (WCAG 4.1.2 - Level A).
* **WARNINGS (Recommended):**
  * Skipped heading levels (e.g., `<h1>` jumping directly to `<h3>`) or multiple `<h1>` elements (WCAG 1.3.1 / 2.4.6).
  * Missing `<main>` landmark region.
  * Non-descriptive link text (`"click here"`, `"read more"`, `"learn more"`).
  * Positive `tabindex` values (`tabindex="1"` or higher) disrupting natural focus order (WCAG 2.4.3).
