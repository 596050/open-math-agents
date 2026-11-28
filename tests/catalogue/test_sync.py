"""Offline adapter routing and pinned-artifact integrity regressions."""
from __future__ import annotations

import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("catalogue_sync", ROOT / "scripts/catalogue/sync.py")
sync = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(sync)


class OfflineSyncTests(unittest.TestCase):
    def test_discovery_keeps_existing_adapters_and_excludes_independent_prize_build(self):
        sources = sync.adapter_sources()
        self.assertEqual(sources["we-solve"][0].name, "import_cs.py")
        self.assertEqual(sources["physlib"][0].name, "import_physics.py")
        self.assertEqual(sources["miplib2017"][0].name, "import_science.py")
        self.assertEqual(sources["lean-millennium"][0].name, "import_lean_sources.py")
        self.assertEqual(sources["standard-tptp"][0].name, "import_standard_sources.py")
        self.assertNotIn("prize-problems", sources)
        self.assertNotIn("jsp-awards", sources)

    def test_committed_sources_reproduce_offline_without_preparing_any_clone(self):
        selected = ["lean-millennium", "standard-tptp"]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sources, http_cache, output = root / "absent-clones", root / "absent-http-cache", root / "output"
            with patch.object(sync, "prepare_repository", side_effect=AssertionError("Snapshot readers must not clone")):
                manifests = sync.sync(sources, http_cache, output, selected, fetch=False)
            self.assertEqual({m["sourceKey"] for m in manifests}, set(selected))
            self.assertFalse(sources.exists())
            self.assertFalse(http_cache.exists())
            for key in selected:
                artifact = output / f"{key}.jsonl.gz"
                self.assertEqual(artifact.read_bytes(), (ROOT / "data/imported" / artifact.name).read_bytes())
                manifest = next(m for m in manifests if m["sourceKey"] == key)
                payload = gzip.decompress(artifact.read_bytes())
                self.assertEqual(hashlib.sha256(payload).hexdigest(), manifest["payloadSha256"])
                self.assertEqual(len(payload.splitlines()), manifest["importedCount"])

    def test_staged_count_and_checksum_are_checked_before_publication(self):
        key = "fixture"
        row = {"id": "ext-fixture-one", "sourceKey": key, "sourceRevision": "a" * 40}
        payload = (json.dumps(row) + "\n").encode()
        lock = {"sourceKey": key, "revision": "a" * 40, "importedCount": 1,
                "payloadSha256": hashlib.sha256(payload).hexdigest()}
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            manifest = folder / f"{key}.manifest.json"
            artifact = folder / f"{key}.jsonl.gz"
            manifest.write_text(json.dumps(lock))
            artifact.write_bytes(gzip.compress(payload, mtime=0))
            self.assertEqual(sync.validate_staged(key, folder, lock)["importedCount"], 1)
            artifact.write_bytes(gzip.compress(b"", mtime=0))
            with self.assertRaisesRegex(ValueError, "payload count"):
                sync.validate_staged(key, folder, lock)
            changed = (json.dumps({**row, "title": "Changed under the same pin"}) + "\n").encode()
            artifact.write_bytes(gzip.compress(changed, mtime=0))
            with self.assertRaisesRegex(ValueError, "payload checksum"):
                sync.validate_staged(key, folder, lock)
            # A matching newly generated manifest cannot silently replace the reviewed payload pin.
            manifest.write_text(json.dumps({**lock, "payloadSha256": hashlib.sha256(changed).hexdigest()}))
            with self.assertRaisesRegex(ValueError, "payload changed at the pinned revision"):
                sync.validate_staged(key, folder, lock)


if __name__ == "__main__":
    unittest.main()
