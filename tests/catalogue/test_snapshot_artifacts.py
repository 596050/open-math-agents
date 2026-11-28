"""Archive layout changes must not relax reproducibility or semantic checks."""
import gzip
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/catalogue"))
from shard import shard_source
from snapshot_artifacts import check_artifacts
from sync import OFFLINE_ADAPTERS, adapter_sources


class SnapshotArtifactTests(unittest.TestCase):
    def fixture(self, root):
        payload = b'{"sourceKey":"sample","sourceRevision":"pinned","sourceId":"a"}\n'
        manifest = {"sourceKey": "sample", "sourceRevision": "pinned", "importedCount": 1,
                    "payloadSha256": hashlib.sha256(payload).hexdigest(), "deterministicGzipMtime": 0,
                    "dataFile": "sample.jsonl.gz", "limitations": ["Source claim only"]}
        artifacts = {
            Path("data/imported/sample.jsonl.gz"): gzip.compress(payload, mtime=0),
            Path("data/imported/sample.manifest.json"): json.dumps(manifest).encode(),
            Path("data/published/summary.json"): b'{"count":1}\n',
        }
        for relative, content in artifacts.items():
            (root / relative).parent.mkdir(parents=True, exist_ok=True)
            (root / relative).write_bytes(content)
        return artifacts

    def test_monolith_and_shards_match_the_same_exact_payload(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            artifacts = self.fixture(root)
            check_artifacts(root, artifacts)
            shard_source(root / "data/imported", "sample")
            check_artifacts(root, artifacts)
            manifest_path = root / "data/imported/sample.manifest.json"
            manifest = json.loads(manifest_path.read_text())
            manifest["limitations"] = []
            manifest_path.write_text(json.dumps(manifest))
            with self.assertRaisesRegex(ValueError, "manifest is stale"):
                check_artifacts(root, artifacts)

    def test_sidecar_changes_and_archive_corruption_fail(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            artifacts = self.fixture(root)
            manifest = shard_source(root / "data/imported", "sample")
            sidecar = root / "data/published/summary.json"
            sidecar.write_bytes(b'{"count":2}\n')
            with self.assertRaisesRegex(ValueError, "artifact is missing or stale"):
                check_artifacts(root, artifacts)
            sidecar.write_bytes(artifacts[Path("data/published/summary.json")])
            archive = root / "data/imported" / manifest["archives"][0]["file"]
            archive.write_bytes(archive.read_bytes() + b"tampered")
            with self.assertRaisesRegex(ValueError, "checksum mismatch"):
                check_artifacts(root, artifacts)

    def test_offline_adapter_registration_does_not_require_upstream_clones(self):
        registered = adapter_sources()
        self.assertEqual(len(OFFLINE_ADAPTERS), 6)
        for key, filename in OFFLINE_ADAPTERS.items():
            path, repository = registered[key]
            self.assertEqual(path.name, filename)
            self.assertTrue(path.is_file())
            self.assertIsNone(repository)


if __name__ == "__main__":
    unittest.main()
