"""Build the reviewed November 2026 research additions without network access.

The input is a curated observation snapshot, not a source-code checkout. Source
claims stay unverified. This adapter neither executes upstream code nor registers
Lean proof targets. Re-running it preserves stable source IDs and checksums.
"""
from __future__ import annotations

import argparse
from collections import Counter
import copy
from datetime import date
import gzip
import hashlib
import io
import json
from pathlib import Path
import re
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[2]
SNAPSHOT = Path("catalogue/snapshots/unsolved-2026-11-28/observations.json")
VERSION = "curated-research-expansion/1"
ID = re.compile(r"^[A-Za-z0-9._'-]{1,300}$")
KEY = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
FORBIDDEN_NATIVE = {"decl", "lean", "module", "file", "certificate", "verdict"}
STATUSES = {"open", "partially-solved", "unknown", "candidate"}
KINDS = {"research-question", "research-agenda", "research-proposal"}


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()


def jsonl_bytes(rows):
    return "".join(json.dumps(r, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n" for r in rows).encode()


def digest(value):
    return hashlib.sha256(value).hexdigest()


def deterministic_gzip(payload):
    # Match scripts/catalogue/shard.py in the shared catalogue. GzipFile also
    # avoids the platform-dependent header of gzip.compress on older Python.
    output = io.BytesIO()
    with gzip.GzipFile(filename="", fileobj=output, mode="wb", compresslevel=6, mtime=0) as stream:
        stream.write(payload)
    return output.getvalue()


def reject_embedded_prose(value):
    prose_keys = {"statement", "sourceproblemtext", "sourcestatement", "fulltext",
                  "fullstatement", "abstract", "latex", "lean"}
    if isinstance(value, dict):
        for key, item in value.items():
            if key.lower().replace("_", "") in prose_keys and item not in (None, "", [], {}):
                raise ValueError("Metadata-only observations cannot contain embedded source prose")
            reject_embedded_prose(item)
    elif isinstance(value, list):
        for item in value:
            reject_embedded_prose(item)


def require_url(value):
    if not isinstance(value, str):
        raise ValueError("Missing source/evidence URL")
    p = urlsplit(value)
    if p.scheme not in {"https", "http"} or not p.netloc or p.username or p.password:
        raise ValueError(f"Invalid source/evidence URL: {value}")


def require_date(value):
    if not isinstance(value, str) or date.fromisoformat(value).isoformat() != value:
        raise ValueError("Observation dates must use YYYY-MM-DD")


def normalize_record(original, source, checked_at):
    row = copy.deepcopy(original)
    key = source["sourceKey"]
    if row["sourceKey"] != key:
        raise ValueError("Source key mismatch")
    source_id = row["sourceId"]
    if not isinstance(source_id, str) or not source_id:
        raise ValueError("Missing original source identifier")
    slug = re.sub(r"[^A-Za-z0-9._'-]+", "-", source_id).strip("-")
    canonical_id = f"ext-{key}-{slug}"
    if not slug or not ID.fullmatch(canonical_id):
        raise ValueError("Invalid namespaced identifier")
    if row.get("id", canonical_id) != canonical_id:
        raise ValueError("ID must preserve its namespaced source identifier")
    row["id"] = canonical_id
    for field in ["source", "sourceRevision"]:
        if row.get(field, source[field]) != source[field]:
            raise ValueError(f"Record {field} differs from its source registry")
        row[field] = source[field]
    if source.get("sourceRepository"):
        row.setdefault("sourceRepository", source["sourceRepository"])
    if not isinstance(row.get("title"), str) or not row["title"].strip():
        raise ValueError("Missing title")
    require_url(row["sourceUrl"])
    if row.get("sourceRepository"):
        require_url(row["sourceRepository"])
    if row.get("recordType") not in KINDS or row.get("researchStatus") not in STATUSES:
        raise ValueError("Only unresolved research observations belong in this addition")
    if not isinstance(row.get("sourceStatus"), str) or not row["sourceStatus"]:
        raise ValueError("Original source status is required")
    for field in ["authors", "disciplines", "fields", "tags", "references"]:
        if not isinstance(row.get(field), list) or not all(isinstance(x, str) for x in row[field]):
            raise ValueError(f"Invalid {field}")
    if not row["disciplines"]:
        raise ValueError("Missing discipline")
    for url in row["references"]:
        require_url(url)
    rights = row.get("rights", {})
    if rights.get("mode") not in {"full-text", "metadata-only"} or not rights.get("license") or not rights.get("attribution"):
        raise ValueError("Source reuse mode and attribution are required")
    if rights["mode"] == "full-text" and not source.get("licenseEvidenceUrls"):
        raise ValueError("Redistributed statements require explicit licence evidence")
    if not isinstance(row.get("statement"), str):
        raise ValueError("Statement must be a string")
    if rights["mode"] == "metadata-only" and row["statement"]:
        raise ValueError("Metadata-only observations cannot contain statement text")
    if rights["mode"] == "metadata-only":
        reject_embedded_prose(row)
    if row.get("statementFormat") not in {"text", "markdown", "latex"}:
        raise ValueError("This curated import does not contain Lean statements")
    if FORBIDDEN_NATIVE.intersection(row):
        raise ValueError("Imported research must not register a native proof target")
    verification = row.get("verification", {})
    if verification.get("state") != "unverified" or verification.get("method") != "none":
        raise ValueError("Imported mathematical claims must remain unverified")
    meta = row.get("sourceMetadata", {})
    require_date(meta.get("retrievedAt"))
    require_date(meta.get("primaryStatusCheckedAt"))
    if meta["primaryStatusCheckedAt"] != checked_at:
        raise ValueError("Status review date differs from this snapshot")
    require_url(meta.get("primaryStatusEvidence", {}).get("url"))
    review = meta.get("statusReview", {})
    if review.get("checkedAt") != checked_at or not review.get("conclusion"):
        raise ValueError("A dated, scoped status review is required")
    for url in review.get("evidenceUrls", []):
        require_url(url)
    if not meta.get("recordUnit") or not meta.get("sourceLocator"):
        raise ValueError("Original problem granularity and locator are required")
    f = meta.get("formalization", {})
    if f.get("proofDispatchReady") is not False or f.get("compiled", False) is not False:
        raise ValueError("These observations are not compiled proof targets")
    if f.get("stage") not in {"statement-needed", "informal-statement"}:
        raise ValueError("These observations have only informal or incomplete statements")
    if "formalization" in row:
        raise ValueError("Source-linked informal targets must not claim native formalization")
    meta["catalogueExpansion"] = {"version": VERSION, "snapshot": SNAPSHOT.as_posix()}
    return row


def build(snapshot):
    if snapshot.get("schemaVersion") != VERSION:
        raise ValueError("Unsupported curated snapshot version")
    checked_at = snapshot["checkedAt"]
    require_date(checked_at)
    sources = {}
    for source in snapshot["sources"]:
        key = source["sourceKey"]
        if not KEY.fullmatch(key) or key in sources:
            raise ValueError("Invalid or duplicate source key")
        for field in ["source", "sourceRevision", "revisionKind", "countUnit"]:
            if not isinstance(source.get(field), str) or not source[field]:
                raise ValueError(f"Source missing {field}")
        require_url(source["sourceUrl"])
        for url in source.get("licenseEvidenceUrls", []):
            require_url(url)
        sources[key] = source
    groups = {key: [] for key in sources}
    seen = set()
    for original in snapshot["records"]:
        row = normalize_record(original, sources[original["sourceKey"]], checked_at)
        if row["id"] in seen:
            raise ValueError("Duplicate or colliding source identifier")
        seen.add(row["id"])
        groups[row["sourceKey"]].append(row)
    outputs = {}
    for key, source in sources.items():
        rows = sorted(groups[key], key=lambda r: r["sourceId"])
        if not rows or len(rows) != source["expectedRecords"]:
            raise ValueError(f"Reviewed count does not match {key}")
        payload = jsonl_bytes(rows)
        compressed = deterministic_gzip(payload)
        # One shard per reviewed source is sufficient for these small additions.
        # Fail rather than silently generate a file beyond the shared limits.
        if len(rows) > 1000 or len(compressed) > 524288:
            raise ValueError("Source exceeds the shared archive shard limits")
        filename = f"{key}.part-00001.jsonl.gz"
        manifest = {
            **source,
            "adapterVersion": VERSION,
            "observationSnapshot": SNAPSHOT.as_posix(),
            "retrievedAt": checked_at,
            "checkedAt": checked_at,
            "importedCount": len(rows),
            "complete": source.get("complete", False),
            "countUnit": source["countUnit"],
            "recordTypes": dict(Counter(r["recordType"] for r in rows)),
            "researchStatuses": dict(Counter(r["researchStatus"] for r in rows)),
            "rightsModes": dict(Counter(r["rights"]["mode"] for r in rows)),
            "licenses": sorted({r["rights"]["license"] for r in rows}),
            "archiveFormat": "jsonl-gzip-shards-v1",
            "archiveLimits": {"maxRecords": 1000, "maxCompressedBytes": 524288},
            "deterministicGzipMtime": 0,
            "payloadSha256": digest(payload),
            "archives": [{"file": filename, "count": len(rows), "compressedBytes": len(compressed),
                          "payloadSha256": digest(payload), "compressedSha256": digest(compressed)}],
        }
        outputs[filename] = compressed
        outputs[f"{key}.manifest.json"] = json_bytes(manifest)
    return outputs, groups


def run(root, snapshot_path=None, check=False):
    root = Path(root)
    snapshot = json.loads(Path(snapshot_path or root / SNAPSHOT).read_text())
    outputs, groups = build(snapshot)
    directory = root / "data/imported"
    if not check:
        directory.mkdir(parents=True, exist_ok=True)
    for filename, value in outputs.items():
        dest = directory / filename
        if check:
            if not dest.exists() or dest.read_bytes() != value:
                raise ValueError(f"Regeneration mismatch: {filename}")
        else:
            dest.write_bytes(value)
    return {"sources": len(groups), "records": sum(map(len, groups.values())),
            "counts": {key: len(rows) for key, rows in groups.items()}, "check": check}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--snapshot", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.root, args.snapshot, args.check), sort_keys=True))
