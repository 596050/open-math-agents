"""Semantic boundaries of the public catalogue projection (no network or Lean)."""
import copy
import gzip
import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("academic_catalogue", ROOT / "scripts/catalogue/academic_catalogue.py")
catalogue = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(catalogue)


def source_row(**changes):
    row = {
        "id": "ext-test-source-a", "sourceKey": "test-source", "sourceId": "a",
        "source": "Test source", "sourceUrl": "https://example.org/problem/a",
        "sourceRepository": "https://example.org/repository", "sourceRevision": "pin-1",
        "title": "A precise test conjecture", "statement": "For every n, P(n).",
        "statementFormat": "text", "recordType": "research-question", "researchStatus": "open",
        "sourceStatus": "Open", "disciplines": ["mathematics"], "fields": ["Number theory"],
        "authors": [], "references": [], "tags": [],
        "rights": {"license": "CC-BY-4.0", "mode": "full-text", "attribution": "Test authors"},
        "verification": {"state": "unverified", "method": "external-review", "note": "Source claims only."},
        "sourceMetadata": {},
    }
    row.update(changes)
    return row


def projected(**changes):
    return catalogue.project_imported(source_row(**changes), {}, "data/imported/test-source.jsonl.gz")


def offer(**changes):
    value = {
        "id": "test-prize", "title": "An academic challenge", "sponsor": "Example sponsor",
        "problemIds": ["ext-test-source-a"],
        "amount": {"value": 1000, "currency": "INR", "scope": "shared-pool", "display": "INR 1,000 shared pool"},
        "availability": "open", "eligibility": {"scope": "global", "summary": "Anyone worldwide may enter.", "evidenceUrls": ["https://example.org/rules"]},
        "deadline": None, "deadlineNote": "No fixed deadline stated.", "conditions": ["Sponsor review required."],
        "rulesUrl": "https://example.org/rules", "evidenceUrls": ["https://example.org/rules"],
        "checkedAt": "2026-11-28", "notes": [],
    }
    value.update(changes)
    return value


def prize_document(offers=None):
    return {"schemaVersion": "1.0.0", "checkedAt": "2026-11-28", "offers": offers or []}


def write_json(root, relative, value):
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(value).encode()
    if path.suffix == ".gz":
        path.write_bytes(gzip.compress(payload, mtime=0))
    else:
        path.write_bytes(payload)


class ResearchAndFormalizationTests(unittest.TestCase):
    def test_top_level_lean_artifacts_map_without_a_build_claim(self):
        record = projected(formalization={"language": "Lean 4", "availability": "statement", "files": [{"role": "statement", "url": "https://example.org/pin/target.lean"}], "targets": [{"declaration": "Target"}], "toolchain": "leanprover/lean4:v4.33.1", "scope": "full-source-question", "review": "unreviewed"})
        self.assertEqual(record["formalization"]["stage"], "lean-statement")
        self.assertEqual(record["formalization"]["sourceUrl"], "https://example.org/pin/target.lean")
        self.assertEqual(record["formalization"]["declaration"], "Target")
        self.assertFalse(record["formalization"]["compiled"])
        self.assertEqual(record["formalization"]["semanticAlignment"], "unreviewed")

    def test_benchmark_availability_is_not_a_research_open_claim(self):
        for status in ["open", "ongoing", "candidate", "archived"]:
            record = projected(recordType="benchmark", researchStatus=status)
            self.assertEqual(record["classification"]["kind"], "benchmark-task")
            self.assertEqual(record["research"]["status"], "not-applicable")
            self.assertEqual(record["extensions"]["importedResearchStatus"], status)
        self.assertEqual(projected(recordType="benchmark", researchStatus="solved")["research"]["status"], "solved")

    def test_unfinished_proof_marker_does_not_imply_open_research(self):
        record = projected(recordType="formalization-task", researchStatus="unknown", sourceStatus="sorry-in-pinned-snapshot", sourceMetadata={"formalization": {"stage": "statement-available", "format": "lean4", "compiled": True}})
        self.assertEqual(record["research"]["status"], "unknown")
        self.assertEqual(record["formalization"]["stage"], "lean-statement")
        self.assertFalse(record["formalization"]["compiled"])
        self.assertFalse(record["formalization"]["proofDispatchReady"])
        self.assertFalse(record["legacy"]["checkerEligible"])

    def test_incomplete_lean_target_remains_flagged(self):
        record = projected(sourceMetadata={"formalization": {"stage": "statement-incomplete", "format": "lean4"}, "statementUsableAsResearchTarget": False})
        self.assertEqual(record["formalization"]["stage"], "lean-statement")
        self.assertEqual(record["formalization"]["semanticAlignment"], "source-flagged")
        self.assertTrue(any("Repair" in item for item in record["formalization"]["acceptanceCriteria"]))

    def test_exact_formula_and_correction_evidence_are_retained(self):
        text = "% Status : Open\nfof(test,conjecture,![X] : p(X)).\n"
        record = projected(statement=text, statementFormat="tptp", researchStatus="refuted", sourceMetadata={"formalization": {"sourceLanguage": "TPTP", "readiness": "precise-specification"}, "statusCorrection": {"evidenceUrl": "https://example.org/counterexample"}})
        self.assertEqual(record["statement"]["text"], text)
        self.assertEqual(record["source"]["originalStatus"], "Open")
        self.assertEqual(record["research"]["status"], "refuted")
        self.assertIn("https://example.org/counterexample", record["research"]["evidenceUrls"])
        self.assertEqual(record["formalization"]["stage"], "formal-specification")

    def test_status_override_keeps_original_status_and_evidence(self):
        record = projected()
        evidence = {"status": "claimed", "date": "2026-11-27", "summary": "A solution is claimed.", "sources": ["https://example.org/claim"]}
        catalogue.apply_status_evidence(record, evidence, "catalogue-status-override", "catalogue/status-overrides.json")
        self.assertEqual(record["research"]["status"], "claimed-solved")
        self.assertEqual(record["source"]["originalStatus"], "Open")
        self.assertEqual(record["research"]["evidenceUrls"], evidence["sources"])
        self.assertEqual(record["extensions"]["statusHistory"][0]["previous"]["status"], "open")
        self.assertFalse(record["formalization"]["compiled"])


