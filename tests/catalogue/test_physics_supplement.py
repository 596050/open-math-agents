"""Verify source identity, rights, preservation and non-verification boundaries."""
from __future__ import annotations

from collections import Counter
import copy
import gzip
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "physics_supplement", ROOT / "scripts/catalogue/import_physics_supplement.py"
)
supplement = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(supplement)
SNAPSHOT = ROOT / supplement.SNAPSHOT_REL


class PhysicsSupplementTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.observations = supplement.read_jsonl(SNAPSHOT / "observations.jsonl.gz")
        cls.original = {row["id"]: row for row in cls.observations}
        cls.crosswalk = supplement.read_jsonl(SNAPSHOT / "crosswalk.jsonl.gz")
        cls.aliases = {row["observationId"]: row for row in cls.crosswalk}
        cls.rows = []
        for source in supplement.PHYSICS_SOURCES.values():
            if not source["existing"]:
                cls.rows.extend(supplement.read_jsonl(ROOT / "data/imported" / f"{source['key']}.jsonl.gz"))

    def test_complete_crosswalk_and_no_duplicate_frontend_rows(self):
        self.assertEqual(len(self.observations), 815)
        self.assertEqual(len(self.crosswalk), 815)
        self.assertEqual(set(self.original), set(self.aliases))
        self.assertEqual(Counter(row["disposition"] for row in self.crosswalk), {"existing-import": 543, "supplement": 272})
        self.assertEqual(len({row["targetId"] for row in self.crosswalk}), 815)
        new_ids = {row["targetId"] for row in self.crosswalk if row["disposition"] == "supplement"}
        old_ids = {row["targetId"] for row in self.crosswalk if row["disposition"] == "existing-import"}
        self.assertEqual({row["id"] for row in self.rows}, new_ids)
        self.assertFalse(new_ids & old_ids)
        self.assertEqual(Counter(row["sourceKey"] for row in self.rows), {
            "kerrproblems": 160, "physlib-api-maps": 92, "princeton-mathphys": 13,
            "clay-physics": 2, "formal-conjectures-physics-assets": 5,
        })

    def test_existing_aliases_require_authority_identifier_revision_and_title(self):
        evidence = supplement.read_jsonl(SNAPSHOT / "existing-source-identities.jsonl.gz")
        self.assertEqual(len(evidence), 543)
        for row in evidence:
            original = self.original[row["originalObservationId"]]
            alias = self.aliases[original["id"]]
            self.assertEqual(tuple(alias["sourceIdentity"]), supplement.source_identity(original))
            self.assertEqual(alias["sourceIdentity"][0], supplement.repository_authority(row["sourceRepository"]))
            self.assertEqual(original["source_record_id"], row["sourceId"])
            self.assertEqual(original["source_revision"], row["sourceRevision"])
            self.assertEqual(original["title"], row["title"])
            self.assertEqual(alias["targetId"], row["id"])
        # The imported records are optional in this isolated branch. Verify the
        # real combined catalogue whenever the three existing packs are present.
        imported = ROOT / "data/imported"
        if all((imported / f"{key}.jsonl.gz").exists() or (imported / f"{key}.manifest.json").exists() for key in ["oqp", "qiqcop", "physics-open-problems"]):
            supplement.validate_existing_imports(self.crosswalk, imported)

    def test_manifest_declared_shards_preserve_exact_identity_checks(self):
        evidence = supplement.read_jsonl(SNAPSHOT / "existing-source-identities.jsonl.gz")
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            for key in ["oqp", "qiqcop", "physics-open-problems"]:
                rows = [row for row in evidence if row["sourceKey"] == key]
                chunks = [rows[:len(rows) // 2], rows[len(rows) // 2:]]
                archives = []
                for i, chunk in enumerate(chunks, 1):
                    filename = f"{key}.part-{i:05d}.jsonl.gz"
                    payload = supplement.jsonl_bytes(chunk)
                    compressed = gzip.compress(payload, mtime=0)
                    (directory / filename).write_bytes(compressed)
                    archives.append({"file": filename, "count": len(chunk), "payloadSha256": supplement.digest(payload), "compressedSha256": supplement.digest(compressed)})
                manifest = {"sourceKey": key, "importedCount": len(rows), "payloadSha256": supplement.digest(supplement.jsonl_bytes(rows)), "archives": archives}
                (directory / f"{key}.manifest.json").write_text(json.dumps(manifest))
            supplement.validate_existing_imports(self.crosswalk, directory)
            manifest_path = directory / "oqp.manifest.json"
            broken = json.loads(manifest_path.read_text())
            broken["archives"][0]["payloadSha256"] = "0" * 64
            manifest_path.write_text(json.dumps(broken))
            with self.assertRaisesRegex(ValueError, "checksum mismatch"):
                supplement.validate_existing_imports(self.crosswalk, directory)

    def test_revision_drift_and_missing_existing_packs_fail_closed(self):
        evidence = supplement.read_jsonl(SNAPSHOT / "existing-source-identities.jsonl.gz")
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            with self.assertRaisesRegex(ValueError, "Missing required"):
                supplement.validate_existing_imports(self.crosswalk, directory)
            for key in ["oqp", "qiqcop", "physics-open-problems"]:
                rows = [row for row in evidence if row["sourceKey"] == key]
                (directory / f"{key}.jsonl.gz").write_bytes(gzip.compress(supplement.jsonl_bytes(rows), mtime=0))
            supplement.validate_existing_imports(self.crosswalk, directory)
            rows = supplement.read_jsonl(directory / "oqp.jsonl.gz")
            rows[0]["sourceRevision"] = "0" * 40
            (directory / "oqp.jsonl.gz").write_bytes(gzip.compress(supplement.jsonl_bytes(rows), mtime=0))
            with self.assertRaisesRegex(ValueError, "drift requires review"):
                supplement.validate_existing_imports(self.crosswalk, directory)

    def test_original_and_mapped_relationships_remain_non_equivalences(self):
        original = supplement.read_json(SNAPSHOT / "source-links.json.gz")["links"]
        mapped = supplement.read_jsonl(SNAPSHOT / "mapped-source-links.jsonl.gz")
        self.assertEqual(len(original), 1352)
        self.assertEqual(len(mapped), 1352)
        self.assertEqual(sum("toImportedId" in row for row in mapped), 1319)
        for before, after in zip(original, mapped):
            self.assertEqual(before, {key: after[key] for key in before})
            self.assertFalse(after["equivalence_asserted"])
            self.assertEqual(after["fromImportedId"], self.aliases[before["from"]]["targetId"])
            if "to" in before:
                self.assertEqual(after["toImportedId"], self.aliases[before["to"]]["targetId"])
        candidates = supplement.read_json(SNAPSHOT / "duplicate-candidates.json")
        self.assertEqual(len(candidates), 6)
        self.assertTrue(all(row["equivalence_asserted"] is False for row in candidates))

    def test_unlicensed_metadata_has_no_statement_prose(self):
        self.assertEqual(sum(row["reuse"]["mode"] == "metadata_only" for row in self.observations), 476)
        self.assertEqual(sum(row["rights"]["mode"] == "metadata-only" for row in self.rows), 175)
        for row in self.observations:
            if row["reuse"]["mode"] == "metadata_only":
                self.assertIsNone(row["statement"])
                supplement.reject_unlicensed_prose(row["source_metadata"])
        for row in self.rows:
            if row["rights"]["mode"] == "metadata-only":
                self.assertEqual(row["statement"], "")
                supplement.reject_unlicensed_prose(row["sourceMetadata"])
                self.assertEqual(row["rights"]["license"], "unspecified-content-license")
            self.assertTrue(row["rights"]["attribution"])
        bad = copy.deepcopy(next(row for row in self.rows if row["rights"]["mode"] == "metadata-only"))
        bad["sourceMetadata"]["statement"] = "Source prose must not enter a metadata-only record."
        with self.assertRaisesRegex(ValueError, "Unlicensed source prose"):
            supplement.validate_record(bad, supplement.read_json(SNAPSHOT / "target-taxonomy.json"))

    def test_licensed_content_and_attribution_are_retained_exactly(self):
        self.assertEqual(sum(row["rights"]["mode"] == "full-text" for row in self.rows), 97)
        for row in self.rows:
            if row["rights"]["mode"] != "full-text":
                continue
            original = self.original[row["sourceMetadata"]["physicsSupplement"]["observationId"]]
            self.assertEqual(row["rights"]["license"], "Apache-2.0")
            if original["record_kind"] == "formal_source_file":
                path = SNAPSHOT / Path(original["snapshot_path"]).relative_to("snapshots")
                self.assertEqual(row["statement"], path.read_text())
                self.assertIn("Licensed under the Apache License", row["statement"])
            else:
                self.assertEqual(row["statement"], original["statement"]["text"])
        for license_file in ["Physlib-Apache-2.0.txt", "Formal-Conjectures-Apache-2.0.txt", "Open-Quantum-Content.txt"]:
            self.assertGreater((SNAPSHOT / "licenses" / license_file).stat().st_size, 100)

    def test_source_statuses_are_preserved_without_promoting_proofs(self):
        for row in self.rows:
            info = row["sourceMetadata"]["physicsSupplement"]
            original = self.original[info["observationId"]]
            self.assertEqual(row["sourceStatus"], original["source_claim"]["status"])
            self.assertEqual(info["sourceClaim"], original["source_claim"])
            self.assertEqual(row["verification"]["state"], "unverified")
            self.assertEqual(row["verification"]["method"], "none")
            self.assertFalse(info["proofDispatchReady"])
            self.assertIsNone(info["canonicalProblemId"])
            self.assertEqual(info["proofVerification"], {"status": "not_run", "certificate": None})
            self.assertNotIn("decl", row)
            self.assertNotIn("lean", row)
        conditional = [row for row in self.rows if row["sourceStatus"] in {"conditional", "needs_review"}]
        self.assertEqual(len(conditional), 7)
        self.assertTrue(all(row["researchStatus"] == "unknown" for row in conditional))
        historical_open = [row for row in self.rows if row["sourceStatus"] == "historical_open_not_revalidated"]
        self.assertEqual(len(historical_open), 11)
        self.assertTrue(all(row["researchStatus"] == "unknown" for row in historical_open))
        provisional = [row for row in self.rows if row["sourceMetadata"]["physicsSupplement"]["originalRecordKind"] == "provisional_catalogue_entry"]
        self.assertEqual(len(provisional), 100)
        self.assertTrue(all(row["recordType"] == "research-proposal" for row in provisional))

    def test_archive_and_case_differences_do_not_overwrite_existing_rows(self):
        archived = [row for row in self.crosswalk if row["disposition"] == "existing-import" and row["targetSourceKey"] == "oqp" and row["sourceClaim"]["status"] != row["existingSourceStatus"]]
        self.assertEqual({row["sourceRecordId"] for row in archived}, {"A16", "E15", "E2", "F11", "F2", "M11", "M3", "N9", "QF4", "U5"})
        self.assertTrue(all(row["existingSourceStatus"] == "archived" for row in archived))
        jgmcm = [row for row in self.crosswalk if row["targetSourceKey"] == "physics-open-problems"]
        self.assertEqual(len(jgmcm), 84)
        self.assertTrue(all(row["sourceClaim"]["status"] == "open" and row["existingSourceStatus"] == "OPEN" for row in jgmcm))
        self.assertTrue(all(row["existingSourceMetadata"]["statusChecked"] for row in jgmcm))

    def test_source_file_assets_link_to_native_declarations_without_equivalence(self):
        assets = [row for row in self.rows if row["sourceKey"] == "formal-conjectures-physics-assets"]
        self.assertEqual(len(assets), 5)
        self.assertEqual(sum(len(row["sourceMetadata"]["physicsSupplement"]["nativeDeclarationReferences"]) for row in assets), 52)
        for row in assets:
            info = row["sourceMetadata"]["physicsSupplement"]
            self.assertTrue(info["assetOnly"])
            self.assertEqual(row["researchStatus"], "unknown")
            formalization = row["sourceMetadata"]["formalization"]
            self.assertEqual(formalization["stage"], "not-applicable")
            self.assertEqual(formalization["inputFormat"], "lean")
            self.assertEqual(formalization["sourceUrl"], row["sourceUrl"])
            self.assertEqual(formalization["scope"], "source-file-asset")
            self.assertFalse(formalization["proofDispatchReady"])
            for link in info["nativeDeclarationReferences"]:
                self.assertEqual(link["file"], row["sourceId"])
                self.assertNotEqual(link["sourceRevision"], row["sourceRevision"])
                self.assertFalse(link["statementEquivalenceReviewed"])
                self.assertFalse(link["proofVerificationPerformed"])
        gaps = [row for row in self.rows if row["sourceKey"] == "physlib-api-maps"]
        self.assertEqual(len(gaps), 92)
        self.assertTrue(all(row["sourceMetadata"]["atomic_target"] is False for row in gaps))

    def test_web_revision_values_are_explicit_local_metadata_hashes(self):
        for row in self.rows:
            if row["sourceKey"] not in {"clay-physics", "princeton-mathphys"}:
                continue
            info = row["sourceMetadata"]["physicsSupplement"]
            self.assertTrue(row["sourceRevision"].startswith("metadata-snapshot-sha256:"))
            self.assertEqual(info["sourceRevisionOrigin"], "local-normalized-metadata-sha256")
            self.assertIsNone(info["upstreamSourceRevision"])

    def test_external_import_contract_and_deterministic_artifacts(self):
        actual_taxonomy = ROOT / "data/catalogue-taxonomy.json"
        taxonomy = supplement.read_json(actual_taxonomy if actual_taxonomy.exists() else SNAPSHOT / "target-taxonomy.json")
        for row in self.rows:
            supplement.validate_record(row, taxonomy)
        artifacts, report, _ = supplement.build(SNAPSHOT)
        self.assertEqual(report["sourceRegistryEntries"], 24)
        self.assertEqual(report["sourceRelationshipsResolvedToImportedIds"], 1319)
        self.assertIsNone(report["scientificallyDistinctProblemCount"])
        for relative, expected in artifacts.items():
            actual = (ROOT / relative).read_bytes()
            self.assertEqual(actual, expected, str(relative))
            if relative.suffix == ".gz":
                self.assertEqual(actual[4:8], b"\0\0\0\0")
            if relative.name.endswith(".manifest.json"):
                manifest = json.loads(actual)
                self.assertEqual(manifest["retrievedAt"], manifest["observedAt"])
                self.assertEqual(manifest["retrievedAt"], "2026-11-28")
                data = ROOT / relative.parent / manifest["dataFile"]
                payload = gzip.decompress(data.read_bytes())
                self.assertEqual(supplement.digest(payload), manifest["payloadSha256"])
                self.assertEqual(len(payload.decode().splitlines()), manifest["importedCount"])


if __name__ == "__main__":
    unittest.main()
