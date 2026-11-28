#!/usr/bin/env python3
"""Rebuild standard-format imports from the reviewed, pinned local snapshots.

No remote code or proof is executed. Run from any directory; by default outputs
are written under data/imported. All source text with an unclear reuse grant is
excluded. TPTP files are retained verbatim under its attributed-redistribution
permission. A source's Open/Unknown tag is never treated as a checked proof.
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
SNAPSHOTS = ROOT / "catalogue/snapshots/standard"
CHECKED = "2026-11-28"
SOURCES = {
    "standard-tptp": ("TPTP open-tagged problems", "https://tptp.tptp.org/", "tptp-v10.0.0"),
    "standard-bbchallenge": ("Busy Beaver Challenge", "https://wiki.bbchallenge.org/", "bbchallenge"),
    "standard-econcs": ("EconCS research challenges", "https://github.com/aieconcs/econcs-bench", "econcs"),
    "standard-ari": ("ARI confluence problems", "https://ari-cops.uibk.ac.at/ARI/", "ari"),
    "standard-a3nm": ("Antoine Amarilli's open questions", "https://a3nm.net/work/research/questions/", "a3nm"),
}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def safe_id(value):
    # Preserve distinctions among TPTP's +, -, and ^ presentation names.
    return re.sub(r"[^A-Za-z0-9._~-]", lambda m: f"-u{ord(m[0]):04x}-", value)


def base(key, sid, revision, url, title):
    label, repository, _ = SOURCES[key]
    return {
        "id": f"ext-{key}-{safe_id(sid)}", "sourceKey": key,
        "sourceId": sid, "source": label, "sourceUrl": url,
        "sourceRepository": repository, "sourceRevision": revision,
        "title": title, "statement": "", "statementFormat": "text",
        "recordType": "research-question", "researchStatus": "unknown",
        "sourceStatus": "unknown", "disciplines": ["computer-science"],
        "fields": [], "tags": [], "authors": [], "references": [],
        "rights": {}, "verification": {
            "method": "external-review", "state": "unverified",
            "note": "Source status is attributed to the named catalogue. No Lean build, solution, or mathematical proof was independently checked during import.",
        }, "sourceMetadata": {"checkedAt": CHECKED},
    }


def formalization(language, readiness, assumptions, note):
    return {"sourceLanguage": language, "targetLanguage": "Lean4",
            "readiness": readiness, "compiled": False,
            "assumptions": assumptions, "note": note}


def tptp(root):
    meta = read_json(root / "snapshot.json")
    rows = []
    for path in sorted((root / "Problems").glob("*/*.p")):
        text = path.read_text(encoding="utf-8")
        header = {m[1].strip(): m[2].strip() for m in
                  re.finditer(r"^%[ \t]*([A-Za-z]+)[ \t]*:[ \t]*(.*)$", text, re.M)}
        if header.get("Status") != "Open":
            raise ValueError(f"Unexpected non-Open source file: {path}")
        sid = path.stem
        url = f"https://seetptp.tptp.org/file/TPTPWorld/TPTP/Problems/{path.parent.name}/{path.name}"
        r = base("standard-tptp", sid, meta["revision"], url, header["Problem"])
        r.update(statement=text, statementFormat="tptp", researchStatus="open", sourceStatus="Open",
                 fields=[header["Domain"]], disciplines=["mathematics", "computer-science"],
                 authors=["TPTP contributors"], tags=["tptp", "source-reported-open", "precise-specification"])
        r["rights"] = {
            "license": "LicenseRef-TPTP-verbatim", "mode": "full-text",
            "attribution": "TPTP, copyright 1993-onwards Geoff Sutcliffe and Christian Suttner; original contributors and references remain in each unmodified file.",
            "licenseUrl": meta["sourceUrls"][2],
            "changes": "Problem and axiom file bytes are unchanged. Separate catalogue metadata and status corrections were added.",
            "note": "TPTP permits attributed verbatim redistribution. Distribution of modified TPTP source requires permission; this import does not grant such permission.",
        }
        includes = []
        for include in re.findall(r"include\('([^']+)'", text):
            axiom = root / include
            if not axiom.is_file():
                raise ValueError(f"Missing included TPTP axiom file: {include}")
            includes.append({"path": include, "sha256": digest(axiom.read_bytes()),
                             "url": "https://seetptp.tptp.org/file/TPTPWorld/TPTP/" + include})
        forms = sorted(set(re.findall(r"^(thf|tff|fof|cnf)\(", text, re.M)))
        r["sourceMetadata"].update({
            "sourcePath": str(path.relative_to(root)), "sourceFileSha256": digest(path.read_bytes()),
            "abstractProblemId": sid[:6], "logicalForms": forms, "includedAxioms": includes,
            "tptpVersion": meta["revision"], "tptpRating": header.get("Rating"),
            "tptpSpecialistClass": header.get("SPC"),
            "formalization": formalization("TPTP", "precise-specification", [
                "Retain every included axiom, formula role, and quantifier scope.",
                "CNF free variables are universally quantified; Skolem symbols and negated conjectures require explicit semantics.",
                "Typed higher-order problems require a deliberate match between TPTP's logical semantics and Lean types; a syntactic translation alone is not an equivalence proof.",
            ], "No translator or Lean proof has been run. Recheck current research status and prove encoding equivalence before treating a result as a new research solution."),
        })
        correction = meta.get("corrections", {}).get(sid)
        if correction:
            r.update(researchStatus=correction["researchStatus"], recordType=correction["recordType"])
            r["sourceMetadata"]["statusCorrection"] = correction
            r["references"].append(correction["evidenceUrl"])
            r["tags"] = ["tptp", "stale-source-status", "known-result", "formalization-needed"]
        rows.append(r)
    if len(rows) != meta["selectedCount"]:
        raise ValueError("TPTP snapshot count changed")
    return rows, meta["revision"], [
        meta["selection"],
        "TPTP Open is an upstream assertion, distinct from Unknown (not solved by ATP). Old Open tags can be stale.",
        "Four Ramsey presentations have separately documented status corrections; none is included as an open research question.",
        "Alternative TPTP presentations remain separate records and share abstractProblemId.",
        "Source files and the needed lattice axiom file are unchanged; no Lean conversion or proof was checked.",
    ]


def decode_machine(code):
    states = code.split("_")
    if len(states) != 6 or any(len(s) != 6 for s in states):
        raise ValueError(f"Not a six-state binary machine: {code}")
    transitions = []
    for i, pair in enumerate(states):
        for symbol in (0, 1):
            token = pair[3 * symbol:3 * symbol + 3]
            if token == "---":
                effect = None
            else:
                if not re.fullmatch(r"[01][LR][A-FZ]", token):
                    raise ValueError(f"Invalid machine transition: {token}")
                effect = {"write": int(token[0]), "move": token[1], "nextState": token[2]}
            transitions.append({"state": chr(65 + i), "read": symbol, "effect": effect})
    return transitions


def bbchallenge(root):
    meta = read_json(root / "snapshot.json")
    raw = (root / "BB6_holdouts_608.txt").read_bytes()
    if digest(raw) != meta["sha256"]:
        raise ValueError("Busy Beaver snapshot hash mismatch")
    snapshot_entries = [line.split() for line in raw.decode().splitlines()]
    if any(len(row) != 2 or not row[0].isdigit() for row in snapshot_entries):
        raise ValueError("Expected source machine index followed by a transition string")
    machines = [row[1] for row in snapshot_entries]
    if len(machines) != 608 or len(set(machines)) != len(machines):
        raise ValueError("Busy Beaver snapshot count/uniqueness mismatch")
    named = {m["machine"]: m for m in meta["named"]}
    if not set(named).issubset(machines):
        raise ValueError("Named-machine source does not match the holdout snapshot")
    revision = "sha256:" + meta["sha256"]
    rows = []
    rights = {"license": meta["license"], "mode": "full-text", "attribution": meta["attribution"],
              "licenseUrl": meta["licenseUrl"], "changes": "Exact machine strings retained; JSON transition tables, original question summaries, and conservative status metadata added."}
    for i, code in enumerate(machines, 1):
        short = digest(code.encode())[:16]
        n = named.get(code)
        title = n["name"] + " halting problem" if n else f"BB(6) snapshot holdout {short}"
        r = base("standard-bbchallenge", "tm-" + short, revision,
                 n["url"] if n else "https://bbchallenge.org/" + code, title)
        r.update(sourceId=code, fields=["Computability", "Busy Beaver"],
                 researchStatus="open" if n else "unknown",
                 sourceStatus=n["sourceStatus"] if n else "undecided in 2026-10-30 snapshot",
                 statement=(n["question"] if n else "Determine whether this six-state, two-symbol Turing machine halts from state A on an all-zero tape.") + "\n\n" + code,
                 statementFormat="turing-machine", authors=["Busy Beaver Challenge contributors", "mxdys (snapshot)"],
                 tags=["turing-machine", "precise-specification", "blank-tape-halting", "source-reported-open" if n else "historical-holdout-status-needs-recheck"],
                 rights=dict(rights), references=[meta["sourceUrl"], "https://wiki.bbchallenge.org/wiki/BB(6)"])
        r["sourceMetadata"].update({
            "snapshotDate": meta["snapshotDate"], "snapshotLine": i, "snapshotCount": 608,
            "sourceSnapshotIndex": int(snapshot_entries[i - 1][0]),
            "currentOpenStatusChecked": bool(n), "machineCode": code,
            "machineCodeSha256": digest(code.encode()), "stateCount": 6, "symbolCount": 2,
            "initialState": "A", "blankSymbol": 0, "tape": "two-way-infinite",
            "transitions": decode_machine(code), "goal": "decide-blank-tape-halting",
            "formalization": formalization("bbchallenge-standard-machine", "precise-specification", [
                "Initial state A, all-zero two-way-infinite tape, head at origin.",
                "Each defined transition writes one symbol, moves one cell, and enters the next state.",
                "An undefined transition is a halt; make halting and step-count conventions explicit.",
            ], "The transition table is exact input for a Lean small-step semantics. Simulation or an absence of a discovered halt is not a non-halting proof."),
        })
        rows.append(r)
    r = base("standard-bbchallenge", "bb6", revision, "https://wiki.bbchallenge.org/wiki/BB(6)",
             "Exact value of the six-state binary Busy Beaver function")
    r.update(statement="Determine the maximum running time among halting six-state, two-symbol deterministic Turing machines started on an all-zero tape, using the Busy Beaver Challenge machine convention.",
             sourceStatus="unsolved", researchStatus="open", fields=["Computability", "Busy Beaver"],
             tags=["busy-beaver", "precise-prose", "source-reported-open"], rights=dict(rights),
             authors=["Busy Beaver Challenge contributors"], references=["https://wiki.bbchallenge.org/wiki/Holdouts_lists"])
    r["sourceMetadata"]["formalization"] = formalization("mathematical-prose", "precise-prose", [
        "Fix the machine enumeration, blank-tape convention, halting semantics, and whether the final transition contributes a step."
    ], "The previous five-state case is solved; its old seed database must not be imported as open research.")
    rows.append(r)
    return rows, revision, meta["notes"]


def metadata_only(key, root):
    meta = read_json(root / "metadata.json")
    rows = []
    for entry in meta["records"]:
        sid = entry["sourceId"]
        url = entry.get("sourceUrl") or f"{SOURCES[key][1]}/blob/{meta['revision']}/{entry['sourcePath']}"
        r = base(key, sid, meta["revision"], url, entry["title"])
        r["rights"] = {"license": "unspecified", "mode": "metadata-only",
                       "attribution": SOURCES[key][0] + "; contributors retained in authors and source metadata.",
                       "note": "No clear source-wide content reuse grant was located. No statement, formula, or explanatory source prose is redistributed."}
        r["references"] = entry.get("references", [])
        r["sourceMetadata"].update({k: v for k, v in entry.items() if k not in {"sourceId", "title", "references"}})
        if key == "standard-econcs":
            status = entry["status"]
            if status not in {"open", "partial", "resolved-preprint", "resolved-published"}:
                raise ValueError(f"Unexpected EconCS status: {status}")
            r.update(sourceStatus=status, researchStatus={"open": "open", "partial": "partially-solved", "resolved-preprint": "claimed-solved", "resolved-published": "solved"}[status],
                     disciplines=["economics", "computer-science"], fields=["Economics and computation"],
                     authors=[entry["contributor"]] if entry.get("contributor") else [],
                     tags=["econcs", "mechanism-design", "metadata-only", "structured-research-question"])
            r["sourceMetadata"]["formalization"] = formalization("markdown-with-yaml-metadata", "precise-prose", [
                "Specify agents, goods, valuation domains, allocation constraints, information model, and all approximation or complexity quantifiers from the pinned statement.",
                "A claim's Lean field describes the source's assertion and does not certify that the original research goal has a complete checked proof."
            ], "Follow the pinned PROBLEM.md for definitions and the research goal; full source text is not redistributed.")
        elif key == "standard-ari":
            r.update(recordType="benchmark-task", sourceStatus="no-CR-YES-or-NO-tag", researchStatus="not-applicable",
                     fields=["Term rewriting", "Automated reasoning"], authors=entry.get("authors", []),
                     tags=["confluence", "ari", "benchmark", "metadata-only"])
            r["sourceMetadata"]["formalization"] = formalization("ARI-" + entry["format"], "precise-specification", [
                "Import declared function symbols with their arities, variables, and the full list of rewrite rules.",
                "Use the correct ordinary, conditional, constrained, or context-sensitive rewrite relation and ask confluence of that relation."
            ], "Missing catalogue CR tags are operational metadata, not a verified claim of a new unsolved research problem.")
        else:
            r.update(sourceStatus=entry["sourceStatus"], researchStatus="open", fields=[entry["field"]],
                     authors=["Antoine Amarilli"], tags=["theoretical-computer-science", "metadata-only", "source-reported-open"])
            r["sourceMetadata"]["formalization"] = formalization("mathematical-prose", "precise-prose", [
                "Retain the exact input class and parameter restrictions from the linked section.",
                "For complexity questions fix the input representation, cost model, reduction notion, and uniformity requirements."
            ], "These are author-listed active questions. The catalogue itself warns that errors are possible; no independent literature-completeness check was performed.")
        rows.append(r)
    limitations = [
        "Metadata and links only because content licensing is unspecified; no statement or source prose is included.",
        "Source status, bibliographic claims, and claimed Lean coverage are not independent verification.",
    ]
    if key == "standard-ari":
        limitations.append(meta["selection"])
    if key == "standard-econcs":
        limitations.append("Claimed solutions in preprints remain claimed-solved, distinct from published solutions, partial progress, and open questions.")
    return rows, meta["revision"], limitations


def write_output(key, rows, revision, limitations, output, snapshots):
    rows.sort(key=lambda r: r["id"])
    if len({r["id"] for r in rows}) != len(rows):
        raise ValueError(f"Duplicate records for {key}")
    for r in rows:
        if not re.fullmatch(r"[A-Za-z0-9._~-]+", r["id"]):
            raise ValueError(f"Invalid record ID: {r['id']}")
        if r["rights"]["mode"] == "metadata-only" and r["statement"]:
            raise ValueError("Metadata-only record contains a statement")
    payload = "".join(json.dumps(r, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n" for r in rows).encode()
    output.mkdir(parents=True, exist_ok=True)
    compressed = gzip.compress(payload, mtime=0)
    # Pin the gzip OS byte too: Python/zlib versions can otherwise differ.
    compressed = compressed[:9] + b"\xff" + compressed[10:]
    (output / f"{key}.jsonl.gz").write_bytes(compressed)
    snapshot_dir = snapshots / SOURCES[key][2]
    snapshot_hashes = {str(p.relative_to(snapshots)): digest(p.read_bytes()) for p in sorted(snapshot_dir.rglob("*")) if p.is_file()}
    manifest = {"sourceKey": key, "source": SOURCES[key][0], "sourceRepository": SOURCES[key][1],
                "revision": revision, "checkedAt": CHECKED, "rawCount": len(rows), "importedCount": len(rows),
                "licenses": sorted({r["rights"]["license"] for r in rows}), "limitations": limitations,
                "URLs": sorted({SOURCES[key][1], *[r["rights"]["licenseUrl"] for r in rows if r["rights"].get("licenseUrl")]}),
                "countsByType": dict(sorted(Counter(r["recordType"] for r in rows).items())),
                "countsByStatus": dict(sorted(Counter(r["researchStatus"] for r in rows).items())),
                "payloadSha256": digest(payload), "compressedSha256": digest(compressed), "deterministicGzipMtime": 0,
                "snapshotFiles": snapshot_hashes}
    (output / f"{key}.manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    return {k: manifest[k] for k in ("sourceKey", "importedCount", "countsByType", "countsByStatus", "payloadSha256")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshots", type=Path, default=SNAPSHOTS)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "data/imported")
    parser.add_argument("--source", action="append", choices=tuple(SOURCES))
    args = parser.parse_args()
    summaries = []
    for key in args.source or SOURCES:
        root = args.snapshots / SOURCES[key][2]
        if key == "standard-tptp":
            rows, revision, limitations = tptp(root)
        elif key == "standard-bbchallenge":
            rows, revision, limitations = bbchallenge(root)
        else:
            rows, revision, limitations = metadata_only(key, root)
        summaries.append(write_output(key, rows, revision, limitations, args.output_dir, args.snapshots))
    print(json.dumps(summaries, indent=2))


if __name__ == "__main__":
    main()
