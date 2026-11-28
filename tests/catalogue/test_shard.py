import gzip
import hashlib
import json
from pathlib import Path
import random
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "catalogue"))
import shard


class ShardingTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)

    def fixture(self, count=150):
        generator = random.Random(123)
        rows = [{"id": f"ext-test-{i}", "sourceKey": "test", "sourceRevision": "a" * 40,
                 "statement": "".join(generator.choices("abcdef0123456789", k=400))} for i in range(count)]
        payload = b"".join((json.dumps(row) + "\n").encode() for row in rows)
        manifest = {"sourceKey": "test", "sourceRevision": "a" * 40, "importedCount": count, "rawCount": count,
                    "payloadSha256": hashlib.sha256(payload).hexdigest()}
        (self.root / "test.jsonl.gz").write_bytes(shard.deterministic_gzip(payload))
        (self.root / "test.manifest.json").write_text(json.dumps(manifest))
        return payload, manifest

    def test_bounded_parts_preserve_every_byte_and_are_reproducible(self):
        payload, _ = self.fixture()
        manifest = shard.shard_source(self.root, "test", max_bytes=2048, max_records=50)
        self.assertGreater(len(manifest["archives"]), 1)
        self.assertFalse((self.root / "test.jsonl.gz").exists())
        pieces = [(self.root / part["file"]).read_bytes() for part in manifest["archives"]]
        self.assertTrue(all(len(piece) <= 2048 for piece in pieces))
        self.assertEqual(b"".join(gzip.decompress(piece) for piece in pieces), payload)
        self.assertEqual(sum(part["count"] for part in manifest["archives"]), 150)
        before = {file.name: file.read_bytes() for file in self.root.iterdir()}
        shard.shard_source(self.root, "test", max_bytes=2048, max_records=50)
        self.assertEqual(before, {file.name: file.read_bytes() for file in self.root.iterdir()})

    def test_failed_input_validation_leaves_original_snapshot_in_place(self):
        _, manifest = self.fixture(3)
        manifest["importedCount"] = 4
        (self.root / "test.manifest.json").write_text(json.dumps(manifest))
        before = {file.name: file.read_bytes() for file in self.root.iterdir()}
        with self.assertRaisesRegex(ValueError, "input count"):
            shard.shard_source(self.root, "test", max_records=1)
        self.assertEqual(before, {file.name: file.read_bytes() for file in self.root.iterdir()})

    def test_regeneration_removes_stale_parts_only_after_new_output_is_valid(self):
        self.fixture(6)
        shard.shard_source(self.root, "test", max_records=2)
        self.assertEqual(len(list(self.root.glob("test.part-*.jsonl.gz"))), 3)
        self.fixture(2)
        (self.root / "unrelated.part-00001.jsonl.gz").write_bytes(b"leave alone")
        shard.shard_source(self.root, "test", max_records=10)
        self.assertEqual(len(list(self.root.glob("test.part-*.jsonl.gz"))), 1)
        self.assertEqual((self.root / "unrelated.part-00001.jsonl.gz").read_bytes(), b"leave alone")

    def test_single_record_above_limit_is_never_silently_dropped(self):
        self.fixture(1)
        with self.assertRaisesRegex(ValueError, "single record"):
            shard.shard_source(self.root, "test", max_bytes=64)
        self.assertTrue((self.root / "test.jsonl.gz").exists())
        self.assertFalse(list(self.root.glob("test.part-*.jsonl.gz")))

    def test_archive_hash_mismatch_is_rejected(self):
        self.fixture(3)
        manifest = shard.shard_source(self.root, "test", max_records=1)
        manifest["archives"][1]["compressedSha256"] = "0" * 64
        (self.root / "test.manifest.json").write_text(json.dumps(manifest))
        with self.assertRaisesRegex(ValueError, "compressed checksum"):
            shard.shard_source(self.root, "test")


if __name__ == "__main__":
    unittest.main()
