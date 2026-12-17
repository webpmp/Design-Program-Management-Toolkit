/**
 * Framework-agnostic Playwright screenshot runner template.
 *
 * Usage:
 *   npx tsx scripts/screenshots.ts
 *   npx tsx scripts/screenshots.ts --screen=dashboard --orientation=portrait
 *   npx tsx scripts/screenshots.ts --help
 */
import fs from "node:fs/promises";
import path from "node:path";
import { chromium, type Page } from "playwright";

export type ScreenshotOrientation = "landscape" | "portrait" | "mobile";

export interface ScreenConfig {
  id: string;
  route: string;
  filename: string;
  /** Optional per-screen viewport override */
  viewport?: { width: number; height: number };
  /** Optional UI interaction before readiness check (e.g., open a modal/tab) */
  prepare?: (page: Page) => Promise<void>;
  /** Content-aware DOM predicate run in the browser context */
  isReady: () => boolean;
}

const BASE_URL = process.env.APP_URL ?? "http://localhost:3000";
const OUTPUT_DIR = path.resolve(process.cwd(), "screenshots");

const ORIENTATION_VIEWPORTS: Record<ScreenshotOrientation, { width: number; height: number }> = {
  landscape: { width: 1440, height: 900 },
  portrait: { width: 1200, height: 1600 },
  mobile: { width: 390, height: 844 },
};

const SCREENS: ScreenConfig[] = [
  {
    id: "dashboard",
    route: "/",
    filename: "dashboard.png",
    isReady: () => document.querySelectorAll("main table tbody tr").length > 0,
  },
  {
    id: "settings-modal",
    route: "/settings",
    filename: "settings-modal.png",
    prepare: async (page) => {
      await page.getByRole("button", { name: /edit profile/i }).click();
    },
    isReady: () => document.querySelector('[role="dialog"]') !== null,
  },
];

const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);

function withOrientation(filename: string, orientation: ScreenshotOrientation): string {
  const ext = path.extname(filename) || ".png";
  const base = filename.slice(0, filename.length - ext.length);
  return `${base}-${orientation}${ext}`;
}

function parseArgs(argv: string[]) {
  let screen: string | undefined;
  let orientations: ScreenshotOrientation[] = ["landscape"];
  let help = false;

  for (const arg of argv) {
    if (arg === "--help" || arg === "-h") help = true;
    else if (arg.startsWith("--screen=")) screen = arg.slice("--screen=".length).trim();
    else if (arg.startsWith("--orientation=")) {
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

async function preflightCheck(url: string): Promise<void> {
  try {
    const res = await fetch(url);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
  } catch (err) {
    throw new Error(
      `Pre-flight check failed for ${url}. Start your dev server first. (${(err as Error).message})`
    );
  }
}

async function waitForPageReady(page: Page, screen: ScreenConfig, timeout = 15_000): Promise<void> {
  const spinnerSelector = '.animate-spin, [aria-busy="true"], .animate-pulse, [data-skeleton]';
  await page.waitForFunction(
    (sel) => document.querySelectorAll(sel).length === 0,
    spinnerSelector,
    { timeout }
  );
  await page.waitForFunction(screen.isReady, undefined, { timeout });
  await page.evaluate(async () => {
    await document.fonts.ready;
    const imgs = Array.from(document.querySelectorAll("img")).filter((i) => i.offsetParent !== null);
    await Promise.all(
      imgs.map(async (img) => {
        if (!img.complete || img.naturalWidth === 0) {
          throw new Error(`Broken image: ${img.src || img.alt}`);
        }
        if (typeof img.decode === "function") await img.decode().catch(() => {});
      })
    );
    await Promise.all(document.getAnimations().map((a) => a.finished));
  });
}

async function writePngAtomic(filePath: string, buf: Buffer): Promise<void> {
  if (buf.length <= 1024 || !buf.subarray(0, 8).equals(PNG_MAGIC)) {
    throw new Error(`Invalid PNG output for ${filePath} (${buf.length} bytes)`);
  }
  const tmp = `${filePath}.tmp`;
  await fs.writeFile(tmp, buf);
  await fs.rename(tmp, filePath);
}

async function main() {
  const opts = parseArgs(process.argv.slice(2));
  if (opts.help) {
    console.log("Valid --screen IDs:", SCREENS.map((s) => s.id).join(", "));
    console.log("Orientations: landscape (1440x900), portrait (1200x1600), mobile (390x844), all, or comma-separated");
    process.exit(0);
  }

  const targets = opts.screen ? SCREENS.filter((s) => s.id === opts.screen) : SCREENS;
  if (targets.length === 0) {
    throw new Error(`Unknown --screen="${opts.screen}". Valid IDs: ${SCREENS.map((s) => s.id).join(", ")}`);
  }

  const orientations = opts.orientations;
  const includeSuffix = orientations.length > 1;

  await preflightCheck(BASE_URL);
  await fs.mkdir(OUTPUT_DIR, { recursive: true });

  const browser = await chromium.launch();
  try {
    for (const screen of targets) {
      await Promise.all(
        orientations.map(async (orientation) => {
          const viewport = screen.viewport ?? ORIENTATION_VIEWPORTS[orientation];
          const page = await browser.newPage({ viewport });
          try {
            await page.goto(`${BASE_URL}${screen.route}`, { waitUntil: "domcontentloaded" });
            if (screen.prepare) await screen.prepare(page);
            await waitForPageReady(page, screen);
            const buf = await page.screenshot({ fullPage: false });
            const filename = includeSuffix ? withOrientation(screen.filename, orientation) : screen.filename;
            const outPath = path.join(OUTPUT_DIR, filename);
            await writePngAtomic(outPath, buf);
            console.log(`[ok] ${screen.id} (${orientation} ${viewport.width}x${viewport.height}) -> ${outPath}`);
          } finally {
            await page.close();
          }
        })
      );
    }
  } finally {
    await browser.close();
  }
}

main().catch((err) => {
  console.error(`[error] ${(err as Error).message}`);
  process.exit(1);
});
