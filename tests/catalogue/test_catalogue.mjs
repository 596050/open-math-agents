import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { DatabaseSync } from "node:sqlite";
import test from "node:test";
import { fileURLToPath } from "node:url";
import vm from "node:vm";
import zlib from "node:zlib";
import ts from "typescript";
import { loadImports, loadImportsAsync } from "../../scripts/catalogue/load_imports.mjs";
import { standardizeProblem } from "../../scripts/catalogue/standardize.mjs";
import { workProfile } from "../../lib/workflow-core.ts";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../..");
const REVISION = "a".repeat(40);
const record = () => ({
  id: "ext-fixture-1", sourceKey: "fixture", sourceId: "1", source: "Fixture source",
  sourceUrl: "https://example.org/problems/1", sourceRepository: "https://github.com/example/problems",
  sourceRevision: REVISION, title: "An attributed research question", statement: "For all n, is P(n) true?",
  statementFormat: "text", recordType: "research-question", researchStatus: "proved", sourceStatus: "proved",
  disciplines: ["mathematics"], fields: ["number-theory"], tags: [], authors: ["An author"], references: [],
  rights: { license: "CC-BY-4.0", mode: "full-text", attribution: "An author, Fixture source" },
  verification: { method: "external-review", state: "unverified", note: "Source-reported status." },
});

function fixture(t, records, changes = {}) {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), "catalogue-test-"));
  t.after(() => fs.rmSync(root, { recursive: true, force: true }));
  const dir = path.join(root, "data", "imported");
  fs.mkdirSync(dir, { recursive: true });
  fs.copyFileSync(path.join(ROOT, "data", "catalogue-taxonomy.json"), path.join(root, "data", "catalogue-taxonomy.json"));
  const payload = records.map((p) => JSON.stringify(p) + "\n").join("");
  fs.writeFileSync(path.join(dir, "fixture.jsonl.gz"), zlib.gzipSync(payload));
  fs.writeFileSync(path.join(dir, "fixture.manifest.json"), JSON.stringify({
    sourceKey: "fixture", sourceRevision: REVISION, importedCount: records.length,
    payloadSha256: createHash("sha256").update(payload).digest("hex"), ...changes,
  }));
  return root;
}

function shardedFixture(t) {
  const records = [record(), { ...record(), id: "ext-fixture-2", sourceId: "2" }];
  const root = fixture(t, records);
  const dir = path.join(root, "data", "imported");
  const manifestPath = path.join(dir, "fixture.manifest.json");
  const manifest = JSON.parse(fs.readFileSync(manifestPath, "utf8"));
  manifest.archives = records.map((record, i) => {
    const payload = JSON.stringify(record) + "\n";
    const bytes = zlib.gzipSync(payload);
    const file = `fixture.part-${String(i + 1).padStart(5, "0")}.jsonl.gz`;
    fs.writeFileSync(path.join(dir, file), bytes);
    return { file, count: 1, payloadSha256: createHash("sha256").update(payload).digest("hex"), compressedSha256: createHash("sha256").update(bytes).digest("hex") };
  });
  fs.writeFileSync(manifestPath, JSON.stringify(manifest));
  fs.unlinkSync(path.join(dir, "fixture.jsonl.gz"));
  return { root, dir, manifestPath, manifest };
}

// Execute selected production functions with controlled dependencies; do not copy their implementations.
function production(file, names, globals = {}) {
  const text = fs.readFileSync(path.join(ROOT, file), "utf8");
  const ast = ts.createSourceFile(file, text, ts.ScriptTarget.Latest, true, ts.ScriptKind.TS);
  const selected = ast.statements.filter((statement) =>
    (ts.isFunctionDeclaration(statement) && names.includes(statement.name?.text)) ||
    (ts.isVariableStatement(statement) && statement.declarationList.declarations.some((d) => ts.isIdentifier(d.name) && names.includes(d.name.text))),
  );
  const source = selected.map((node) => {
    const exported = node.modifiers?.some((modifier) => modifier.kind === ts.SyntaxKind.ExportKeyword);
    return ts.isFunctionDeclaration(node) && !exported ? `export ${node.getText(ast)}` : node.getText(ast);
  }).join("\n");
  const javascript = ts.transpileModule(source, {
    compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2022 },
  }).outputText;
  const exports = {};
  vm.runInNewContext(javascript, { exports, console, ...globals }, { filename: file });
  for (const name of names) assert.ok(name in exports, `Missing production export: ${name}`);
  return exports;
}

