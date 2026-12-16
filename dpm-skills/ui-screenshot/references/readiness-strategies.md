# Content-Aware Readiness Strategies

Never use arbitrary fixed sleeps (`waitForTimeout`) as the primary wait mechanism. Instead, wait for observable DOM, network, and rendering signals that prove the UI is ready for capture.

## 1. Async APIs & Data Tables

* **Wait for loading indicators to disappear:** Assert that `.animate-spin`, `[aria-busy="true"]`, `.animate-pulse`, and `[data-skeleton]` match `0` elements.
* **Assert populated content:** Check that expected data containers have rendered real items (e.g., `table tbody tr` count > 0, or empty-state banner explicitly visible if intentionally empty).
* **Avoid `networkidle` alone:** Background polling, analytics, or WebSockets can keep `networkidle` from firing or fire it before React/Vue state commits. Pair `domcontentloaded` with explicit DOM predicates.

## 2. Streaming Text & AI Responses

* **Wait for stream completion:** Poll for a terminal state indicator (e.g., `[data-streaming="false"]`, absence of a blinking cursor/typing indicator, or presence of action buttons like "Copy" / "Regenerate").
* **Text stabilization fallback:** If no terminal attribute exists, sample `textContent.length` across two short intervals (e.g., 250ms apart) until it stops changing and is non-empty.

## 3. Web Animations & CSS Transitions

* **Await `getAnimations()`:** Run `Promise.all(document.getAnimations().map(a => a.finished))` inside `page.evaluate()` so drawers, modals, and route transitions finish before capture.
* **Optional reduced motion:** For deterministic captures, consider `page.emulateMedia({ reducedMotion: 'reduce' })` when testing static states.

## 4. Charts, Canvases & SVGs

* **Canvas:** Verify `canvas.width > 0 && canvas.height > 0` and that bounding box dimensions are non-zero.
* **SVG:** Verify the chart `<svg>` has rendered child paths/rects/circles (`svg.querySelectorAll('path, rect, circle').length > 0`).

## 5. Embedded Iframes

* **Frame readiness:** Locate the `frameLocator` or `contentFrame()`, wait for its `document.readyState === 'complete'`, and run spinner/font/image checks inside the frame context as well.
