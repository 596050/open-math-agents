import gzip
import hashlib
import json
from pathlib import Path
import sys
import unittest


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "catalogue"))
import import_lean as importer


class LeanImportTests(unittest.TestCase):
    def test_comment_text_cannot_be_mistaken_for_a_declaration(self):
        text = '''/- def target : False := by sorry
/- nested comment -/
-/
namespace Example
-- def target : False := by sorry
def target : Prop := ∀ n : Nat, n = n

theorem helper : True := by trivial
end Example
'''
        target = importer.declaration(text, "target")
        self.assertEqual(target["declaration"], "Example.target")
        self.assertEqual(target["statement"], "def target : Prop := ∀ n : Nat, n = n")
        self.assertNotIn("helper", target["sourceText"])

    def test_theorem_target_keeps_all_quantifiers_without_claiming_its_sorry_is_a_proof(self):
        text = '''namespace Example
theorem question :
    ∀ n : Nat, 0 < n → P n := by
  intro n hn
  sorry

end Example
'''
        target = importer.declaration(text, "question")
        self.assertEqual(target["statement"], "theorem question :\n    ∀ n : Nat, 0 < n → P n")
        self.assertIn("sorry", target["sourceText"])

    def test_source_punctuation_does_not_merge_different_named_conjectures(self):
        self.assertNotEqual(importer.slug("n conjecture"), importer.slug("n! conjecture"))
        self.assertEqual(importer.slug("1/3–2/3 conjecture"), "1-3-2-3-conjecture")
        self.assertEqual(importer.slug("Erdős–Straus conjecture"), "erdos-straus-conjecture")

    def test_parentheses_in_source_urls_are_retained(self):
        cell = "[Artin conjecture (L-functions)](https://en.wikipedia.org/wiki/Artin_conjecture_(L-functions))"
        self.assertEqual(importer.index_references(cell), ["https://en.wikipedia.org/wiki/Artin_conjecture_(L-functions)"])

    def test_every_vendored_file_matches_its_pinned_source_hash(self):
        for key in importer.SOURCES:
            manifest = json.loads((ROOT / "data" / "imported" / f"{key}.manifest.json").read_text())
            for item in manifest["nativeFiles"]:
                content = (ROOT / manifest["nativeFilesRoot"] / item["path"]).read_bytes()
                self.assertEqual(hashlib.sha256(content).hexdigest(), item["sha256"])
                self.assertEqual(len(content), item["bytes"])

    def test_lean_sources_are_statements_and_stay_outside_local_verification(self):
        native = 0
        for key in importer.SOURCES:
            directory = ROOT / "data" / "imported"
            manifest = json.loads((directory / f"{key}.manifest.json").read_text())
            files = [item["file"] for item in manifest.get("archives", [])] or [f"{key}.jsonl.gz"]
            records = []
            for name in files:
                with gzip.open(directory / name, "rt") as stream:
                    records.extend(json.loads(line) for line in stream)
            for record in records:
                self.assertEqual(record["verification"]["state"], "unverified")
                self.assertNotEqual(record["formalization"]["availability"], "proof")
                if record["formalization"]["availability"] == "statement":
                    native += 1
                    self.assertTrue(record["formalization"]["targets"])
                    self.assertTrue(record["formalization"]["files"])
                    self.assertEqual(record["formalization"]["review"], "unreviewed")
                else:
                    self.assertEqual(record["statement"], "")
                    self.assertEqual(record["rights"]["mode"], "metadata-only")
                if key == "equational-theories":
                    self.assertFalse(record["sourceMetadata"]["sourceEntry"]["proven"])
                    self.assertEqual(record["researchStatus"], "unknown")
                    self.assertEqual(record["recordType"], "formalization-task")
        self.assertEqual(native, 48)


if __name__ == "__main__":
    unittest.main()
