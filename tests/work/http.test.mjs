import assert from "node:assert/strict";
import fs from "node:fs";
import { createRequire } from "node:module";
import test from "node:test";
import vm from "node:vm";
import ts from "typescript";
import * as store from "../../lib/work-store-core.ts";

const require = createRequire(import.meta.url);
const logs = [];
// Load the complete production HTTP helper. Only its server-only marker and path alias are adapted.
// NextResponse itself is the installed implementation, not a replacement.
const source = fs.readFileSync(new URL("../../lib/work-http.ts", import.meta.url), "utf8");
const compiled = ts.transpileModule(source, { compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2022 } }).outputText;
const module = { exports: {} };
vm.runInNewContext(compiled, {
  module, exports: module.exports, require: (id) => id === "server-only" ? {} : id === "@/lib/work-store-core" ? store : require(id),
  Request, Response, URL, TextDecoder, Uint8Array,
  console: { error: (...values) => logs.push(values) },
}, { filename: "lib/work-http.ts" });
const { workBody, workString, workGuard, workJSON, workOptions } = module.exports;
const req = (body, type = "application/json") => new Request("http://localhost/api/work/claim", { method: "POST", headers: type == null ? {} : { "Content-Type": type }, body });
const rejects = (promise, code, status) => assert.rejects(promise, (error) => error instanceof store.WorkStoreError && error.code === code && error.status === status);

test("JSON request parsing accepts the exact media type with parameters and rejects lookalikes", async () => {
  for (const contentType of ["application/json", "Application/JSON; charset=utf-8", " application/json ; charset=UTF-8"]) {
    assert.equal((await workBody(req('{"track":"review"}', contentType))).track, "review");
  }
  for (const contentType of ["text/plain", "application/jsonp", "application/json-extra", "application/ld+json", null]) {
    await rejects(workBody(req("{}", contentType)), "json_body_required", 415);
  }
});

test("only valid UTF-8 JSON objects enter work handlers", async () => {
  for (const body of ["null", "[]", "12", '"text"', "true"]) await rejects(workBody(req(body)), "json_object_required", 400);
  await rejects(workBody(req("{")), "invalid_json", 400);
  await rejects(workBody(req(new Uint8Array([0xff]))), "invalid_json", 400);
  const empty = new Request("http://localhost/api/work/note", { method: "POST", headers: { "Content-Type": "application/json" } });
  await rejects(workBody(empty), "json_body_required", 400);
});

test("request size is measured in bytes, bounded while streaming, and over-limit reads are cancelled", async () => {
  assert.deepEqual(Object.keys(await workBody(req("{}" + " ".repeat(16_382)))), []);
  await rejects(workBody(req("{}" + " ".repeat(16_383))), "body_too_large", 413);
  await rejects(workBody(req(JSON.stringify({ text: "😀".repeat(5000) }))), "body_too_large", 413);
  let cancelled = false;
  const chunks = new ReadableStream({
    pull(controller) { controller.enqueue(new Uint8Array(9000).fill(32)); },
    cancel() { cancelled = true; },
  });
  const streaming = new Request("http://localhost/api/work/note", { method: "POST", headers: { "Content-Type": "application/json" }, body: chunks, duplex: "half" });
  await rejects(workBody(streaming), "body_too_large", 413);
  assert.equal(cancelled, true);
});

test("bounded string fields trim valid values and reject missing, empty, nonstring or overlong input", () => {
  assert.equal(workString({ agent: "  local-agent  " }, "agent", 30), "local-agent");
  assert.equal(workString({}, "agent", 30, "unspecified"), "unspecified");
  for (const value of [undefined, "", "  ", 42, ["agent"], "x".repeat(31)]) {
    assert.throws(() => workString({ agent: value }, "agent", 30), (error) => error.code === "invalid_agent" && error.status === 400);
  }
});

test("work responses and preflight prohibit caching and advertise JSON-only request headers", async () => {
  const response = workJSON({ stored: true }, 201);
  assert.equal(response.status, 201);
  assert.equal(response.headers.get("cache-control"), "no-store");
  assert.equal(response.headers.get("access-control-allow-origin"), "*");
  assert.equal(response.headers.get("access-control-allow-headers"), "Content-Type");
  assert.equal((await response.json()).stored, true);
  const options = workOptions();
  assert.equal(options.status, 204);
  assert.equal(options.headers.get("cache-control"), "no-store");
  assert.equal(options.headers.get("access-control-allow-methods"), "GET, POST, OPTIONS");
});

test("known reservation conflicts return stored:false and only the redacted public lease", async () => {
  const publicLease = { id: "public-id", problemId: "question-1", track: "review", handle: "reviewer", agent: "agent", createdAt: "2026-11-29T00:00:00.000Z", expiresAt: "2026-11-29T00:30:00.000Z" };
  const handler = workGuard(async () => { throw new store.WorkStoreError("work_reserved", 409, publicLease); });
  const response = await handler(req("{}"));
  assert.equal(response.status, 409);
  const body = await response.json();
  assert.deepEqual(body, { stored: false, error: "work_reserved", lease: publicLease });
  assert.ok(!JSON.stringify(body).includes("token"));
});

test("unexpected storage failures are never rendered as success or disclose raw exception details", async () => {
  const before = logs.length;
  const handler = workGuard(async () => { throw new Error("private-database-location-and-token"); });
  const response = await handler(req("{}"));
  assert.equal(response.status, 503);
  const text = await response.text();
  const body = JSON.parse(text);
  assert.equal(body.stored, false);
  assert.equal(body.error, "work_store_unavailable");
  assert.ok(body.hint.includes("without a reservation"));
  assert.ok(!text.includes("private-database-location-and-token"));
  assert.ok(!JSON.stringify(logs.slice(before)).includes("private-database-location-and-token"));
  assert.equal(response.headers.get("cache-control"), "no-store");
});

test("guard preserves a handler's explicit stored success without changing its status", async () => {
  const response = await workGuard(async () => workJSON({ stored: true, released: true }, 200))(req("{}"));
  assert.equal(response.status, 200);
  assert.deepEqual(await response.json(), { stored: true, released: true });
});