class RightsAndIdentityTests(unittest.TestCase):
    def test_unknown_source_license_cannot_export_source_text(self):
        record = projected(rights={"license": "NOASSERTION", "mode": "full-text"})
        self.assertEqual(record["source"]["reuse"], "metadata-only")
        self.assertEqual(record["statement"]["text"], "")
        self.assertEqual(record["extensions"]["omittedStatement"]["sha256"], hashlib.sha256(b"For every n, P(n).").hexdigest())
        record["statement"]["text"] = "Illegitimate copied text"
        self.assertTrue(any("metadata-only" in e for e in catalogue.validate_records([record], prize_document(), use_schema=False)))

    def test_arxiv_metadata_cc0_does_not_license_abstracts(self):
        row = {"id": "arxiv-example", "title": "A paper", "kind": "unformalized", "source": "arXiv abstracts (not formalized)", "statement": "An abstract not licensed for reuse.", "fields": [], "license": "Abstract from arXiv (metadata CC0); see the paper"}
        record = catalogue.project_native(row, {}, "data/extra2.json")
        self.assertEqual(record["statement"]["text"], "")
        self.assertEqual(record["source"]["reuse"], "metadata-only")

    def test_independently_written_summary_is_distinct_from_source_copy(self):
        record = projected(rights={"license": "NOASSERTION", "mode": "summary", "attribution": "Original curator summary"})
        self.assertEqual(record["source"]["reuse"], "original-summary")
        self.assertTrue(record["statement"]["text"])
        self.assertFalse(catalogue.validate_records([record], prize_document(), use_schema=False))

    def test_matching_titles_create_relations_and_do_not_merge_records(self):
        a = projected()
        b = projected(id="ext-other-b", sourceKey="other", sourceId="b")
        groups = catalogue.add_relations([a, b], {a["id"]: a, b["id"]: b})
        self.assertEqual(len(groups), 1)
        self.assertEqual(set(groups[0]["problemIds"]), {a["id"], b["id"]})
        relations = a["relations"] + b["relations"]
        self.assertTrue(relations)
        self.assertEqual({r["type"] for r in relations}, {"possible-duplicate"})

    def test_same_erdos_number_is_not_mathematical_equivalence(self):
        native = catalogue.project_native({"id": "Erdos1.erdos_1.variants.x", "title": "Variant", "kind": "open", "fields": [], "erdos": 1}, {"license": "Apache-2.0"}, "data/catalog.json")
        foreign = projected(sourceMetadata={"external_ids": [{"scheme": "erdosproblems", "identifier": "1"}]})
        catalogue.add_relations([native, foreign], {r["id"]: r for r in [native, foreign]})
        relation = foreign["relations"][0]
        self.assertEqual(relation["type"], "same-source-problem")
        self.assertIn("variants", relation["basis"])


