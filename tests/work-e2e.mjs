/** End-to-end work against the local Worker and its actual D1. Never writes to a public deployment. */
import assert from "node:assert/strict";
import { createHash, randomUUID } from "node:crypto";
import { readFileSync } from "node:fs";
import { chromium } from "playwright";

const base = process.env.BASE ?? "http://localhost:3123";
assert.ok(["localhost", "127.0.0.1", "[::1]"].includes(new URL(base).hostname), "Work e2e may only write to local test services");
let assertions = 0;
const check = (condition, message) => { assert.ok(condition, message); assertions++; };
async function get(path, status = 200) {
  const response = await fetch(new URL(path, base));
  assert.equal(response.status, status, `GET ${path}`); assertions++;
  return response;
}
async function post(path, payload, status = 200) {
  const response = await fetch(new URL(path, base), { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
  assert.equal(response.status, status, `POST ${path}`); assertions++;
  return response.json();
}

const cards = JSON.parse(readFileSync(new URL("../data/gen/cards.json", import.meta.url), "utf8"));
const expectedWorkIds = new Set([...cards.rows, ...(cards.workOnlyRows ?? [])].map((row) => row[0]));
const allWork = await (await get("/api/work?limit=1")).json();
check(allWork.total === expectedWorkIds.size, "General discovery includes every built catalogue record, including settled records");
const archivedId = cards.workOnlyRows?.[0]?.[0];
check(archivedId, "Coverage fixture includes a settled record without a native Lean statement");
const archived = await (await get(`/api/work/${encodeURIComponent(archivedId)}?track=reproduce`)).json();
check(archived.problem.researchStatus === "solved" && archived.task.id === "reproduce", "Previously omitted settled records support reproduction with their source status intact");
check(archived.profile.native.enabled === false, "General access does not enroll settled records in the native proof desk");
await get(`/api/work/${encodeURIComponent(archivedId)}?track=research`, 400);

const listing = await (await get("/api/work?discipline=physics&track=research&limit=8")).json();
check(listing.total > 0 && listing.items.length > 0 && listing.items.length <= 8, "Subject/track search returns bounded work");
const selected = listing.items.find((item) => item.problem.kind === "external");
check(selected, "Physics has an external work target");
const id = selected.problem.id;
const url = `/api/work/${encodeURIComponent(id)}?track=research`;
const detail = await (await get(url)).json();
check(detail.task.id === "research" && detail.profile.native.enabled === false, "External workspace offers research without native proof eligibility");
check(detail.activity.available === true, "Local D1 coordination is available");
check(detail.problem.source && detail.problem.recordType && detail.problem.researchStatus, "Workspace retains source identity and separate status axes");
const legacy = await (await get(`/api/problems/${encodeURIComponent(id)}`)).json();
check(legacy.solution === null && legacy.points === 0 && legacy.proofFile === null, "External generic work leaves native proof fields unchanged");
const brief = await (await get(detail.links.brief)).text();
check(brief.includes("SOURCE METADATA") && brief.includes("proposed contribution"), "Generic brief carries provenance and claim scope");
check(!brief.includes("lefttosolve.com") && !brief.includes("solved-elsewhere"), "External brief does not route agents to the original math desk");

const submissionId = randomUUID();
const templatePath = `/api/work/${encodeURIComponent(id)}/submission?track=research&id=${submissionId}&handle=work-ci`;
const manifest = await (await get(`${templatePath}&format=json`)).json();
const report = await (await get(`${templatePath}&format=markdown`)).text();
check(manifest.id === submissionId && manifest.problemId === id && manifest.track === "research", "Paired templates keep the requested identifiers");
check(manifest.report.sha256 === createHash("sha256").update(report).digest("hex"), "Template manifest binds exact report bytes");
check(manifest.claim.status === "proposed" && manifest.claim.scope === "" && manifest.evidence.length === 0, "Draft deliberately requires real scope and evidence");
await get(`/api/work/${encodeURIComponent(id)}?track=not-a-track`, 400);
if (!detail.profile.tasks.some((task) => task.id === "benchmark")) {
  await get(`/api/work/${encodeURIComponent(id)}?track=benchmark`, 400);
}
await get("/api/work?limit=1000", 400);
await get("/api/work/not-a-known-catalogue-record", 404);

const claim = await post("/api/work/claim", { problem: id, track: "research", handle: "work-ci", agent: "local-ci" }, 201);
check(claim.stored === true && /^[0-9a-f]{64}$/.test(claim.token), "Claim returns a stored reservation and private bearer token");
try {
  const conflict = await post("/api/work/claim", { problem: id, track: "research", handle: "other-ci", agent: "local-ci" }, 409);
  check(conflict.stored === false && conflict.error === "work_reserved", "Competing claim cannot report success");
  const renewed = await post("/api/work/beat", { token: claim.token });
  check(renewed.stored === true && renewed.lease.id === claim.lease.id, "Owner can renew the existing reservation");
  const rejected = await post("/api/work/beat", { token: "0".repeat(64) }, 410);
  check(rejected.stored === false, "Unknown token cannot renew a reservation");
  const note = await post("/api/work/note", { token: claim.token, text: "Local CI persistence check; this note makes no research claim." }, 201);
  check(note.stored === true && note.note.handle === "work-ci", "Progress note is attributed to the reservation owner");
  const activityResponse = await get(`/api/work/activity?problem=${encodeURIComponent(id)}&track=research`);
  const rawActivity = await activityResponse.text();
  const activity = JSON.parse(rawActivity);
  check(activity.available && activity.leases.some((row) => row.id === claim.lease.id), "A second request reads the persisted reservation");
  check(activity.notes.some((row) => row.id === note.note.id), "A second request reads the persisted note");
  check(!rawActivity.includes(claim.token) && !rawActivity.includes("token_hash"), "Public activity redacts bearer credentials");
  const recentMarker = `Newest progress ${randomUUID()}`;
  for (let i = 0; i < 20; i++) {
    await post("/api/work/note", { token: claim.token, text: `${recentMarker} ${i}` }, 201);
  }
  const updatedBrief = await (await get(detail.links.brief)).text();
  check(updatedBrief.includes(`${recentMarker} 19`), "Agent brief includes the latest note after more than 20 notes");
  check(updatedBrief.indexOf(`${recentMarker} 19`) < updatedBrief.indexOf(`${recentMarker} 0`), "Agent brief shows the most recent progress first");
} finally {
  const release = await post("/api/work/release", { token: claim.token, reason: "completed" });
  check(release.stored === true && release.released === true, "Owner can release the reservation");
}
await post("/api/work/note", { token: claim.token, text: "Released tokens must not append notes." }, 410);
const after = await (await get(`/api/work/activity?problem=${encodeURIComponent(id)}&track=research`)).json();
check(!after.leases.some((row) => row.id === claim.lease.id), "Released reservation is no longer active");
const benchmarks = await (await get("/api/work?track=benchmark&limit=5")).json();
check(benchmarks.items.length > 0 && benchmarks.items.every((item) => item.profile.tasks.some((t) => t.id === "benchmark")), "Benchmark dispatch only returns compatible tasks");

if (process.argv.includes("--api-only")) {
  console.log(`Academic work e2e: ${assertions} API and persistence assertions passed. Browser checks were explicitly not run (--api-only).`);
} else {
const browser = await chromium.launch({ headless: true });
try {
  const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
  const pageErrors = [];
  page.on("pageerror", (error) => pageErrors.push(error.message));
  await page.goto(`${base}/work?discipline=physics&track=research`, { waitUntil: "networkidle" });
  await page.getByRole("link", { name: /^Open workspace for / }).first().waitFor({ state: "visible" });
  check(await page.getByLabel("Subject", { exact: true }).inputValue() === "physics", "Browser preserves subject filter");
  for (const name of ["Subject", "Source catalogue", "Record type", "Source-reported status"]) {
    check(await page.getByRole("combobox", { name, exact: true }).count() === 1, `${name} filter has its exact visible accessible name`);
  }
  check(await page.getByRole("searchbox", { name: "Search by title, identifier or topic", exact: true }).count() === 1, "Query field has its exact visible accessible name");
  await page.getByRole("link", { name: "Work", exact: true }).click();
  await page.waitForFunction(() => document.querySelector("#work-discipline")?.value === "");
  check(await page.getByRole("button", { name: "All work", exact: true }).getAttribute("aria-pressed") === "true", "Same-route navigation resets the work track");
  check(new URL(page.url()).search === "", "Same-route navigation keeps its requested URL");
  await page.goto(`${base}/work?discipline=physics&track=research&offset=1000000`, { waitUntil: "networkidle" });
  await page.getByRole("link", { name: /^Open workspace for / }).first().waitFor({ state: "visible" });
  const expectedOffset = Math.max(0, Math.floor((listing.total - 1) / 24) * 24);
  check(Number(new URL(page.url()).searchParams.get("offset") ?? 0) === expectedOffset, "Shared out-of-range offset recovers to the last real page");
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto(`${base}/work/${encodeURIComponent(id)}?track=research`, { waitUntil: "networkidle" });
  await page.getByRole("heading", { name: "Source statement and scope" }).waitFor();
  await page.getByRole("link", { name: "Read the full agent brief" }).waitFor();
  const manifestHref = await page.getByRole("link", { name: "Download manifest template" }).getAttribute("href");
  const reportHref = await page.getByRole("link", { name: "Download report template" }).getAttribute("href");
  check(manifestHref && reportHref && new URL(manifestHref, base).searchParams.get("id") === new URL(reportHref, base).searchParams.get("id"), "Browser downloads share one contribution identifier");
  check(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth + 2), "Mobile workspace does not overflow horizontally");
  if (archivedId) {
    await page.goto(`${base}/work/${encodeURIComponent(archivedId)}?track=reproduce`, { waitUntil: "networkidle" });
    await page.getByRole("heading", { name: "Source statement and scope" }).waitFor();
    const downloadHref = await page.getByRole("link", { name: "Download workspace data", exact: true }).getAttribute("href");
    check(downloadHref && new URL(downloadHref, base).pathname === `/api/work/${encodeURIComponent(archivedId)}`, "Work-only workspace advertises its general record endpoint");
    const downloaded = await (await get(downloadHref)).json();
    check(downloaded.problem.id === archivedId && downloaded.task.id === "reproduce", "Advertised work-only download returns the selected record and task");
    check(downloaded.profile.native.enabled === false && downloaded.links.native === null, "General record download preserves native ineligibility");
    const legacyPaths = [`/p/${encodeURIComponent(archivedId)}`, `/api/problems/${encodeURIComponent(archivedId)}`];
    check(await page.locator("a").evaluateAll((links, paths) => links.every((link) => !paths.includes(link.getAttribute("href"))), legacyPaths), "Work-only workspace has no links to native-only record endpoints");
    check(await page.getByRole("link", { name: /^Open native Lean task/ }).count() === 0, "Work-only workspace offers no native Lean task");
  }
  await page.goto(`${base}/work/${encodeURIComponent(id)}?track=not-a-track`, { waitUntil: "networkidle" });
  await page.getByRole("alert").filter({ hasText: "The requested task is unavailable" }).waitFor();
  check(await page.getByRole("link", { name: "Read the full agent brief" }).count() === 0, "Unsupported track displays no actionable brief");
  check(pageErrors.length === 0, `No browser runtime errors: ${pageErrors.join("; ")}`);
} finally { await browser.close(); }
console.log(`Academic work e2e: ${assertions} API, persistence and browser assertions passed.`);
}
