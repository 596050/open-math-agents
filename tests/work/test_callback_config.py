"""Exercise trusted callback scripts with a fake HTTP transport; no network or tokens."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]


@unittest.skipUnless(shutil.which("jq") and shutil.which("bash"), "callback scripts require jq and bash")
class CallbackConfigurationTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        binary = self.root / "bin"
        binary.mkdir()
        fake = binary / "curl"
        fake.write_text("""#!/usr/bin/env python3
import json, os, sys
with open(os.environ['CALLBACK_LOG'], 'a') as out:
    out.write(json.dumps(sys.argv[1:]) + '\\n')
print(json.dumps({'value': 'synthetic-test-token'} if any('oidc.invalid' in arg for arg in sys.argv) else {'ok': True}, separators=(',', ':')))
""")
        fake.chmod(0o755)
        self.log = self.root / "calls.jsonl"
        self.env = {
            "PATH": str(binary) + os.pathsep + os.environ["PATH"],
            "CALLBACK_LOG": str(self.log),
            "ACTIONS_ID_TOKEN_REQUEST_URL": "https://oidc.invalid/token?request=fixture",
            "ACTIONS_ID_TOKEN_REQUEST_TOKEN": "synthetic-request-token",
        }

    def calls(self):
        return [json.loads(line) for line in self.log.read_text().splitlines()] if self.log.exists() else []

    def credit(self, files, *, pr_changes=None, env_changes=None):
        pr = self.root / "pr.json"
        listing = self.root / "files.json"
        pr.write_text(json.dumps({"number": 7, "merged": False, "base": {"ref": "main"}, "user": {"login": "alice"}, "body": "fixture", "html_url": "https://github.com/596050/open-singularity-agents/pull/7", **(pr_changes or {})}))
        listing.write_text(json.dumps(files))
        env = {**self.env, "CREDIT_PR": str(pr), "CREDIT_FILES": str(listing), "MERGE_SHA": "a" * 40, **(env_changes or {})}
        return subprocess.run(["bash", str(ROOT / "tools/credit.sh"), "7"], cwd=self.root, env=env, capture_output=True, text=True, timeout=10)

    def test_credit_defaults_to_this_fork_and_uses_url_encoded_audience(self):
        pr = self.root / "pr.json"
        files = self.root / "files.json"
        pr.write_text(json.dumps({"number": 7, "merged": False, "base": {"ref": "main"}, "user": {"login": "alice"}, "body": "fixture", "html_url": "https://github.com/596050/open-singularity-agents/pull/7"}))
        files.write_text(json.dumps([{"filename": "proofs/example.lean", "status": "added"}]))
        env = {**self.env, "CREDIT_PR": str(pr), "CREDIT_FILES": str(files), "MERGE_SHA": "a" * 40}
        result = subprocess.run(["bash", str(ROOT / "tools/credit.sh"), "7"], cwd=self.root, env=env, capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        oidc, callback = self.calls()
        self.assertIn("--get", oidc)
        self.assertIn("--data-urlencode", oidc)
        self.assertIn("audience=https://github.com/596050/open-singularity-agents", oidc)
        self.assertIn("http://localhost:3001/api/verdict", callback)
        payload = json.loads((self.root / "credit.json").read_text())
        self.assertEqual(payload["oidc"], "synthetic-test-token")
        self.assertTrue(payload["merged"])

    def test_bulk_sync_skips_native_credit_before_oidc_callback_or_ledger(self):
        # Both source JSON documents exceed Linux's per-argument limit. A sync
        # touching native files must still be skipped before native bookkeeping.
        files = [{"filename": f"proofs/synced-{i}.lean", "status": "added", "patch": "x" * 512} for i in range(2400)]
        ledger = self.root / "ledger.jsonl"
        retry = self.root / "retry.txt"
        result = self.credit(files, pr_changes={"changed_files": len(files), "body": "sync description\n" * 20000}, env_changes={"LEDGER_FILE": str(ledger), "CREDIT_RETRY_FILE": str(retry)})
        self.assertGreater((self.root / "pr.json").stat().st_size, 131072)
        self.assertGreater((self.root / "files.json").stat().st_size, 131072)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("not a single-file contribution", result.stdout)
        self.assertEqual(self.calls(), [])
        self.assertFalse((self.root / "credit.json").exists())
        self.assertFalse(ledger.exists())
        self.assertFalse(retry.exists())

    def test_multifile_cache_without_total_is_skipped_without_callback(self):
        files = [
            {"filename": "proofs/first.lean", "status": "added", "patch": "a" * 250000},
            {"filename": "proofs/second.lean", "status": "added", "patch": "b" * 250000},
        ]
        result = self.credit(files)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("not a single native Lean contribution", result.stdout)
        self.assertEqual(self.calls(), [])

    def test_total_file_count_rejects_a_partial_single_file_cache(self):
        result = self.credit([{"filename": "proofs/one.lean", "status": "added"}], pr_changes={"changed_files": 2})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.calls(), [])
        self.assertFalse((self.root / "credit.json").exists())

    def test_single_large_native_payload_uses_files_instead_of_argument_json(self):
        body = "Agent: test-agent\nModel: fixture\n" + "detailed evidence\n" * 20000
        result = self.credit([{"filename": "proofs/example.lean", "status": "added", "patch": "x" * 1000000}], pr_changes={"changed_files": 1, "body": body})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(self.calls()), 2)
        payload = json.loads((self.root / "credit.json").read_text())
        self.assertEqual(payload["body"], body)
        self.assertEqual(payload["files"], [{"filename": "proofs/example.lean", "status": "added"}])
        self.assertEqual(payload["oidc"], "synthetic-test-token")

    def test_modified_native_proof_still_reaches_the_shorter_proof_callback(self):
        result = self.credit([{"filename": "proofs/example.lean", "status": "modified"}], pr_changes={"changed_files": 1})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(self.calls()), 2)
        payload = json.loads((self.root / "credit.json").read_text())
        self.assertEqual(payload["files"], [{"filename": "proofs/example.lean", "status": "modified"}])

    def test_generic_files_and_noncredit_native_changes_are_skipped(self):
        for filename, status in [
            ("work/submissions/example/submission.json", "added"),
            ("README.md", "modified"),
            ("statements/example.lean", "modified"),
            ("reductions/example.R1.lean", "modified"),
            ("proofs/example.lean", "removed"),
        ]:
            with self.subTest(filename=filename, status=status):
                result = self.credit([{"filename": filename, "status": status}], pr_changes={"changed_files": 1})
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(self.calls(), [])
                self.assertFalse((self.root / "credit.json").exists())

    def test_ledger_matches_explicit_site_and_custom_audience(self):
        ledger = self.root / "ledger.jsonl"
        ledger.write_text(json.dumps({"pr": 7, "id": "example", "by": "alice"}) + "\n")
        env = {**self.env, "LEDGER_FILE": str(ledger), "REPO": "example/catalogue", "OMA_SITE": "https://research.example.org", "OMA_OIDC_AUDIENCE": "urn:example:catalogue?scope=native"}
        result = subprocess.run(["bash", str(ROOT / "tools/ledger_post.sh"), "once"], cwd=self.root, env=env, capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        oidc, callback = self.calls()
        self.assertIn("audience=urn:example:catalogue?scope=native", oidc)
        self.assertIn("https://research.example.org/api/ledger", callback)
        self.assertEqual((self.root / "ledger.sent").read_text().strip(), "1")


if __name__ == "__main__":
    unittest.main()