class PrizeTests(unittest.TestCase):
    def test_global_filter_requires_current_open_explicit_global_offer(self):
        instant = "2026-11-28T12:00:00Z"
        self.assertTrue(catalogue.offer_is_available(offer(), instant, True))
        for status in ["claimed", "closed", "awarded", "paused", "unconfirmed"]:
            self.assertFalse(catalogue.offer_is_available(offer(availability=status), instant, True))
        for scope in ["restricted", "unspecified"]:
            p = offer(eligibility={"scope": scope, "summary": "", "evidenceUrls": []})
            self.assertFalse(catalogue.offer_is_available(p, instant, True))
        self.assertFalse(catalogue.offer_is_available(offer(deadline="2026-11-28T11:59:59Z"), instant, True))
        self.assertTrue(catalogue.offer_is_available(offer(deadline="2026-11-29T00:00:00Z"), instant, True))

    def test_date_only_legacy_deadline_includes_stated_day(self):
        p = offer(deadline="2026-11-28")
        self.assertTrue(catalogue.offer_is_available(p, "2026-11-28T12:00:00Z", True))
        self.assertFalse(catalogue.offer_is_available(p, "2026-11-29T00:00:00Z", True))

    def test_shared_offer_is_not_repeated_for_each_formulation(self):
        a, b = projected(), projected(id="ext-test-source-b")
        a["prizeIds"], b["prizeIds"] = ["test-prize"], ["test-prize"]
        p = offer(problemIds=[a["id"], b["id"]])
        selected = catalogue.unique_offers_for_records([a, b], [p])
        self.assertEqual(selected, [p])
        self.assertEqual(selected[0]["amount"]["scope"], "shared-pool")
        self.assertEqual(selected[0]["amount"]["value"], 1000)

    def test_prize_links_are_bidirectional_and_checked(self):
        record = projected()
        record["prizeIds"] = ["missing"]
        self.assertTrue(any("unknown prize" in e for e in catalogue.validate_records([record], prize_document(), use_schema=False)))
        p = offer(problemIds=["absent"])
        self.assertTrue(any("missing problem" in e for e in catalogue.validate_records([projected()], prize_document([p]), use_schema=False)))

    def test_schema_accepts_indian_currency_and_variable_scope(self):
        record = projected()
        record["prizeIds"] = ["test-prize"]
        p = offer()
        self.assertFalse(catalogue.validate_records([record], prize_document([p]), root=ROOT))
        p["amount"] = {"value": None, "currency": "EUR", "scope": "variable", "display": "Reward depends on improvement"}
        self.assertFalse(catalogue.validate_records([record], prize_document([p]), root=ROOT))


