import assert from "node:assert/strict";
import { webcrypto } from "node:crypto";
import fs from "node:fs";
import test from "node:test";
import vm from "node:vm";
import ts from "typescript";
import * as workflow from "../../lib/workflow-core.ts";
import { WorkStoreError } from "../../lib/work-store-core.ts";

// Exercise the actual catalogue and route code with a small source snapshot and
// an injectable D1 boundary. Production card/search/status logic is not mocked.
function load(relative, imports) {
  const code = ts.transpileModule(fs.readFileSync(new URL(relative, import.meta.url), "utf8"), {
    compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2022, esModuleInterop: true },
  }).outputText;
  const module = { exports: {} };
  vm.runInNewContext(code, {
    exports: module.exports, module, crypto: webcrypto, URL, URLSearchParams,
    Response, Request, TextEncoder, TextDecoder, Uint8Array, console: { error() {} },
    require(name) {
      if (name === "server-only") return {};
      if (Object.hasOwn(imports, name)) return imports[name];
      throw new Error(`Unexpected import ${name}`);
    },
  }, { filename: relative });
  return module.exports;
}

function fixture() {
  const state = { down: false, missing: false, reads: [] };
  const row = (id, kind, recordType, researchStatus, source = 0, discipline = 0) => [
    id, id, source, kind, [], [], 5, 10, "$1000", 0, id.startsWith("Erdos") ? 142 : null,
    `${id}.target`, 0, [discipline], recordType, researchStatus, 1,
  ];
  const cards = {
    meta: { upstream: "https://github.com/source/formal", upstreamCommit: "pinned", counts: {}, moBuckets: 1 },
    sources: ["Current source", "Historical source"], kinds: ["open", "external"],
    disciplines: ["physics", "history"], recordTypes: ["research-question", "benchmark-task", "research-result"],
    researchStatuses: ["open", "solved", "not-applicable"],
    rows: [
      row("active.question", 0, 0, 0), row("Erdos142.erdos_142", 0, 0, 0, 1, 1),
      row("ext-source-result", 1, 2, 1), row("ext-source-benchmark", 1, 1, 2),
      row("ext-source-claimed", 1, 0, 0),
    ],
    workOnlyRows: [row("settled-elsewhere.question", 0, 0, 1, 1, 1)],
  };
  const overrides = { reviewed: "2026-11-29", entries: [
    { id: "Erdos142.erdos_142", status: "solved", title: "A settled source result", summary: "Source reports a resolution.", date: "2026-11-28", sources: ["https://source.example/result"] },
    { id: "ext-source-claimed", status: "claimed", summary: "Unverified reported result.", date: "2026-11-28", sources: ["https://source.example/claim"] },
  ] };
  const d1 = {
    async problemDetail(p) {
      state.reads.push(p.id);
      if (state.down) throw new Error("D1 unavailable");
      if (state.missing) return null;
      return { statement: `Exact statement for ${p.id}`, sourceUrl: `https://source.example/${p.id}`, sourceRevision: "pinned-source-revision", ref: `https://source.example/${p.id}` };
    },
    async problemDetails() { return new Map(); },
    async catalogSearch() { return ["Erdos142.erdos_142", "active.question", "ext-source-result", "ext-source-benchmark", "ext-source-claimed", "settled-elsewhere.question"]; },
    async excerpts() { return new Map(); },
  };
  const catalog = load("../../lib/catalog.ts", {
    "@/data/placeholders.json": {}, "@/content/prizes.json": { prizes: {} },
    "@/data/gen/cards.json": cards, "@/data/status_overrides.json": overrides,
    "@/lib/d1": d1, "@/lib/prize-registry": { offersForProblem: () => [], offerIsOpen: () => false },
    "@/lib/workflow-core": workflow, "@/lib/texplain": { texPlain: (text) => text },
    "@/scripts/catalogue/standardize.mjs": { standardizeProblem(p) {
      return { schemaVersion: 1, problemSpec: {
        statement: { text: p.statement, sourceUrl: p.sourceUrl ?? null },
        resolution: { localVerifier: p.kind === "external" ? null : "existing-lean-desk" },
      } };
    } },
  });
  const work = load("../../lib/work-catalog.ts", {
    "@/lib/catalog": catalog,
    "@/lib/taxonomy": { DISCIPLINE_LABEL: {}, RECORD_TYPE_LABEL: {}, RESEARCH_STATUS_LABEL: {} },
    "@/lib/workflow-core": workflow, "@/lib/work-store-core": { WorkStoreError },
    "@/lib/work-store": { workActivity: async () => ({ available: true, leases: [], notes: [] }) },
    "@/lib/site": { REPO_URL: "https://github.com/owner/fork" },
    "@/data/gen/work-contributions.json": { schemaVersion: "1.0.0", submissions: [] },
  });
  const http = load("../../lib/work-http.ts", {
    "next/server": { NextResponse: { json: (value, options) => Response.json(value, options) } },
    "@/lib/work-store-core": { WorkStoreError },
  });
  const submission = load("../../app/api/work/[id]/submission/route.ts", {
    "@/lib/params": { HANDLE_RE: /^[A-Za-z0-9][A-Za-z0-9-]{0,38}$/, idParam: (id) => /^[A-Za-z0-9._'-]{1,300}$/.test(id) ? id : null },
    "@/lib/work-catalog": work, "@/lib/work-http": http,
    "@/lib/work-store-core": { WorkStoreError }, "@/lib/workflow-core": workflow,
  });
  const detailRoute = load("../../app/api/work/[id]/route.ts", {
    "@/lib/params": { idParam: (id) => id }, "@/lib/work-catalog": work,
    "@/lib/work-http": http, "@/lib/work-store-core": { WorkStoreError },
  });
  const briefRoute = load("../../app/work/[id]/agent.txt/route.ts", {
    "@/lib/params": { idParam: (id) => id }, "@/lib/work-catalog": work,
    "@/lib/work-http": http, "@/lib/work-store-core": { WorkStoreError },
    "@/lib/site": { SITE: "https://fork.example", REPO: "owner/fork" }, "@/lib/workflow-core": workflow,
  });
  return { state, catalog, work, submission, detailRoute, briefRoute };
}

const ids = (rows) => Array.from(rows, (p) => p.id);

test("general work retains settled records without adding them back to native lookup or proof work", async () => {
  const { catalog, work } = fixture();
  assert.equal(catalog.PROBLEMS.length, 4);
  assert.equal(catalog.WORK_PROBLEMS.length, 6);
  assert.equal(catalog.getProblem("Erdos142.erdos_142"), undefined);
  assert.equal(await catalog.getFull("Erdos142.erdos_142"), undefined);
  const settled = catalog.getWorkProblem("Erdos142.erdos_142");
  assert.equal(settled.researchStatus, "solved");
  assert.equal(settled.nativeWorkflowAvailable, false);
  assert.equal(settled.kind, "open", "Original record kind is preserved");
  assert.equal(catalog.prizeOf(settled), null);
  assert.equal(workflow.workProfile(settled).native.enabled, false);
  assert.equal(work.checkedWork(settled.id).task.id, "reproduce");
  assert.throws(() => work.checkedWork(settled.id, "research"), /unsupported_track/);
  assert.equal(catalog.getProblem("settled-elsewhere.question"), undefined);
  assert.equal(work.checkedWork("settled-elsewhere.question").task.id, "reproduce");
  assert.equal(workflow.workProfile(catalog.getWorkProblem("settled-elsewhere.question")).native.enabled, false);
  assert.equal(catalog.WORK_PROBLEMS[0], catalog.PROBLEMS[0], "Active cards are shared");
});

test("general discovery and source facets cover archived records while ordinary search stays filtered", async () => {
  const { catalog, work } = fixture();
  assert.equal((await catalog.search({})).total, 4);
  assert.equal((await catalog.search({ q: "result" })).total, 4);
  assert.equal((await catalog.search({ q: "Erdos 142" })).total, 0);
  const search = await work.workList(new URLSearchParams({ researchStatus: "solved", track: "reproduce" }));
  assert.deepEqual(ids(search.items.map((item) => item.problem)).sort(), ["Erdos142.erdos_142", "ext-source-result", "settled-elsewhere.question"]);
  assert.equal((await work.workList(new URLSearchParams({ q: "Erdos 142" }))).total, 1);
  assert.equal((await work.workList(new URLSearchParams({ q: "result", discipline: "history" }))).total, 2);
  assert.ok(search.facets.disciplines.some((item) => item.id === "history"));
  assert.ok(catalog.WORK_SOURCES.includes("Historical source"));
  assert.ok(!catalog.SOURCES.includes("Historical source"));
});

test("settled aliases resolve only in the general catalogue; claimed records remain reviewable", () => {
  const { catalog, work } = fixture();
  assert.equal(catalog.resolveId("erdos-142"), null);
  assert.equal(catalog.resolveWorkId("erdos-142"), "Erdos142.erdos_142");
  assert.equal(catalog.resolveWorkId("ERDOS142.ERDOS_142"), "Erdos142.erdos_142");
  assert.equal(catalog.resolveWorkId("Erdos142"), "Erdos142.erdos_142");
  assert.equal(catalog.resolveId("SETTLED-ELSEWHERE.QUESTION"), null);
  assert.equal(catalog.resolveWorkId("SETTLED-ELSEWHERE.QUESTION"), "settled-elsewhere.question");
  assert.equal(work.checkedWork("ext-source-claimed").task.id, "review");
});

test("strict source reads retain real provenance and remove archived native verifier declarations", async () => {
  const { catalog, work } = fixture();
  const record = await catalog.getWorkFull("Erdos142.erdos_142");
  assert.equal(record.sourceRevision, "pinned-source-revision");
  assert.equal(record.statement, "Exact statement for Erdos142.erdos_142");
  assert.equal(record.problemSpec.resolution.localVerifier, null);
  const detail = await work.workDetail(record.id);
  assert.equal(detail.task.id, "reproduce");
  assert.equal(detail.links.native, null);
  assert.equal(detail.problem.researchStatus, "solved");
});

test("missing or failed D1 reads fail strict work reads instead of creating provenance-free drafts", async () => {
  for (const failure of ["down", "missing"]) {
    const { state, catalog, work } = fixture();
    state[failure] = true;
    await assert.rejects(catalog.getWorkFull("active.question"), { name: "ProblemDetailUnavailable" });
    await assert.rejects(work.workDetail("active.question"), (error) => error instanceof WorkStoreError && error.status === 503 && error.code === "problem_detail_unavailable");
    assert.equal((await catalog.getFull("active.question")).statement, "", "Existing native fallback is retained");
    assert.equal((await catalog.getWorkFull("active.question", { requireDetail: false })).statement, "", "Pages can explicitly retain the read-only fallback");
    assert.equal(await catalog.getWorkFull("unknown"), undefined);
  }
});

test("detail, agent-brief and paired submission routes return explicit 503 for unavailable provenance", async () => {
  const { state, submission, detailRoute, briefRoute } = fixture();
  state.down = true;
  for (const [route, path] of [
    [detailRoute, "/api/work/active.question"], [briefRoute, "/work/active.question/agent.txt"],
    [submission, "/api/work/active.question/submission?format=json"],
    [submission, "/api/work/active.question/submission?format=markdown"],
  ]) {
    const response = await route.GET(new Request(`https://fork.example${path}`), { params: Promise.resolve({ id: "active.question" }) });
    assert.equal(response.status, 503, path);
    assert.equal(response.headers.get("Cache-Control"), "no-store");
    const body = await response.json();
    assert.equal(body.error, "problem_detail_unavailable");
    assert.equal(body.stored, false);
  }
});

test("reproduction templates for archived records retain the exact source revision and proposed scope", async () => {
  const { submission } = fixture();
  const response = await submission.GET(new Request("https://fork.example/api/work/Erdos142.erdos_142/submission?track=reproduce&handle=researcher"), { params: Promise.resolve({ id: "Erdos142.erdos_142" }) });
  assert.equal(response.status, 200);
  const manifest = await response.json();
  assert.equal(manifest.track, "reproduce");
  assert.equal(manifest.source.revision, "pinned-source-revision");
  assert.equal(manifest.source.url, "https://source.example/Erdos142.erdos_142");
  assert.equal(manifest.claim.status, "proposed");
});
