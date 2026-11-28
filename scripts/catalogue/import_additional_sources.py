#!/usr/bin/env python3
"""Rebuild two additional catalogue imports from reviewed metadata snapshots.

The snapshots intentionally exclude third-party statement bodies and proofs.
No network request, upstream code, proof, or Lean build is executed. An old
open-problem post is not promoted to independently confirmed current research.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import re
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SNAPSHOTS = ROOT / "catalogue/snapshots/additional"
# Literal declaration consumed by the unified synchronizer's AST discovery.
SOURCES = {
    "automata-exchange": {"repository": "michaelcadilhac/automata-exchange"},
    "kimberling": {"repository": None},
}
SNAPSHOT_HASHES = {
    "automata-exchange": "776622351a1d1005784f6898af10b4bda1b2676ae18a8aa6d6bcd3745ab90098",
    "kimberling": "7067ccdcbfa46ad0ce8e2964a5c10b3d1d197a7fdf7972941a886d822fc1be53",
}


def digest(payload):
    return hashlib.sha256(payload).hexdigest()


def read_snapshot(key, snapshots=SNAPSHOTS):
    path = snapshots / key / "metadata.json"
    payload = path.read_bytes()
    if digest(payload) != SNAPSHOT_HASHES[key]:
        raise ValueError(f"Reviewed metadata snapshot hash mismatch: {key}")
    meta = json.loads(payload)
    if meta["sourceKey"] != key or len(meta["records"]) != meta["expectedCount"]:
        raise ValueError(f"Source identity or count mismatch: {key}")
    return meta


def formalization(key, entry):
    agenda = entry["recordType"] == "research-agenda"
    clarification = entry.get("sourceClarificationRequired")
    if key == "automata-exchange":
        assumptions = [
            "Fix the exact automaton, transducer, game, algebraic, or transition-system model from the linked source.",
            "Preserve finite versus infinite inputs, acceptance conditions, observation rules, and every parameter restriction.",
            "For complexity questions specify the representation, cost model, reduction notion, and uniformity; do not replace a sharp-bound question by decidability.",
            "Separate multiple subquestions and check current literature before declaring a new solution.",
        ]
        if agenda:
            assumptions.insert(0, "Choose a concrete mathematical model and acceptance criterion for this broad research agenda before writing a Lean target.")
    else:
        assumptions = [
            "Preserve the recurrence or geometric construction, initial conditions, indexing, domain, and quantifier scope from the numbered source section.",
            "Resolve externally referenced definitions and split bundled subquestions before attempting a Lean encoding.",
            "Check the current research status and distinguish a known solution needing formalisation from new research.",
        ]
        if clarification:
            assumptions.insert(0, clarification)
    return {
        "sourceLanguage": "org-mathematical-prose" if key == "automata-exchange" else "html-mathematical-prose",
        "targetLanguage": "Lean4",
        "readiness": "statement-required" if agenda or clarification else "precise-prose",
        "compiled": False,
        "assumptions": assumptions,
        "note": "The mathematical source is linked. No source statement, encoding equivalence, or Lean proof was independently checked during import.",
    }


def records_for(meta):
    key = meta["sourceKey"]
    rows = []
    for entry in meta["records"]:
        sid = entry["sourceId"]
        if not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", sid):
            raise ValueError(f"Unexpected numbered source ID: {sid}")
        if key == "automata-exchange" and entry["researchStatus"] != "unknown":
            raise ValueError("Dated Automata Exchange membership cannot establish current research status")
        if key == "kimberling" and (entry["reward"]["paymentToSolver"] or not entry["reward"]["notActiveSolverCashPrize"]):
            raise ValueError("Kimberling's current reward policy is a sponsor donation, not solver cash")
        disciplines = ["computer-science"] if key == "automata-exchange" else ["mathematics"]
        if key == "automata-exchange" and sid == "22.13":
            disciplines.append("machine-learning")
        if key == "automata-exchange" and sid == "22.12":
            disciplines.append("mathematics")
        source_meta = {k: v for k, v in entry.items() if k not in {
            "sourceId", "title", "authors", "sourceUrl", "recordType", "researchStatus", "sourceStatus", "fields", "tags", "references",
        }}
        source_meta.update({
            "checkedAt": meta["checkedAt"], "statusPolicy": meta["statusPolicy"],
            "currentResearchStatusIndependentlyChecked": False,
            "formalization": formalization(key, entry),
        })
        rows.append({
            "id": f"ext-{key}-{sid}", "sourceKey": key, "sourceId": sid,
            "source": meta["source"], "sourceUrl": entry["sourceUrl"],
            "sourceRepository": meta["sourceRepository"], "sourceRevision": meta["revision"],
            "title": entry["title"], "statement": "", "statementFormat": "text",
            "recordType": entry["recordType"], "researchStatus": entry["researchStatus"],
            "sourceStatus": entry["sourceStatus"], "disciplines": disciplines,
            "fields": entry.get("fields", ["Formal languages and automata theory", *entry.get("tags", [])]),
            "tags": entry.get("tags", []) + ["metadata-only", "source-status-needs-literature-review"],
            "authors": entry.get("authors", ["Clark Kimberling"]), "references": entry["references"],
            "rights": {
                "license": "unspecified", "mode": "metadata-only",
                "attribution": meta["source"] + "; individual contributors retained in authors where available.",
                "note": meta["licenseDecision"],
            },
            "verification": {
                "method": "external-review", "state": "unverified",
                "note": "Source identifiers, metadata and status qualifications were inspected. No mathematical proof, current novelty claim, Lean build, or sponsor payout was independently verified.",
            },
            "sourceMetadata": source_meta,
        })
    rows.sort(key=lambda row: row["id"])
    if len({row["id"] for row in rows}) != len(rows):
        raise ValueError(f"Duplicate source IDs: {key}")
    return rows


def write_output(meta, rows, output):
    key = meta["sourceKey"]
    payload = "".join(json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n" for row in rows).encode()
    compressed = gzip.compress(payload, mtime=0)
    compressed = compressed[:9] + b"\xff" + compressed[10:]
    output.mkdir(parents=True, exist_ok=True)
    (output / f"{key}.jsonl.gz").write_bytes(compressed)
    limitations = [
        meta["licenseDecision"], meta["statusPolicy"],
        "Counts are source sections or posts, not independently verified distinct unsolved questions; bundled parts and alternate formulations remain grouped.",
        "No declaration has been compiled or admitted to automated proof dispatch.",
    ]
    if key == "automata-exchange":
        limitations.append("Two posts are broad research agendas rather than ready theorem statements. Original filename IDs and displayed IDs are both preserved.")
    else:
        limitations.append("No solver-cash prize link is assigned: the January 2025 policy makes new rewards donations to OEIS in the solver's name. Historical dollar amounts are retained only as source metadata.")
    manifest = {
        "sourceKey": key, "source": meta["source"], "sourceRepository": meta["sourceRepository"],
        "revision": meta["revision"], "checkedAt": meta["checkedAt"],
        "adapter": "scripts/catalogue/import_additional_sources.py",
        "dataFile": f"{key}.jsonl.gz", "rawCount": len(rows), "importedCount": len(rows),
        "completeWithinSelectedSnapshot": True, "countUnit": meta["countUnit"],
        "licenses": ["unspecified"], "limitations": limitations,
        "URLs": sorted({meta["sourceRepository"], meta.get("sourceWebsite", meta["sourceRepository"])}),
        "disciplines": dict(sorted(Counter(d for row in rows for d in row["disciplines"]).items())),
        "countsByStatus": dict(sorted(Counter(row["researchStatus"] for row in rows).items())),
        "countsByType": dict(sorted(Counter(row["recordType"] for row in rows).items())),
        "snapshotFiles": {f"{key}/metadata.json": SNAPSHOT_HASHES[key]},
        "payloadSha256": digest(payload), "compressedSha256": digest(compressed),
        "deterministicGzipMtime": 0,
    }
    (output / f"{key}.manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    return {k: manifest[k] for k in ("sourceKey", "importedCount", "countsByStatus", "countsByType", "payloadSha256")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshots", type=Path, default=SNAPSHOTS)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "data/imported")
    parser.add_argument("--source", action="append", choices=tuple(SNAPSHOT_HASHES))
    args = parser.parse_args()
    summaries = []
    for key in args.source or SNAPSHOT_HASHES:
        meta = read_snapshot(key, args.snapshots)
        summaries.append(write_output(meta, records_for(meta), args.output_dir))
    print(json.dumps(summaries, indent=2))


if __name__ == "__main__":
    main()
