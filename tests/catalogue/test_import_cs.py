"""Protect source-status, attribution, and reproducibility boundaries in imports."""

import gzip
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

import yaml


ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("import_cs", ROOT / "scripts/catalogue/import_cs.py")
import_cs = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(import_cs)


class MemorySource:
    revision = "a" * 40

    def __init__(self, key, files):
        self.spec = import_cs.SOURCES[key]
        self.files = files
        self.paths = sorted(files)

    def read(self, path):
        return self.files[path]

    def has(self, path):
        return path in self.files

    def url(self, path):
        return f"https://github.com/{self.spec['repository']}/blob/{self.revision}/{path}"


def we_solve_source(**updates):
    metadata = {
        "problem_id": "prb_example",
        "title": "A source-reported result",
        "kind": "catalogued",
        "disciplines": [{"discipline": "physics", "role": "primary"}],
        "topics": ["quantum-information"],
        "sources": [{"normalised_status": "proved", "raw_status": "proved"}],
        "statement_artifact": {"path": "statement.tex"},
        "rights": {
            "licence": "CC-BY-SA-4.0",
            "redistribution": "permitted",
            "holders": ["Original Author"],
            "third_party": [{"description": "Catalogue", "licence": "CC-BY-4.0", "source_url": "https://example.org/catalogue"}],
            "notes": "Retain the original qualifications.",
        },
    }
    metadata.update(updates)
    return MemorySource("we-solve", {
        "problems/00/prb_example/problem.yaml": yaml.safe_dump(metadata),
        "problems/00/prb_example/statement.tex": "\\begin{document}A statement.\\end{document}\n",
    })


