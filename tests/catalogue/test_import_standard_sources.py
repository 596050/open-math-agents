"""Protect distinctions between exact specifications, benchmarks and open research."""
from __future__ import annotations

import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
SNAPSHOTS = ROOT / "catalogue/snapshots/standard"
SPEC = importlib.util.spec_from_file_location("standard_import", ROOT / "scripts/catalogue/import_standard_sources.py")
standard = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(standard)


def records(key):
    return [json.loads(line) for line in gzip.open(ROOT / "data/imported" / f"{key}.jsonl.gz", "rt")]


class StandardSourceBoundaries(unittest.TestCase):
    def test_tptp_presentations_are_distinct_and_stale_open_tags_are_corrected(self):
        rows = {r["sourceId"]: r for r in records("standard-tptp")}
        first, second = rows["GRA057^1"], rows["GRA057^2"]
        self.assertNotEqual(first["id"], second["id"])
        self.assertEqual(first["sourceMetadata"]["abstractProblemId"], second["sourceMetadata"]["abstractProblemId"])
        for sid, status in {"GRA057^1": "solved", "GRA057^2": "solved", "GRA063^1": "refuted", "GRA069^1": "solved"}.items():
            self.assertEqual(rows[sid]["sourceStatus"], "Open")
            self.assertEqual(rows[sid]["researchStatus"], status)
            self.assertEqual(rows[sid]["recordType"], "formalization-task")
            self.assertTrue(rows[sid]["sourceMetadata"]["statusCorrection"]["evidenceUrl"].startswith("https://"))
        # Encoding '+' and '^' as just '-' would silently merge different formats.
        self.assertEqual(len({standard.safe_id(s) for s in ("GRA057^1", "GRA057+1", "GRA057-1")}), 3)

    def test_tptp_licensed_text_is_verbatim_and_required_axioms_are_present(self):
        root = SNAPSHOTS / "tptp-v10.0.0"
        includes = 0
        for row in records("standard-tptp"):
            meta = row["sourceMetadata"]
            original = (root / meta["sourcePath"]).read_bytes()
            self.assertEqual(row["statement"].encode(), original, row["id"])
            self.assertEqual(hashlib.sha256(original).hexdigest(), meta["sourceFileSha256"])
            for axiom in meta["includedAxioms"]:
                includes += 1
                self.assertEqual(hashlib.sha256((root / axiom["path"]).read_bytes()).hexdigest(), axiom["sha256"])
            self.assertEqual(row["rights"]["license"], "LicenseRef-TPTP-verbatim")
            self.assertIs(meta["formalization"]["compiled"], False)
        self.assertGreater(includes, 0)

    def test_historical_busy_beaver_holdouts_are_not_all_claimed_currently_open(self):
        rows = records("standard-bbchallenge")
        machines = [r for r in rows if "machineCode" in r["sourceMetadata"]]
        self.assertEqual(len(machines), 608)
        self.assertEqual(len({r["sourceMetadata"]["machineCode"] for r in machines}), 608)
        self.assertEqual(sum(r["researchStatus"] == "open" for r in machines), 3)
        self.assertEqual(sum(r["researchStatus"] == "unknown" for r in machines), 605)
        for row in machines:
            meta = row["sourceMetadata"]
            self.assertEqual(meta["currentOpenStatusChecked"], row["researchStatus"] == "open")
            self.assertEqual(meta["stateCount"], 6)
            self.assertEqual(meta["symbolCount"], 2)
            self.assertEqual(len(meta["transitions"]), 12)
            self.assertEqual(meta["initialState"], "A")
            self.assertEqual(meta["blankSymbol"], 0)
            self.assertEqual(meta["tape"], "two-way-infinite")
        target = next(r for r in rows if r["sourceId"] == "bb6")
        self.assertEqual(target["researchStatus"], "open")
        self.assertNotIn("machineCode", target["sourceMetadata"])

    def test_machine_parser_preserves_halts_and_rejects_malformed_targets(self):
        decoded = standard.decode_machine("1RB---_0LC1RZ_1LD0RE_0RF1LA_1LE0RB_0RC1RD")
        self.assertEqual(decoded[0], {"state": "A", "read": 0, "effect": {"write": 1, "move": "R", "nextState": "B"}})
        self.assertEqual(decoded[1], {"state": "A", "read": 1, "effect": None})
        self.assertEqual(decoded[3]["effect"]["nextState"], "Z")
        for invalid in ("1RB---", "1RB--_0LC1RZ_1LD0RE_0RF1LA_1LE0RB_0RC1RD", "2RB---_0LC1RZ_1LD0RE_0RF1LA_1LE0RB_0RC1RD"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                standard.decode_machine(invalid)

    def test_absent_ari_tags_are_benchmark_metadata_not_research_discoveries(self):
        for row in records("standard-ari"):
            self.assertEqual(row["recordType"], "benchmark-task")
            self.assertEqual(row["researchStatus"], "not-applicable")
            self.assertEqual(row["sourceStatus"], "no-CR-YES-or-NO-tag")
            self.assertEqual(row["rights"]["mode"], "metadata-only")

    def test_economics_preprints_and_partial_progress_remain_distinct(self):
        expected = {"open": "open", "partial": "partially-solved", "resolved-preprint": "claimed-solved", "resolved-published": "solved"}
        rows = records("standard-econcs")
        self.assertEqual({r["sourceStatus"] for r in rows}, set(expected))
        for row in rows:
            self.assertEqual(row["researchStatus"], expected[row["sourceStatus"]])
            self.assertEqual(set(row["disciplines"]), {"economics", "computer-science"})
            self.assertEqual(row["verification"]["state"], "unverified")

    def test_metadata_only_sources_have_no_hidden_statement_payloads(self):
        forbidden = {"statement", "description", "proof", "rules", "formula", "abstract", "problemText"}
        def nested_keys(value):
            if isinstance(value, dict):
                for key, child in value.items():
                    yield key
                    yield from nested_keys(child)
            elif isinstance(value, list):
                for child in value:
                    yield from nested_keys(child)
        for key in ("standard-ari", "standard-econcs", "standard-a3nm"):
            for row in records(key):
                self.assertEqual(row["statement"], "")
                self.assertEqual(row["rights"]["mode"], "metadata-only")
                self.assertFalse(forbidden.intersection(nested_keys(row["sourceMetadata"])), row["id"])

    def test_busy_beaver_tampering_fails_instead_of_changing_the_target(self):
        root = SNAPSHOTS / "bbchallenge"
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "snapshot.json").write_bytes((root / "snapshot.json").read_bytes())
            (folder / "BB6_holdouts_608.txt").write_text("changed machine\n")
            with self.assertRaisesRegex(ValueError, "hash mismatch"):
                standard.bbchallenge(folder)

    def test_output_payload_and_all_snapshot_files_are_auditable(self):
        for key in standard.SOURCES:
            path = ROOT / "data/imported" / f"{key}.jsonl.gz"
            compressed = path.read_bytes()
            payload = gzip.decompress(compressed)
            manifest = json.loads((ROOT / "data/imported" / f"{key}.manifest.json").read_text())
            self.assertEqual(hashlib.sha256(payload).hexdigest(), manifest["payloadSha256"])
            self.assertEqual(hashlib.sha256(compressed).hexdigest(), manifest["compressedSha256"])
            self.assertEqual(compressed[4:8], b"\0\0\0\0")
            self.assertEqual(len(payload.splitlines()), manifest["importedCount"])
            for relative, expected in manifest["snapshotFiles"].items():
                self.assertEqual(hashlib.sha256((SNAPSHOTS / relative).read_bytes()).hexdigest(), expected, relative)


if __name__ == "__main__":
    unittest.main()