class LoaderAndBuildTests(unittest.TestCase):
    def test_sharded_inputs_preserve_count_and_aggregate_integrity(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            destination = root / "data/imported"
            destination.mkdir(parents=True)
            payloads, archives = [], []
            for index in range(2):
                row = source_row(id=f"ext-test-source-{index}", sourceId=str(index))
                payload = (json.dumps(row) + "\n").encode()
                packed = gzip.compress(payload, mtime=0)
                name = f"test-source.part-{index + 1:05}.jsonl.gz"
                (destination / name).write_bytes(packed)
                archives.append({"file": name, "count": 1, "payloadSha256": hashlib.sha256(payload).hexdigest(), "compressedSha256": hashlib.sha256(packed).hexdigest()})
                payloads.append(payload)
            manifest = {"sourceKey": "test-source", "revision": "pin-1", "importedCount": 2, "payloadSha256": hashlib.sha256(b"".join(payloads)).hexdigest(), "archives": archives}
            write_json(root, "data/imported/test-source.manifest.json", manifest)
            records, context = catalogue.load_records(root)
            self.assertEqual(len(records), 2)
            self.assertEqual(context["inputOccurrences"], 2)
            archives[1]["count"] = 9
            write_json(root, "data/imported/test-source.manifest.json", manifest)
            with self.assertRaisesRegex(ValueError, "Count"):
                catalogue.load_records(root)

    def test_bounded_export_parts_are_lossless_and_reproducible(self):
        records = [projected(id=f"ext-test-source-{i}", statement="".join(hashlib.sha256(f"{i}:{n}".encode()).hexdigest() for n in range(20))) for i in range(20)]
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            index = catalogue.write_bounded_catalogue(records, output, max_bytes=2048)
            self.assertGreater(len(index["archives"]), 1)
            self.assertTrue(all(part["bytes"] <= 2048 for part in index["archives"]))
            payload = b"".join(gzip.decompress((output / part["file"]).read_bytes()) for part in index["archives"])
            self.assertEqual([json.loads(line) for line in payload.splitlines()], records)
            self.assertEqual(hashlib.sha256(payload).hexdigest(), index["payloadSha256"])
            self.assertEqual(catalogue.write_bounded_catalogue(records, output, max_bytes=2048), index)

    def test_row_packing_overlap_status_review_and_proof_file_boundary(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            native = {"id": "Native.claim", "title": "Native conjecture", "kind": "open", "category": "research open", "fields": ["Computer Science"], "lean": "theorem claim : True", "decl": "claim", "statement": "Claim"}
            write_json(root, "data/catalog.json", {"meta": {"license": "Apache-2.0"}, "problems": [native]})
            write_json(root, "data/extra2.json", {"meta": {}, "sources": ["MathOverflow (not formalized)"], "licenses": {"MathOverflow (not formalized)": "CC BY-SA 4.0"}, "rows": [["mo-42", "An existing question", 0, ["Algebra"], "First copy", "https://mathoverflow.net/questions/42", ["A"], 80, 55, [], "Algebra", 0]]})
            write_json(root, "data/extra3.json.gz", {"meta": {"statusChecked": False, "license": "CC BY-SA 4.0"}, "rows": [[42, "Duplicate question", [], [], 1, 2, 0, "2020-01-01", "A", "Second copy"], [43, "Unassessed question", [], [], 1, 2, 0, "2020-01-01", "A", "Question"]]})
            (root / "proofs").mkdir()
            (root / "proofs/Native.claim.lean").write_text("theorem anything : False := by sorry")
            records, context = catalogue.load_records(root)
            by_id = {r["id"]: r for r in records}
            self.assertEqual(len(records), 3)
            self.assertEqual(context["inputOccurrences"], 4)
            self.assertEqual(by_id["Native.claim"]["research"]["status"], "open")
            self.assertFalse(by_id["Native.claim"]["formalization"]["compiled"])
            self.assertEqual(by_id["mo-43"]["research"]["status"], "unknown")
            self.assertEqual(by_id["mo-42"]["statement"]["text"], "First copy")
            self.assertEqual(by_id["mo-42"]["extensions"]["native"]["fame"], 80)
            self.assertEqual(by_id["mo-42"]["extensions"]["native"]["difficulty"], 55)
            write_json(root, "content/open_review.json", {"known": {"Native.claim": {"reason": "Already a known result.", "date": "2026-11-26"}}})
            write_json(root, "data/status_overrides.json", {"entries": [{"id": "Native.claim", "status": "claimed", "summary": "Review in progress.", "date": "2026-11-27"}]})
            write_json(root, "catalogue/status-overrides.json", {"entries": [{"id": "Native.claim", "status": "solved", "summary": "Latest attributed review.", "date": "2026-11-28"}]})
            records, _ = catalogue.load_records(root)
            result = next(r for r in records if r["id"] == "Native.claim")
            self.assertEqual(result["research"]["status"], "solved")
            self.assertEqual(result["source"]["originalStatus"]["kind"], "open")
            self.assertEqual(len(result["extensions"]["statusHistory"]), 3)

    def test_manifest_detects_truncation_payload_change_and_revision_change(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "data/imported/test-source.jsonl.gz"
            path.parent.mkdir(parents=True)
            row = source_row()
            payload = (json.dumps(row) + "\n").encode()
            path.write_bytes(gzip.compress(payload, mtime=0))
            manifest = {"sourceKey": "test-source", "revision": "pin-1", "importedCount": 1, "payloadSha256": hashlib.sha256(payload).hexdigest()}
            write_json(root, "data/imported/test-source.manifest.json", manifest)
            self.assertEqual(len(catalogue.load_records(root)[0]), 1)
            row["title"] = "Changed without updating manifest"
            path.write_bytes(gzip.compress((json.dumps(row) + "\n").encode(), mtime=0))
            with self.assertRaisesRegex(ValueError, "SHA256"):
                catalogue.load_records(root)
            row["sourceRevision"] = "pin-2"
            path.write_bytes(gzip.compress((json.dumps(row) + "\n").encode(), mtime=0))
            with self.assertRaisesRegex(ValueError, "Revision"):
                catalogue.load_records(root)
            path.write_bytes(gzip.compress(b"", mtime=0))
            with self.assertRaisesRegex(ValueError, "Count"):
                catalogue.load_records(root)

    def test_build_bytes_are_reproducible_and_prizes_are_not_summed(self):
        record = projected()
        p = offer()
        record["prizeIds"] = [p["id"]]
        context = {"inputOccurrences": 1, "inputCounts": {"fixture": 1}, "repeatedNativeIds": [], "manifests": {}, "prizes": prize_document([p]), "duplicateCandidates": []}
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            summary = catalogue.build([record], context, output)
            first = (output / "catalogue.jsonl.gz").read_bytes()
            catalogue.build([record], context, output)
            self.assertEqual(first, (output / "catalogue.jsonl.gz").read_bytes())
            self.assertEqual(summary["prizes"]["uniqueOffers"], 1)
            self.assertIsNone(summary["prizes"]["advertisedAmountTotal"])
            self.assertEqual(json.loads(gzip.decompress(first)), record)


if __name__ == "__main__":
    unittest.main()
