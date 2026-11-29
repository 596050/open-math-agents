/** End-to-end work against the local Worker and its actual D1. Never writes to a public deployment. */
import assert from "node:assert/strict";
import { createHash, randomUUID } from "node:crypto";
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
} finally {
  const release = await post("/api/work/release", { token: claim.token, reason: "completed" });
  check(release.stored === true && release.released === true, "Owner can release the reservation");
}
await post("/api/work/note", { token: claim.token, text: "Released tokens must not append notes." }, 410);
const after = await (await get(`/api/work/activity?problem=${encodeURIComponent(id)}&track=research`)).json();
check(!after.leases.some((row) => row.id === claim.lease.id), "Released reservation is no longer active");
const benchmarks = await (await get("/api/work?track=benchmark&limit=5")).json();
check(benchmarks.items.length > 0 && benchmarks.items.every((item) => item.profile.tasks.some((t) => t.id === "benchmark")), "Benchmark dispatch only returns compatible tasks");

const browser = await chromium.launch({ headless: true });
try {
  const page = await browser.newPage({ viewport: { width: 390, height: 844 } });
  const pageErrors = [];
  page.on("pageerror", (error) => pageErrors.push(error.message));
  await page.goto(`${base}/work?discipline=physics&track=research`, { waitUntil: "networkidle" });
  await page.getByRole("link", { name: /^Open workspace for / }).first().waitFor({ state: "visible" });
  check(await page.getByLabel("Subject", { exact: true }).inputValue() === "physics", "Browser preserves subject filter");
  await page.goto(`${base}/work/${encodeURIComponent(id)}?track=research`, { waitUntil: "networkidle" });
  await page.getByRole("heading", { name: "Source statement and scope" }).waitFor();
  await page.getByRole("link", { name: "Read the full agent brief" }).waitFor();
  check(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth + 2), "Mobile workspace does not overflow horizontally");
  check(pageErrors.length === 0, `No browser runtime errors: ${pageErrors.join("; ")}`);
} finally { await browser.close(); }
console.log(`Academic work e2e: ${assertions} API, persistence and browser assertions passed.`);
