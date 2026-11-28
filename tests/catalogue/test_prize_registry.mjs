import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";
import vm from "node:vm";
import ts from "typescript";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../..");
const NOW = new Date("2026-11-28T12:00:00Z");

// Evaluate the production registry with controlled JSON input and no app/runtime imports.
function registry(offers) {
  const filename = "lib/prize-registry.ts";
  const javascript = ts.transpileModule(fs.readFileSync(path.join(ROOT, filename), "utf8"), {
    compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2022 },
  }).outputText;
  const exports = {};
  vm.runInNewContext(javascript, {
    exports, console,
    require(name) {
      assert.equal(name, "@/catalogue/prizes.json");
      return { default: { checkedAt: "2026-11-28", offers } };
    },
  }, { filename });
  return exports;
}

// Select the actual prize/card functions; fixtures supply the unrelated catalog dependencies.
function catalog(prizes) {
  const filename = "lib/catalog.ts";
  const source = fs.readFileSync(path.join(ROOT, filename), "utf8");
  const names = ["CLAY", "CLAY_RULES", "prizeOf", "prizeValue", "toCard"];
  const ast = ts.createSourceFile(filename, source, ts.ScriptTarget.Latest, true, ts.ScriptKind.TS);
  const selected = ast.statements.filter((node) =>
    (ts.isFunctionDeclaration(node) && names.includes(node.name?.text)) ||
    (ts.isVariableStatement(node) && node.declarationList.declarations.some((d) => ts.isIdentifier(d.name) && names.includes(d.name.text))),
  );
  const javascript = ts.transpileModule(selected.map((node) => node.getText(ast)).join("\n"), {
    compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2022 },
  }).outputText;
  const exports = {};
  vm.runInNewContext(javascript, {
    exports, console, THIRD_PARTY: { prizes: {} }, texPlain: (text) => text,
    offersForProblem: prizes.offersForProblem,
    offerIsOpen: (offer) => prizes.offerIsOpen(offer, NOW),
  }, { filename });
  return exports;
}

function offer(id, problemId, patch = {}) {
  return {
    id, title: id, sponsor: "Test sponsor", problemIds: [problemId],
    amount: { value: 500, currency: "USD", scope: "per-problem", display: "$500" },
    availability: "open", eligibility: { scope: "global", summary: "Worldwide under the sponsor's rules.", evidenceUrls: [] },
    deadline: null, deadlineNote: "No fixed deadline.", conditions: ["The complete problem and sponsor review are required."],
    rulesUrl: "https://example.org/rules", evidenceUrls: ["https://example.org/rules"], checkedAt: "2026-11-28", notes: [],
    ...patch,
  };
}

function problem(id, patch = {}) {
  return { id, title: id, source: "Test", kind: "open", researchStatus: "open", disciplines: ["mathematics"],
    recordType: "research-question", fields: [], difficulty: 50, prize: "$999999", ...patch };
}

test("inactive or claimed sponsor offers cannot revive through legacy prize badges or Clay fallback", () => {
  const id = "ComplexityTheory.P_ne_NP";
  for (const availability of ["claimed", "closed", "awarded", "paused", "unconfirmed"]) {
    const api = catalog(registry([offer("offer", id, { availability })]));
    const p = problem(id);
    assert.equal(api.prizeOf(p), null, availability);
    assert.equal(api.prizeValue(p), 0, availability);
    assert.equal(api.toCard(p).prize, null, availability);
    assert.equal(p.prize, "$999999", "raw source metadata remains available unchanged");
  }
});

test("a scientific solution claim suppresses an otherwise open cash badge", () => {
  const api = catalog(registry([offer("offer", "problem")]));
  for (const researchStatus of ["solved", "proved", "disproved", "refuted", "claimed-solved"]) {
    const p = problem("problem", { researchStatus });
    assert.equal(api.prizeOf(p), null, researchStatus);
    assert.equal(api.toCard(p).prize, null, researchStatus);
  }
  assert.equal(api.prizeOf(problem("problem", { claim: { summary: "Proof announced; review pending." } })), null);
  assert.equal(api.prizeOf(problem("problem")).label, "$500");
});

