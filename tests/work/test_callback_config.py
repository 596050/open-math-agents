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
if os.environ.get('CALLBACK_OIDC_FAIL') and any('oidc.invalid' in arg for arg in sys.argv):
    raise SystemExit(7)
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

    def credit_fixture(self, files, **fields):
        pr = self.root / "pr.json"
        changes = self.root / "files.json"
        value = {"number": 7, "merged": False, "base": {"ref": "main"}, "user": {"login": "alice"},
                 "body": "fixture", "html_url": "https://github.com/596050/open-singularity-agents/pull/7"}
        value.update(fields)
        pr.write_text(json.dumps(value))
        changes.write_text(json.dumps(files))
        return {**self.env, "CREDIT_PR": str(pr), "CREDIT_FILES": str(changes), "MERGE_SHA": "a" * 40}

    def run_credit(self, env):
        return subprocess.run(["bash", str(ROOT / "tools/credit.sh"), "7"], cwd=self.root,
                              env=env, capture_output=True, text=True, timeout=10)

    def test_credit_defaults_to_this_fork_and_uses_url_encoded_audience(self):
        env = self.credit_fixture([{"filename": "proofs/example.lean", "status": "added"}])
        result = self.run_credit(env)
        self.assertEqual(result.returncode, 0, result.stderr)
        oidc, callback = self.calls()
        self.assertIn("--get", oidc)
        self.assertIn("--data-urlencode", oidc)
        self.assertIn("audience=https://github.com/596050/open-singularity-agents", oidc)
        self.assertIn("http://localhost:3001/api/verdict", callback)
        payload = json.loads((self.root / "credit.json").read_text())
        self.assertEqual(payload["oidc"], "synthetic-test-token")
        self.assertTrue(payload["merged"])

    def test_native_statement_reduction_and_proof_replacement_still_receive_credit(self):
        for filename, status in [("statements/example.lean", "added"), ("reductions/example.R1.lean", "added"),
                                 ("proofs/example'.lean", "modified")]:
            with self.subTest(filename=filename, status=status):
                self.log.unlink(missing_ok=True)
                env = self.credit_fixture([{"filename": filename, "status": status}], changed_files=1)
                result = self.run_credit(env)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(len(self.calls()), 2)
                self.assertEqual(json.loads((self.root / "credit.json").read_text())["files"],
                                 [{"filename": filename, "status": status}])

    def test_large_native_payload_uses_files_instead_of_argument_values(self):
        # A single Linux command argument is commonly limited to 128 KiB. Both
        # source payloads exceed that, while the callback only needs file names.
        body = "Scoped contribution evidence.\n" * 12_000
        files = [{"filename": "proofs/example.lean", "status": "added", "patch": "+ exact proof\n" * 30_000}]
        result = self.run_credit(self.credit_fixture(files, body=body, changed_files=1))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(self.calls()), 2)
        payload = json.loads((self.root / "credit.json").read_text())
        self.assertEqual(payload["body"], body)
        self.assertEqual(payload["files"], [{"filename": "proofs/example.lean", "status": "added"}])
        self.assertEqual((self.root / "credit.json").stat().st_mode & 0o077, 0)

    def test_bulk_sync_skips_before_oidc_credit_and_ledger(self):
        files = [{"filename": f"proofs/example-{n}.lean", "status": "added", "patch": "+ proof\n" * 100}
                 for n in range(300)]
        # Deliberately omit changed_files to exercise inspection of the complete
        # cached file list, rather than only the cheap metadata early exit.
        env = self.credit_fixture(files, body="Sync evidence\n" * 20_000)
        env["LEDGER_FILE"] = str(self.root / "ledger.jsonl")
        result = self.run_credit(env)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("skipped native credit", result.stdout)
        self.assertEqual(self.calls(), [])
        self.assertFalse((self.root / "credit.json").exists())
        self.assertFalse((self.root / "ledger.jsonl").exists())

    def test_cached_partial_list_cannot_turn_multi_file_pr_into_native_credit(self):
        env = self.credit_fixture([{"filename": "proofs/example.lean", "status": "added"}], changed_files=40)
        result = self.run_credit(env)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("skipped native credit", result.stdout)
        self.assertEqual(self.calls(), [])

    def test_general_packages_and_non_native_changes_do_not_request_credit(self):
        cases = [
            [{"filename": "work/submissions/example/artifacts/result.lean", "status": "added"}],
            [{"filename": "proofs/example.lean", "status": "added"}, {"filename": "README.md", "status": "modified"}],
            [{"filename": "statements/example.lean", "status": "modified"}],
            [{"filename": "reductions/example.R1.lean", "status": "modified"}],
            [{"filename": "proofs/example.lean", "status": "removed"}],
            [{"filename": "proofs/subdirectory/example.lean", "status": "added"}],
            [{"filename": "proofs/../example.lean", "status": "added"}],
        ]
        for files in cases:
            with self.subTest(files=files):
                result = self.run_credit(self.credit_fixture(files))
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("skipped native credit", result.stdout)
                self.assertEqual(self.calls(), [])
                self.assertFalse((self.root / "credit.json").exists())

    def test_non_main_merge_does_not_request_native_credit(self):
        result = self.run_credit(self.credit_fixture([{"filename": "proofs/example.lean", "status": "added"}],
                                                    base={"ref": "experimental"}))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.calls(), [])

    def test_malformed_file_response_is_retried_instead_of_credited_or_skipped(self):
        env = self.credit_fixture([{"filename": "proofs/example.lean", "status": "added"}])
        Path(env["CREDIT_FILES"]).write_text("{invalid-json")
        env["CREDIT_RETRY_FILE"] = str(self.root / "retry.txt")
        result = self.run_credit(env)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual((self.root / "retry.txt").read_text(), "7\n")
        self.assertEqual(self.calls(), [])

    def test_large_responses_from_github_transport_receive_native_credit(self):
        files = [{"filename": "proofs/example.lean", "status": "added", "patch": "+ proof\n" * 30_000}]
        env = self.credit_fixture(files, merged=True, changed_files=1, body="Evidence\n" * 20_000,
                                  merge_commit_sha="a" * 40)
        fake = self.root / "bin/gh"
        fake.write_text("""#!/usr/bin/env python3
import json, os, sys
from pathlib import Path
with open(os.environ['GH_CALL_LOG'], 'a') as out:
    out.write(json.dumps(sys.argv[1:]) + '\\n')
fixture = 'files.json' if '/files?' in sys.argv[2] else 'pr.json'
sys.stdout.write((Path(os.environ['GH_FIXTURE_ROOT']) / fixture).read_text())
""")
        fake.chmod(0o755)
        env.pop("CREDIT_PR"); env.pop("CREDIT_FILES"); env.pop("MERGE_SHA")
        env.update({"GH_FIXTURE_ROOT": str(self.root), "GH_CALL_LOG": str(self.root / "gh-calls.jsonl")})
        result = self.run_credit(env)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(self.calls()), 2)
        self.assertEqual([json.loads(line) for line in (self.root / "gh-calls.jsonl").read_text().splitlines()], [
            ["api", "repos/596050/open-singularity-agents/pulls/7"],
            ["api", "repos/596050/open-singularity-agents/pulls/7/files?per_page=2"],
        ])
        self.assertEqual(json.loads((self.root / "credit.json").read_text())["files"],
                         [{"filename": "proofs/example.lean", "status": "added"}])

    def test_failed_cached_file_copy_is_queued_without_requesting_oidc(self):
        env = self.credit_fixture([{"filename": "proofs/example.lean", "status": "added"}])
        env["CREDIT_RETRY_FILE"] = str(self.root / "retry.txt")
        fake = self.root / "bin/cp"
        fake.write_text("#!/bin/sh\nexit 1\n"); fake.chmod(0o755)
        result = self.run_credit(env)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual((self.root / "retry.txt").read_text(), "7\n")
        self.assertEqual(self.calls(), [])

    def test_failed_oidc_transport_is_queued_without_posting_credit(self):
        env = self.credit_fixture([{"filename": "proofs/example.lean", "status": "added"}])
        env.update({"CREDIT_RETRY_FILE": str(self.root / "retry.txt"), "CALLBACK_OIDC_FAIL": "1"})
        result = self.run_credit(env)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual((self.root / "retry.txt").read_text(), "7\n")
        self.assertEqual(len(self.calls()), 1)
        self.assertFalse((self.root / "credit.json").exists())

    def test_failed_payload_construction_is_queued_without_posting_credit(self):
        env = self.credit_fixture([{"filename": "proofs/example.lean", "status": "added"}])
        env["CREDIT_RETRY_FILE"] = str(self.root / "retry.txt")
        fake = self.root / "bin/jq"
        real_jq = shutil.which("jq")
        fake.write_text("#!/usr/bin/env python3\nimport os,sys\n"
                        "if '--rawfile' in sys.argv: raise SystemExit(3)\n"
                        f"os.execv({real_jq!r}, [{real_jq!r}, *sys.argv[1:]])\n")
        fake.chmod(0o755)
        result = self.run_credit(env)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual((self.root / "retry.txt").read_text(), "7\n")
        self.assertEqual(len(self.calls()), 1)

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
