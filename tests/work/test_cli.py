import base64
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import shutil
import unittest
from unittest.mock import patch
import urllib.parse

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("academic_work_cli", ROOT / "tools/work.py")
cli = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cli)
SID = "d52a5b3c-55d9-40f4-9a99-86b4bbf5ea9f"
PROBLEM = "ext-example-a"
PACKAGE = "work/submissions/" + SID


class CliTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.client = cli.WorkClient(self.root, cli.DEFAULT_SITE, cli.DEFAULT_REPOSITORY)

    def fixture(self):
        directory = self.root / PACKAGE
        (directory / "artifacts").mkdir(parents=True)
        report = b"# Evidence\nThis is a proposed partial result. The supplied source records the attempted formulation; its correctness and correspondence remain unreviewed.\n"
        artifact = b"from pathlib import Path\nPath('ARTIFACT_WAS_EXECUTED').touch()\n"
        manifest = {
            "schemaVersion": "1.0.0", "id": SID, "problemId": PROBLEM,
            "track": "formalize", "title": "A scoped formulation", "summary": "Proposed formulation for review.",
            "author": "alice", "createdAt": "2026-11-29T00:00:00Z",
            "source": {"name": "Example", "key": "example", "id": "a", "url": None, "revision": None},
            "claim": {"scope": "The formulation only; no proof claim.", "status": "proposed"},
            "report": {"path": "report.md", "sha256": cli.digest(report)},
            "evidence": [{"kind": "code", "label": "Unexecuted source", "path": "artifacts/attempt.py", "sha256": cli.digest(artifact)}],
            "details": {"language": "Lean 4", "target": "Example.target", "toolchain": "lean4:example", "command": "touch COMMAND_WAS_EXECUTED", "correspondence": "Assumptions recorded in report"},
        }
        (directory / "report.md").write_bytes(report)
        (directory / "artifacts/attempt.py").write_bytes(artifact)
        (directory / "submission.json").write_bytes(cli.json_bytes(manifest))
        files = sorted(path.relative_to(self.root).as_posix() for path in directory.rglob("*") if path.is_file())
        validation = {"ok": True, "submissions": [{"id": SID, "problemId": PROBLEM, "sha256": cli.digest((directory / "submission.json").read_bytes()), "files": files}], "reviews": [], "errors": []}
        return manifest, validation

    def test_defaults_and_explicit_configuration(self):
        self.assertEqual(self.client.repository, "596050/open-singularity-agents")
        self.assertEqual(self.client.site, "http://localhost:3001")
        for value in ("https://example.org/user/path", "https://user:pass@example.org", "http://remote.example.org", "file:///etc/passwd"):
            with self.assertRaises(cli.WorkError):
                cli.site_origin(value)
        self.assertEqual(cli.WorkClient(self.root, "https://research.example.org/", "owner/catalogue").site, "https://research.example.org")

    def test_init_downloads_matching_templates_and_hashes_exact_report_bytes(self):
        requests = []
        problem = "ext-example-a/problem?quoted"
        report = "# Report\n\nUnicode: λ and ö.\n"
        def request(path, **options):
            requests.append(path)
            self.assertIn("/api/work/ext-example-a%2Fproblem%3Fquoted/submission?", path)
            query = urllib.parse.parse_qs(urllib.parse.urlsplit(path).query)
            self.assertEqual(query["id"], [SID])
            self.assertEqual(query["handle"], ["alice"])
            if options.get("text"):
                return report
            return {"schemaVersion": "1.0.0", "id": SID, "problemId": problem, "track": "research", "author": "alice", "report": {"path": "report.md", "sha256": "placeholder"}, "claim": {"status": "proposed"}}
        with patch.object(self.client, "request", side_effect=request):
            result = self.client.initialize(problem, "research", "alice", SID)
            with self.assertRaises(cli.WorkError):
                self.client.initialize(problem, "research", "alice", SID)
        manifest = json.loads((self.root / PACKAGE / "submission.json").read_text())
        self.assertEqual(result["state"], "draft")
        self.assertEqual(manifest["report"]["sha256"], cli.digest(report.encode()))
        self.assertEqual((self.root / PACKAGE / "report.md").read_bytes(), report.encode())
        self.assertEqual(len(requests), 2)

    def test_init_rejects_a_different_server_manifest(self):
        with patch.object(self.client, "request", side_effect=[{"id": "foreign", "problemId": PROBLEM}, "# Report\n"]):
            with self.assertRaises(cli.WorkError):
                self.client.initialize(PROBLEM, "research", "alice", SID)
        self.assertFalse((self.root / PACKAGE).exists())

    def test_check_invokes_only_the_data_validator_and_does_not_refresh_hashes(self):
        _, validation = self.fixture()
        before = (self.root / PACKAGE / "submission.json").read_bytes()
        with patch.object(self.client, "run", return_value=json.dumps(validation)) as run:
            self.client.validate(PACKAGE)
        self.assertEqual(run.call_args.args[0][1:], [str(self.root / "scripts/work/validate.py"), "--package", PACKAGE, "--json"])
        self.assertEqual((self.root / PACKAGE / "submission.json").read_bytes(), before)
        self.assertFalse((self.root / "ARTIFACT_WAS_EXECUTED").exists())
        self.assertFalse((self.root / "COMMAND_WAS_EXECUTED").exists())

    def test_hash_refresh_is_explicit_and_rejects_symlinks(self):
        _, _ = self.fixture()
        (self.root / PACKAGE / "report.md").write_bytes(b"# Revised report\n")
        self.client.refresh_hashes(PACKAGE)
        manifest = json.loads((self.root / PACKAGE / "submission.json").read_text())
        self.assertEqual(manifest["report"]["sha256"], cli.digest(b"# Revised report\n"))
        target = self.root / "outside.txt"
        target.write_text("outside")
        evidence = self.root / PACKAGE / "artifacts/attempt.py"
        evidence.unlink()
        evidence.symlink_to(target)
        with self.assertRaises(cli.WorkError):
            self.client.refresh_hashes(PACKAGE)
        self.assertEqual(target.read_text(), "outside")

    def test_submit_dry_run_has_no_remote_calls_and_lists_only_package_files(self):
        _, validation = self.fixture()
        (self.root / "unrelated-secret.txt").write_text("do not submit")
        with patch.object(self.client, "validate", return_value=validation), patch.object(self.client, "gh") as gh:
            result = self.client.submit(PACKAGE, dry_run=True)
        gh.assert_not_called()
        self.assertFalse(result["remoteWrites"])
        self.assertEqual(result["repository"], cli.DEFAULT_REPOSITORY)
        self.assertEqual(result["files"], validation["submissions"][0]["files"])
        self.assertNotIn("unrelated-secret.txt", result["files"])

    def test_real_validator_and_cli_dry_run_agree_without_executing_source(self):
        manifest, _ = self.fixture()
        (self.root / "scripts/work").mkdir(parents=True)
        (self.root / "catalogue/schemas").mkdir(parents=True)
        shutil.copyfile(ROOT / "scripts/work/validate.py", self.root / "scripts/work/validate.py")
        for name in ("contribution.schema.json", "review.schema.json"):
            shutil.copyfile(ROOT / "catalogue/schemas" / name, self.root / "catalogue/schemas" / name)
        imported = self.root / "data/imported"
        imported.mkdir(parents=True)
        (imported / "example.manifest.json").write_text(json.dumps({"sourceKey": "example", "idPrefix": "ext-example-", "dataFile": "example.jsonl.gz"}))
        problem = {"id": PROBLEM, "source": "Example", "sourceKey": "example", "sourceId": "a", "sourceUrl": None, "sourceRevision": None, "recordType": "research-question", "researchStatus": "open"}
        with gzip.open(imported / "example.jsonl.gz", "wt") as stream:
            stream.write(json.dumps(problem) + "\n")
        result = self.client.validate(PACKAGE)
        self.assertTrue(result["ok"])
        self.assertEqual(result["submissions"][0]["id"], manifest["id"])
        with patch.object(self.client, "gh") as gh:
            plan = self.client.submit(PACKAGE, dry_run=True)
        gh.assert_not_called()
        self.assertEqual(len(plan["files"]), 3)
        self.assertFalse((self.root / "ARTIFACT_WAS_EXECUTED").exists())
        self.assertFalse((self.root / "COMMAND_WAS_EXECUTED").exists())

    def test_submit_uses_gh_exact_tree_and_new_ref_without_executing_artifacts(self):
        _, validation = self.fixture()
        calls = []
        def gh(endpoint, payload=None):
            calls.append((endpoint, payload))
            if endpoint == "user":
                return {"login": "alice"}
            if endpoint == "repos/596050/open-singularity-agents":
                return {"id": 1475827545, "default_branch": "main"}
            if "/git/ref/heads/" in endpoint:
                return {"object": {"sha": "a" * 40}}
            if endpoint.endswith("/git/commits/" + "a" * 40):
                return {"tree": {"sha": "b" * 40}}
            if endpoint.endswith("/git/trees/" + "b" * 40):
                return {"tree": [], "truncated": False}
            if endpoint.endswith("/git/blobs"):
                raw = base64.b64decode(payload["content"])
                return {"sha": hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()}
            if endpoint.endswith("/git/trees"):
                return {"sha": "c" * 40}
            if endpoint.endswith("/git/commits"):
                return {"sha": "d" * 40}
            if endpoint.endswith("/git/refs"):
                return {"ref": payload["ref"]}
            self.fail(endpoint)
        def run(command, **kwargs):
            self.assertEqual(command[:3], ["gh", "pr", "create"])
            self.assertIn("596050/open-singularity-agents", command)
            self.assertIn("596050:work/" + SID, command)
            body_path = Path(command[command.index("--body-file") + 1])
            self.assertIn("proposed", body_path.read_text().lower())
            return "https://github.com/596050/open-singularity-agents/pull/123\n"
        with patch.object(self.client, "validate", return_value=validation), patch.object(self.client, "gh", side_effect=gh), patch.object(self.client, "run", side_effect=run):
            result = self.client.submit(PACKAGE)
        tree = next(payload for endpoint, payload in calls if endpoint.endswith("/git/trees"))
        self.assertEqual(tree["base_tree"], "b" * 40)
        self.assertEqual([entry["path"] for entry in tree["tree"]], validation["submissions"][0]["files"])
        ref = next(payload for endpoint, payload in calls if endpoint.endswith("/git/refs"))
        self.assertEqual(ref, {"ref": "refs/heads/work/" + SID, "sha": "d" * 40})
        self.assertTrue(result["pullRequest"].endswith("/123"))
        self.assertFalse((self.root / "ARTIFACT_WAS_EXECUTED").exists())
        self.assertFalse((self.root / "COMMAND_WAS_EXECUTED").exists())

    def test_submit_refuses_changed_evidence_before_any_remote_write(self):
        _, validation = self.fixture()
        (self.root / PACKAGE / "report.md").write_text("changed after validation")
        with patch.object(self.client, "validate", return_value=validation), patch.object(self.client, "gh") as gh:
            with self.assertRaises(cli.WorkError):
                self.client.submit(PACKAGE)
        gh.assert_not_called()

    def test_submit_refuses_a_changed_file_set(self):
        _, validation = self.fixture()
        (self.root / PACKAGE / "artifacts/unlisted.txt").write_text("not validated")
        with patch.object(self.client, "validate", return_value=validation), patch.object(self.client, "gh") as gh:
            with self.assertRaises(cli.WorkError):
                self.client.submit(PACKAGE)
        gh.assert_not_called()

    def test_claim_requires_real_persistence_and_keeps_the_token_out_of_output(self):
        lease = {"id": "lease-id", "problemId": PROBLEM, "track": "research", "handle": "alice"}
        with patch.object(self.client, "request", return_value={"stored": False, "token": "not-real", "lease": lease}):
            with self.assertRaises(cli.WorkError):
                self.client.coordinate("claim", PROBLEM, "research", author="alice")
        path = self.client.lease_path(PROBLEM, "research")
        self.assertFalse(path.exists())
        with patch.object(self.client, "request", return_value={"stored": True, "token": "secret-lease", "lease": lease}):
            result = self.client.coordinate("claim", PROBLEM, "research", author="alice")
        self.assertNotIn("secret-lease", json.dumps(result))
        self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        self.assertEqual(json.loads(path.read_text())["token"], "secret-lease")

    def test_note_and_release_send_tokens_in_json_and_keep_failed_leases(self):
        lease = {"problemId": PROBLEM, "track": "research"}
        with patch.object(self.client, "request", return_value={"stored": True, "token": "secret-lease", "lease": lease}):
            self.client.coordinate("claim", PROBLEM, "research", author="alice")
        path = self.client.lease_path(PROBLEM, "research")
        with patch.object(self.client, "request", return_value={"stored": True, "note": {"text": "Progress"}}) as request:
            self.client.coordinate("note", PROBLEM, "research", note="Progress")
        self.assertEqual(request.call_args.args[0], "/api/work/note")
        self.assertEqual(request.call_args.kwargs["payload"], {"token": "secret-lease", "text": "Progress"})
        with patch.object(self.client, "request", return_value={"stored": False}):
            with self.assertRaises(cli.WorkError):
                self.client.coordinate("release", PROBLEM, "research")
        self.assertTrue(path.exists())
        with patch.object(self.client, "request", return_value={"stored": True, "released": True}):
            self.client.coordinate("release", PROBLEM, "research")
        self.assertFalse(path.exists())

    def test_reservations_are_isolated_by_site_repository_and_track(self):
        path = self.client.lease_path(PROBLEM, "research")
        other = cli.WorkClient(self.root, "https://other.example.org", cli.DEFAULT_REPOSITORY)
        self.assertNotEqual(path, other.lease_path(PROBLEM, "research"))
        self.assertNotEqual(path, self.client.lease_path(PROBLEM, "formalize"))
        with self.assertRaises(cli.WorkError):
            self.client.package("work/submissions/../../escape")


if __name__ == "__main__":
    unittest.main()