test("source-reported proof status stays external and unverified, even with forged Lean fields", (t) => {
  const input = { ...record(), kind: "open", decl: "Unsafe.claim", lean: "theorem claim : False := by sorry", module: "Unsafe", difficulty: 99, prize: "$1000000" };
  const { rows } = loadImports(fixture(t, [input]));
  assert.equal(rows[0].researchStatus, "proved");
  assert.equal(rows[0].verification.state, "unverified");
  assert.equal(rows[0].kind, "external");
  for (const key of ["decl", "lean", "module", "file"]) assert.equal(rows[0][key], "");
  assert.equal(rows[0].difficulty, 0);
  assert.equal(rows[0].prize, null);
});

test("metadata-only records cannot carry copied statements", (t) => {
  const p = record();
  p.rights.mode = "metadata-only";
  assert.throws(() => loadImports(fixture(t, [p])), /metadata-only source contains statement/);
});

test("an imported claim cannot acquire local verification", (t) => {
  const p = record();
  p.verification.state = "verified";
  assert.throws(() => loadImports(fixture(t, [p])), /must remain unverified/);
});

test("formalization metadata has a checked shape and cannot bypass content rights", (t) => {
  const p = record();
  p.formalization = { language: "Lean 4", availability: "statement", files: [], targets: [], scope: "selected-statements", review: "unreviewed" };
  assert.equal(loadImports(fixture(t, [p])).rows[0].formalization.availability, "statement");
  p.formalization.review = "verified";
  assert.throws(() => loadImports(fixture(t, [p])), /invalid source formalization state/);
  p.formalization.review = "unreviewed";
  p.formalization.files = [{ path: "Problem.lean", url: "javascript:alert(1)", role: "statement" }];
  assert.throws(() => loadImports(fixture(t, [p])), /invalid formalization file/);
  p.formalization.files = [];
  p.formalization.targets = [{ declaration: "Question", statement: "def Question : Prop := True" }];
  p.statement = "";
  p.rights.mode = "metadata-only";
  assert.throws(() => loadImports(fixture(t, [p])), /embedded formal statement/);
});

test("record revisions must match their snapshot manifest", (t) => {
  const p = { ...record(), sourceRevision: "b".repeat(40) };
  assert.throws(() => loadImports(fixture(t, [p])), /revision does not match manifest/);
  assert.throws(() => loadImports(fixture(t, [record()], { revision: "b".repeat(40) })), /manifest revisions disagree/);
  const legacyManifest = fixture(t, [record()], { sourceRevision: undefined, revision: REVISION });
  assert.equal(loadImports(legacyManifest).rows.length, 1);
});

test("corrupted counts and payloads are rejected", (t) => {
  assert.throws(() => loadImports(fixture(t, [record()], { importedCount: 2 })), /manifest count mismatch/);
  assert.throws(() => loadImports(fixture(t, [record()], { payloadSha256: "0".repeat(64) })), /payload checksum mismatch/);
});

test("duplicate and unsafe identifiers are rejected", (t) => {
  assert.throws(() => loadImports(fixture(t, [record(), record()])), /duplicate id/);
  assert.throws(() => loadImports(fixture(t, [{ ...record(), id: "ext-fixture-../../target" }])), /invalid namespaced id/);
});

test("only registered subjects, entry types and research statuses are accepted", (t) => {
  for (const [key, value, message] of [
    ["disciplines", ["unclassified"], /unclassified discipline/],
    ["recordType", "verified-proof", /unknown recordType/],
    ["researchStatus", "locally-verified", /unknown researchStatus/],
  ]) assert.throws(() => loadImports(fixture(t, [{ ...record(), [key]: value }])), message);
});

test("links are restricted to HTTP(S)", (t) => {
  assert.throws(() => loadImports(fixture(t, [{ ...record(), sourceUrl: "javascript:alert(1)" }])), /invalid source URL/);
  assert.throws(() => loadImports(fixture(t, [{ ...record(), references: ["file:///etc/passwd"] }])), /invalid reference URL/);
});

test("the production proof and reduction generators exclude external catalogue entries", () => {
  const api = production("lib/catalog.ts", ["isProvable", "answerPlaceholder", "skeleton", "reductionSkeleton", "statementSkeleton"], { PLACEHOLDERS: {} });
  const p = { id: "test", title: "Test", decl: "Test.target", module: "Test", file: "Test.lean", line: 1, source: "Test" };
  for (const kind of ["external", "unformalized"]) {
    assert.equal(api.isProvable({ ...p, kind }), false);
    assert.throws(() => api.skeleton({ ...p, kind }), /registered Lean target/);
    assert.throws(() => api.reductionSkeleton({ ...p, kind }), /registered Lean target/);
  }
  for (const kind of ["open", "known", "warmup"]) {
    assert.equal(api.isProvable({ ...p, kind }), true);
    assert.match(api.skeleton({ ...p, kind }), /type_of% @Test.target/);
    assert.match(api.reductionSkeleton({ ...p, kind }), /type_of% @Test.target/);
    assert.throws(() => api.statementSkeleton({ ...p, kind }), /unformalized problem/);
  }
  assert.throws(() => api.statementSkeleton({ ...p, kind: "external" }), /unformalized problem/);
  assert.match(api.statementSkeleton({ ...p, kind: "unformalized" }), /theorem main/);
});

