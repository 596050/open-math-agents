"""Check offline adapter artifacts across equivalent archive representations.

Source JSONL bytes and every semantic manifest field must match regeneration.
Only the monolith/shard file layout may differ; sidecar artifacts remain exact.
"""
from __future__ import annotations

import gzip
import hashlib
import json
from pathlib import Path

from shard import archives, input_records


LAYOUT_FIELDS = {"archives", "archiveFormat", "archiveLimits", "dataFile"}


def source_payload(directory: Path, key: str) -> bytes:
    manifest = json.loads((directory / f"{key}.manifest.json").read_text(encoding="utf8"))
    if manifest.get("sourceKey") != key:
        raise ValueError(f"{key}: manifest source mismatch")
    digest = hashlib.sha256()
    lines = list(input_records(directory, key, manifest, digest))
    if len(lines) != manifest["importedCount"]:
        raise ValueError(f"{key}: aggregate record count mismatch")
    if manifest.get("payloadSha256") != digest.hexdigest():
        raise ValueError(f"{key}: aggregate payload checksum mismatch")
    for archive in archives(directory, key, manifest):
        with (directory / archive["file"]).open("rb") as stream:
            if stream.read(8)[4:8] != b"\0\0\0\0":
                raise ValueError(f"{archive['file']}: non-deterministic gzip timestamp")
    return b"".join(lines)


def check_artifacts(root: Path, artifacts: dict[Path, bytes]) -> None:
    """Raise if any regenerated artifact differs beyond its archive layout."""
    checked: set[Path] = set()
    for relative, expected_bytes in artifacts.items():
        if relative.parent != Path("data/imported") or not relative.name.endswith(".manifest.json"):
            continue
        key = relative.name.removesuffix(".manifest.json")
        payload_path = relative.with_name(f"{key}.jsonl.gz")
        if payload_path not in artifacts:
            raise ValueError(f"{key}: regenerated manifest has no payload")
        expected = json.loads(expected_bytes)
        actual = json.loads((root / relative).read_text(encoding="utf8"))
        semantic = lambda value: {k: v for k, v in value.items() if k not in LAYOUT_FIELDS}
        if semantic(actual) != semantic(expected):
            raise ValueError(f"Generated manifest is stale: {relative}")
        if source_payload(root / relative.parent, key) != gzip.decompress(artifacts[payload_path]):
            raise ValueError(f"Generated payload is stale: {key}")
        checked.update({relative, payload_path})
    for relative, expected_bytes in artifacts.items():
        if relative in checked:
            continue
        destination = root / relative
        if not destination.is_file() or destination.read_bytes() != expected_bytes:
            raise ValueError(f"Generated artifact is missing or stale: {relative}")
