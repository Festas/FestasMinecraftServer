// Takes reference screenshots of the public BlueMap and summarizes the architect atlas marker sets.
// Needs: playwright (chromium). Used by .github/workflows/bluemap-shots.yml; every setting comes from the environment.
import { mkdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { chromium } from "playwright";

const env = process.env;
const base = new URL(env.BASE_URL || "https://survival.festas-builds.com");
const map = env.MAP || "world";
const number = (name, fallback) => {
  const value = Number(env[name] ?? fallback);
  if (!Number.isFinite(value)) throw new Error(`${name} must be a number`);
  return value;
};
const [x, y, z, distance, wait] = [number("X", 0), number("Y", 70), number("Z", 0), number("DISTANCE", 160), number("WAIT_SECONDS", 25)];
const outDir = env.OUT_DIR || "shots";
const loopback = base.protocol === "http:" && ["127.0.0.1", "localhost"].includes(base.hostname);
if (!loopback && (base.protocol !== "https:" || !/(^|\.)festas-builds\.com$/.test(base.hostname))) throw new Error("BASE_URL must be an https festas-builds.com address");
if (!/^[A-Za-z0-9_-]{1,64}$/.test(map)) throw new Error("MAP is invalid");
mkdirSync(outDir, { recursive: true });

// The hash is map:x:y:z:distance:rotation:angle:tilt:ortho:state, with rotation and angle in radians.
const views = [
  { name: "overview", state: "perspective", distance: distance * 2.4, rotation: 0.6, angle: 0.95 },
  { name: "south", state: "perspective", distance, rotation: 0, angle: 0.8 },
  { name: "east", state: "perspective", distance, rotation: 1.57, angle: 0.8 },
  { name: "north", state: "perspective", distance, rotation: 3.14, angle: 0.8 },
  { name: "west", state: "perspective", distance, rotation: -1.57, angle: 0.8 },
  { name: "flat", state: "flat", distance: distance * 2, rotation: 0, angle: 0 }
];

const summary = { base: base.origin, map, centre: [x, y, z], views: [], markerSets: {} };
const browser = await chromium.launch({
  args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist", "--no-sandbox"]
});
try {
  const context = await browser.newContext({ viewport: { width: 1600, height: 900 }, deviceScaleFactor: 1 });
  const failed = [];
  for (const view of views) {
    // A fresh page per view: a hash-only navigation would not reload the viewer state.
    const page = await context.newPage();
    page.on("requestfailed", request => failed.push(request.url().replace(base.origin, "")));
    const hash = `#${map}:${x}:${y}:${z}:${view.distance}:${view.rotation}:${view.angle}:0:0:${view.state}`;
    const response = await page.goto(`${base.origin}/${hash}`, { waitUntil: "domcontentloaded", timeout: 60_000 });
    if (!response || !response.ok()) throw new Error(`The map page answered ${response?.status() ?? "nothing"}`);
    await page.waitForSelector("canvas", { timeout: 60_000 });
    await page.waitForLoadState("networkidle", { timeout: 60_000 }).catch(() => undefined);
    await page.waitForTimeout(wait * 1000);
    const file = `${view.name}.png`;
    await page.screenshot({ path: join(outDir, file) });
    summary.views.push({ file, hash });
    await page.close();
    console.log(`saved ${file}`);
  }
  const markers = await context.request.get(`${base.origin}/maps/${map}/live/markers.json`, { timeout: 30_000 });
  if (markers.ok()) {
    const sets = await markers.json();
    for (const [id, set] of Object.entries(sets)) {
      const byType = {};
      for (const marker of Object.values(set.markers ?? {})) byType[marker.type] = (byType[marker.type] ?? 0) + 1;
      summary.markerSets[id] = { markers: Object.keys(set.markers ?? {}).length, byType, defaultHidden: Boolean(set.defaultHidden) };
    }
  } else {
    summary.markerSets = { error: `markers.json answered ${markers.status()}` };
  }
  summary.failedRequests = failed.length;
} finally {
  await browser.close();
}
writeFileSync(join(outDir, "summary.json"), JSON.stringify(summary, null, 2));
console.log(JSON.stringify(summary, null, 2));
