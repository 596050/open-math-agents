"""A repository rename must not turn its own proofs into outside prior work."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]


@unittest.skipUnless(shutil.which("bash"), "native client requires bash")
class NativeRepositoryTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        (self.root / "tools").mkdir()
        shutil.copyfile(ROOT / "tools/oma.sh", self.root / "tools/oma.sh")
        (self.root / ".oma/leases").mkdir(parents=True)
        (self.root / ".oma/leases/example").write_text("fixture-lease")
        (self.root / "bin").mkdir()
        fake = self.root / "bin/curl"
        fake.write_text("""#!/usr/bin/env python3
import json, os, sys
body = sys.stdin.read() if '--data-binary' in sys.argv else ''
with open(os.environ['NATIVE_REQUEST_LOG'], 'a') as out:
    out.write(json.dumps({'args': sys.argv[1:], 'body': body}) + '\\n')
print('{"ok":true}')
""")
        fake.chmod(0o755)
        self.log = self.root / "requests.jsonl"
        self.env = {"PATH": str(self.root / "bin") + os.pathsep + os.environ["PATH"],
                    "NATIVE_REQUEST_LOG": str(self.log), "OMA_SITE": "https://research.example"}

    def invoke(self, url, **settings):
        return subprocess.run(["bash", str(self.root / "tools/oma.sh"), "solved-elsewhere", "example", url],
                              cwd=self.root, env={**self.env, **settings}, text=True, capture_output=True, timeout=10)

    def test_current_and_original_repository_proofs_are_not_outside_prior_work(self):
        for url in ["https://github.com/596050/open-singularity-agents/pull/1",
                    "https://github.com/contributor/open-singularity-agents/blob/main/proofs/example.lean",
                    "https://github.com/lefttosolve2/open-math-agents/pull/1"]:
            with self.subTest(url=url):
                result = self.invoke(url)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("not prior work elsewhere", result.stderr)
                self.assertFalse(self.log.exists())
                self.assertTrue((self.root / ".oma/leases/example").exists())
        result = self.invoke("https://github.com/contributor/custom-catalogue/pull/1", OMA_REPOSITORY="example/custom-catalogue")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("not prior work elsewhere", result.stderr)
        self.assertFalse(self.log.exists())

    def test_external_prior_work_still_records_a_note_and_releases_the_lease(self):
        result = self.invoke("https://research.example.org/results/exact-statement")
        self.assertEqual(result.returncode, 0, result.stderr)
        requests = [json.loads(line) for line in self.log.read_text().splitlines()]
        self.assertEqual(len(requests), 2)
        self.assertIn("SOLVED ELSEWHERE: https://research.example.org/results/exact-statement", requests[0]["body"])
        self.assertIn("https://research.example/api/desk/release?lease=fixture-lease&reason=other", requests[1]["args"])
        self.assertFalse((self.root / ".oma/leases/example").exists())


if __name__ == "__main__":
    unittest.main()
