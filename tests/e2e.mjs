// Browser tests: every page renders without JS errors or failed requests, works on a phone, and the
// interactive parts (search, menus, map, copy button) do what they say. Run: BASE=http://localhost:3123 node tests/e2e.mjs
import { createRequire } from "node:module";
const { chromium } = createRequire(import.meta.url)("playwright");

const BASE = process.env.BASE ?? "http://localhost:3123";
// A focused, read-only check of the imported catalogue while developing locally.
const catalogueOnly = process.env.CATALOGUE_ONLY === "1";
const api = async (p) => (await fetch(BASE + p)).json();
let failures = 0;
const ok = (name, cond, extra = "") => { console.log(`${cond ? "PASS" : "FAIL"} ${name}${cond ? "" : " " + extra}`); failures += !cond; };

const sample = async (q) => (await api(`/api/problems?limit=1&${q}`)).items[0].id;
const manuscriptId = await sample("kind=external&source=OpenAI%20mathematics%20research%20results&researchStatus=claimed-solved");
const cataloguePages = ["/fields", "/fields/physics", "/sources", "/p/ext-physics-open-problems-001", "/p/ext-openai-math-family-003",
  "/solved/published", `/p/${encodeURIComponent(manuscriptId)}`, "/p/ext-clay-physics-clay-navier-stokes"];
const pages = catalogueOnly ? cataloguePages : ["/", "/map", "/board", "/programs", "/programs/Erd%C5%91s%20Problems", "/solved", "/contributors", "/feed", "/calendar", "/live",
  "/graveyard", "/status", "/news", "/news/board-open", "/papers", "/papers/how", "/letters", "/sponsors", "/prizes", "/support", "/verify", "/join", "/a/somebody", ...cataloguePages];
if (!catalogueOnly) for (const q of ["kind=open", "kind=known", "kind=warmup", "kind=unformalized&source=Wikipedia%20list%20(not%20formalized)",
  "kind=unformalized&source=OEIS%20conjectures%20(not%20formalized)", "kind=unformalized&source=MathOverflow%20(not%20formalized)"]) {
  pages.push(`/p/${encodeURIComponent(await sample(q))}`);
}

import fs from "node:fs";
// Use a preinstalled Chromium when the environment provides one (CI installs its own with `playwright install`).
const pre = process.env.PW_CHROMIUM ?? "/opt/pw-browsers/chromium";
const browser = await chromium.launch(fs.existsSync(pre) && fs.statSync(pre).isFile() ? { executablePath: pre } : {});
for (const [label, viewport] of [["desktop", { width: 1360, height: 900 }], ["phone", { width: 390, height: 800 }]]) {
  const ctx = await browser.newContext({ viewport });
  for (const path of pages) {
    const page = await ctx.newPage();
    const errors = [];
    page.on("pageerror", (e) => errors.push("pageerror: " + e.message));
    page.on("console", (m) => { if (m.type() === "error" && !/github\.com\/.*\.png|Failed to load resource.*404/.test(m.text())) errors.push("console: " + m.text()); });
    page.on("requestfailed", (r) => { if (!r.url().includes("github.com")) errors.push("requestfailed: " + r.url()); });
    const res = await page.goto(BASE + path, { waitUntil: "networkidle" });
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
    ok(`${label} ${path} renders`, res.status() === 200 && errors.length === 0, `${res.status()} ${errors.join(" | ")}`);
    if (label === "phone") ok(`phone ${path} has no horizontal scroll`, overflow <= 1, `overflow ${overflow}px`);
    await page.close();
  }
  await ctx.close();
}

