import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import { publicationQuery, searchPublications } from "../../lib/published-results-core.ts";

const catalogue = JSON.parse(readFileSync(new URL("../../data/published/openai-math.json", import.meta.url), "utf8"));
const query = (s = "") => publicationQuery(new URLSearchParams(s));

test("active publication counts come from unique records and preserve historical withdrawals", () => {
  const ids = new Set(catalogue.manuscripts.map((r) => r.id));
  assert.equal(ids.size, catalogue.manuscripts.length);
  assert.equal(catalogue.counts.activeManuscripts, catalogue.manuscripts.filter((r) => r.active).length);
  assert.equal(catalogue.counts.historicalArtifacts, catalogue.manuscripts.filter((r) => !r.active).length);
  assert.equal(catalogue.counts.families, catalogue.families.length);
  assert.equal(searchPublications(catalogue, query()).total, catalogue.counts.activeManuscripts);
  const withdrawn = searchPublications(catalogue, query("status=withdrawn"));
  assert.ok(withdrawn.total > 0, "upstream withdrawals must remain represented");
  assert.ok(withdrawn.rows.every((r) => !r.active && r.sourceStatus === "withdrawn"));
  assert.equal(searchPublications(catalogue, query("status=all&limit=100")).total, ids.size);
});

test("source Lean material never becomes a locally checked proof or solver credit", () => {
  assert.equal(catalogue.counts.locallyVerified, 0);
  const withLean = catalogue.manuscripts.filter((r) => r.hasAssociatedLean);
  assert.ok(withLean.length > 0);
  for (const row of catalogue.manuscripts) {
    assert.deepEqual(row.verification, { state: "not-run", certificate: null, checkedHere: false });
    for (const key of ["points", "solver", "handle", "pr_url", "outcome"]) assert.equal(key in row, false);
    assert.equal(row.active, row.sourceStatus === "published_claim");
  }
  assert.ok(searchPublications(catalogue, query("evidence=lean")).rows.every((r) => r.hasAssociatedLean));
  assert.ok(searchPublications(catalogue, query("evidence=manuscript")).rows.every((r) => !r.hasAssociatedLean));
});

test("family-level evidence remains scoped and all references resolve", () => {
  const families = new Map(catalogue.families.map((f) => [f.id, f]));
  const manuscripts = new Map(catalogue.manuscripts.map((p) => [p.id, p]));
  for (const p of catalogue.manuscripts) {
    for (const id of p.familyIds) assert.ok(families.has(id), `${p.id}: missing family ${id}`);
    for (const url of [p.sourceUrl, p.readmeUrl, ...p.pdfUrls, ...p.leanEvidence.documentationUrls].filter(Boolean)) {
      assert.equal(new URL(url).protocol, "https:");
      assert.ok(url.includes(catalogue.source.revision), `unpinned source link: ${url}`);
    }
    assert.equal(p.leanEvidence.association, p.hasAssociatedLean ? "family-level" : "none");
    if (p.hasAssociatedLean) assert.ok(p.leanEvidence.documentationUrls.length || p.leanEvidence.statementUrls.length || p.leanEvidence.configurationUrls.length || p.leanEvidence.formalizationCatalogueUrl,
      `source evidence must be reviewable: ${p.sourceId}`);
  }
  for (const family of families.values()) for (const id of family.manuscriptIds) assert.ok(manuscripts.has(id));
  // This family explicitly distinguishes the weaker formalized bound from the manuscript's stronger claim.
  const mub = families.get("266");
  assert.ok(mub?.leanEvidence.scope, "retain the upstream MUB scope documentation");
  assert.match(mub.leanEvidence.scope, /five|5/);
});

test("filters and pagination preserve the source collection without broadening malformed input", () => {
  assert.deepEqual(query("page=NaN&limit=Infinity").page, 1);
  assert.equal(query("page=-10&limit=0").limit, 25);
  assert.equal(query("limit=1000000").limit, 100);
  assert.equal(query("page=1.5").page, 1);
  assert.equal(query("status=solved").status, "active");
  const end = searchPublications(catalogue, query("page=1000000&limit=100"));
  assert.equal(end.query.page, end.pages);
  assert.ok(end.rows.length > 0 && end.rows.length <= 100);
  const discipline = catalogue.manuscripts.find((p) => p.active).disciplines[0];
  const found = searchPublications(catalogue, query(`discipline=${encodeURIComponent(discipline)}`));
  assert.ok(found.total > 0);
  assert.ok(found.rows.every((p) => p.disciplines.includes(discipline)));
  assert.equal(searchPublications(catalogue, query("q=__no_such_manuscript_8b62b4__")).total, 0);
});
