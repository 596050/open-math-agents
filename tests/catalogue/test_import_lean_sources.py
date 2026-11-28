"""Regressions for the scientific and licensing boundaries of Lean imports.

These checks validate source pins and task semantics. They do not run Lean or
certify any imported statement or proof.
"""
from __future__ import annotations

import copy
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
SNAPSHOTS = ROOT / "catalogue/snapshots/lean"
SPEC = importlib.util.spec_from_file_location("lean_import", ROOT / "scripts/catalogue/import_lean_sources.py")
lean = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(lean)


def records(key):
    return [json.loads(line) for line in gzip.open(ROOT / "data/imported" / f"{key}.jsonl.gz", "rt")]


def all_keys(value):
    if isinstance(value, dict):
        for key, child in value.items():
            yield key
            yield from all_keys(child)
    elif isinstance(value, list):
        for child in value:
            yield from all_keys(child)


class LeanSnapshotBoundaries(unittest.TestCase):
    def test_snapshot_tampering_is_rejected_before_parsing(self):
        key = "lean-open-problems"
        meta = json.loads((SNAPSHOTS / f"{key}.snapshot.json").read_text())
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / f"{key}.snapshot.json").write_text(json.dumps(meta))
            (folder / meta["snapshotFile"]).write_bytes(gzip.compress(b'{"tampered":true}\n', mtime=0))
            with self.assertRaisesRegex(ValueError, "checksum mismatch"):
                lean.load_snapshot(folder, key)

    def test_all_imports_remain_unverified_and_have_pinned_sources(self):
        for key in lean.SOURCES:
            rows = records(key)
            payload = gzip.decompress((ROOT / "data/imported" / f"{key}.jsonl.gz").read_bytes())
            manifest = json.loads((ROOT / "data/imported" / f"{key}.manifest.json").read_text())
            self.assertEqual(hashlib.sha256(payload).hexdigest(), manifest["payloadSha256"], key)
            self.assertEqual(len(rows), manifest["importedCount"], key)
            self.assertEqual(len(rows), len({r["id"] for r in rows}), key)
            for row in rows:
                self.assertEqual(row["sourceRevision"], manifest["revision"], row["id"])
                self.assertRegex(row["sourceRevision"], r"^[0-9a-f]{40}$")
                self.assertEqual(row["verification"]["state"], "unverified", row["id"])
                f = row["sourceMetadata"].get("formalization")
                if f:
                    self.assertIs(f["compiled"], False, row["id"])
                    self.assertEqual(f["semanticAlignment"], "unreviewed", row["id"])

    def test_sorry_is_not_evidence_of_open_research_or_permission_to_copy(self):
        rows = records("lean-sorrydb")
        self.assertGreater(len(rows), 5000)
        self.assertTrue(any(r["recordType"] == "benchmark" for r in rows))
        forbidden = {"snippet", "goal", "goalPretty", "proof", "email", "authorEmail", "hashedEmail"}
        for row in rows:
            self.assertEqual(row["researchStatus"], "unknown")
            self.assertEqual(row["rights"]["mode"], "metadata-only")
            self.assertEqual(row["statement"], "")
            self.assertFalse(forbidden.intersection(all_keys(row["sourceMetadata"])), row["id"])
            self.assertEqual(row["sourceMetadata"]["taskAvailability"], "historical-snapshot-needs-recheck")
            self.assertRegex(row["sourceMetadata"]["upstreamTaskRevision"], r"^[0-9a-f]{40}$")

    def test_completed_tracker_results_are_excluded_without_relabelling_known_theorems(self):
        _, meta = lean.load_snapshot(SNAPSHOTS, "lean-mathlib1000")
        data = {"sourcePath": "docs/1000.yaml", "theorems": {
            "Q1": {"title": "Existing declaration", "decl": "Known.theorem"},
            "Q2": {"title": "Several declarations", "decls": ["Known.one", "Known.two"]},
            "Q3": {"title": "External formal proof", "url": "https://example.org/proof"},
            "Q4": {"title": "Known theorem without a formal statement"},
            "Q5": {"title": "Known theorem with a statement only", "statement": "Unproved.statement"},
        }}
        rows, _ = lean.import_mathlib1000(data, meta, {})
        self.assertEqual({r["sourceId"] for r in rows}, {"Q4", "Q5"})
        self.assertTrue(all(r["researchStatus"] == "solved" for r in rows))
        by_id = {r["sourceId"]: r for r in rows}
        self.assertEqual(by_id["Q4"]["sourceMetadata"]["formalization"]["stage"], "not-stated")
        self.assertEqual(by_id["Q5"]["sourceMetadata"]["formalization"]["stage"], "statement-available")

    def test_benchmark_lifecycle_never_becomes_mathematical_novelty(self):
        rows = records("lean-eval")
        self.assertEqual({r["sourceStatus"] for r in rows}, {"active", "archived", "draft"})
        for row in rows:
            self.assertEqual(row["recordType"], "benchmark")
            self.assertNotEqual(row["researchStatus"], "open")
            self.assertEqual(row["researchStatus"], "claimed-solved" if row["sourceId"] == "hopf_s6_complex_structure" else "unknown")
            self.assertEqual(row["sourceMetadata"]["taskAvailability"] == "active-in-source", row["sourceStatus"] == "active")

    def test_incomplete_millennium_targets_are_explicitly_unusable(self):
        by_id = {r["sourceId"]: r for r in records("lean-millennium")}
        for sid in ("hodge_conjecture", "yang_mills"):
            row = by_id[sid]
            self.assertEqual(row["researchStatus"], "open")
            self.assertEqual(row["sourceStatus"], "statement_incomplete")
            self.assertIs(row["sourceMetadata"]["statementUsableAsResearchTarget"], False)
            self.assertEqual(row["sourceMetadata"]["formalization"]["stage"], "statement-incomplete")
        self.assertEqual(by_id["riemann_hypothesis"]["researchStatus"], "solved")
        self.assertEqual(by_id["riemann_hypothesis"]["sourceStatus"], "open_problem")
        self.assertEqual(by_id["navier_stokes"]["researchStatus"], "claimed-solved")
        self.assertEqual(by_id["poincare"]["researchStatus"], "solved")
        self.assertTrue(all("canonicalProblemId" not in r for r in by_id.values()))

    def test_frozen_membership_is_not_inflated_into_new_open_problems(self):
        rows = records("lean-open-problems")
        self.assertEqual(len(rows), 4)
        self.assertEqual(sum(r["sourceMetadata"]["memberCount"] for r in rows), 762)
        for row in rows:
            self.assertEqual(row["recordType"], "benchmark")
            self.assertEqual(row["researchStatus"], "unknown")
            self.assertEqual(row["statement"], "")
            meta = row["sourceMetadata"]
            self.assertEqual(meta["memberCount"], len(meta["members"]))
            for member in meta["members"]:
                self.assertNotIn("canonicalProblemId", member)
                if member.get("relatedNativeProblemId"):
                    self.assertIn("Not an equivalence assertion", member["relationshipBasis"])
        personal = next(r for r in rows if r["sourceId"] == "personal_corresp")
        self.assertEqual(personal["sourceMetadata"]["underlyingSource"], "personal-correspondence")

    def test_proximity_targets_have_distinct_types_and_no_prize_amount_claim(self):
        rows = records("lean-proximity")
        self.assertEqual(len(rows), 4)
        declarations = set()
        for row in rows:
            meta = row["sourceMetadata"]
            declaration = meta["formalization"]["declaration"]
            declarations.add(declaration)
            self.assertIn(declaration.rsplit(".", 1)[1], row["statement"])
            self.assertEqual(row["statementFormat"], "lean")
            self.assertEqual(row["recordType"], "benchmark")
            self.assertEqual(row["researchStatus"], "unknown")
            self.assertNotIn("prize", row)
            self.assertIn("no numeric amount", meta["awardNote"])
            self.assertIn("neither the score nor a proof establishes full-protocol security", meta["scopeNote"])
        self.assertEqual(len(declarations), 4)

    def test_offline_regeneration_is_byte_stable(self):
        key = "lean-millennium"
        data, meta = lean.load_snapshot(SNAPSHOTS, key)
        rows, limitations = lean.IMPORTERS[key](data, meta, {})
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            lean.write_output(out, key, copy.deepcopy(rows), meta, limitations, len(rows))
            generated = (out / f"{key}.jsonl.gz").read_bytes()
            lean.write_output(out, key, list(reversed(copy.deepcopy(rows))), meta, limitations, len(rows))
            self.assertEqual(generated, (out / f"{key}.jsonl.gz").read_bytes())
            self.assertEqual(generated, (ROOT / "data/imported" / f"{key}.jsonl.gz").read_bytes())
            self.assertEqual(generated[4:8], b"\0\0\0\0")


if __name__ == "__main__":
    unittest.main()