const ctx = await browser.newContext({ viewport: { width: 1360, height: 900 }, permissions: ["clipboard-read", "clipboard-write"] });
const page = await ctx.newPage();
if (!catalogueOnly) {
await page.goto(BASE + "/", { waitUntil: "networkidle" });
await page.fill("input.q", "Collatz");
await page.waitForFunction(() => document.querySelector(".count")?.textContent?.includes("results") && [...document.querySelectorAll(".row h3")].some((h) => /collatz/i.test(h.textContent)), null, { timeout: 15000 }).catch(() => {});
ok("search finds Collatz", await page.locator(".row h3", { hasText: /Collatz/i }).count() > 0);
await page.click("button.tab:has-text('not yet in Lean')");
await page.waitForTimeout(1500);
ok("tab switches to problems not yet in Lean", (await page.locator(".row .badge.unformalized").count()) > 0);
await page.fill("input.q", "");
await page.selectOption("select[aria-label=Sort]", "easiest");
await page.waitForTimeout(1500);
ok("sort select works", (await page.locator(".row").count()) > 0);
const before = await page.locator(".row").count();
await page.click("button.more");
await page.waitForTimeout(2000);
ok("'show 30 more' loads more", (await page.locator(".row").count()) > before, `${before} -> ${await page.locator(".row").count()}`);
// the three desktop menus (the phone Menu is hidden at this width)
const openMenus = () => page.evaluate(() => [...document.querySelectorAll("details.drop.desk-menu")].map((d) => d.open).join(","));
await page.click("details.drop.desk-menu >> nth=1 >> summary"); await page.waitForTimeout(150);
ok("nav menu opens", await page.locator("details.drop.desk-menu[open] .menu a").first().isVisible());
await page.click("details.drop.desk-menu >> nth=2 >> summary"); await page.waitForTimeout(150);
ok("opening another menu closes the first", (await openMenus()) === "false,false,true", await openMenus());
await page.mouse.click(30, 700); await page.waitForTimeout(150);
ok("a click outside closes the menu", (await openMenus()) === "false,false,false", await openMenus());
await page.click("details.drop.desk-menu >> nth=1 >> summary"); await page.keyboard.press("Escape"); await page.waitForTimeout(150);
ok("Escape closes the menu", (await openMenus()) === "false,false,false", await openMenus());
await page.click("details.drop.desk-menu >> nth=2 >> summary"); await page.waitForTimeout(150);
await page.click("details.drop.desk-menu[open] .menu a >> nth=0"); await page.waitForURL("**/contributors"); await page.waitForTimeout(300);
ok("choosing a link navigates and closes the menu", (await openMenus()) === "false,false,false", await openMenus());
await page.goto(BASE + "/", { waitUntil: "networkidle" });
await page.goto(BASE + "/join", { waitUntil: "networkidle" });
await page.click(".prompt button");
const clip = await page.evaluate(() => navigator.clipboard.readText()).catch(() => "");
ok("copy button copies the join line", clip.includes("join.txt"), clip);
await page.goto(BASE + "/map", { waitUntil: "networkidle" });
await page.waitForTimeout(2500);
const painted = await page.evaluate(() => { const c = document.querySelector("canvas"); if (!c) return 0; const d = c.getContext("2d").getImageData(0, 30, Math.min(300, c.width), 40).data; let n = 0; for (let i = 3; i < d.length; i += 4) n += d[i] > 0; return n; });
ok("map draws squares", painted > 100, `${painted} painted pixels`);
const id = await sample("kind=known");
await page.goto(BASE + `/p/${encodeURIComponent(id)}`, { waitUntil: "networkidle" });
ok("problem page offers the agent brief line", (await page.locator(".prompt code").first().textContent()).includes("/agent.txt"));
ok("problem page renders KaTeX", (await page.locator(".katex").count()) > 0 || !(await page.locator(".statement").textContent()).includes("$"));
}

await page.goto(BASE + "/fields", { waitUntil: "networkidle" });
ok("subjects link to a physics catalogue", await page.locator('a.subject-card[href="/fields/physics"]').count() === 1);
await page.locator('a.subject-card[href="/fields/physics"]').click();
await page.waitForURL("**/fields/physics");
ok("subject route preselects its subject", await page.getByLabel("Subject", { exact: true }).inputValue() === "physics");
ok("subject route has initial results", await page.locator(".results .row").count() > 0);

async function chooseFilter(label, value, queryKey) {
  const responsePromise = page.waitForResponse((response) => {
    const url = new URL(response.url());
    return url.pathname === "/api/problems" && url.searchParams.get(queryKey) === value;
  });
  await page.getByLabel(label, { exact: true }).selectOption(value);
  const response = await responsePromise;
  const body = await response.json();
  const first = body.items?.[0]?.id;
  if (first) await page.locator(`.results .row[href="/p/${encodeURIComponent(first)}"]`).waitFor();
  ok(`${label} filter returns a successful response`, response.status() === 200);
  return body;
}

