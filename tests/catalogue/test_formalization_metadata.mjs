import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";
import vm from "node:vm";
import ts from "typescript";
import { formalizationAvailabilityOf, formalizationOf, standardizeProblem } from "../../scripts/catalogue/standardize.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../..");

// Read the actual card-generation expression without running the full web build.
function cardAvailability() {
  const filename = "scripts/build_data.mjs";
  const ast = ts.createSourceFile(filename, fs.readFileSync(path.join(ROOT, filename), "utf8"), ts.ScriptTarget.Latest, true, ts.ScriptKind.JS);
  const node = ast.statements.find((statement) => ts.isVariableStatement(statement) && statement.declarationList.declarations.some((d) => ts.isIdentifier(d.name) && d.name.text === "availabilityOf"));
  assert.ok(node, "Card builder must define its formalization availability projection");
  const context = { formalizationAvailabilityOf };
  vm.runInNewContext(node.getText(ast) + "; result = availabilityOf;", context, { filename });
  return context.result;
}

const sourceUrl = "https://github.com/example/source/blob/aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa/Proofs/Target.lean#L12";
const missingProof = () => ({
  id: "ext-lean-sorrydb-fixture", kind: "external", sourceKey: "lean-sorrydb",
  statement: "", lean: "", statementFormat: "text", recordType: "formalization-task", sourceUrl,
  rights: { mode: "metadata-only", license: "Source project terms vary" },
  sourceMetadata: {
    taskAvailability: "historical-snapshot-needs-recheck",
    formalization: { format: "lean4", stage: "statement-available", file: "Proofs/Target.lean",
      declaration: null, declarations: [], toolchain: "leanprover/lean4:v4.24.0", sourceUrl,
      compiled: false, semanticAlignment: "unreviewed" },
  },
});

test("metadata-only SorryDB locations appear in Lean-statement filters without embedding source text or admitting proof work", () => {
  const p = missingProof();
  p.sourceMetadata.formalization.statement = "unlicensed source target text";
  p.sourceMetadata.formalization.goal = "unlicensed source goal text";
  const result = standardizeProblem(p);
  assert.equal(cardAvailability()(p), "statement");
  assert.equal(result.formalization.availability, "statement");
  assert.equal(result.formalization.language, "Lean 4");
  assert.equal(result.formalization.toolchain, "leanprover/lean4:v4.24.0");
  assert.deepEqual(result.formalization.files, [{ path: "Proofs/Target.lean", url: sourceUrl, role: "statement" }]);
  assert.deepEqual(result.formalization.targets, []);
  assert.equal(result.problemSpec.statement.text, null);
  assert.equal(result.problemSpec.statement.extraction, "link-only");
  assert.equal(result.problemSpec.resolution.localVerifier, null);
  assert.equal(result.formalization.compiled, false);
  assert.equal(result.formalization.proofDispatchReady, false);
  assert.equal(result.formalization.review, "unreviewed");
  assert.equal(result.formalization.registration, "source-only");
  assert.ok(!JSON.stringify(result).includes("unlicensed source"));
});

test("incomplete Millennium Lean targets retain repair flags and do not imply headline equivalence", () => {
  const p = missingProof();
  p.id = "ext-lean-millennium-hodge_conjecture";
  p.sourceKey = "lean-millennium";
  p.rights = { mode: "full-text", license: "Apache-2.0" };
  p.sourceMetadata.statementUsableAsResearchTarget = false;
  p.sourceMetadata.relationNote = "Alternative formulation; no canonical equivalence has been established.";
  Object.assign(p.sourceMetadata.formalization, {
    stage: "statement-incomplete", declaration: "MillenniumHodge.ClayHodge",
    declarations: ["MillenniumHodge.ClayHodge"], compiled: true, semanticAlignment: "verified",
  });
  const result = standardizeProblem(p);
  assert.equal(cardAvailability()(p), "statement");
  assert.equal(result.formalization.sourceStage, "statement-incomplete");
  assert.equal(result.formalization.statementIncomplete, true);
  assert.equal(result.formalization.statementUsableAsResearchTarget, false);
  assert.deepEqual(result.formalization.targets, [{ declaration: "MillenniumHodge.ClayHodge", role: "statement" }]);
  assert.equal(result.formalization.compiled, false, "Upstream assertions never become a local compilation claim");
  assert.equal(result.formalization.semanticAlignment, "unreviewed");
  assert.equal(result.formalization.proofDispatchReady, false);
  assert.equal(result.problemSpec.resolution.localVerifier, null);
  assert.match(result.formalization.scopeNote, /incomplete target/);
  assert.match(result.formalization.scopeNote, /no canonical equivalence/);
});

test("a Lean format label alone does not claim that a missing tracker theorem is stated", () => {
  const p = missingProof();
  p.sourceMetadata.formalization.stage = "not-stated";
  p.sourceMetadata.formalization.file = null;
  assert.equal(cardAvailability()(p), "none");
  assert.equal(formalizationOf(p).availability, "none");
  p.sourceMetadata.formalization = { sourceLanguage: "TPTP", readiness: "precise-specification" };
  assert.equal(cardAvailability()(p), "none", "A different formal logic is not a Lean statement");
});

test("source proof availability and existing registered statements retain their separate meanings", () => {
  const supplied = { kind: "external", formalization: { language: "Lean 4", availability: "proof", targets: [], files: [], review: "source-claim" } };
  assert.equal(cardAvailability()(supplied), "proof");
  assert.equal(formalizationOf(supplied).review, "unreviewed");
  const native = { id: "Known.target", kind: "known", decl: "Known.target", lean: "theorem target : True", file: "Known.lean" };
  assert.equal(cardAvailability()(native), "statement");
  assert.equal(formalizationOf(native).registration, "existing-lean-desk");
});
