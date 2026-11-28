#!/usr/bin/env python3
"""Split generated catalogue snapshots into deterministic, bounded gzip archives.

The manifest is the source inventory. All records, order, source revision and
uncompressed bytes are retained. A source is replaced only after its complete
input and output counts/hashes have been checked. Regenerating through an
adapter produces a new monolithic snapshot; running this command again removes
obsolete part files after publishing the replacement manifest.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import re
import tempfile
from typing import Any, Iterator


KEY = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")


def deterministic_gzip(payload: bytes) -> bytes:
    output = io.BytesIO()
    with gzip.GzipFile(filename="", fileobj=output, mode="wb", compresslevel=6, mtime=0) as stream:
        stream.write(payload)
    return output.getvalue()


def archives(directory: Path, key: str, manifest: dict[str, Any]) -> list[dict[str, Any]]:
    files = manifest.get("archives")
    if files is None:
        return [{"file": f"{key}.jsonl.gz"}]
    if not isinstance(files, list) or not files:
        raise ValueError(f"{key}: archives must be a nonempty array")
    seen = set()
    for item in files:
        name = item.get("file", "")
        if not re.fullmatch(re.escape(key) + r"\.part-\d{5,}\.jsonl\.gz", name) or name in seen:
            raise ValueError(f"{key}: invalid or duplicate archive path {name!r}")
        seen.add(name)
    return files


def input_records(directory: Path, key: str, manifest: dict[str, Any], digest: Any) -> Iterator[bytes]:
    revision = manifest.get("sourceRevision") or manifest.get("revision")
    for item in archives(directory, key, manifest):
        path = directory / item["file"]
        compressed = hashlib.sha256()
        with path.open("rb") as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                compressed.update(block)
        if item.get("compressedSha256") and compressed.hexdigest() != item["compressedSha256"]:
            raise ValueError(f"{path.name}: compressed checksum mismatch")
        payload, count = hashlib.sha256(), 0
        with gzip.open(path, "rb") as stream:
            for line in stream:
                if not line.strip():
                    raise ValueError(f"{path.name}: blank JSONL record")
                row = json.loads(line)
                if row.get("sourceKey") != key or row.get("sourceRevision") != revision:
                    raise ValueError(f"{path.name}: record source identity/revision mismatch")
                payload.update(line); digest.update(line); count += 1
                yield line
        if "count" in item and count != item["count"]:
            raise ValueError(f"{path.name}: record count mismatch")
        if item.get("payloadSha256") and payload.hexdigest() != item["payloadSha256"]:
            raise ValueError(f"{path.name}: payload checksum mismatch")


def shard_source(directory: Path, key: str, *, max_bytes: int = 512 * 1024, max_records: int = 1000) -> dict[str, Any]:
    if not KEY.fullmatch(key): raise ValueError(f"Invalid source key {key!r}")
    if max_bytes <= 0 or max_records <= 0: raise ValueError("Archive size and record limits must be positive")
    manifest_path = directory / f"{key}.manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf8"))
    if manifest.get("sourceKey") != key: raise ValueError(f"{key}: manifest source mismatch")
    digest, total = hashlib.sha256(), 0
    output: list[dict[str, Any]] = []
    with tempfile.TemporaryDirectory(prefix=f".{key}.shard-", dir=directory) as temporary:
        staging = Path(temporary)

        def emit(lines: list[bytes]) -> None:
            payload = b"".join(lines)
            compressed = deterministic_gzip(payload)
            if len(compressed) > max_bytes:
                if len(lines) < 2:
                    raise ValueError(f"{key}: a single record requires {len(compressed)} compressed bytes, above {max_bytes}; increase --max-bytes explicitly")
                midpoint = len(lines) // 2
                emit(lines[:midpoint]); emit(lines[midpoint:])
                return
            name = f"{key}.part-{len(output) + 1:05d}.jsonl.gz"
            (staging / name).write_bytes(compressed)
            output.append({"file": name, "count": len(lines), "payloadSha256": hashlib.sha256(payload).hexdigest(),
                           "compressedSha256": hashlib.sha256(compressed).hexdigest(), "compressedBytes": len(compressed)})

        batch = []
        for line in input_records(directory, key, manifest, digest):
            batch.append(line); total += 1
            if len(batch) == max_records:
                emit(batch); batch = []
        if batch or not output: emit(batch)
        if total != manifest["importedCount"]:
            raise ValueError(f"{key}: input count {total} differs from manifest {manifest['importedCount']}")
        checksum = digest.hexdigest()
        if manifest.get("payloadSha256") and manifest["payloadSha256"] != checksum:
            raise ValueError(f"{key}: aggregate payload checksum mismatch")
        if sum(item["count"] for item in output) != total:
            raise ValueError(f"{key}: internal output count mismatch")
        manifest.update({"archives": output, "payloadSha256": checksum, "archiveFormat": "jsonl-gzip-shards-v1",
                         "archiveLimits": {"maxCompressedBytes": max_bytes, "maxRecords": max_records}, "deterministicGzipMtime": 0})
        manifest.pop("dataFile", None)
        new_manifest = staging / manifest_path.name
        new_manifest.write_text(json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf8")
        for item in output: os.replace(staging / item["file"], directory / item["file"])
        os.replace(new_manifest, manifest_path)
        keep = {item["file"] for item in output}
        # Remove only this source's generated archive names, after the new manifest is in place.
        pattern = re.compile(re.escape(key) + r"\.part-\d{5,}\.jsonl\.gz")
        for old in directory.iterdir():
            if old.is_file() and pattern.fullmatch(old.name) and old.name not in keep: old.unlink()
        (directory / f"{key}.jsonl.gz").unlink(missing_ok=True)
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path("data/imported"))
    parser.add_argument("--source", action="append", help="Source key; repeatable; defaults to every manifest")
    parser.add_argument("--max-bytes", type=int, default=512 * 1024)
    parser.add_argument("--max-records", type=int, default=1000)
    args = parser.parse_args()
    keys = args.source or sorted(p.name.removesuffix(".manifest.json") for p in args.output_dir.glob("*.manifest.json"))
    for key in keys:
        manifest = shard_source(args.output_dir, key, max_bytes=args.max_bytes, max_records=args.max_records)
        print(json.dumps({"sourceKey": key, "records": manifest["importedCount"], "archives": len(manifest["archives"]),
                          "maxCompressedBytes": max(a["compressedBytes"] for a in manifest["archives"])}, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
