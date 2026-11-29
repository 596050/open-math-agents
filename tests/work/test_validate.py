"""Boundary tests for generic contributions. No contributed code is executed."""
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


validator = module("work_validator_tests", ROOT / "scripts/work/validate.py")
builder = module("work_builder_tests", ROOT / "scripts/work/build.py")
ID = "95bb957c-04e6-4878-853a-451674638852"
RID = "e9bdb6ef-30d6-43f9-95d3-f40a9e80c3cb"
REPORT = b"# Proposed result\n\nThis report records the exact scope, method, evidence and limitations of a proposed research contribution. It does not assert independent verification.\n"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def problem(record_type="research-question", status="open"):
    return {"id": "science.question", "title": "A precise scientific question", "kind": "external", "recordType": record_type, "researchStatus": status, "disciplines": ["physics"], "source": "Original source", "sourceKey": "source", "sourceId": "Q1", "sourceUrl": "https://example.org/q1", "sourceRevision": "pinned-revision"}


def manifest(track="research"):
    details = {
        "research": {"method": "A scoped analysis of the stated assumptions.", "resultType": "negative-result", "limitations": "This does not establish the unrestricted general claim."},
        "specify": {"assumptions": [], "definitions": ["The object is a finite simple graph."], "goal": "Determine a bound for the selected finite family.", "acceptance": ["State exact quantifiers and boundary cases."]},
        "formalize": {"language": "Lean 4", "target": "Example.main", "toolchain": "leanprover/lean4:v4.20.0", "command": "lake build Example", "correspondence": "The target only covers the selected finite case."},
        "benchmark": {"dataset": "Dataset v1", "split": "test-split-a", "evaluator": "evaluator@abc123", "environment": "Python 3.12, CPU", "metrics": [{"name": "mean error", "value": 0.125, "unit": None, "direction": "lower", "uncertainty": "One run; no uncertainty estimate."}]},
        "reproduce": {"target": "Published result 1", "method": "Repeat the stated finite computation.", "result": "Agreement within the stated tolerance.", "limitations": "Only this configuration was examined."},
        "review": {"target": "The source status claim", "method": "Compare the primary source and its cited evidence.", "assessment": "A narrower claim is supported by the cited source.", "limitations": "No independent formal proof was run."},
    }
    return {"schemaVersion": "1.0.0", "id": ID, "problemId": "science.question", "track": track, "title": "A scoped contribution to the question", "summary": "This contribution records a limited method and result with explicit limitations.", "author": "researcher", "createdAt": "2026-01-01T00:00:00Z", "source": {"name": "Original source", "key": "source", "id": "Q1", "url": "https://example.org/q1", "revision": "pinned-revision"}, "claim": {"scope": "Only the explicitly defined finite case is assessed by this contribution.", "status": "proposed"}, "report": {"path": "report.md", "sha256": sha(REPORT)}, "evidence": [], "details": details[track]}


class ContributionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.package = self.root / "work/submissions" / ID
        self.package.mkdir(parents=True)
        self.problems = {"science.question": problem()}
        self.data = manifest()
        self.write()

    def write(self):
        (self.package / "report.md").write_bytes(REPORT)
        self.write_manifest()

    def write_manifest(self):
        (self.package / "submission.json").write_text(json.dumps(self.data, indent=2) + "\n", encoding="utf-8")

    def check(self):
        return validator.validate_package(self.package, self.problems, root=self.root)

    def rejected(self, pattern=None):
        with self.assertRaisesRegex(validator.ValidationError, pattern or "."):
            self.check()

    def add_artifact(self, name="artifacts/evidence.json", content=b'{"observed":true}\n'):
        path = self.package / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        self.data["evidence"].append({"kind": "artifact", "label": "Recorded result", "path": name, "sha256": sha(content)})
        self.write_manifest()
        return path

    def review(self, digest_value=None, reviewer="maintainer"):
        submission = self.check()
        directory = self.root / "work/reviews"
        directory.mkdir(parents=True, exist_ok=True)
        value = {"schemaVersion": "1.0.0", "id": RID, "submissionId": ID, "submissionSha256": digest_value or submission["sha256"], "verdict": "accepted-contribution", "reviewer": reviewer, "createdAt": "2026-01-02T00:00:00Z", "scope": "Review of the limited contribution and its declared evidence.", "rationale": "The report is suitable for inclusion as a scoped proposed contribution; scientific truth is not independently certified.", "evidence": []}
        path = directory / f"{RID}.json"
        path.write_text(json.dumps(value) + "\n", encoding="utf-8")
        return path, submission

    def test_valid_tracks_and_negative_result_remain_proposed(self):
        for track in sorted(validator.TRACKS):
            with self.subTest(track=track):
                self.data = manifest(track)
                self.problems["science.question"] = problem("benchmark-task" if track == "benchmark" else "research-question")
                self.write_manifest()
                result = self.check()
                self.assertEqual(result["manifest"]["claim"]["status"], "proposed")
                self.assertEqual(result["files"], [f"work/submissions/{ID}/report.md", f"work/submissions/{ID}/submission.json"])

    def test_wrong_track_and_known_result_are_rejected(self):
        self.data = manifest("benchmark"); self.write_manifest()
        self.rejected("not offered")
        self.data = manifest(); self.write_manifest()
        for kind, status in [("research-result", "unknown"), ("research-question", "solved"), ("dataset-membership", "not-applicable")]:
            with self.subTest(kind=kind):
                self.problems["science.question"] = problem(kind, status)
                self.rejected("not offered")

    def test_benchmark_aliases_have_same_policy(self):
        self.data = manifest("benchmark"); self.write_manifest()
        for kind in validator.BENCHMARK:
            self.problems["science.question"] = problem(kind, "not-applicable")
            self.check()

    def test_unknown_problem_and_wrong_source_are_rejected(self):
        self.problems = {}
        self.rejected("Unknown problemId")
        self.problems = {"science.question": problem()}
        for field in ["name", "key", "id", "revision", "url"]:
            with self.subTest(field=field):
                self.data = manifest(); self.data["source"][field] = "https://wrong.example" if field == "url" else "wrong"
                self.write_manifest(); self.rejected("source")

    def test_genuinely_unknown_source_values_may_be_null(self):
        self.problems = {"science.question": {"id": "science.question", "recordType": "research-question", "researchStatus": "open"}}
        self.data["source"] = dict.fromkeys(["name", "key", "id", "url", "revision"])
        self.write_manifest(); self.check()

    def test_no_self_issued_verification_or_unknown_fields(self):
        for field in ["verified", "solved", "points", "certificate", "review", "accepted"]:
            with self.subTest(field=field):
                self.data = manifest(); self.data[field] = True
                self.write_manifest(); self.rejected("Additional properties")
        self.data = manifest(); self.data["claim"]["status"] = "verified"; self.write_manifest(); self.rejected("proposed")
        self.data = manifest(); self.data["details"]["verified"] = True; self.write_manifest(); self.rejected("Additional properties")

    def test_incomplete_track_details_rejected(self):
        for track, missing in [("benchmark", "dataset"), ("formalize", "correspondence"), ("specify", "acceptance"), ("reproduce", "result"), ("review", "assessment"), ("research", "limitations")]:
            with self.subTest(track=track):
                self.data = manifest(track); self.data["details"].pop(missing); self.write_manifest(); self.rejected("required property")

    def test_empty_benchmark_metrics_and_non_finite_values_rejected(self):
        self.data = manifest("benchmark"); self.data["details"]["metrics"] = []; self.write_manifest(); self.rejected("non-empty")
        self.data = manifest("benchmark"); self.data["details"]["metrics"][0]["value"] = float("nan"); self.write_manifest(); self.rejected("Non-finite")

    def test_json_exponent_overflow_cannot_be_a_benchmark_metric(self):
        self.data = manifest("benchmark")
        self.problems["science.question"] = problem("benchmark-task", "not-applicable")
        wire = json.dumps(self.data)
        for literal in ("1e9999", "-1e9999"):
            with self.subTest(literal=literal):
                (self.package / "submission.json").write_text(wire.replace('"value": 0.125', f'"value": {literal}'), encoding="utf-8")
                self.rejected("non-finite JSON number from exponent overflow")
        (self.package / "submission.json").write_text(wire.replace('"value": 0.125', '"value": 1e308'), encoding="utf-8")
        self.check()

    def test_duplicate_json_key_rejected(self):
        (self.package / "submission.json").write_text('{"id":"first","id":"second"}', encoding="utf-8")
        self.rejected("Duplicate JSON key")

    def test_local_evidence_is_hashed_and_exact_file_set_is_returned(self):
        self.add_artifact()
        result = self.check()
        self.assertEqual(len(result["files"]), 3)
        self.assertIn(f"work/submissions/{ID}/artifacts/evidence.json", result["files"])
        self.assertEqual(result["sha256"], sha((self.package / "submission.json").read_bytes()))

    def test_unlisted_and_changed_artifacts_rejected(self):
        path = self.add_artifact()
        path.write_text('{"changed":true}', encoding="utf-8"); self.rejected("SHA-256 mismatch")
        path.unlink(); self.data["evidence"] = []; self.write_manifest()
        (self.package / "artifacts/unlisted.txt").write_text("not listed", encoding="utf-8"); self.rejected("Unlisted artifact")

    def test_report_hash_and_duplicate_artifact_path_rejected(self):
        (self.package / "report.md").write_bytes(REPORT + b" changed\n"); self.rejected("report.md SHA-256")
        self.write(); self.add_artifact(); self.data["evidence"].append(copy.deepcopy(self.data["evidence"][0])); self.write_manifest(); self.rejected("Duplicate local evidence")

    def test_artifact_traversal_backslash_hidden_and_percent_paths_rejected(self):
        for path in ["artifacts/../secret.txt", "artifacts//file.txt", "artifacts/.hidden", "artifacts/a\\b.txt", "artifacts/%2e%2e/secret.txt", "/etc/passwd"]:
            with self.subTest(path=path):
                self.data = manifest(); self.data["evidence"] = [{"kind": "artifact", "label": "Evidence", "path": path, "sha256": "0" * 64}]
                self.write_manifest(); self.rejected()

    def test_symlinked_report_and_directory_rejected(self):
        original = self.root / "outside.md"; original.write_bytes(REPORT)
        report = self.package / "report.md"; report.unlink(); report.symlink_to(original)
        self.rejected("Symlink")
        report.unlink(); report.write_bytes(REPORT)
        (self.package / "artifacts").symlink_to(self.root, target_is_directory=True)
        self.rejected("Symlink")

    def test_hardlinked_or_executable_file_rejected(self):
        other = self.root / "other.txt"; other.write_bytes(REPORT)
        report = self.package / "report.md"; report.unlink(); os.link(other, report)
        self.rejected("non-linked")
        report.unlink(); report.write_bytes(REPORT); report.chmod(0o755)
        self.rejected("executable")

    def test_artifact_type_size_and_package_count_limits(self):
        path = self.add_artifact("artifacts/result.exe", b"MZ fake executable"); self.rejected("unsupported local artifact")
        path.unlink(); self.data["evidence"] = []; self.write_manifest()
        path = self.add_artifact("artifacts/plot.png", b"not a PNG"); self.rejected("file type")
        path.unlink(); self.data["evidence"] = []; self.write_manifest()
        self.add_artifact("artifacts/data.txt", b"a" * 100)
        with patch.object(validator, "MAX_ARTIFACT", 50): self.rejected("byte limit")
        with patch.object(validator, "MAX_FILES", 2): self.rejected("file-count")
        with patch.object(validator, "MAX_PACKAGE", 100): self.rejected("total-size")

    def test_file_directory_id_mismatch_rejected(self):
        self.data["id"] = RID; self.write_manifest(); self.rejected("does not match")
        with self.assertRaisesRegex(validator.ValidationError, "Parent traversal"):
            validator.validate_package(Path("work/submissions/../other"), self.problems, root=self.root)

    def test_urls_reject_credentials_and_active_schemes_without_fetching(self):
        for url in ["javascript:alert(1)", "file:///etc/passwd", "https://user:password@example.org/data", "https://example.org/white space"]:
            with self.subTest(url=url):
                self.data["evidence"] = [{"kind": "reference", "label": "Source", "url": url}]
                self.write_manifest(); self.rejected()
        self.data["evidence"] = [{"kind": "reference", "label": "Unavailable but syntactically valid external evidence", "url": "https://nonexistent.invalid/no-fetch"}]
        self.write_manifest(); self.check()

    def test_formalization_commands_are_never_executed(self):
        marker = self.root / "must-not-exist"
        self.data = manifest("formalize"); self.data["details"]["command"] = f"touch {marker}"
        self.add_artifact("artifacts/attempt.py", f"open({str(marker)!r}, 'w').write('unsafe')\n".encode())
        self.check(); self.assertFalse(marker.exists())

    def test_valid_review_updates_only_scoped_index_state(self):
        self.review()
        result = validator.validate_all(root=self.root, problems=self.problems)
        self.assertTrue(result["ok"], result["errors"])
        index = builder.build_index(result); row = index["submissions"][0]
        self.assertEqual(row["state"], "accepted-contribution")
        self.assertEqual(row["claim"]["status"], "proposed")
        self.assertEqual(row["reviews"][0]["submissionSha256"], row["submissionSha256"])
        self.assertFalse(any(key in row for key in ["solved", "verified", "points", "certificate", "solution"]))

    def test_stale_review_never_reaches_read_index(self):
        self.review(digest_value="0" * 64)
        result = validator.validate_all(root=self.root, problems=self.problems)
        self.assertFalse(result["ok"])
        self.assertTrue(any("Stale review" in error for error in result["errors"]))
        with self.assertRaises(builder.ValidationError): builder.build_index(result)

    def test_manifest_edit_invalidates_previous_review_even_when_report_is_unchanged(self):
        self.review(); self.data["summary"] += " A revised interpretation."; self.write_manifest()
        result = validator.validate_all(root=self.root, problems=self.problems)
        self.assertFalse(result["ok"])
        self.assertTrue(any("Stale review" in error for error in result["errors"]))

    def test_self_acceptance_and_review_predating_submission_rejected(self):
        path, submission = self.review(reviewer="RESEARCHER")
        with self.assertRaisesRegex(validator.ValidationError, "own contribution"):
            validator.validate_review(path, {ID: submission}, root=self.root)
        data = json.loads(path.read_text()); data["reviewer"] = "maintainer"; data["createdAt"] = "2025-12-31T00:00:00Z"; path.write_text(json.dumps(data))
        with self.assertRaisesRegex(validator.ValidationError, "precedes"):
            validator.validate_review(path, {ID: submission}, root=self.root)

    def test_cli_returns_exact_safe_file_list_and_structured_error(self):
        fixtures = self.root / "problems.json"; fixtures.write_text(json.dumps(self.problems))
        command = [sys.executable, str(ROOT / "scripts/work/validate.py"), "--root", str(self.root), "--package", f"work/submissions/{ID}", "--problems", str(fixtures), "--json"]
        success = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(success.returncode, 0, success.stderr + success.stdout)
        result = json.loads(success.stdout); self.assertTrue(result["ok"]); self.assertEqual(len(result["submissions"][0]["files"]), 2)
        self.data["claim"]["status"] = "solved"; self.write_manifest()
        failure = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(failure.returncode, 1); self.assertFalse(json.loads(failure.stdout)["ok"])

    def test_empty_repository_build_is_deterministic(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            result = validator.validate_all(root=root)
            self.assertEqual(builder.build_index(result), {"schemaVersion": "1.0.0", "submissions": []})
            command = [sys.executable, "-I", str(ROOT / "scripts/work/build.py"), "--root", str(root)]
            run = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr + run.stdout)
            self.assertEqual(json.loads((root / "data/gen/work-contributions.json").read_text()), {"schemaVersion": "1.0.0", "submissions": []})

    def test_source_loader_matches_native_and_editorial_dispatch_status(self):
        data = self.root / "data"; data.mkdir()
        rows = [
            {"id": "native.known", "kind": "known", "source": "Native"},
            {"id": "native.warmup", "kind": "warmup", "source": "Native"},
            {"id": "native.textbook", "kind": "warmup", "category": "textbook", "source": "Native"},
            {"id": "native.settled", "kind": "open", "erdosState": "proved", "decl": "native.settled", "source": "Native"},
            {"id": "native.open", "kind": "open", "source": "Native"},
        ]
        (data / "catalog.json").write_text(json.dumps({"problems": rows, "meta": {}}))
        (data / "status_overrides.json").write_text(json.dumps({"entries": [{"id": "native.open", "status": "claimed"}]}))
        found = validator.load_problems(self.root, {row["id"] for row in rows})
        for ident in ["native.known", "native.warmup", "native.textbook", "native.settled"]:
            self.assertEqual(found[ident]["researchStatus"], "solved")
            self.assertNotIn("research", validator.allowed_tracks(found[ident]))
        self.assertEqual(found["native.open"]["researchStatus"], "claimed-solved")

    def test_source_loader_reads_only_requested_import_family_and_editorial_status(self):
        import gzip
        directory = self.root / "data/imported"; directory.mkdir(parents=True)
        row = {**problem(), "id": "ext-example-q1", "sourceKey": "example"}
        (directory / "example.manifest.json").write_text(json.dumps({"sourceKey": "example", "sourceRevision": "pinned-revision", "archives": [{"file": "example.part-00001.jsonl.gz"}]}))
        with gzip.open(directory / "example.part-00001.jsonl.gz", "wt", encoding="utf-8") as stream: stream.write(json.dumps(row) + "\n")
        # An unrelated archive need not be present; this bounded lookup does not open it.
        (directory / "unrelated.manifest.json").write_text(json.dumps({"sourceKey": "unrelated", "archives": [{"file": "unrelated.part-00001.jsonl.gz"}]}))
        catalogue = self.root / "catalogue"; catalogue.mkdir()
        (catalogue / "status-overrides.json").write_text(json.dumps({"entries": [{"id": row["id"], "status": "solved"}]}))
        found = validator.load_problems(self.root, {row["id"]})
        self.assertEqual(found[row["id"]]["sourceRevision"], "pinned-revision")
        self.assertEqual(found[row["id"]]["researchStatus"], "solved")
        self.assertNotIn("research", validator.allowed_tracks(found[row["id"]]))

    def test_source_loader_retains_settled_work_only_cards_without_reopening_them(self):
        data = self.root / "data"; (data / "gen").mkdir(parents=True)
        ident = "archived.question"
        (data / "catalog.json").write_text(json.dumps({"meta": {}, "problems": [
            {"id": ident, "kind": "unformalized", "source": "Historical source", "ref": "https://example.org/archive"},
        ]}))
        card = [ident, "Historical result", 0, 0, [], [], 1, 1, None, 0, None, "", 0, [0], 0, 0, 0]
        (data / "gen/cards.json").write_text(json.dumps({
            "kinds": ["unformalized"], "recordTypes": ["research-question"], "researchStatuses": ["solved"],
            "rows": [], "workOnlyRows": [card],
        }))
        found = validator.load_problems(self.root, {ident})
        self.assertEqual(found[ident]["kind"], "unformalized")
        self.assertEqual(found[ident]["researchStatus"], "solved")
        self.assertEqual(found[ident]["ref"], "https://example.org/archive")
        self.assertNotIn("research", validator.allowed_tracks(found[ident]))
        self.assertIn("reproduce", validator.allowed_tracks(found[ident]))

    def test_trusted_validator_ignores_candidate_catalogue_and_schema_changes(self):
        import shutil
        trusted = self.root / "trusted"; (trusted / "scripts/work").mkdir(parents=True)
        (trusted / "catalogue/schemas").mkdir(parents=True); (trusted / "data").mkdir()
        shutil.copyfile(ROOT / "scripts/work/validate.py", trusted / "scripts/work/validate.py")
        for name in ("contribution.schema.json", "review.schema.json"):
            shutil.copyfile(ROOT / "catalogue/schemas" / name, trusted / "catalogue/schemas" / name)
        (trusted / "data/catalog.json").write_text(json.dumps({"problems": [problem()], "meta": {}}))
        # Neither a forged source record nor an allowing schema in candidate is authoritative.
        (self.root / "data").mkdir(); (self.root / "data/catalog.json").write_text(json.dumps({"problems": [{**problem(), "source": "Forged source"}]}))
        (self.root / "catalogue/schemas").mkdir(parents=True)
        (self.root / "catalogue/schemas/contribution.schema.json").write_text("true")
        command = [sys.executable, "-I", str(trusted / "scripts/work/validate.py"), "--root", str(self.root), "--catalogue-root", str(trusted), "--all", "--json"]
        first = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(first.returncode, 0, first.stderr + first.stdout)
        self.data["source"]["name"] = "Forged source"; self.write_manifest()
        second = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(second.returncode, 1)
        self.assertTrue(any("source.name" in e for e in json.loads(second.stdout)["errors"]))
        self.data = manifest(); self.data["verified"] = True; self.write_manifest()
        third = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(third.returncode, 1)
        self.assertTrue(any("Additional properties" in e for e in json.loads(third.stdout)["errors"]))


if __name__ == "__main__":
    unittest.main()
