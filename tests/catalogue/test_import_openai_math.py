"""Verify complete family indexing and source/proof-role boundaries."""
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("openai_math_import", ROOT / "scripts/catalogue/import_openai_math.py")
adapter = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(adapter)


class FamilyParserTests(unittest.TestCase):
    def test_nonconsecutive_ids_and_html_anchors_preserve_family_units(self):
        contents = """**2 manuscripts covering 2 result families.**
<td>**001. First result.** A source assertion.</td>
<td>&emsp;[First paper](preprints/first/paper.pdf) The abstract.</td>
<td><a name="family-380"></a>**380. Last result.** A second assertion.</td>
<td>&emsp;[Companion paper](preprints/last/paper.pdf) Lemmas support this result.</td>"""
        families = adapter.families_from_contents(contents)
        self.assertEqual([f["familyId"] for f in families], ["001", "380"])
        self.assertEqual([len(f["manuscripts"]) for f in families], [1, 1])
        with self.assertRaises(ValueError):
            adapter.families_from_contents(contents.replace("2 manuscripts", "3 manuscripts"))

    def test_repository_relative_links_cannot_escape(self):
        self.assertEqual(adapter.normalize_relative("lean/docs/003.md", "../ComparatorChallenges/X.lean"), "lean/ComparatorChallenges/X.lean")
        with self.assertRaises(ValueError):
            adapter.normalize_relative("lean/docs/003.md", "../../../outside")


class SourceSnapshotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads((ROOT / "data/imported/openai-math.manifest.json").read_text())
        files = [part["file"] for part in cls.manifest.get("archives", [])] or ["openai-math.jsonl.gz"]
        cls.rows = [json.loads(line) for name in files for line in gzip.decompress((ROOT / "data/imported" / name).read_bytes()).decode().splitlines()]
        cls.provenance = json.loads((ROOT / "corpus/solved/openai-math/provenance.json").read_text())

    def test_all_families_and_manuscripts_are_indexed_once(self):
        self.assertEqual(len(self.rows), 375)
        self.assertEqual(len({r["id"] for r in self.rows}), 375)
        papers = [p["path"] for r in self.rows for p in r["sourceMetadata"]["manuscripts"]]
        self.assertEqual(len(papers), 730)
        self.assertEqual(len(set(papers)), 730)
        self.assertTrue(all(r["sourceRevision"] == self.manifest["sourceRevision"] for r in self.rows))

    def test_solved_source_category_does_not_certify_proofs(self):
        self.assertTrue(all(r["researchStatus"] == "solved" and r["recordType"] == "research-question" for r in self.rows))
        self.assertTrue(all(r["verification"]["state"] == "unverified" for r in self.rows))
        self.assertTrue(all(r["sourceMetadata"]["formalization"]["review"]["status"] == "unchecked" for r in self.rows))
        self.assertTrue(all(r["formalization"]["review"] == "unreviewed" for r in self.rows))
        self.assertTrue(all(r["formalization"]["scope"] != "full-source-question" for r in self.rows))
        self.assertEqual(sum(r["formalization"]["availability"] == "none" for r in self.rows), 127)

    def test_statement_placeholders_and_solution_implementations_remain_distinct(self):
        row = next(r for r in self.rows if r["sourceId"] == "003")
        statements = [t["statement"] for t in row["formalization"]["targets"] if t.get("statement")]
        self.assertTrue(any("import Mathlib" in s and "sorry" in s for s in statements))
        files = row["formalization"]["files"]
        self.assertTrue(any(f["role"] == "statement" and "ComparatorChallenges" in f["path"] for f in files))
        self.assertTrue(any(f["role"] == "solution" and "Nonvanishing.lean" in f["path"] for f in files))
        self.assertTrue(any(f["role"] == "context" and f["path"].endswith("upstream/lean") for f in files))

    def test_every_declared_main_target_is_retained_even_when_scope_links_changed(self):
        targets = {(t["comparator_config"], t["declaration"], t["file"]) for r in self.rows for t in r["sourceMetadata"]["formalization"]["mainResults"]}
        self.assertEqual(len(targets), 224)
        self.assertEqual(self.manifest["declaredMainResultTargets"], 225)
        self.assertEqual(len(self.manifest["unassignedMainResults"]), 1)
        self.assertEqual(len(self.manifest["formalizationManuscriptsOutsideCurrentMap"]), 2)

    def test_copied_context_files_match_provenance_hashes(self):
        for artifact in self.provenance["artifacts"]:
            if artifact["storage"] == "copied-source":
                path = ROOT / artifact["path"]
                self.assertTrue(path.is_file(), artifact["path"])
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), artifact["sha256"], artifact["path"])
        self.assertEqual(self.provenance["completeSource"]["storage"], "git-submodule")
        self.assertEqual(self.provenance["upstreamLeanFileCount"], 189310)


if __name__ == "__main__":
    unittest.main()
