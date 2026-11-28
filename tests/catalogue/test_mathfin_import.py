#!/usr/bin/env python3
"""Semantic regression checks for the pinned MathFin catalogue import."""
import copy
import gzip
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("mathfin_import", ROOT / "scripts/catalogue/import_mathfin.py")
import_mathfin = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(import_mathfin)


class MathFinImportTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data, cls.meta = import_mathfin.load_snapshot(ROOT / "catalogue/snapshots/mathfin")
        cls.rows = import_mathfin.import_records(cls.data, cls.meta)
        cls.by_id = {r["sourceId"]: r for r in cls.rows}

    def test_maintained_json_overrides_stale_readme_counts(self):
        self.assertEqual(len(self.rows), 18)
        self.assertEqual(sum(r["researchStatus"] == "open" for r in self.rows), 13)
        self.assertEqual(sum(r["researchStatus"] == "claimed-solved" for r in self.rows), 3)
        self.assertEqual(self.by_id["MF-OP-014"]["researchStatus"], "claimed-solved")
        self.assertEqual(self.by_id["MF-OP-014"]["sourceStatus"], "resolution_reported")

    def test_partial_proofs_do_not_settle_general_mixability_question(self):
        row = self.by_id["MF-OP-016"]
        self.assertEqual(row["researchStatus"], "open")
        self.assertEqual(len(row["sourceMetadata"]["partialResultDeclarations"]), 2)
        self.assertEqual(row["sourceMetadata"]["formalization"]["declarations"], ["MathFinFrontier.uniform_convex_completelyMixable"])
        self.assertEqual(row["sourceMetadata"]["sourceProofAvailability"], "statement-only")

    def test_readiness_and_referee_evidence_do_not_create_local_verification(self):
        for sid in ["MF-OP-008", "MF-OP-016", "MF-OP-017"]:
            row = self.by_id[sid]
            self.assertEqual(row["sourceMetadata"]["sourceRecord"]["review"]["referee"]["verdict"], "faithful")
            self.assertEqual(row["verification"]["state"], "unverified")
            self.assertFalse(row["sourceMetadata"]["formalization"]["compiled"])
        self.assertEqual(self.by_id["MF-OP-001"]["sourceMetadata"]["sourceLeanStatementStatus"], "blocked")
        self.assertEqual(self.by_id["MF-OP-001"]["sourceMetadata"]["formalization"]["stage"], "informal-statement")
        self.assertTrue(self.by_id["MF-OP-003"]["sourceMetadata"]["singlePropositionRequired"])

    def test_evidence_date_is_not_refreshed_by_retrieval(self):
        meta = self.by_id["MF-OP-009"]["sourceMetadata"]
        original = meta["sourceRecord"]["review"]
        self.assertEqual(meta["primaryStatusCheckedAt"], original["checked_at"])
        self.assertEqual(meta["latestOpennessEvidenceDate"], original["latest_openness_evidence_date"])
        self.assertNotEqual(meta["latestOpennessEvidenceDate"], meta["retrievedAt"])

    def test_unknown_status_cannot_be_silently_normalized(self):
        data = copy.deepcopy(self.data)
        document = json.loads(data["sourceFiles"][import_mathfin.SOURCE_PATH])
        document["problems"][0]["mathematical_status"] = "withdrawn"
        data["sourceFiles"][import_mathfin.SOURCE_PATH] = json.dumps(document)
        with self.assertRaisesRegex(ValueError, "Unmapped research status"):
            import_mathfin.import_records(data, self.meta)

    def test_output_is_reproducible(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder)
            import_mathfin.write_output(output, self.rows, self.meta)
            before = {p.name: p.read_bytes() for p in output.iterdir()}
            import_mathfin.write_output(output, self.rows, self.meta)
            self.assertEqual(before, {p.name: p.read_bytes() for p in output.iterdir()})
            rows = [json.loads(line) for line in gzip.decompress(before["formal-mathfin.jsonl.gz"]).splitlines()]
            self.assertEqual(len(rows), 18)

    def test_common_sync_arguments_reproduce_reviewed_artifacts(self):
        # sync.py supplies --snapshots and one --source per selected source.
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder)
            result = subprocess.run([
                sys.executable, str(ROOT / "scripts/catalogue/import_mathfin.py"),
                "--snapshots", str(ROOT / "catalogue/snapshots/mathfin"),
                "--source", "formal-mathfin", "--output-dir", str(output),
            ], text=True, capture_output=True, check=True)
            self.assertEqual(json.loads(result.stdout)["sourceKey"], "formal-mathfin")
            for filename in ("formal-mathfin.jsonl.gz", "formal-mathfin.manifest.json"):
                self.assertEqual((output / filename).read_bytes(), (ROOT / "data/imported" / filename).read_bytes())


if __name__ == "__main__":
    unittest.main()