test("date-only deadlines include the entire UTC date and expired/invalid deadlines are excluded", () => {
  const api = registry([]);
  const p = offer("date", "problem", { deadline: "2026-11-28" });
  assert.equal(api.offerIsOpen(p, new Date("2026-11-28T00:00:00Z")), true);
  assert.equal(api.offerIsOpen(p, new Date("2026-11-28T23:59:59.999Z")), true);
  assert.equal(api.offerIsOpen(p, new Date("2026-11-29T00:00:00Z")), false);
  assert.equal(api.offerIsOpen({ ...p, deadline: "2026-11-28T11:59:59Z" }, NOW), false);
  assert.equal(api.offerIsOpen({ ...p, deadline: "invalid-date" }, NOW), false);
  assert.equal(api.offerIsOpen({ ...p, availability: "closed", deadline: "2099-01-01" }, NOW), false);
});

test("worldwide/open filtering requires explicit global eligibility and an unexpired offer", () => {
  const offers = [
    offer("worldwide", "a"),
    offer("unspecified", "b", { eligibility: { scope: "unspecified", summary: "No geographical limit found.", evidenceUrls: [] } }),
    offer("restricted", "c", { eligibility: { scope: "restricted", summary: "Residents only.", evidenceUrls: [] } }),
    offer("expired", "d", { deadline: "2026-11-27" }),
    offer("under-review", "e", { availability: "claimed" }),
  ];
  const api = registry(offers);
  assert.deepEqual(Array.from(api.currentPrizeOffers({ globalOnly: true, status: "open", at: NOW }), (o) => o.id), ["worldwide"]);
  assert.equal(api.currentPrizeOffers({ status: "all", at: NOW }).length, offers.length);
  assert.equal(api.currentPrizeOffers({ status: "claimed", at: NOW })[0].id, "under-review");
});

test("only per-problem USD offers contribute a comparable numeric prize value", () => {
  const amounts = [
    ["usd", { value: 500, currency: "USD", scope: "per-problem", display: "$500" }, 500],
    ["pool", { value: 1000000, currency: "USD", scope: "shared-pool", display: "$1,000,000 shared pool" }, 0],
    ["gbp", { value: 1000, currency: "GBP", scope: "per-problem", display: "£1,000" }, 0],
    ["variable", { value: null, currency: "USD", scope: "variable", display: "Discretionary amount" }, 0],
  ];
  const api = catalog(registry(amounts.map(([id, amount]) => offer(id, id, { amount }))));
  for (const [id, amount, expected] of amounts) {
    assert.equal(api.prizeValue(problem(id)), expected, id);
    assert.equal(api.prizeOf(problem(id)).label, amount.display, id);
  }
});

test("Erdős variants inherit offer availability without changing their own mathematical status", () => {
  const api = catalog(registry([
    offer("erdos-97", "Erdos97.erdos_97", { availability: "closed" }),
    offer("erdos-601", "Erdos601.erdos_601", { availability: "unconfirmed" }),
    offer("erdos-123", "Erdos123.erdos_123"),
  ]));
  for (const id of ["Erdos97.erdos_97.variants.k_equidistant", "Erdos601.erdos_601.variants.universal"]) {
    const p = problem(id);
    assert.equal(api.prizeOf(p), null);
    assert.equal(api.toCard(p).prize, null);
    assert.equal(p.researchStatus, "open", "A settled main question does not decide a different variant");
  }
  const p = problem("Erdos123.erdos_123.variants.special_case");
  assert.equal(api.prizeValue(p), 0);
  assert.match(api.prizeOf(p).label, /original problem/);
  assert.match(api.prizeOf(p).claim, /does not independently qualify/);
  assert.equal(api.prizeValue(problem("Erdos123.erdos_123")), 500);
});

test("the committed registry suppresses the observed stale 97/601 source badges", () => {
  const data = JSON.parse(fs.readFileSync(path.join(ROOT, "catalogue/prizes.json"), "utf8"));
  const prizes = registry(data.offers), api = catalog(prizes);
  for (const id of ["Erdos97.erdos_97.variants.k_equidistant", "Erdos601.erdos_601.variants.omega_1_omega_plus_2", "Erdos601.erdos_601.variants.universal"]) {
    assert.ok(prizes.offersForProblem(id).length > 0);
    assert.equal(api.toCard(problem(id)).prize, null, id);
  }
});
