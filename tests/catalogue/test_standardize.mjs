import test from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { standardizeProblem } from "../../scripts/catalogue/standardize.mjs";
import { loadImportsAsync } from "../../scripts/catalogue/load_imports.mjs";

test("normalization does not invent a goal or omit unknown hypotheses", () => {
  const s = standardizeProblem({ kind: "external", title: "An ambiguous research question", statement: "", sourceUrl: "https://example.org/problem" });
  assert.equal(s.problemSpec.statement.text, null);
  assert.equal(s.problemSpec.statement.extraction, "link-only");
  assert.equal(s.problemSpec.assumptions.state, "not-extracted");
  assert.equal(s.problemSpec.goal.text, null);
  assert.equal(s.problemSpec.resolution.localVerifier, null);
  assert.equal(s.formalization.availability, "none");
});

test("a registered Lean statement retains its exact quantified target and pinned context", () => {
  const lean = "theorem target (n : Nat) (h : n > 2) : n + 1 > 3 := by\n  sorry";
  const s = standardizeProblem({ kind: "open", decl: "Example.target", lean, module: "Example", file: "Example.lean" }, {
    upstream: "https://github.com/example/formal", upstreamCommit: "a".repeat(40),
  });
  assert.equal(s.formalization.targets[0].statement, lean);
  assert.equal(s.formalization.targets[0].declaration, "Example.target");
  assert.equal(s.formalization.files[0].url, `https://github.com/example/formal/blob/${"a".repeat(40)}/Example.lean`);
  assert.equal(s.problemSpec.assumptions.state, "embedded-in-formal-statement");
  assert.equal(s.problemSpec.resolution.localVerifier, "existing-lean-desk");
});

test("source-provided proofs retain selected scope without acquiring a local verifier", () => {
  const p = { kind: "external", researchStatus: "solved", formalization: { language: "Lean 4", availability: "proof", scope: "selected-statements", review: "unreviewed", targets: [{ declaration: "SpecialCase.main" }], files: [] } };
  const s = standardizeProblem(p);
  assert.equal(s.formalization.scope, "selected-statements");
  assert.equal(s.formalization.availability, "proof");
  assert.equal(s.formalization.review, "unreviewed");
  assert.equal(s.problemSpec.resolution.localVerifier, null);
  assert.equal(p.researchStatus, "solved");
});

test("the actual standard projection satisfies JSON Schema across every source and formalization class", async () => {
  const root = fileURLToPath(new URL("../../", import.meta.url));
  const examples = [], seen = new Set();
  await loadImportsAsync(root, { collect: false, onRecord: (p) => {
    const key = `${p.sourceKey}/${p.rights.mode}/${p.formalization?.availability ?? "none"}`;
    if (!seen.has(key)) { seen.add(key); examples.push({ ...p, ...standardizeProblem(p) }); }
  } });
  assert.ok(examples.length >= 27);
  const checked = spawnSync("python3", ["-c", "import json,sys,jsonschema; schema=json.load(open(sys.argv[1])); validator=jsonschema.Draft202012Validator(schema); rows=json.load(sys.stdin); [validator.validate(row) for row in rows]; print(len(rows))", `${root}/data/schemas/problem.schema.json`], { input: JSON.stringify(examples), encoding: "utf8", maxBuffer: 2 * 1024 * 1024 });
  assert.equal(checked.status, 0, checked.stderr);
  assert.equal(Number(checked.stdout.trim()), examples.length);
});