class ImportBoundaryTests(unittest.TestCase):
    def test_source_proved_is_not_local_verification(self):
        record = next(import_cs.we_solve_records(we_solve_source()))
        self.assertEqual(record["researchStatus"], "proved")
        self.assertEqual(record["verification"]["state"], "unverified")
        self.assertEqual(record["statementFormat"], "latex")
        self.assertIn("A statement", record["statement"])
        self.assertIn("/" + "a" * 40 + "/", record["sourceUrl"])

    def test_share_alike_and_original_attribution_survive(self):
        record = next(import_cs.we_solve_records(we_solve_source()))
        self.assertEqual(record["rights"]["license"], "CC-BY-SA-4.0")
        self.assertEqual(record["rights"]["holders"], ["Original Author"])
        self.assertEqual(record["rights"]["third_party"][0]["licence"], "CC-BY-4.0")
        self.assertEqual(record["rights"]["notes"], "Retain the original qualifications.")
        self.assertEqual(record["sourceMetadata"]["rights"]["licence"], "CC-BY-SA-4.0")

    def test_conflicting_source_statuses_are_not_promoted_to_solved(self):
        source = we_solve_source(sources=[
            {"normalised_status": "solved", "raw_status": "solved"},
            {"normalised_status": "open", "raw_status": "open"},
        ])
        record = next(import_cs.we_solve_records(source))
        self.assertEqual(record["researchStatus"], "unknown")
        self.assertEqual(record["sourceStatus"], "solved | open")

    def test_missing_source_status_is_unknown(self):
        record = next(import_cs.we_solve_records(we_solve_source(sources=[])))
        self.assertEqual(record["researchStatus"], "unknown")

    def test_restricted_rights_do_not_copy_a_statement(self):
        source = we_solve_source(rights={"licence": "NOASSERTION", "redistribution": "unknown"})
        record = next(import_cs.we_solve_records(source))
        self.assertEqual(record["rights"]["mode"], "metadata-only")
        self.assertEqual(record["statement"], "")

    def test_statement_artifact_cannot_escape_its_directory(self):
        source = we_solve_source(statement_artifact={"path": "../../README.md"})
        with self.assertRaisesRegex(ValueError, "Invalid statement artifact path"):
            next(import_cs.we_solve_records(source))

    def test_synthesized_ai_prose_is_not_republished_without_a_licence(self):
        source = MemorySource("ai-research", {
            "topics/01-models/README.md": "# Model design\n",
            "topics/01-models/question.md": (
                "---\nid: 01-models/question\ntitle: A methodological gap\n"
                "topic: 01-models\nstatus: methodologically-blocked\nprovenance: synthesized\n---\n"
                "# Protected source prose\nSee https://example.org/paper.\n"
            ),
        })
        record = next(import_cs.samyama_records(source, "ai-research"))
        self.assertEqual(record["statement"], "")
        self.assertEqual(record["rights"]["mode"], "metadata-only")
        self.assertEqual(record["researchStatus"], "unknown")
        self.assertEqual(record["sourceStatus"], "methodologically-blocked")
        self.assertEqual(record["recordType"], "research-agenda")
        self.assertEqual(record["references"], ["https://example.org/paper"])

    def test_dbms_empirical_status_qualifier_survives(self):
        source = MemorySource("dbms-research", {
            "topics/01-query/README.md": "# Query planning\n",
            "topics/01-query/question.md": (
                "---\nid: 01-query/question\ntitle: A measured question\n"
                "topic: 01-query\nstatus: empirically-open\n---\n# The complete source text\n"
            ),
        })
        record = next(import_cs.samyama_records(source, "dbms-research"))
        self.assertEqual(record["researchStatus"], "open")
        self.assertEqual(record["sourceStatus"], "empirically-open")
        self.assertIn("complete source text", record["statement"])
        self.assertEqual(record["rights"]["license"], "CC-BY-4.0")

    def test_candidate_remains_a_candidate_and_resolves_bibliography(self):
        source = MemorySource("dl-open-problems", {
            "bibliography.json": json.dumps([{"id": "paper1", "url": "https://example.org/paper", "reading_depth": "abstract"}]),
            "problems/DLOP-0001/metadata.json": json.dumps({
                "id": "DLOP-0001", "title": "A candidate", "status": "candidate",
                "topics": ["optimization"], "sources": ["paper1"], "contributors": ["Source Author"],
            }),
            "problems/DLOP-0001/README.md": "# Candidate question\n",
        })
        record = next(import_cs.dl_records(source))
        self.assertEqual(record["researchStatus"], "candidate")
        self.assertEqual(record["recordType"], "research-proposal")
        self.assertEqual(record["authors"], ["Source Author"])
        self.assertEqual(record["sourceMetadata"]["bibliography"][0]["reading_depth"], "abstract")

    def test_topp_status_does_not_promote_solved_special_cases(self):
        self.assertEqual(import_cs.topp_status("Open. A special case has been solved."), "open")
        self.assertEqual(import_cs.topp_status("Please see below."), "unknown")
        self.assertEqual(import_cs.topp_status("A partial solution exists; the general case is open."), "partially-solved")
        self.assertEqual(import_cs.topp_status("Settled negatively, January 2004."), "disproved")

    def test_topp_alternate_status_header_and_metadata_only(self):
        source = MemorySource("topp", {"Problems/P.000078": (
            "* Number: 78\n* Problem: Rectangles\n* Statement: Source prose\n"
            "* Status: A partial solution is known.\n* Categories: packing, partitioning.\n"
            "* Entry Revision History: Source Editor, 2012.\n----------------------\n"
        )})
        record = next(import_cs.topp_records(source))
        self.assertEqual(record["sourceId"], "78")
        self.assertEqual(record["researchStatus"], "partially-solved")
        self.assertEqual(record["fields"], ["packing", "partitioning"])
        self.assertEqual(record["statement"], "")
        self.assertNotIn("Source prose", json.dumps(record))

    def test_gzip_bytes_are_reproducible_across_output_names(self):
        record = next(import_cs.we_solve_records(we_solve_source()))
        with tempfile.TemporaryDirectory() as temporary:
            first, second = Path(temporary) / "one.gz", Path(temporary) / "another.gz"
            import_cs.write_records([record], first)
            import_cs.write_records([record], second)
            self.assertEqual(first.read_bytes(), second.read_bytes())
            with gzip.open(first, "rt") as stream:
                self.assertEqual(json.loads(stream.readline()), record)

    def test_metadata_only_status_does_not_copy_a_source_paragraph(self):
        source = MemorySource("topp", {"Problems/P.000001": (
            "* Number: 1\n* Problem: Example\n* Statement: The source statement.\n"
            "* Status/Conjectures: Just solved.\nA lengthy copyrighted status discussion follows.\n"
            "* Categories: algorithms\n"
        )})
        record = next(import_cs.topp_records(source))
        self.assertEqual(record["sourceStatus"], "solved")
        self.assertNotIn("copyrighted status discussion", json.dumps(record))
        self.assertEqual(record["sourceMetadata"]["sourceStatusUrl"], record["sourceUrl"])

    def test_duplicate_ids_do_not_replace_a_previous_valid_snapshot(self):
        record = next(import_cs.we_solve_records(we_solve_source()))
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "source.gz"
            import_cs.write_records([record], path)
            original = path.read_bytes()
            with self.assertRaisesRegex(ValueError, "Duplicate imported ID"):
                import_cs.write_records([record, record], path)
            self.assertEqual(path.read_bytes(), original)
            self.assertFalse(path.with_suffix(".gz.tmp").exists())


if __name__ == "__main__":
    unittest.main()
