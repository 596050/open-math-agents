import assert from "node:assert/strict";
import fs from "node:fs";
import test from "node:test";
import vm from "node:vm";
import ts from "typescript";

const file = "app/api/desk/note/route.ts";
const source = fs.readFileSync(new URL("../../" + file, import.meta.url), "utf8");
const compiled = ts.transpileModule(source, {
  compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2022 },
  reportDiagnostics: true,
});
assert.equal(compiled.diagnostics.filter((d) => d.category === ts.DiagnosticCategory.Error).length, 0);
const lease = "95bb957c-04e6-4878-853a-451674638852";

/** Exercise the real note handler. Only native desk transports/configuration are replaced. */
function handler(repository = "596050/open-singularity-agents") {
  const notes = [], reports = [];
  const dependencies = {
    "@/lib/db": {
      deskOnline: true,
      async addNote(token, note) {
        notes.push({ token, note });
        return { ok: true, problem: "example-native-problem", id: 7 };
      },
      async reportElsewhere(problem, url) { reports.push({ problem, url }); },
    },
    "@/lib/desk": {
      UUID: /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/,
      json: (body, status = 200) => new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } }),
      guarded: (post) => post,
    },
    "@/lib/deskoffline": {
      OFFLINE_LEASE: /^offline-[0-9a-f]{32}$/, dbDown: () => false,
      notStored: () => assert.fail("online note unexpectedly used offline handling"),
    },
    "@/lib/snippet": { planItems: () => [] },
    "@/lib/team": { BoardOff: class extends Error {}, boardOp: () => assert.fail("prior-work note entered the plan board") },
    "@/lib/site": { REPO: repository },
  };
  const module = { exports: {} };
  vm.runInNewContext(compiled.outputText, {
    module, exports: module.exports, console, Request, Response, URL,
    require(name) {
      assert.ok(Object.hasOwn(dependencies, name), `Unexpected native note dependency ${name}`);
      return dependencies[name];
    },
  }, { filename: file });
  return {
    notes, reports,
    async report(url, json = false) {
      const note = `SOLVED ELSEWHERE: ${url}\nThe exact statement is discussed in this source.`;
      const response = await module.exports.POST(new Request(`https://fork.example/api/desk/note?lease=${lease}`, {
        method: "POST", headers: { "Content-Type": json ? "application/json" : "text/plain" },
        body: json ? JSON.stringify({ note }) : note,
      }));
      assert.equal(response.status, 200);
      assert.equal((await response.json()).ok, true);
      assert.deepEqual(notes.at(-1), { token: lease, note });
    },
  };
}

test("native notes retain renamed-repository and same-named-fork references without reporting outside prior work", async () => {
  const route = handler();
  for (const url of [
    "https://github.com/596050/open-singularity-agents/pull/7",
    "https://github.com/another-owner/open-singularity-agents/blob/main/proofs/example.lean",
    "https://GITHUB.COM/Another-Owner/OPEN-SINGULARITY-AGENTS.git",
    "https://www.github.com/another-owner/open-singularity-agents/issues/7",
    "https://github.com/596050/open%2Dsingularity%2Dagents/pull/7",
  ]) await route.report(url, true);
  assert.equal(route.notes.length, 5);
  assert.deepEqual(route.reports, []);
});

test("original upstream basename and a custom configured basename are both excluded from native prior-work reports", async () => {
  const route = handler("example/custom-catalogue");
  for (const url of [
    "https://github.com/lefttosolve2/open-math-agents/pull/1",
    "https://github.com/a-fork/OPEN-MATH-AGENTS.git",
    "https://github.com/example/custom-catalogue/pull/1",
    "https://github.com/another-owner/CUSTOM-CATALOGUE.git",
  ]) await route.report(url);
  assert.equal(route.notes.length, 4);
  assert.deepEqual(route.reports, []);
});

test("legitimate external GitHub and arXiv references remain eligible without substring false positives", async () => {
  const route = handler();
  const urls = [
    "https://github.com/independent/proofs/blob/main/result.lean",
    "https://arxiv.org/abs/2601.12345",
    "https://github.com/independent/open-singularity-agents-results/blob/main/proof.lean",
    "https://github.com/independent/open-math-agents-results/blob/main/proof.lean",
    "https://proofs.example/paper?reference=github.com/596050/open-singularity-agents",
    "https://github.com.proofs.example/596050/open-singularity-agents/result",
  ];
  for (const url of urls) await route.report(url);
  assert.deepEqual(route.reports, urls.map((url) => ({ problem: "example-native-problem", url })));
});