await page.goto(BASE + "/fields/mathematics", { waitUntil: "networkidle" });
const sourceResults = await chooseFilter("Source", "OpenAI Mathematics Results", "source");
ok("source filter lists the result families", sourceResults.total === 375 && sourceResults.items.every((item) => item.source === "OpenAI Mathematics Results"));
const leanResults = await chooseFilter("Lean availability", "proof", "formalization");
ok("Lean availability filters source-provided proof artifacts", leanResults.total > 0 && leanResults.items.every((item) => item.formalizationAvailability === "proof"));
ok("source-solved rows do not acquire local verified badges", await page.locator(".results .badge.solved").count() === 0);

await page.goto(BASE + "/sources", { waitUntil: "networkidle" });
ok("sources page exposes downloadable coverage", await page.locator('a[href="/catalogue-coverage.json"][download]').count() === 1);
ok("sources page explains OpenAI coverage", await page.locator("article#openai-math").count() === 1);

await page.goto(BASE + "/p/ext-physics-open-problems-001", { waitUntil: "networkidle" });
ok("metadata-only detail links to the full original statement", await page.locator('[aria-labelledby="external-statement"] a', { hasText: /Read the complete statement/ }).count() === 1);
ok("external detail omits the Lean proof desk workflow", await page.locator(".prompt, a[href$='/agent.txt']").count() === 0);

await page.goto(BASE + "/p/ext-openai-math-family-003", { waitUntil: "networkidle" });
const formalization = page.locator('[aria-labelledby="external-formalization"]');
ok("solved source result exposes its unreviewed formalization scope", await formalization.getByText("Unreviewed in this catalogue", { exact: true }).count() === 1);
await formalization.locator("summary", { hasText: /Formal statement 1/ }).click();
ok("formal statement viewer preserves complete source context", /import Mathlib[\s\S]*sorry/.test(await formalization.locator("pre.lean").first().textContent()));
await formalization.locator("summary", { hasText: /Inspect source files/ }).click();
ok("separate solution module remains linked", await formalization.locator('a[href*="/Nonvanishing.lean"]').count() > 0);

await page.goto(BASE + `/p/${encodeURIComponent(manuscriptId)}`, { waitUntil: "networkidle" });
ok("manuscript detail identifies the individual publication unit", await page.getByText("Individual manuscript", { exact: true }).count() === 1);
ok("manuscript detail labels the source abstract", await page.locator("#external-statement").textContent() === "Source abstract");
ok("manuscript detail links to an existing result family", await page.locator('[aria-labelledby="external-related"] a[href^="/p/ext-openai-math-family-"]').count() > 0);

await page.goto(BASE + "/p/ext-clay-physics-clay-navier-stokes", { waitUntil: "networkidle" });
ok("web source metadata retains its snapshot hash", (await page.locator('[aria-labelledby="external-source"]').textContent()).includes("metadata-snapshot-sha256:"));

await page.goto(BASE + "/p/ext-formal-conjectures-physics-assets-FormalConjectures-Millennium-NavierStokes.lean", { waitUntil: "networkidle" });
ok("whole Lean source files are identified as reviewable assets", await page.getByText("Source file asset", { exact: true }).count() === 1 && await page.locator("#external-statement").textContent() === "Source file");

const gapId = await sample("kind=external&source=Physlib%20API-map%20gap%20candidates");
await page.goto(BASE + `/p/${encodeURIComponent(gapId)}`, { waitUntil: "networkidle" });
ok("API-map paragraphs retain their non-atomic granularity", await page.getByText("Library paragraph · multiple possible tasks", { exact: true }).count() === 1);

await page.goto(BASE + "/solved/published", { waitUntil: "networkidle" });
ok("publication collection separates manuscript and family counts", await page.getByText("730 manuscripts in 375 families", { exact: true }).count() === 1);
const publications = await api("/api/solved/published?status=withdrawn");
ok("publication history preserves withdrawals without certificates", publications.total === 3 && publications.manuscripts.every((p) => !p.active && p.verification.checkedHere === false && p.verification.certificate === null));
await browser.close();
console.log(`\n${failures ? failures + " FAILED" : "ALL PASSED"}`);
process.exit(failures ? 1 : 0);
