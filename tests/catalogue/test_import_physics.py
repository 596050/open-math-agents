"""Protect the trust boundaries of imported physics catalogue data."""
from __future__ import annotations

import gzip
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("physics_import", ROOT / "scripts/catalogue/import_physics.py")
physics = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(physics)


def records(key):
    directory = ROOT / "data/imported"
    manifest = json.loads((directory / f"{key}.manifest.json").read_text())
    names = [part["file"] for part in manifest.get("archives", [])] or [f"{key}.jsonl.gz"]
    return [json.loads(line) for name in names for line in gzip.decompress((directory / name).read_bytes()).decode().splitlines()]


class StaticExtractionTests(unittest.TestCase):
    def test_raw_tex_and_only_literal_url_interpolation(self):
        p = physics.JSLiteral(r'{statement: r`$\rho_{AB}$', constants={})
        with self.assertRaises(physics.LiteralError):
            p.value()  # Incomplete source is rejected, never silently truncated.
        raw = r'{statement: r`$\rho_{AB}$`, url: `${BASE}/paper`, refs: ["a", "b"]}'
        parsed = physics.JSLiteral(raw, constants={"BASE": "https://example.org"}).value()
        self.assertEqual(parsed["statement"], r'$\rho_{AB}$')
        self.assertEqual(parsed["url"], "https://example.org/paper")

    def test_executable_expressions_are_rejected(self):
        for text in [
            '{id: "X1", statement: process.exit(1)}',
            '{id: "X1", statement: `${process.exit(1)}`}',
            '{id: "X1", get statement() { return "unsafe"; }}',
        ]:
            with self.subTest(text=text), self.assertRaises(physics.LiteralError):
                physics.JSLiteral(text).value()

    def test_record_extraction_does_not_execute_module(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "data.js"
            path.write_text('throw new Error("must not run");\nexport const DATA = ['
                            '{id: "X1", title: "A target", statement: "A precise question", '
                            'relations: [{id: "X2", type: "related"}]}];\n')
            self.assertEqual([r["id"] for r in physics.js_records(path)], ["X1"])

    def test_lean_comments_strings_and_real_missing_proofs(self):
        source = '''/- Nested example /- TODO "fake" -/ theorem fake : False := by sorry -/
def message := "TODO fake, sorry"
/-- The actual pending lemma. -/
theorem pending : True := by
  sorry
/-- An already proved lemma. -/
theorem done : True := by trivial
TODO "Add the physical interpretation."
/-- A missing physical definition. -/
informal_definition potential where
  deps := []
  tag := "POT1"
'''
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "Example.lean"
            path.write_text(source)
            tasks = physics.lean_tasks(path)
        self.assertEqual([r["kind"] for r in tasks], ["sorryful-result", "todo", "informal_definition"])
        self.assertEqual(tasks[0]["name"], "pending")
        self.assertEqual(tasks[0]["content"], "The actual pending lemma.")
        self.assertNotIn("already proved", tasks[0]["declaration"])
        self.assertEqual(tasks[-1]["tag"], "POT1")


class ImportedSnapshotTests(unittest.TestCase):
    def test_committed_source_counts_and_unique_ids(self):
        expected = {"oqp": 325, "qiqcop": 217, "physics-open-problems": 84, "physlib": 216}
        all_ids = []
        for key, count in expected.items():
            rows = records(key)
            manifest = json.loads((ROOT / "data/imported" / f"{key}.manifest.json").read_text())
            self.assertEqual(len(rows), count, key)
            self.assertEqual(manifest["rawCount"], count)
            self.assertEqual(manifest["importedCount"], count)
            all_ids.extend(r["id"] for r in rows)
            self.assertTrue(all(r["sourceRevision"] == manifest["revision"] for r in rows))
        self.assertEqual(len(all_ids), len(set(all_ids)))

    def test_rights_do_not_leak_unlicensed_statements(self):
        for key in ["qiqcop", "physics-open-problems"]:
            for row in records(key):
                self.assertEqual(row["rights"]["mode"], "metadata-only")
                self.assertEqual(row["statement"], "")
                self.assertFalse({"statement", "progress", "comment", "claim"} & set(row.get("sourceMetadata", {})))

    def test_proposals_archives_and_formalization_are_not_open_discoveries(self):
        rows = records("oqp")
        self.assertEqual(sum(r["recordType"] == "research-proposal" for r in rows), 83)
        self.assertEqual(sum(r["researchStatus"] == "candidate" for r in rows), 74)
        self.assertEqual(sum(r["researchStatus"] == "archived" for r in rows), 19)
        self.assertEqual(sum(r["researchStatus"] == "claimed-solved" for r in rows), 37)
        for row in records("physlib"):
            self.assertEqual(row["recordType"], "formalization-task")
            self.assertEqual(row["researchStatus"], "unknown")
        for key in physics.SOURCES:
            self.assertTrue(all(r["verification"]["state"] == "unverified" for r in records(key)))

    def test_deterministic_gzip_payload(self):
        rows = records("physics-open-problems")
        sha = rows[0]["sourceRevision"]
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            physics.write_output(out, "physics-open-problems", list(rows), sha, [])
            first = (out / "physics-open-problems.jsonl.gz").read_bytes()
            physics.write_output(out, "physics-open-problems", list(reversed(rows)), sha, [])
            self.assertEqual(first, (out / "physics-open-problems.jsonl.gz").read_bytes())
            self.assertEqual(first[4:8], b"\0\0\0\0")


if __name__ == "__main__":
    unittest.main()