test("the actual detail API preserves all three formalization classes without enabling the proof desk", async () => {
  const details = new Map(["none", "statement", "proof"].map((availability) => {
    const p = { ...record(), id: `ext-fixture-${availability}`, kind: "external" };
    if (availability === "none") { p.statement = ""; p.rights.mode = "metadata-only"; }
    p.formalization = {
      language: availability === "none" ? null : "Lean 4", availability, review: "unreviewed",
      scope: availability === "none" ? "not-assessed" : "selected-statements",
      files: availability === "none" ? [] : [
        { path: "Question.lean", url: "https://example.org/Question.lean", role: availability === "proof" ? "solution" : "statement", sha256: "a".repeat(64) },
        { path: "Definitions.lean", url: "https://example.org/Definitions.lean", role: "definitions", sha256: "b".repeat(64) },
      ],
      targets: availability === "none" ? [] : [{ declaration: "Question.main", statement: "∀ n : Nat, n = n", role: "source target" }],
      toolchain: "leanprover/lean4:v4.24.0", libraryRevision: REVISION,
    };
    return [p.id, p];
  }));
  const cards = new Map([...details].map(([id, p]) => [id, {
    id, title: p.title, source: p.source, kind: p.kind, disciplines: p.disciplines,
    fields: p.fields, tags: p.tags, recordType: p.recordType, researchStatus: p.researchStatus,
    formalizationAvailability: p.formalization.availability,
  }]));
  const { getFull } = production("lib/catalog.ts", ["getFull"], {
    BY_ID: cards, MO_BUCKETS: 1, META: { upstream: "https://github.com/example/source", upstreamCommit: REVISION },
    problemDetail: async (p) => details.get(p.id), standardizeProblem,
  });
  const unexpectedLedgerRead = () => assert.fail("An external record must not query the Lean proof ledger");
  const { build } = production("app/api/problems/[id]/route.ts", ["build"], {
    getFull, workProfile, getStats: unexpectedLedgerRead, getLiveMap: unexpectedLedgerRead, getSolution: unexpectedLedgerRead,
  });
  for (const availability of ["none", "statement", "proof"]) {
    const response = await build(`ext-fixture-${availability}`, undefined, 1);
    assert.equal(response.schemaVersion, 1);
    assert.equal(response.formalization.availability, availability);
    assert.equal(response.formalization.review, "unreviewed");
    assert.equal(response.verification.state, "unverified");
    assert.equal(response.sourceRevision, REVISION);
    assert.equal(response.problemSpec.resolution.localVerifier, null);
    assert.equal(response.problemSpec.assumptions.state, availability === "none" ? "not-extracted" : "embedded-in-formal-statement");
    assert.equal(response.problemSpec.dependencies.length, availability === "none" ? 0 : 1);
    assert.equal(response.points, 0);
    assert.equal(response.workProfile.native.enabled, false);
    assert.equal(response.workLinks.workspace, `/work/${response.id}`);
    for (const key of ["solution", "proofFile", "skeleton", "disproofSkeleton", "reductionFile", "reductionSkeleton"]) assert.equal(response[key], null);
    assert.equal(response.steps.length, 0);
  }
});

test("missing external scores do not rank as easiest tasks or proof-desk activity", async () => {
  const problems = [
    { id: "external", kind: "external", difficulty: 0, fame: 0, prizeUsd: 0 },
    { id: "hard", kind: "open", difficulty: 80, fame: 50, prizeUsd: 100 },
    { id: "easy", kind: "warmup", difficulty: 10, fame: 10, prizeUsd: 0 },
  ];
  const { search } = production("lib/catalog.ts", ["search"], {
    PROBLEMS: problems, BY_ID: new Map(problems.map((p) => [p.id, p])),
    catalogSearch: async () => problems.map((p) => p.id), prizeValue: (p) => p.prizeUsd,
  });
  for (const sort of ["easiest", "hardest", "prize", "active"]) {
    const result = await search({ sort, live: new Map([["external", 99], ["hard", 1]]) });
    assert.equal(result.items.at(-1).id, "external", sort);
  }
  assert.equal((await search({ sort: "easiest" })).items[0].id, "easy");
  assert.equal((await search({ sort: "hardest" })).items[0].id, "hard");
  assert.equal((await search({ kind: "external", sort: "easiest" })).total, 1);
});

