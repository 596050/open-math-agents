#!/usr/bin/env python3
"""Import the pinned MathFin research catalogue without running upstream code.

Research status comes from the maintained JSON, not its older README summary.
Lean statement availability, partial results and claimed solutions remain
independent. This adapter does not build Lean or certify the source's claims.
"""
from __future__ import annotations

import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
KEY = "formal-mathfin"
REPOSITORY = "formal-applied-math/formal-mathfin"
# Keep this literal so sync.py can discover the trusted adapter without import.
SOURCES = {
    "formal-mathfin": {"repository": "formal-applied-math/formal-mathfin"},
}
SOURCE_PATH = "docs/research-problems/problems.json"
STATUS = {"open": "open", "solved": "solved", "resolution_reported": "claimed-solved"}
STATEMENT_PATHS = {
    "MF-OP-008": "MathFinFrontier/OpenProblems/KyleUniqueness.lean",
    "MF-OP-016": "MathFinFrontier/OpenProblems/CompleteMixability.lean",
    "MF-OP-017": "MathFinFrontier/OpenProblems/CompleteMixability.lean",
}
AREAS = {
    "stoch-vol": "Stochastic volatility", "credit": "Credit and systemic risk",
    "portfolio": "Portfolio theory", "pricing": "Derivative pricing",
    "risk": "Risk aggregation", "market-microstructure": "Market microstructure",
    "foundations": "Stochastic analysis", "no-arbitrage": "No-arbitrage theory",
}


