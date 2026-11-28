"""Prevent benchmark labels and solution sketches becoming acceptance claims.

These checks use the pinned Lean Eval source and run in normal unittest
discovery. They do not execute Lean or certify any mathematical proof.
"""
import copy
import importlib.util
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[2]


def module_from_file(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


importer = module_from_file("lean_eval_status_importer", ROOT / "scripts/catalogue/import_lean_sources.py")
projection = module_from_file("lean_eval_status_projection", ROOT / "scripts/catalogue/academic_catalogue.py")


class LeanEvalResearchStatusTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data, cls.meta = importer.load_snapshot(ROOT / "catalogue/snapshots/lean", "lean-eval")
        cls.rows, _ = importer.import_eval(cls.data, cls.meta, {})
        cls.by_source_id = {row["sourceId"]: row for row in cls.rows}

    def test_claim_is_not_promoted_to_accepted_result(self):
        manifest = self.data["manifests"]["hopf_s6_complex_structure"]
        self.assertIn("claimed", manifest["notes"])
        self.assertIn("correctness is not assumed", manifest["notes"])
        row = self.by_source_id["hopf_s6_complex_structure"]
        self.assertEqual(row["researchStatus"], "claimed-solved")
        self.assertEqual(row["sourceMetadata"]["sourceNotes"], manifest["notes"])
        self.assertIn(self.meta["revision"], row["sourceMetadata"]["primaryStatusEvidence"]["url"])

    def test_benchmark_labels_do_not_establish_research_acceptance(self):
        # An unaudited entry stays unassessed even when it has a solution sketch
        # and shares the benchmark group of well-established theorems.
        fixture = copy.deepcopy(self.data)
        source = copy.deepcopy(fixture["index"][0])
        source["id"] = "unreviewed_future_target"
        source["group"] = "formalization-evaluation"
        source["status"] = "active"
        fixture["index"] = [source]
        fixture["manifests"][source["id"]] = {
            "source": "A paper whose status has not been reviewed.",
            "informal_solution": "An author-supplied argument sketch.",
        }
        rows, _ = importer.import_eval(fixture, self.meta, {})
        self.assertEqual(rows[0]["researchStatus"], "unknown")
        fixture["index"][0]["status"] = "archived"
        archived, _ = importer.import_eval(fixture, self.meta, {})
        self.assertEqual(archived[0]["researchStatus"], "unknown")
        self.assertEqual(archived[0]["sourceStatus"], "archived")

    def test_projection_retains_claim_evidence_without_verification_claim(self):
        row = self.by_source_id["hopf_s6_complex_structure"]
        projected = projection.project_imported(row, self.meta, "pinned-test-fixture")
        self.assertEqual(projected["research"]["status"], "claimed-solved")
        self.assertIn(row["sourceMetadata"]["primaryStatusEvidence"]["url"], projected["research"]["evidenceUrls"])
        self.assertEqual(projected["verification"]["state"], "unverified")
        self.assertFalse(projected["formalization"]["compiled"])
        self.assertFalse(projected["formalization"]["proofDispatchReady"])

    def test_every_pinned_target_keeps_its_identity_and_stays_uncompiled(self):
        self.assertEqual(len(self.rows), len(self.data["index"]))
        self.assertEqual(set(self.by_source_id), {item["id"] for item in self.data["index"]})
        for row in self.rows:
            self.assertNotEqual(row["researchStatus"], "open")
            self.assertEqual(row["verification"]["state"], "unverified")
            self.assertFalse(row["sourceMetadata"]["formalization"]["compiled"])


if __name__ == "__main__":
    unittest.main()
