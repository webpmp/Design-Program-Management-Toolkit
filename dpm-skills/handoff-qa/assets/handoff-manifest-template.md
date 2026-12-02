# Design-to-Engineering Handoff Manifest: [Feature / Component Name]

* **Designer:** [Name] | **Eng Lead:** [Name]
* **Figma Spec URL:** [URL]
* **Target Sprint:** [Sprint #]
* **Handoff QA Verdict:** [Approved for Dev | Action Required Before Handoff]

## 1. Interactive State Coverage
* [ ] **Default & Hover:** [Verified / Notes]
* [ ] **Focus-Visible:** [Verified — ring token & offset specified]
* [ ] **Disabled:** [Verified / Notes]
* [ ] **Loading / Skeleton:** [Verified / Notes]
* [ ] **Empty & Error States:** [Verified / Copy & recovery CTA included]

## 2. Token & Accessibility Verification
| Surface / Element | Foreground Token | Background Token | Contrast Ratio | WCAG AA |
| :--- | :--- | :--- | :--- | :--- |
| [e.g., Primary CTA Label] | `color.text.on-brand` | `color.bg.brand` | [e.g., 5.2:1] | [PASS] |

* **Off-Grid / Custom Token Exceptions:** [None OR list approved deviations]
* **Keyboard & Screen Reader Notes:** [Tab order, ARIA labels, Escape key behavior]
* **Reduced Motion Fallback:** [Specify static/fade alternative if animated]

## 3. Pre-Development Blockers (If Any)
* [ ] [Action item designer must resolve before eng picks up ticket]