def encode(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()


def digest(value):
    return hashlib.sha256(value).hexdigest()


def load_snapshot(folder):
    meta = json.loads((folder / f"{KEY}.snapshot.json").read_text())
    if meta["sourceKey"] != KEY or meta["repository"] != REPOSITORY:
        raise ValueError("Unexpected MathFin snapshot identity")
    if not re.fullmatch(r"[0-9a-f]{40}", meta["revision"]):
        raise ValueError("MathFin source revision must be pinned")
    payload = gzip.decompress((folder / meta["snapshotFile"]).read_bytes())
    if digest(payload) != meta["snapshotSha256"]:
        raise ValueError("MathFin snapshot checksum mismatch")
    data = json.loads(payload)
    for entry in meta["inputs"]:
        if digest(data["sourceFiles"][entry["path"]].encode()) != entry["sha256"]:
            raise ValueError(f"MathFin input checksum mismatch: {entry['path']}")
    return data, meta


def import_records(data, meta):
    files = data["sourceFiles"]
    document = json.loads(files[SOURCE_PATH])
    toolchain = files["lean-toolchain"].strip()
    repository_url = f"https://github.com/{REPOSITORY}"
    base_url = f"{repository_url}/blob/{meta['revision']}/"
    source_url = base_url + SOURCE_PATH
    rows = []
    for item in document["problems"]:
        sid = item["id"]
        if item["mathematical_status"] not in STATUS:
            raise ValueError(f"Unmapped research status on {sid}")
        if not re.fullmatch(r"MF-OP-[0-9]{3}", sid):
            raise ValueError(f"Unexpected MathFin stable ID: {sid}")
        original_formalization = item["formalization"]
        lean = original_formalization["lean_statement"]
        lean_status = lean["status"]
        path = STATEMENT_PATHS.get(sid) if lean_status == "stated" else None
        if lean_status == "stated":
            if not path or not lean.get("lean") or lean["lean"] not in files[path]:
                raise ValueError(f"Stated MathFin target missing from snapshot: {sid}")
        declarations = [lean["lean"]] if lean.get("lean") else (
            original_formalization.get("declarations", []) if lean_status == "proved" else [])
        # Proofs of partial cases never become proofs of an open main target.
        formalization = {
            "format": "lean4" if lean_status in {"stated", "proved"} else "markdown",
            "stage": "statement-available" if lean_status in {"stated", "proved"} else "informal-statement",
            "declaration": declarations[0] if len(declarations) == 1 else None,
            "declarations": declarations, "file": path,
            "sourceUrl": base_url + path if path else source_url,
            "toolchain": toolchain if lean_status in {"stated", "proved"} else None,
            "compiled": False, "semanticAlignment": "unreviewed",
            "note": lean.get("note", "") + " Source-reported availability; no compilation or semantic-equivalence audit was performed by this import.",
        }
        evidence_urls = list(dict.fromkeys(s["url"] for s in item["sources"] if s.get("url")))
        review = item.get("review", {})
        row = {
            "id": f"ext-{KEY}-{sid}", "sourceKey": KEY, "sourceId": sid,
            "source": "MathFin mathematical-finance research problems",
            "sourceUrl": source_url, "sourceRepository": repository_url,
            "sourceRevision": meta["revision"], "title": item["title"],
            "statement": item["statement"], "statementFormat": "markdown",
            "recordType": "research-result" if item["mathematical_status"] == "solved" else "research-question",
            "researchStatus": STATUS[item["mathematical_status"]],
            "sourceStatus": item["mathematical_status"],
            "disciplines": ["mathematics", "economics", "statistics"],
            "fields": ["Mathematical finance", AREAS.get(item["area"], item["area"])],
            "tags": item.get("tags", []) + ["mathematical-finance"],
            "authors": ["Raphael Coelho", "MathFin contributors"],
            "references": list(dict.fromkeys([source_url, item["issue_url"], *evidence_urls])),
            "rights": {
                "license": "Apache-2.0", "mode": "full-text",
                "licenseUrl": base_url + "LICENSE",
                "attribution": "MathFin contributors; Copyright (c) 2026 Raphael Coelho. Source statements and evidence retained with attribution.",
                "changes": "Original records normalized into catalogue fields. Research and Lean statuses mapped separately; source records retained unchanged in sourceMetadata.",
            },
            "verification": {
                "state": "unverified", "method": "external-review",
                "note": "Source literature reviews, referee opinions and proof claims are attributed metadata; no proof was independently compiled or checked by this import.",
            },
            "sourceMetadata": {
                "sourcePath": SOURCE_PATH, "retrievedAt": meta["retrievedAt"],
                "documentUpdatedAt": document["updated_at"],
                "sourceRecord": item,
                "sourceStatusPolicy": document["status_policy"],
                "formalization": formalization,
                "sourceLeanStatementStatus": lean_status,
                "sourceProofAvailability": "proof-claimed-by-source" if lean_status == "proved" else "statement-only" if lean_status == "stated" else "not-stated",
                "partialResultDeclarations": original_formalization.get("declarations", []) if lean_status != "proved" else [],
                "formalizationDependencies": lean.get("needs", []),
                "singlePropositionRequired": lean_status == "not_a_proposition",
                "primaryStatusCheckedAt": review.get("checked_at"),
                "latestOpennessEvidenceDate": review.get("latest_openness_evidence_date"),
                "primaryStatusEvidence": {"url": source_url, "note": review.get("conclusion", "Source-reported assessment."), "evidenceUrls": evidence_urls},
                "statusBasis": "Maintained JSON mathematical_status, with its own dated review; source README counts and retrieval date are not research-status evidence.",
                "difficulty": item.get("difficulty", "unassessed"),
                "taskAvailability": "source-statement-needs-review" if lean_status == "stated" else "source-reported-resolution" if lean_status == "proved" else "statement-formalization-required",
                "leanConversion": {"readiness": "precise-prose", "note": "Retain every source hypothesis and source-identified missing definition. A source not_a_proposition record needs an explicit target before formalisation."},
            },
        }
        if path:
            row["sourceMetadata"]["leanSourceSha256"] = digest(files[path].encode())
        rows.append(row)
    if len({row["id"] for row in rows}) != len(rows):
        raise ValueError("Duplicate MathFin IDs")
    return sorted(rows, key=lambda row: row["id"])


def write_output(folder, rows, meta):
    folder.mkdir(parents=True, exist_ok=True)
    payload = b"".join(encode(row) for row in rows)
    (folder / f"{KEY}.jsonl.gz").write_bytes(gzip.compress(payload, mtime=0))
    manifest = {
        "sourceKey": KEY, "source": "MathFin mathematical-finance research problems",
        "sourceRepository": f"https://github.com/{REPOSITORY}",
        "revision": meta["revision"], "retrievedAt": meta["retrievedAt"],
        "rawCount": len(rows), "importedCount": len(rows),
        "countsByType": dict(sorted(Counter(r["recordType"] for r in rows).items())),
        "countsByStatus": dict(sorted(Counter(r["researchStatus"] for r in rows).items())),
        "countsBySourceStatus": dict(sorted(Counter(r["sourceStatus"] for r in rows).items())),
        "licenses": ["Apache-2.0"], "URLs": [f"https://github.com/{REPOSITORY}"],
        "snapshotSha256": meta["snapshotSha256"], "payloadSha256": digest(payload),
        "deterministicGzipMtime": 0,
        "limitations": [
            "Counts derive from the pinned maintained JSON: 13 open, 3 resolution_reported, 2 solved. The source README's 14/2/2 summary is stale.",
            "Three targets are stated in Lean; only MF-OP-016 among these has source mathematical status open. MF-OP-008 and MF-OP-017 have reported resolutions.",
            "MF-OP-016's two partial-result declarations do not resolve its general research question.",
            "Source review dates and older openness-evidence dates are retained separately from this retrieval date. Openness was not independently re-established.",
            "Source referee verdicts, pinned statement hashes, missing definitions and proof claims are preserved but were not independently validated by compiling Lean.",
            "Some questions ask for criteria or hypotheses rather than one proposition; their source not_a_proposition status remains explicit.",
            "No cash prize is asserted for this source. These records concern academic mathematics, not personalised financial guidance.",
        ],
    }
    (folder / f"{KEY}.manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n")
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshots", "--snapshots-dir", dest="snapshots_dir", type=Path,
                        default=ROOT / "catalogue/snapshots/mathfin")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "data/imported")
    parser.add_argument("--source", choices=tuple(SOURCES), action="append",
                        help="Select the MathFin source; accepted for the common sync interface")
    args = parser.parse_args()
    data, meta = load_snapshot(args.snapshots_dir)
    manifest = write_output(args.output_dir, import_records(data, meta), meta)
    print(json.dumps({k: manifest[k] for k in ["sourceKey", "importedCount", "countsByStatus", "revision"]}, indent=2))


if __name__ == "__main__":
    main()
