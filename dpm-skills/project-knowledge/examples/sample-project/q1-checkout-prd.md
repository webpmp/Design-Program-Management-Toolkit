# Q1 Checkout Redesign PRD

**Date:** 2026-12-05
**Owner:** Maya Lin (Design Program Manager)
**Status:** Approved for Engineering Handoff

## Scope & Target Launch

The Q1 Checkout Redesign targets a **February 15** production launch across web and mobile web.

Key deliverables in scope:
- **Guest Checkout:** Allow shoppers to complete purchases without creating an account, with optional account creation on the order confirmation screen.
- **Express Payment Buttons:** Integrate Apple Pay and Google Pay express checkout buttons at the top of the cart and shipping step.
- **Address Autocomplete:** Replace legacy multi-field address entry with a single-line Google Places autocomplete input and manual fallback.

## Accessibility & Compliance

All new checkout components must meet **WCAG 2.2 AA** compliance, including:
- Minimum 4.5:1 color contrast for form labels, error messages, and helper text.
- Visible focus indicators (`2px` solid ring) for keyboard-only navigation.
- Inline error summaries announced via `aria-live="polite"`.
