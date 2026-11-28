"""Exercise the import's scientific-status and identity boundaries against its retained source."""
import gzip
import importlib.util
import json
from pathlib import Path
import unittest
import tempfile
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/catalogue"))
from snapshot_artifacts import check_artifacts, source_payload
spec = importlib.util.spec_from_file_location("openai_import", ROOT / "scripts/catalogue/import_openai_math_manuscripts.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class ImportBoundaries(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = module.read_json(ROOT / "catalogue/snapshots/openai-math-manuscripts/inventory.json.gz")
        cls.catalogue, cls.rows, cls.manifest = module.build(cls.source)

    def test_rebuild_matches_published_catalogue(self):
        self.assertEqual(self.catalogue, json.loads((ROOT / "data/published/openai-math.json").read_text()))
        self.assertEqual({"source": self.catalogue["source"], "counts": self.catalogue["counts"]},
                         json.loads((ROOT / "data/published/openai-math-summary.json").read_text()))
        check_artifacts(ROOT, module.build_artifacts(self.catalogue, self.rows, self.manifest))
        actual = [json.loads(line) for line in source_payload(ROOT / "data/imported", module.SOURCE_KEY).decode().splitlines()]
        self.assertEqual(self.rows, actual)

    def test_every_source_artifact_retains_its_exact_observation_and_state(self):
        observations = {m["id"]: m for m in self.source["manuscripts"]}
        self.assertEqual(len(self.rows), len(observations))
        for row in self.rows:
            original = observations[row["sourceId"]]
            self.assertEqual(row["sourceMetadata"]["sourceObservation"], original)
            self.assertEqual(row["sourceStatus"], original["source_status"])
            self.assertEqual(row["researchStatus"], "claimed-solved" if original["active_catalogue_member"] else "archived")
            self.assertEqual(row["verification"]["state"], "unverified")
            self.assertEqual(row["verification"]["method"], "none")
            self.assertFalse(row["sourceMetadata"]["proofDispatchReady"])
            self.assertEqual(row["recordType"], "research-result")

    def test_import_cannot_promote_external_proof_claim_to_local_verification(self):
        altered = json.loads(json.dumps(self.source))
        altered["manuscripts"][0]["proof_verification"]["status"] = "verified"
        with self.assertRaisesRegex(ValueError, "local verification"):
            module.build(altered)

    def test_withdrawal_cannot_remain_an_active_published_claim(self):
        altered = json.loads(json.dumps(self.source))
        row = next(r for r in altered["manuscripts"] if r["active_catalogue_member"])
        row["source_status"] = "withdrawn"
        with self.assertRaisesRegex(ValueError, "mismatch"):
            module.build(altered)

    def test_evidence_cannot_drift_to_a_branch_or_another_repository(self):
        for bad_url in ["https://github.com/openai/math/blob/main/CONTENTS.md",
                        "https://github.com/example/other/blob/" + self.source["source"]["commit"] + "/CONTENTS.md"]:
            altered = json.loads(json.dumps(self.source))
            altered["families"][0]["source_catalogue_url"] = bad_url
            with self.assertRaisesRegex(ValueError, "pinned openai/math revision"):
                module.build(altered)

    def test_result_type_extension_preserves_other_kinds_and_is_idempotent(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "data").mkdir()
            (root / "catalogue").mkdir()
            (root / "scripts/catalogue").mkdir(parents=True)
            module.write_json(root / "data/catalogue-taxonomy.json", {"recordTypes": {"research-question": "Question"}, "keep": [1, 2]})
            module.write_json(root / "catalogue/taxonomy.json", {"kinds": {"exercise": "Exercise"}})
            code = root / "scripts/catalogue/academic_catalogue.py"
            code.write_text('KINDS = {\n    "research-question", "exercise",\n}\nKEEP = "unchanged"\n')
            changed = module.install_taxonomy(root)
            self.assertEqual(len(changed), 3)
            self.assertEqual(module.read_json(root / "data/catalogue-taxonomy.json")["keep"], [1, 2])
            self.assertIn('KEEP = "unchanged"', code.read_text())
            self.assertIn('"research-question", "exercise"', code.read_text())
            self.assertEqual(module.install_taxonomy(root), [])


if __name__ == "__main__":
    unittest.main()
