# Reusable Playwright TypeScript Patterns

Drop-in helpers for building reliable, framework-agnostic screenshot runners.

## `parseArgs`

```ts
export type ScreenshotOrientation = "landscape" | "portrait" | "mobile";

export const ORIENTATION_VIEWPORTS: Record<ScreenshotOrientation, { width: number; height: number }> = {
  landscape: { width: 1440, height: 900 },
  portrait: { width: 1200, height: 1600 },
  mobile: { width: 390, height: 844 },
};

export interface CliOptions {
  screen?: string;
  orientations: ScreenshotOrientation[];
  help: boolean;
}

export function parseArgs(argv: string[]): CliOptions {
  let screen: string | undefined;
  let orientations: ScreenshotOrientation[] = ["landscape"];
  let help = false;

  for (const arg of argv) {
    if (arg === "--help" || arg === "-h") {
      help = true;
    } else if (arg.startsWith("--screen=")) {
      screen = arg.slice("--screen=".length).trim();
    } else if (arg.startsWith("--orientation=")) {
      const raw = arg.slice("--orientation=".length).trim();
      if (raw === "all") {
        orientations = ["landscape", "portrait", "mobile"];
      } else {
        const parts = raw.split(",").map((s) => s.trim()).filter(Boolean);
        const valid: ScreenshotOrientation[] = [];
        for (const p of parts) {
          if (p !== "landscape" && p !== "portrait" && p !== "mobile") {
            throw new Error(
              `Invalid --orientation="${p}". Valid options: landscape, portrait, mobile, all, or a comma-separated list.`
            );
          }
          if (!valid.includes(p)) valid.push(p);
        }
        if (valid.length === 0) {
          throw new Error(`Invalid --orientation="${raw}". Valid options: landscape, portrait, mobile, all.`);
        }
        orientations = valid;
      }
    }
  }
  return { screen, orientations, help };
}
```

## `waitForNoSpinners`

```ts
import type { Page } from "playwright";

export async function waitForNoSpinners(page: Page, timeout = 15_000): Promise<void> {
  const selector = '.animate-spin, [aria-busy="true"], .animate-pulse, [data-skeleton]';
  await page.waitForFunction(
    (sel) => document.querySelectorAll(sel).length === 0,
    selector,
    { timeout }
  );
}
```

## `waitForFontsAndImages`

```ts
import type { Page } from "playwright";

export async function waitForFontsAndImages(page: Page, timeout = 15_000): Promise<void> {
  await page.evaluate(async () => {
    await document.fonts.ready;
    const imgs = Array.from(document.querySelectorAll("img")).filter(
      (img) => img.offsetParent !== null
    );
    await Promise.all(
      imgs.map(async (img) => {
        if (!img.complete || img.naturalWidth === 0) {
          throw new Error(`Broken image detected: ${img.src || img.alt || "unknown"}`);
        }
        if (typeof img.decode === "function") {
          await img.decode().catch(() => {});
        }
      })
    );
    await Promise.all(document.getAnimations().map((anim) => anim.finished));
  });
}
```

## `waitForModuleContentReady`

```ts
import type { Page } from "playwright";

export async function waitForModuleContentReady(
  page: Page,
  screenId: string,
  predicate: () => boolean | Promise<boolean>,
  timeout = 15_000
): Promise<void> {
  try {
    await page.waitForFunction(predicate, undefined, { timeout });
  } catch (err) {
    throw new Error(
      `[${screenId}] Content readiness predicate timed out after ${timeout}ms: ${(err as Error).message}`
    );
  }
}
```

## `isValidPng` & Atomic Write

```ts
import fs from "node:fs/promises";

const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);

export function isValidPng(buf: Buffer, minBytes = 1024): boolean {
  return buf.length > minBytes && buf.subarray(0, 8).equals(PNG_MAGIC);
}

export async function writePngAtomic(filePath: string, buf: Buffer): Promise<void> {
  if (!isValidPng(buf)) {
    throw new Error(`Invalid PNG buffer for ${filePath} (${buf.length} bytes)`);
  }
  const tmpPath = `${filePath}.tmp`;
  await fs.writeFile(tmpPath, buf);
  await fs.rename(tmpPath, filePath);
}
```