test("LaTeX list excerpts show the question instead of document setup", () => {
  const { statementExcerpt } = production("lib/d1.ts", ["statementExcerpt"]);
  const latex = String.raw`% source notice
\documentclass{article}
\usepackage{fontspec}
\title{Repeated title}
\begin{document}
\maketitle
\section*{UnsolvedMath ID: 123}
\textbf{Source problem code:} catalogue entry
\subsection{Definitions and mathematical statement}
For every $n \in \mathbb{N}$, determine $f(n)$.`;
  const excerpt = statementExcerpt(latex, "latex");
  assert.ok(excerpt.startsWith("For every"));
  assert.ok(!/documentclass|fontspec|UnsolvedMath|catalogue entry/.test(excerpt));
  assert.ok(excerpt.includes(String.raw`\mathbb{N}`));
  assert.equal(statementExcerpt(String.raw`\documentclass{article}\usepackage{fontspec}`, "latex"), "");
  assert.equal(statementExcerpt("Plain question.", "text"), "Plain question.");
});

test("the production excerpt query joins multipart records in order", async (t) => {
  const database = new DatabaseSync(":memory:");
  t.after(() => database.close());
  database.exec("CREATE TABLE problem (id TEXT, part INTEGER, data TEXT, PRIMARY KEY (id, part))");
  const statement = String.raw`\documentclass{article}\begin{document}\section{Title}Is every $n$ valid?`;
  const data = JSON.stringify({ statement, statementFormat: "latex", sourceKey: "fixture", sourceMetadata: "x".repeat(20000) });
  const insert = database.prepare("INSERT INTO problem VALUES (?, ?, ?)");
  // Insert in reverse order to ensure the SQL's explicit ordering is necessary.
  for (let part = Math.ceil(data.length / 12000) - 1; part >= 0; part--) insert.run("long", part, data.slice(part * 12000, (part + 1) * 12000));
  const { excerpts } = production("lib/d1.ts", ["statementExcerpt", "excerpts"], {
    moBuckets: async () => new Map(),
    db: () => ({ prepare: (sql) => ({ bind: (...values) => ({ all: async () => ({ results: database.prepare(sql).all(...values) }) }) }) }),
  });
  assert.equal((await excerpts([{ id: "long", shard: 0 }], 1)).get("long"), "Is every $n$ valid?");
});

test("streaming and synchronous readers produce identical records and digest", async (t) => {
  const root = fixture(t, [record()]);
  assert.deepEqual(await loadImportsAsync(root), loadImports(root));
});

test("shards belong to one manifest and retain complete aggregate counts", async (t) => {
  const { root, dir } = shardedFixture(t);
  // A stale part left by an interrupted regeneration is not a second source.
  fs.writeFileSync(path.join(dir, "fixture.part-99999.jsonl.gz"), zlib.gzipSync("stale"));
  const asynchronous = await loadImportsAsync(root);
  assert.deepEqual(asynchronous, loadImports(root));
  assert.equal(asynchronous.manifests.length, 1);
  assert.equal(asynchronous.rowCount, 2);
  assert.deepEqual(asynchronous.rows.map((p) => p.sourceId), ["1", "2"]);
});

test("sharded readers validate compressed, per-part and aggregate payload checksums", async (t) => {
  for (const [location, field, expected] of [
    ["part", "compressedSha256", /archive compressed checksum mismatch/],
    ["part", "payloadSha256", /archive payload checksum mismatch/],
    ["part", "count", /archive count mismatch/],
    ["manifest", "payloadSha256", /payload checksum mismatch/],
  ]) {
    const { root, manifestPath, manifest } = shardedFixture(t);
    (location === "part" ? manifest.archives[1] : manifest)[field] = field === "count" ? 2 : "0".repeat(64);
    fs.writeFileSync(manifestPath, JSON.stringify(manifest));
    assert.throws(() => loadImports(root), expected);
    await assert.rejects(loadImportsAsync(root), expected);
  }
});

test("a shard manifest cannot read outside its source directory", async (t) => {
  const { root, manifestPath, manifest } = shardedFixture(t);
  manifest.archives[0].file = "../fixture.part-00001.jsonl.gz";
  fs.writeFileSync(manifestPath, JSON.stringify(manifest));
  assert.throws(() => loadImports(root), /invalid or duplicate archive path/);
  await assert.rejects(loadImportsAsync(root), /invalid or duplicate archive path/);
});

test("all committed imports satisfy the canonical schema and provenance rules", { skip: process.env.CATALOGUE_SKIP_CORPUS === "1" }, async () => {
  let count = 0;
  const imported = await loadImportsAsync(ROOT, { collect: false, onRecord: (p) => {
    assert.equal(p.kind, "external");
    assert.equal(p.verification.state, "unverified");
    count++;
  } });
  assert.ok(imported.manifests.length >= 9);
  assert.equal(imported.rowCount, imported.manifests.reduce((n, m) => n + m.importedCount, 0));
  assert.equal(count, imported.rowCount);
  assert.equal(imported.rows.length, 0);
});
