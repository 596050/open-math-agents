"""Coverage, provenance, and trust boundaries for scientific catalogue imports."""
from __future__ import annotations

import gzip
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("science_import", ROOT / "scripts/catalogue/import_science.py")
science = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(science)


def records(key):
    directory = ROOT / "data/imported"
    manifest = json.loads((directory / f"{key}.manifest.json").read_text())
    paths = [directory / archive["file"] for archive in manifest.get("archives", [])] or [directory / f"{key}.jsonl.gz"]
    return [json.loads(line) for path in paths for line in gzip.decompress(path.read_bytes()).decode().splitlines()]


class ExtractionTrustTests(unittest.TestCase):
    def test_solved_substring_does_not_turn_unsolved_into_solved(self):
        cases = {
            "Unsolved": "open", "SOLVED during the Olympiad": "solved",
            "Partially SOLVED": "partially-solved", "Open, $500 prize": "open",
            "Solved by players; unsolved by algorithms in published runs": "partially-solved",
            "No research status in catalogue listing": "unknown",
        }
        for original, expected in cases.items():
            with self.subTest(original=original):
                self.assertEqual(science.normalize_historical_status(original), expected)

    def test_incomplete_or_repeated_frontier_pages_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            pages = root / "openfrontiers-pages"
            pages.mkdir()
            (pages / "001.json").write_text(json.dumps({"data": [], "meta": {"total": 1, "page_count": 2, "page": 1}}))
            with self.assertRaisesRegex(ValueError, "pagination incomplete"):
                science.parse_openfrontiers(root, root)
            (pages / "002.json").write_text((pages / "001.json").read_text())
            (root / "openfrontiers-fields.json").write_text('{"data":{"sources":[]}}')
            with self.assertRaisesRegex(ValueError, "page numbering"):
                science.parse_openfrontiers(root, root)

    def test_last_shoal_page_must_not_advertise_missing_page(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            pages = root / "shoal-pages"
            pages.mkdir()
            (pages / "001.html").write_text('<html><p class="ptally">1 problems</p><a href="/problems?page=2">Next</a></html>')
            with self.assertRaisesRegex(ValueError, "pagination incomplete"):
                science.parse_shoal(root, root)

    def test_gzip_is_reproducible_without_filename_or_timestamp(self):
        record = science.make_record("iqoqi", 1, "Example", "https://example.org/1", "sha256:example", ["physics"])
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            _, manifest = science.result("iqoqi", [record], "sha256:example", 1, [])
            science.write_output(root / "first", "iqoqi", [record], dict(manifest))
            science.write_output(root / "second", "iqoqi", [record], dict(manifest))
            self.assertEqual((root / "first/iqoqi.jsonl.gz").read_bytes(), (root / "second/iqoqi.jsonl.gz").read_bytes())


class ImportedSnapshotTests(unittest.TestCase):
    def test_manifest_counts_and_record_ids_reconcile(self):
        all_ids = set()
        for key in science.SOURCES:
            with self.subTest(source=key):
                rows = records(key)
                manifest = json.loads((ROOT / "data/imported" / f"{key}.manifest.json").read_text())
                self.assertEqual(len(rows), manifest["importedCount"])
                self.assertEqual(len(rows), len({row["sourceId"] for row in rows}))
                self.assertTrue(all(row["sourceKey"] == key for row in rows))
                for row in rows:
                    self.assertNotIn(row["id"], all_ids)
                    all_ids.add(row["id"])
                    self.assertRegex(row["id"], r"^ext-[A-Za-z0-9._~-]+$")
                    self.assertEqual(row["sourceRevision"], manifest["sourceRevision"])
                    self.assertEqual(row["verification"]["state"], "unverified")
                    self.assertTrue(set(row["disciplines"]) <= science.DISCIPLINES)

    def test_no_unlicensed_statements_are_redistributed(self):
        for key in science.SOURCES:
            for row in records(key):
                if row["rights"]["mode"] == "metadata-only":
                    self.assertEqual(row["statement"], "")
                else:
                    self.assertIn(row["rights"]["license"], {"MIT", "Apache-2.0", "CC-BY-4.0", "CC0-1.0"})
                    self.assertTrue(row["rights"]["attribution"])

    def test_agendas_preserve_all_numbers_without_open_status_assertion(self):
        for key, count in [("plant100", 100), ("iahs23", 23)]:
            rows = records(key)
            self.assertEqual({r["sourceMetadata"]["questionNumber"] for r in rows}, set(range(1, count + 1)))
            self.assertTrue(all(r["recordType"] == "research-agenda" and r["researchStatus"] == "unknown" for r in rows))

    def test_benchmarks_and_versions_are_not_extra_open_problems(self):
        tasks = records("openproblems-bio")
        self.assertEqual(len(tasks), 14)
        self.assertEqual(sum(len(r["sourceMetadata"]["releases"]) for r in tasks), 43)
        communication = next(r for r in tasks if r["sourceId"] == "cell_cell_communication")
        self.assertEqual({r["release"] for r in communication["sourceMetadata"]["releases"]},
                         {"v1.0.0-ligand_target", "v1.0.0-source_target"})
        self.assertEqual({r["sourceId"] for r in records("matbench-discovery")}, {"discovery", "geo_opt", "phonons", "diatomics", "md"})
        self.assertTrue(all(r["recordType"] == "benchmark" for r in tasks + records("matbench-discovery")))

    def test_historical_solutions_and_sectionless_colt_paper_are_retained(self):
        self.assertEqual(sum(r["researchStatus"] == "solved" for r in records("iqoqi")), 20)
        self.assertEqual(sum(r["researchStatus"] == "solved" for r in records("nsucrypto")), 9)
        self.assertIn("genalti25a", {r["sourceId"] for r in records("colt2025")})
        self.assertEqual(len(records("miplib2017")), 1065)

    def test_academic_lean_sources_preserve_scope_and_historical_ids(self):
        aim = records("aim")
        self.assertEqual(len(aim), 1186)
        self.assertIn("045", {r["sourceId"] for r in aim})
        self.assertIn("cut-045", {r["sourceId"] for r in aim})
        partial = next(r for r in aim if r["sourceId"] == "114")
        self.assertEqual(partial["formalization"]["scope"], "selected-statements")
        self.assertEqual(partial["formalization"]["review"], "unreviewed")
        self.assertEqual(len(partial["formalization"]["targets"]), 31)
        self.assertNotEqual(partial["researchStatus"], "proved")
        lpbench = records("lpbench")
        self.assertEqual(len(lpbench), 118)
        self.assertEqual(sum(r["researchStatus"] == "open" for r in lpbench), 32)
        self.assertEqual(sum(bool(r["sourceMetadata"]["negationArtifactUrl"]) for r in lpbench), 32)
        self.assertEqual(sum(r["sourceMetadata"]["category"] == "literature" for r in lpbench), 65)
        self.assertEqual(sum(r["sourceMetadata"]["category"] == "calibration" for r in lpbench), 21)
        for row in lpbench:
            self.assertEqual(row["formalization"]["availability"], "statement")
            self.assertEqual(row["formalization"]["review"], "unreviewed")
            self.assertEqual(row["rights"]["mode"], "metadata-only")
            self.assertTrue(row["formalization"]["targets"])
            self.assertTrue(any(f["role"] == "statement" for f in row["formalization"]["files"]))
            self.assertFalse(any("statement" in t for t in row["formalization"]["targets"]))

    def test_nla_licences_and_statement_definitions_do_not_become_proofs(self):
        rows = records("nla")
        self.assertEqual(len(rows), 218)
        self.assertEqual(sum(r["sourceStatus"] == "Lean verified" for r in rows), 90)
        self.assertEqual(sum(r["researchStatus"] == "open" for r in rows), 22)
        self.assertEqual(sum(r["researchStatus"] == "partially-solved" for r in rows), 56)
        self.assertEqual(sum(r["researchStatus"] == "claimed-solved" for r in rows), 7)
        self.assertEqual(sum(r["rights"]["mode"] == "full-text" for r in rows), 72)
        self.assertEqual(sum(r.get("formalization", {}).get("availability") == "statement" for r in rows), 29)
        for row in rows:
            self.assertEqual(row["verification"]["state"], "unverified")
            self.assertNotEqual(row["researchStatus"], "proved")
            if row["rights"]["mode"] == "full-text":
                self.assertEqual(row["rights"]["license"], "Apache-2.0")
                self.assertEqual(row["statementFormat"], "lean")
                self.assertTrue(row["rights"]["licenseEvidence"].endswith("/LICENSE"))
                source = next(f for f in row["formalization"]["files"] if f["path"] == row["sourceMetadata"]["statementSourcePath"])
                import hashlib
                self.assertEqual(hashlib.sha256(row["statement"].encode()).hexdigest(), source["sha256"])


if __name__ == "__main__":
    unittest.main()
