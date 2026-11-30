"""Exercise provenance and research-status boundaries of the curated additions."""
from __future__ import annotations

import copy
import gzip
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("research_expansion", ROOT / "scripts/catalogue/import_research_expansion.py")
expansion = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(expansion)


class ResearchExpansionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshot = json.loads((ROOT / expansion.SNAPSHOT).read_text())

    def changed(self, mutate):
        snapshot = copy.deepcopy(self.snapshot)
        mutate(snapshot["records"][0])
        return snapshot

    def test_committed_shards_reproduce_exactly_and_have_matching_hashes(self):
        result = expansion.run(ROOT, check=True)
        self.assertGreater(result["records"], 0)
        outputs, groups = expansion.build(self.snapshot)
        for key, rows in groups.items():
            manifest = json.loads(outputs[f"{key}.manifest.json"])
            archive = manifest["archives"][0]
            compressed = outputs[archive["file"]]
            payload = gzip.decompress(compressed)
            self.assertEqual(expansion.digest(compressed), archive["compressedSha256"])
            self.assertEqual(expansion.digest(payload), manifest["payloadSha256"])
            self.assertEqual([json.loads(x) for x in payload.splitlines()], sorted(rows, key=lambda r: r["sourceId"]))
        with tempfile.TemporaryDirectory() as temp:
            expansion.run(temp, ROOT / expansion.SNAPSHOT)
            expansion.run(temp, ROOT / expansion.SNAPSHOT, check=True)
            first = next((Path(temp) / "data/imported").glob("*.jsonl.gz"))
            first.write_bytes(first.read_bytes() + b"tampered")
            with self.assertRaisesRegex(ValueError, "Regeneration mismatch"):
                expansion.run(temp, ROOT / expansion.SNAPSHOT, check=True)

    def test_no_source_claim_can_become_a_verified_or_native_target(self):
        mutations = [
            lambda r: r.update(researchStatus="solved"),
            lambda r: r.update(researchStatus="claimed-solved"),
            lambda r: r.update(lean="theorem target : True := by trivial"),
            lambda r: r.update(certificate="fake-certificate"),
            lambda r: r["verification"].update(state="verified"),
            lambda r: r["sourceMetadata"]["formalization"].update(proofDispatchReady=True),
            lambda r: r["sourceMetadata"]["formalization"].update(stage="formally-verified"),
            lambda r: r["sourceMetadata"]["formalization"].update(compiled=True),
            lambda r: r.update(formalization={"availability": "proof"}),
        ]
        for mutate in mutations:
            with self.subTest(mutation=mutate), self.assertRaises(ValueError):
                expansion.build(self.changed(mutate))

    def test_missing_dates_evidence_or_exact_locators_are_rejected(self):
        mutations = [
            lambda r: r["sourceMetadata"].update(primaryStatusCheckedAt="2020-01-01"),
            lambda r: r["sourceMetadata"].update(sourceLocator={}),
            lambda r: r["sourceMetadata"].update(statusReview={}),
            lambda r: r["sourceMetadata"]["primaryStatusEvidence"].update(url="file:///private"),
            lambda r: r.update(sourceUrl="javascript:alert(1)"),
            lambda r: r.update(sourceRevision="unreviewed-new-version"),
        ]
        for mutate in mutations:
            with self.subTest(mutation=mutate), self.assertRaises(ValueError):
                expansion.build(self.changed(mutate))

    def test_rights_boundary_blocks_unlicensed_statement_redistribution(self):
        def mutate(row):
            row["rights"]["mode"] = "metadata-only"
            row["statement"] = "Unlicensed source prose"
        with self.assertRaisesRegex(ValueError, "Metadata-only"):
            expansion.build(self.changed(mutate))
        def embedded(row):
            row["rights"]["mode"] = "metadata-only"
            row["statement"] = ""
            row["sourceMetadata"]["sourceProblemText"] = "Unlicensed source prose"
        with self.assertRaisesRegex(ValueError, "embedded source prose"):
            expansion.build(self.changed(embedded))
        snapshot = copy.deepcopy(self.snapshot)
        row = snapshot["records"][0]
        row["rights"]["mode"] = "full-text"
        for source in snapshot["sources"]:
            if source["sourceKey"] == row["sourceKey"]:
                source["licenseEvidenceUrls"] = []
        with self.assertRaisesRegex(ValueError, "licence evidence"):
            expansion.build(snapshot)

    def test_duplicate_ids_and_source_count_drift_fail_before_writing(self):
        snapshot = copy.deepcopy(self.snapshot)
        snapshot["records"].append(copy.deepcopy(snapshot["records"][0]))
        with self.assertRaisesRegex(ValueError, "Duplicate or colliding"):
            expansion.build(snapshot)
        snapshot = copy.deepcopy(self.snapshot)
        snapshot["sources"][0]["expectedRecords"] += 1
        with self.assertRaisesRegex(ValueError, "count does not match"):
            expansion.build(snapshot)

    def test_every_output_preserves_the_reviewed_source_unit(self):
        _, groups = expansion.build(self.snapshot)
        originals = {(r["sourceKey"], r["sourceId"]): r for r in self.snapshot["records"]}
        seen = set()
        for rows in groups.values():
            for row in rows:
                identity = (row["sourceKey"], row["sourceId"])
                self.assertNotIn(row["id"], seen)
                seen.add(row["id"])
                original = originals[identity]
                for field in ["sourceStatus", "researchStatus", "title", "statement", "rights"]:
                    self.assertEqual(row[field], original[field])
                self.assertEqual(row["verification"]["state"], "unverified")
                self.assertFalse(row["sourceMetadata"]["formalization"]["proofDispatchReady"])
                self.assertEqual(row["sourceMetadata"]["sourceLocator"], original["sourceMetadata"]["sourceLocator"])
        self.assertEqual(len(seen), len(originals))

    def test_shared_sharder_is_idempotent_when_available(self):
        shared = ROOT / "scripts/catalogue/shard.py"
        if not shared.exists():
            self.skipTest("Shared sharder is supplied by the companion catalogue branch")
        spec = importlib.util.spec_from_file_location("shared_catalogue_sharder", shared)
        sharder = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sharder)
        with tempfile.TemporaryDirectory() as temp:
            expansion.run(temp, ROOT / expansion.SNAPSHOT)
            for source in self.snapshot["sources"]:
                sharder.shard_source(Path(temp) / "data/imported", source["sourceKey"])
            expansion.run(temp, ROOT / expansion.SNAPSHOT, check=True)


if __name__ == "__main__":
    unittest.main()
