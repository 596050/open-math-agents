#!/usr/bin/env python3
"""Academic Catalogue 1.0.0: a conservative projection of the source records.

The original inputs remain authoritative for their own assertions. This module
does not run Lean, certify a mathematical claim, or join two source records on
the strength of a matching title. It uses only the Python standard library for
build/query/export. JSON Schema validation additionally uses the version pinned
in catalogue/requirements.txt.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import re
import sys
import unicodedata
import zlib
from collections import Counter, defaultdict
from datetime import datetime, time, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VERSION = "1.0.0"
DISCIPLINES = {
    "mathematics", "computer-science", "machine-learning", "physics",
    "astronomy", "biology", "chemistry", "materials-science", "medicine",
    "earth-science", "engineering", "economics", "statistics",
    "social-science", "philosophy", "interdisciplinary",
}
KINDS = {
    "research-question", "research-proposal", "research-agenda",
    "formalization-task", "benchmark-task", "computational-challenge",
    "dataset-membership", "exercise",
    "research-result",
}
RESEARCH_STATUSES = {
    "open", "partially-solved", "claimed-solved", "solved", "proved",
    "disproved", "refuted", "settled", "independent", "unknown", "candidate",
    "archived", "not-applicable",
}
STAGES = {
    "lean-statement", "formal-specification", "informal-statement",
    "statement-needed", "not-applicable",
}
NATIVE_SOURCE_KEYS = {
    "Open Problem Garden": "native-open-problem-garden",
    "Erdős Problems (not formalized)": "native-erdos-problems",
    "Wikipedia list (not formalized)": "native-wikipedia-list",
    "Wikipedia (not formalized)": "native-wikipedia",
    "MathOverflow (not formalized)": "native-mathoverflow",
    "Mathematics Stack Exchange (not formalized)": "native-math-stackexchange",
    "OEIS conjectures (not formalized)": "native-oeis",
    "arXiv abstracts (not formalized)": "native-arxiv",
    "Open problems in information theory (gokhanmergen)": "native-information-theory",
    "Conjectures of Luc Gillibert": "native-gillibert",
    "Open problems of Krzysztof Burdzy": "native-burdzy",
    "AI Science Tracker (Marcello Pichini)": "native-ai-science-tracker",
    "Literature (not formalized)": "native-literature",
}


def read_json(path, default=None):
    if not path.exists():
        return default
    with (gzip.open(path, "rt", encoding="utf-8") if path.suffix == ".gz"
          else path.open(encoding="utf-8")) as stream:
        return json.load(stream)


def dump_json(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def sha256(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def unique(values):
    return list(dict.fromkeys(x for x in values if x is not None and x != ""))


def as_list(value):
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


class RecordStore:
    """Keep the large catalogue compressed between streaming passes.

    A full expanded projection can exceed a gigabyte. Per-record compression
    bounds working memory without a second on-disk catalogue. Call save after
    modifying a decoded record; iteration deliberately returns independent dicts.
    """
    def __init__(self):
        self.blobs = {}
        self.order = []

    def __len__(self):
        return len(self.order)

    def __contains__(self, ident):
        return ident in self.blobs

    def __getitem__(self, ident):
        if isinstance(ident, int):
            ident = self.order[ident]
        return json.loads(zlib.decompress(self.blobs[ident]))

    def __iter__(self):
        for ident in self.order:
            yield self[ident]

    def save(self, record):
        ident = record["id"]
        if ident not in self.blobs:
            self.order.append(ident)
        self.blobs[ident] = zlib.compress(dump_json(record).encode("utf-8"), level=1)

    def sort(self):
        self.order.sort()


def urls(value):
    return unique(x for x in as_list(value) if isinstance(x, str) and re.match(r"https?://", x))


def known_text_license(license_name):
    """A limited allowlist, not a legal interpretation of arbitrary prose."""
    return bool(re.search(r"(?:Apache-2\.0|\bMIT\b|CC[- ]BY(?:[- ]SA)?(?:[- ]4\.0|[- ]3\.0|\b)|CC0|LicenseRef-TPTP-verbatim)", license_name or ""))


def reuse_policy(rights):
    mode = rights.get("mode", "metadata-only")
    license_name = str(rights.get("license") or rights.get("licence") or "NOASSERTION")
    if mode in {"summary", "original-summary"}:
        # A curator's own summary is distinct from reproducing licensed source prose.
        return license_name, "original-summary"
    if mode == "full-text" and known_text_license(license_name):
        return license_name, "full-text"
    return license_name, "metadata-only"


def native_rights(row, meta, origin):
    text = str(row.get("license") or meta.get("license") or "NOASSERTION")
    if origin == "data/catalog.json":
        return {"license": text, "mode": "full-text", "attribution": "formal-conjectures contributors; original named source and references retained."}
    if "Statement written for this catalogue" in text or "statement written for this catalogue" in text:
        return {"license": "NOASSERTION", "mode": "summary", "attribution": "Original catalogue summary; source references and authors retained.", "note": text}
    if "metadata CC0" in text:
        # arXiv's metadata licence does not license the abstract or paper text.
        return {"license": "NOASSERTION", "mode": "metadata-only", "attribution": "; ".join(row.get("authors", [])), "note": text}
    mode = "full-text" if known_text_license(text) and not text.lower().startswith("metadata") else "metadata-only"
    return {"license": text, "mode": mode, "attribution": "; ".join(row.get("authors", [])) or row.get("source", "Original source contributors")}


def native_disciplines(fields):
    """Conservative broad routing; original subject labels are never replaced."""
    found = {"mathematics"}
    joined = " ".join(fields).lower()
    if any(x in joined for x in ["computer science", "complexity", "algorithms", "computability", "information & communication", "cryptography"]):
        found.add("computer-science")
    if any(x in joined for x in ["quantum", "mechanics", "optics", "physics"]):
        found.add("physics")
    if "econom" in joined:
        found.add("economics")
    if "statistics" in joined:
        found.add("statistics")
    if "machine learning" in joined:
        found.update({"machine-learning", "computer-science"})
    return sorted(found)


def compact_metadata(value, statement):
    """Avoid copying a whole statement twice, without discarding evidence."""
    if isinstance(value, str) and len(statement) > 100 and value == statement:
        return {"canonicalField": "statement.text", "sha256": sha256(statement)}
    if isinstance(value, dict):
        return {key: compact_metadata(item, statement) for key, item in value.items()}
    if isinstance(value, list):
        return [compact_metadata(item, statement) for item in value]
    return value


def empty_formalization():
    return {
        "stage": "statement-needed", "inputFormat": None, "sourceUrl": None,
        "toolchain": None, "declaration": None, "compiled": False,
        "semanticAlignment": "unreviewed", "translationEffort": "unassessed",
        "assumptions": [], "acceptanceCriteria": [
            "Check the exact hypotheses and target against the primary source.",
            "Fix the Lean toolchain and dependencies; compile the complete declaration and audit proof dependencies.",
            "Establish semantic alignment before claiming a solution to the research problem.",
        ], "proofDispatchReady": False,
    }


def imported_formalization(row):
    meta = row.get("sourceMetadata", {})
    given = meta.get("formalization") or row.get("formalization") or {}
    conversion = meta.get("leanConversion", {})
    result = empty_formalization()
    fmt = given.get("format") or given.get("inputFormat") or given.get("sourceLanguage") or row.get("statementFormat") or "text"
    available_lean = given.get("availability") in {"statement", "proof"} and "lean" in str(given.get("language", "")).lower()
    if available_lean:
        fmt = "lean4"
    artifacts = given.get("files", [])
    target_file = next((item for item in artifacts if isinstance(item, dict) and item.get("role") in {"statement", "solution", "proof", "target"}), {})
    targets = given.get("targets", [])
    target_declaration = next((item.get("declaration") for item in targets if isinstance(item, dict) and item.get("declaration")), None)
    result.update(inputFormat=fmt, sourceUrl=given.get("sourceUrl") or row.get("sourceUrl"),
                  toolchain=given.get("toolchain"), declaration=given.get("declaration") or target_declaration,
                  assumptions=as_list(given.get("assumptions")))
    if target_file.get("url"):
        result["sourceUrl"] = target_file["url"]
    stage = given.get("stage")
    readiness = given.get("readiness") or conversion.get("readiness")
    if stage in STAGES:
        result["stage"] = stage
    elif available_lean:
        result["stage"] = "lean-statement"
    elif stage == "statement-available" and str(fmt).lower().startswith("lean"):
        result["stage"] = "lean-statement"
    elif stage == "not-stated" or readiness == "statement-required":
        result["stage"] = "statement-needed"
    elif readiness == "precise-specification" or fmt in {"tptp", "turing-machine", "ARI-TRS", "TPTP", "SMT-LIB"}:
        result["stage"] = "formal-specification"
    elif row.get("statementFormat") == "lean":
        result["stage"] = "lean-statement"
    elif row.get("statement") or readiness in {"precise-prose", "precise-informal"}:
        result["stage"] = "informal-statement"
    if row.get("sourceKey") == "lean-open-problems" or row.get("recordType") == "dataset-membership":
        result["stage"] = "not-applicable"
    if stage == "statement-incomplete" or meta.get("statementUsableAsResearchTarget") is False:
        result["stage"] = "lean-statement" if str(fmt).lower().startswith("lean") else "statement-needed"
        result["semanticAlignment"] = "source-flagged"
        result["acceptanceCriteria"].insert(0, "Repair the source-identified incomplete target and review its hypotheses before using it as the named research problem.")
    if result["stage"] == "formal-specification":
        result["translationEffort"] = "encoding-and-semantics-required"
        result["acceptanceCriteria"].insert(0, "Translate all symbols, formula roles, machine conventions or constraints and prove the encoding preserves their meaning.")
    elif result["stage"] == "lean-statement":
        result["translationEffort"] = "source-review-and-build-required"
    elif result["stage"] == "informal-statement":
        result["translationEffort"] = "definitions-and-formalization-required"
    # No source marker or imported compilation claim is a build performed here.
    return result


def project_imported(row, manifest, origin):
    rights = row.get("rights", {})
    license_name, reuse = reuse_policy(rights)
    original_text = str(row.get("statement") or "")
    text = original_text if reuse != "metadata-only" else ""
    meta = row.get("sourceMetadata", {})
    kind = row.get("recordType", "research-question")
    kind = "benchmark-task" if kind == "benchmark" else kind
    if row.get("sourceKey") == "lean-open-problems":
        kind = "dataset-membership"
    status = row.get("researchStatus", "unknown")
    note = "Status is attributed to the source catalogue; this projection does not independently establish the research claim."
    if kind in {"benchmark-task", "dataset-membership"} and status in {"open", "ongoing", "candidate", "archived"}:
        status = "not-applicable"
        note = "The source label describes a benchmark or dataset task. It is not evidence that a mathematical research question is open."
    if status not in RESEARCH_STATUSES:
        status = "unknown"
    evidence = [row.get("sourceUrl")]
    primary = meta.get("primaryStatusEvidence", {})
    if isinstance(primary, dict):
        evidence.extend(urls(primary.get("url")))
    correction = meta.get("statusCorrection", {})
    if isinstance(correction, dict):
        evidence.extend(urls(correction.get("sources") or correction.get("evidenceUrls") or correction.get("evidenceUrl")))
        if correction:
            note = "An attributed status correction supersedes the original source label; see the corrective evidence and the retained sourceMetadata.statusCorrection. No proof was independently checked."
    observed = meta.get("retrievedAt") or meta.get("checkedAt") or manifest.get("retrievedAt") or manifest.get("checkedAt")
    extensions = {
        "inputFiles": [origin], "importedRecordType": row.get("recordType"),
        "importedResearchStatus": row.get("researchStatus"),
        "authors": row.get("authors", []), "references": row.get("references", []),
        "tags": row.get("tags", []), "rights": rights,
        "sourceMetadata": compact_metadata(meta, text),
        "sourceVerification": row.get("verification", {}),
    }
    if original_text and not text:
        extensions["omittedStatement"] = {"reason": "No source-text reuse grant established.", "sha256": sha256(original_text), "characters": len(original_text)}
    known_keys = {"id", "sourceKey", "sourceId", "source", "sourceUrl", "sourceRepository", "sourceRevision", "title", "statement", "statementFormat", "recordType", "researchStatus", "sourceStatus", "disciplines", "fields", "tags", "authors", "references", "rights", "verification", "sourceMetadata"}
    remaining = {k: v for k, v in row.items() if k not in known_keys}
    if remaining:
        extensions["unmappedSourceFields"] = remaining
    return {
        "schemaVersion": VERSION, "id": row["id"], "title": row.get("title") or row["id"],
        "classification": {"disciplines": unique(row.get("disciplines", [])) or ["interdisciplinary"], "subjects": unique(row.get("fields", [])), "kind": kind},
        "statement": {"text": text, "format": row.get("statementFormat") or "text", "sourceUrl": row.get("sourceUrl") or None},
        "source": {
            "key": row["sourceKey"], "id": str(row.get("sourceId") or row["id"]),
            "name": row.get("source") or row["sourceKey"], "url": row.get("sourceUrl") or None,
            "repository": row.get("sourceRepository") or manifest.get("sourceRepository") or None,
            "revision": row.get("sourceRevision") or manifest.get("sourceRevision") or manifest.get("revision") or None,
            "observedAt": observed, "originalStatus": row.get("sourceStatus"),
            "license": license_name, "reuse": reuse,
            "attribution": rights.get("attribution") or "; ".join(row.get("authors", [])) or row.get("source", "Original source contributors"),
        },
        "research": {"status": status, "basis": "curated-source-correction" if correction else "source-reported", "checkedAt": meta.get("primaryStatusCheckedAt") or observed, "evidenceUrls": urls(evidence), "note": note},
        "formalization": imported_formalization(row),
        "verification": {"state": "unverified", "method": "static-catalogue-projection", "note": row.get("verification", {}).get("note") or "No proof, mathematical status or benchmark result was independently verified."},
        "prizeIds": unique(as_list(meta.get("prizeIds"))), "relations": [],
        "legacy": {"kind": "external", "checkerEligible": False}, "extensions": extensions,
    }


def project_native(row, meta, origin, statements=None):
    p = dict(row)
    authored_statement = (statements or {}).get(p["id"], {})
    if authored_statement:
        # Availability of a declaration changes formalization, never research truth.
        p.update({k: v for k, v in authored_statement.items() if k in {"lean", "decl", "module", "file"}})
    primary = origin == "data/catalog.json"
    source_key = "native-formal-conjectures" if primary else NATIVE_SOURCE_KEYS.get(p.get("source"), "native-other")
    source_name = "Formal Conjectures" if primary else p.get("source", "Native catalogue")
    rights = native_rights(p, meta, origin)
    license_name, reuse = reuse_policy(rights)
    original_text = str(p.get("statement") or "")
    text = original_text if reuse != "metadata-only" else ""
    original_kind = p.get("kind", "unformalized")
    category = p.get("category", "")
    if original_kind == "known" or category == "textbook":
        status, kind = "solved", "formalization-task"
    elif original_kind == "warmup":
        status, kind = "not-applicable", "exercise"
    else:
        status, kind = "open", "research-question"
    if origin == "data/extra3.json.gz":
        status = "unknown"
    formal = empty_formalization()
    reference = p.get("ref") or None
    upstream = meta.get("upstream") if primary else None
    revision = meta.get("upstreamCommit") if primary else meta.get("oeisCommit") if source_key == "native-oeis" else None
    source_url = reference
    if primary and upstream and revision and p.get("file"):
        source_url = f"{upstream}/blob/{revision}/{p['file']}"
        if p.get("line"):
            source_url += f"#L{p['line']}"
    lean = p.get("lean") or ""
    if lean:
        formal.update(stage="lean-statement", inputFormat="lean4", sourceUrl=source_url,
                      declaration=p.get("decl") or None, translationEffort="source-review-and-build-required")
    elif original_text:
        formal.update(stage="informal-statement", inputFormat="text", sourceUrl=reference,
                      translationEffort="definitions-and-formalization-required")
    else:
        formal.update(sourceUrl=reference)
    ext = {"inputFiles": [origin], "authors": p.get("authors", []), "references": urls(reference),
           "tags": p.get("tags", []), "nativeCatalogueSource": p.get("source"),
           "rights": rights, "sourceMetadata": {"nativeInput": origin}}
    excluded = {"id", "title", "source", "statement", "lean", "kind", "fields", "tags", "authors", "ref", "license"}
    ext["native"] = {k: v for k, v in p.items() if k not in excluded}
    if lean and reuse != "metadata-only":
        ext["leanStatement"] = lean
    if authored_statement:
        ext["formalizedHereMetadata"] = {k: v for k, v in authored_statement.items() if k != "lean"}
    if original_text and not text:
        ext["omittedStatement"] = {"reason": "Source statement licence not established; existing raw input retained separately.", "sha256": sha256(original_text), "characters": len(original_text)}
    original_status = {"kind": original_kind, "category": category, "erdosState": p.get("erdosState")}
    if origin == "data/extra3.json.gz":
        original_status["statusChecked"] = bool(meta.get("statusChecked"))
    return {
        "schemaVersion": VERSION, "id": p["id"], "title": p.get("title") or p["id"],
        "classification": {"disciplines": native_disciplines(p.get("fields", [])), "subjects": unique(p.get("fields", [])), "kind": kind},
        "statement": {"text": text, "format": "markdown", "sourceUrl": source_url},
        "source": {"key": source_key, "id": p["id"], "name": source_name, "url": source_url,
                   "repository": upstream, "revision": revision, "observedAt": None,
                   "originalStatus": original_status, "license": license_name, "reuse": reuse,
                   "attribution": rights.get("attribution", source_name)},
        "research": {"status": status, "basis": "native-catalogue-classification" if status != "unknown" else "not-assessed",
                     "checkedAt": None, "evidenceUrls": urls([source_url, reference]),
                     "note": "Native catalogue classification is preserved as a source assertion; its present research status has not been independently verified." if origin != "data/extra3.json.gz" else "The MathOverflow dump explicitly says statusChecked=false. An unanswered question is not evidence of an open research problem."},
        "formalization": formal,
        "verification": {"state": "unverified", "method": "static-catalogue-projection", "note": "No Lean compilation, proof checking or semantic equivalence audit was performed. Proof-file presence is not used as evidence."},
        "prizeIds": [], "relations": [],
        "legacy": {"kind": original_kind, "checkerEligible": bool(lean and p.get("decl") and (original_kind in {"open", "known", "warmup"} or authored_statement))},
        "extensions": ext,
    }


def apply_status_evidence(record, entry, basis, evidence_file):
    status = {"claimed": "claimed-solved"}.get(entry.get("status"), entry.get("status"))
    status = status if status in RESEARCH_STATUSES else "settled"
    old = record["research"].copy()
    record["extensions"].setdefault("statusHistory", []).append({"previous": old, "evidenceFile": evidence_file, "entry": entry})
    evidence = urls(entry.get("sources") or entry.get("source") or entry.get("evidence"))
    record["research"] = {
        "status": status, "basis": basis, "checkedAt": entry.get("date") or entry.get("checkedAt"),
        "evidenceUrls": evidence or old["evidenceUrls"],
        "note": entry.get("summary") or entry.get("reason") or "The catalogue review reports this record as already settled; the cited evidence was not independently proof-checked here.",
    }
    if status in {"solved", "proved", "disproved", "refuted", "settled"} and record["classification"]["kind"] == "research-question":
        record["classification"]["kind"] = "formalization-task"
    # Source.originalStatus is intentionally untouched.


def load_records(root=ROOT):
    root = Path(root)
    records = RecordStore()
    by_id = records
    input_counts = Counter()
    overlap = []
    manifests = {}
    statements = read_json(root / "data/statements.json", {})

    def add(record, origin, allow_existing=False):
        input_counts[origin] += 1
        if record["id"] in by_id:
            if not allow_existing:
                raise ValueError(f"Duplicate input ID {record['id']} in {origin}")
            first = by_id[record["id"]]
            first["extensions"]["inputFiles"] = unique(first["extensions"]["inputFiles"] + [origin])
            first["extensions"].setdefault("repeatedInputOccurrences", []).append({"inputFile": origin, "policy": "Existing native ID takes precedence over the MathOverflow long-tail copy."})
            by_id.save(first)
            overlap.append({"id": record["id"], "inputFile": origin})
            return
        records.save(record)

    for origin in ["data/catalog.json", "data/extra.json"]:
        data = read_json(root / origin, {})
        for row in data.get("problems", []):
            add(project_native(row, data.get("meta", {}), origin, statements), origin)
    origin = "data/extra2.json"
    data = read_json(root / origin, {})
    for row in data.get("rows", []):
        if len(row) != 12:
            raise ValueError(f"Expected 12 native columns in {origin}; got {len(row)}")
        ident, title, si, fields, text, ref, authors, fame, difficulty, tags, area, posts = row
        source = data["sources"][si]
        p = {"id": ident, "title": title, "source": source, "kind": "unformalized", "category": "unformalized", "fields": fields, "statement": text, "ref": ref, "authors": authors, "fame": fame, "difficulty": difficulty, "tags": tags, "area": area, "forumPosts": posts, "license": data.get("licenses", {}).get(source)}
        add(project_native(p, data.get("meta", {}), origin, statements), origin)
    origin = "data/extra3.json.gz"
    data = read_json(root / origin, {})
    for row in data.get("rows", []):
        if len(row) != 10:
            raise ValueError(f"Expected 10 MathOverflow columns; got {len(row)}")
        qid, title, fields, tags, score, views, answers, created, author, text = row
        p = {"id": f"mo-{qid}", "title": title, "source": "MathOverflow (not formalized)", "kind": "unformalized", "category": "unformalized", "fields": fields, "tags": tags, "score": score, "views": views, "forumPosts": answers, "asked": created, "authors": [author] if author else [], "statement": text, "ref": f"https://mathoverflow.net/questions/{qid}", "license": data.get("meta", {}).get("license")}
        add(project_native(p, data.get("meta", {}), origin, statements), origin, allow_existing=True)
    del data
    import_directory = root / "data/imported"
    referenced_archives = set()
    for manifest_path in sorted(import_directory.glob("*.manifest.json")):
        key = manifest_path.name.removesuffix(".manifest.json")
        manifest = read_json(manifest_path)
        manifests[key] = manifest
        expected_source = manifest.get("sourceKey") or key
        expected_prefix = manifest.get("idPrefix") or f"ext-{expected_source}-"
        allowed_revisions = set(manifest.get("recordRevisions") or [])
        pin = manifest.get("sourceRevision") or manifest.get("revision")
        if pin:
            allowed_revisions.add(pin)
        payload_hash = hashlib.sha256()
        row_count = 0
        archive_specs = manifest.get("archives") or [{"file": manifest.get("dataFile") or f"{key}.jsonl.gz", "count": manifest.get("importedCount"), "compressedSha256": manifest.get("compressedSha256")}]
        for archive in archive_specs:
            path = import_directory / archive["file"]
            if not path.resolve().is_relative_to(import_directory.resolve()):
                raise ValueError(f"Archive must stay within data/imported: {archive['file']}")
            if path in referenced_archives:
                raise ValueError(f"Archive referenced more than once: {archive['file']}")
            referenced_archives.add(path)
            origin = path.relative_to(root).as_posix()
            part_hash = hashlib.sha256()
            part_count = 0
            with gzip.open(path, "rb") as stream:
                for line in stream:
                    payload_hash.update(line)
                    part_hash.update(line)
                    if line.strip():
                        row = json.loads(line)
                        if row.get("sourceKey") != expected_source:
                            raise ValueError(f"Source key mismatch in {origin}: {row.get('sourceKey')}")
                        if not row.get("id", "").startswith(expected_prefix):
                            raise ValueError(f"ID namespace mismatch in {origin}: {row.get('id')}")
                        if allowed_revisions and row.get("sourceRevision") not in allowed_revisions:
                            raise ValueError(f"Revision mismatch in {origin}: {row.get('sourceRevision')}")
                        add(project_imported(row, manifest, origin), origin)
                        row_count += 1
                        part_count += 1
            if archive.get("count") is not None and archive["count"] != part_count:
                raise ValueError(f"Count mismatch in {origin}: declared {archive['count']}, actual {part_count}")
            if archive.get("payloadSha256") and part_hash.hexdigest() != archive["payloadSha256"]:
                raise ValueError(f"Payload SHA256 mismatch in {origin}")
            if archive.get("compressedSha256"):
                compressed_hash = hashlib.sha256()
                with path.open("rb") as stream:
                    for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                        compressed_hash.update(chunk)
                if compressed_hash.hexdigest() != archive["compressedSha256"]:
                    raise ValueError(f"Compressed SHA256 mismatch in {origin}")
        if manifest.get("importedCount") != row_count:
            raise ValueError(f"Count mismatch for {key}: manifest {manifest.get('importedCount')}, actual {row_count}")
        if manifest.get("payloadSha256") and payload_hash.hexdigest() != manifest["payloadSha256"]:
            raise ValueError(f"Payload SHA256 mismatch for {key}")
    unreferenced = set(import_directory.rglob("*.jsonl.gz")) - referenced_archives
    if unreferenced:
        raise ValueError("Missing import manifest references for " + ", ".join(str(p.relative_to(root)) for p in sorted(unreferenced)))
    # Apply source-local Erdős status only to the same main problem/part, never to
    # a variant whose truth does not follow from the original question's status.
    for record in records:
        state = record["extensions"].get("native", {}).get("erdosState") or ""
        if record["research"]["status"] == "open" and re.match(r"^(proved|disproved|solved)\b", state, re.I) and not re.search(r"\.variants?\.", record["id"]):
            status = re.match(r"^\w+", state)[0].lower()
            apply_status_evidence(record, {"status": status, "summary": "The native Erdős source status reports this main problem/part as settled.", "sources": record["research"]["evidenceUrls"]}, "native-source-status", "data/catalog.json")
            by_id.save(record)
    review = read_json(root / "content/open_review.json", {})
    for ident, entry in review.get("known", {}).items():
        if ident in by_id:
            record = by_id[ident]
            apply_status_evidence(record, entry, "catalogue-known-result-review", "content/open_review.json#known")
            by_id.save(record)
    for section in ["confirmed", "flagged"]:
        for ident, entry in review.get(section, {}).items():
            if ident in by_id:
                record = by_id[ident]
                record["extensions"].setdefault("semanticReview", {})[section] = entry
                record["formalization"]["semanticAlignment"] = "source-confirmed" if section == "confirmed" else "source-flagged"
                by_id.save(record)
                # Confirmation of statement alignment is not a compilation claim.
    settled_paths = [root / "data/settled_elsewhere.json"] + sorted((root / "data/settled_elsewhere").glob("*.json"))
    for path in settled_paths:
        for ident, entry in read_json(path, {}).get("entries", {}).items():
            if ident in by_id:
                record = by_id[ident]
                apply_status_evidence(record, entry, "catalogue-settled-review", path.relative_to(root).as_posix())
                by_id.save(record)
    for relative in ["data/status_overrides.json", "catalogue/status-overrides.json"]:
        for entry in read_json(root / relative, {}).get("entries", []):
            if entry.get("id") in by_id:
                record = by_id[entry["id"]]
                apply_status_evidence(record, entry, "catalogue-status-override", relative)
                by_id.save(record)
    prizes = read_json(root / "catalogue/prizes.json", {"schemaVersion": VERSION, "checkedAt": None, "offers": []})
    for offer in prizes.get("offers", []):
        for ident in offer.get("problemIds", []):
            if ident in by_id:
                record = by_id[ident]
                record["prizeIds"] = unique(record["prizeIds"] + [offer["id"]])
                by_id.save(record)
    candidates = add_relations(records, by_id)
    context = {"inputOccurrences": sum(input_counts.values()), "inputCounts": dict(sorted(input_counts.items())), "repeatedNativeIds": overlap, "manifests": manifests, "prizes": prizes, "duplicateCandidates": candidates}
    records.sort()
    return records, context


def normalized_title(title):
    value = unicodedata.normalize("NFKD", title).casefold()
    value = "".join(c for c in value if not unicodedata.combining(c))
    return " ".join(re.sub(r"[^\w]+", " ", value).split())


def add_relations(records, by_id):
    groups = defaultdict(list)
    erdos_native = defaultdict(list)
    for record in records:
        number = record["extensions"].get("native", {}).get("erdos")
        if number is not None:
            erdos_native[str(number)].append(record["id"])
    for record in records:
        meta = record["extensions"].get("sourceMetadata", {})
        for external in meta.get("external_ids", []):
            if isinstance(external, dict) and external.get("scheme") == "erdosproblems":
                number = str(external.get("identifier", ""))
                for target in erdos_native.get(number, []):
                    if target != record["id"]:
                        record["relations"].append({"type": "same-source-problem", "targetId": target, "basis": f"Both refer to Erdős problem {number}; parts, variants and conclusions can differ. This is not a proof-equivalence or prize-entitlement assertion."})
        for target in unique(as_list(meta.get("possibleDuplicateIds"))):
            if target in by_id and target != record["id"]:
                record["relations"].append({"type": "possible-duplicate", "targetId": target, "basis": "Source importer identified a candidate; exact mathematical scope is unreviewed."})
        related = as_list(meta.get("relatedProblemIds")) + as_list(meta.get("relatedNativeProblemId"))
        for target in unique(related):
            if target in by_id and target != record["id"]:
                record["relations"].append({"type": "related-record", "targetId": target, "basis": meta.get("relationshipNote") or meta.get("relationNote") or "Source supplies a relation; no statement equivalence is asserted."})
        key = normalized_title(record["title"])
        if len(key) >= 3 and key not in {"open problem", "open problems", "conjecture", "problem", "theorem", "lemma", "proposition", "untitled", "unnamed"}:
            groups[key].append((record["id"], record["source"]["key"]))
        if record["relations"] and hasattr(by_id, "save"):
            by_id.save(record)
    candidates = []
    for title, rows in sorted(groups.items()):
        if len(rows) < 2 or len({source for _, source in rows}) < 2:
            continue
        ids = sorted(ident for ident, _ in rows)
        candidates.append({"id": "title-" + sha256(title)[:16], "normalizedTitle": title, "problemIds": ids, "basis": "Normalized title equality only; no identity, equivalence or shared prize entitlement is asserted."})
        # A star avoids quadratic growth for common titles. The complete group
        # remains in duplicate-candidates.json.
        for ident in ids[1:]:
            record = by_id[ident]
            record["relations"].append({"type": "possible-duplicate", "targetId": ids[0], "basis": "Same normalized title; hypotheses, conclusions and scope need review."})
            if hasattr(by_id, "save"):
                by_id.save(record)
    for record in records:
        if not record["relations"]:
            continue
        seen = set()
        record["relations"] = [r for r in record["relations"] if not ((r["type"], r["targetId"]) in seen or seen.add((r["type"], r["targetId"])))]
        record["relations"].sort(key=lambda r: (r["type"], r["targetId"]))
        if hasattr(by_id, "save"):
            by_id.save(record)
    return candidates


def parse_datetime(value):
    if isinstance(value, datetime):
        return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value
    result = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    return result.replace(tzinfo=timezone.utc) if result.tzinfo is None else result


def offer_is_available(offer, as_of=None, global_only=False):
    """Current advertised availability, never a guarantee of eligibility/payment."""
    when = parse_datetime(as_of) if as_of else datetime.now(timezone.utc)
    if offer.get("availability") != "open":
        return False
    if global_only and offer.get("eligibility", {}).get("scope") != "global":
        return False
    deadline = offer.get("deadline")
    if deadline:
        try:
            # Legacy date-only input means the inclusive stated calendar day.
            # The canonical prize schema requires a precise datetime when known.
            cutoff = parse_datetime(deadline)
            if re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(deadline)):
                cutoff = datetime.combine(cutoff.date(), time.max, timezone.utc)
            if when > cutoff:
                return False
        except ValueError:
            return False
    return True


def unique_offers_for_records(records, offers):
    """One offer remains one offer even when linked to many source records."""
    ids = {pid for record in records for pid in record["prizeIds"]}
    by_id = {offer["id"]: offer for offer in offers}
    return [by_id[ident] for ident in sorted(ids) if ident in by_id]


def filter_records(records, prizes, *, disciplines=(), sources=(), statuses=(), stages=(), has_prize=False, global_prize=False, active_prize=False, as_of=None):
    offers = {offer["id"]: offer for offer in prizes.get("offers", [])}
    for record in records:
        if disciplines and not set(disciplines).intersection(record["classification"]["disciplines"]):
            continue
        if sources and record["source"]["key"] not in sources:
            continue
        if statuses and record["research"]["status"] not in statuses:
            continue
        if stages and record["formalization"]["stage"] not in stages:
            continue
        linked = [offers[pid] for pid in record["prizeIds"] if pid in offers]
        if has_prize and not linked:
            continue
        if (global_prize or active_prize) and not any(offer_is_available(offer, as_of, global_prize) for offer in linked):
            continue
        yield record


def validate_records(records, prizes, root=ROOT, use_schema=True):
    errors = []
    ids = [record.get("id") for record in records]
    duplicate_ids = [ident for ident, count in Counter(ids).items() if count > 1]
    errors.extend(f"Duplicate problem ID: {ident}" for ident in duplicate_ids)
    problem_ids = set(ids)
    offers = prizes.get("offers", [])
    prize_ids = [offer.get("id") for offer in offers]
    errors.extend(f"Duplicate prize ID: {ident}" for ident, count in Counter(prize_ids).items() if count > 1)
    prize_set = set(prize_ids)
    forward = {offer["id"]: set(offer.get("problemIds", [])) for offer in offers}
    for offer in offers:
        errors.extend(f"Prize {offer['id']} references missing problem {ident}" for ident in offer.get("problemIds", []) if ident not in problem_ids)
    for record in records:
        ident = record["id"]
        if record["source"]["reuse"] == "metadata-only" and record["statement"]["text"]:
            errors.append(f"{ident}: metadata-only source contains statement text")
        if record["source"]["reuse"] == "full-text" and not known_text_license(record["source"]["license"]):
            errors.append(f"{ident}: full-text reuse has no recognized grant")
        if record["formalization"]["compiled"] or record["formalization"]["proofDispatchReady"]:
            errors.append(f"{ident}: static projection must not claim compilation or proof-dispatch readiness")
        if record["classification"]["kind"] in {"benchmark-task", "dataset-membership"} and record["research"]["status"] == "open":
            errors.append(f"{ident}: benchmark availability must not become an open-research assertion")
        if not set(record["classification"]["disciplines"]) <= DISCIPLINES:
            errors.append(f"{ident}: unknown discipline")
        if record["classification"]["kind"] not in KINDS or record["research"]["status"] not in RESEARCH_STATUSES or record["formalization"]["stage"] not in STAGES:
            errors.append(f"{ident}: unknown kind, research status or formalization stage")
        for pid in record["prizeIds"]:
            if pid not in prize_set:
                errors.append(f"{ident}: unknown prize {pid}")
            elif ident not in forward[pid]:
                errors.append(f"{ident}: prize {pid} does not declare this problem reference")
        for relation in record["relations"]:
            if relation["targetId"] not in problem_ids:
                errors.append(f"{ident}: missing relation target {relation['targetId']}")
    if use_schema:
        try:
            import jsonschema
            from referencing import Registry, Resource
        except ImportError as exc:
            raise RuntimeError("JSON Schema validation needs: python -m pip install -r catalogue/requirements.txt") from exc
        directory = Path(root) / "catalogue/schemas"
        schemas = {name: read_json(directory / f"{name}.schema.json") for name in ["problem", "source", "prize"]}
        if any(schema is None for schema in schemas.values()):
            raise RuntimeError(f"Missing Academic Catalogue schema in {directory}")
        registry = Registry().with_resources((schema["$id"], Resource.from_contents(schema)) for schema in schemas.values())
        validator = jsonschema.Draft202012Validator(schemas["problem"], registry=registry)
        for record in records:
            for error in validator.iter_errors(record):
                errors.append(f"{record['id']}: {'.'.join(map(str, error.absolute_path))}: {error.message}")
        prize_validator = jsonschema.Draft202012Validator(schemas["prize"], registry=registry, format_checker=jsonschema.FormatChecker())
        for error in prize_validator.iter_errors(prizes):
            errors.append(f"prizes: {'.'.join(map(str, error.absolute_path))}: {error.message}")
    return errors


def source_index(records, context):
    grouped = {}
    for record in records:
        source = record["source"]
        key = source["key"]
        if key not in grouped:
            grouped[key] = {"key": key, "name": source["name"], "recordCount": 0,
                            "repositories": set(), "revisions": set(), "observedAt": set(), "licenses": set(),
                            "reuseModes": Counter(), "disciplines": Counter(), "kinds": Counter(),
                            "researchStatuses": Counter(), "formalizationStages": Counter(), "inputFiles": set()}
        entry = grouped[key]
        entry["recordCount"] += 1
        for field, target in [("repository", "repositories"), ("revision", "revisions"), ("observedAt", "observedAt"), ("license", "licenses")]:
            if source[field]:
                entry[target].add(source[field])
        entry["reuseModes"].update([source["reuse"]])
        entry["disciplines"].update(record["classification"]["disciplines"])
        entry["kinds"].update([record["classification"]["kind"]])
        entry["researchStatuses"].update([record["research"]["status"]])
        entry["formalizationStages"].update([record["formalization"]["stage"]])
        entry["inputFiles"].update(record["extensions"].get("inputFiles", []))
    entries = []
    for key, entry in sorted(grouped.items()):
        manifest = context["manifests"].get(key, {})
        for field, value in list(entry.items()):
            if isinstance(value, set):
                entry[field] = sorted(value)
            elif isinstance(value, Counter):
                entry[field] = dict(sorted(value.items()))
        entry["limitations"] = manifest.get("limitations", ["Source classifications and current research status have not been independently verified."])
        entries.append(entry)
    return {"schemaVersion": VERSION, "sources": entries}


def write_jsonl(records, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256()
    with path.open("wb") as raw:
        stream = gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) if path.suffix == ".gz" else raw
        try:
            for record in records:
                line = (dump_json(record) + "\n").encode("utf-8")
                digest.update(line)
                stream.write(line)
        finally:
            if stream is not raw:
                stream.close()
    return digest.hexdigest()


def write_bounded_catalogue(records, output, max_bytes=7 * 1024 * 1024):
    """Deterministic bounded archives without creating a large monolithic file."""
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    # Remove only this builder's prior generated archives, never source data.
    for old in [output / "catalogue.jsonl.gz", *output.glob("catalogue-[0-9][0-9][0-9][0-9][0-9].jsonl.gz")]:
        if old.exists():
            old.unlink()
    parts, buffered, raw_bytes = [], [], 0
    digest = hashlib.sha256()
    total = 0

    def emit(lines):
        payload = b"".join(lines)
        compressed = gzip.compress(payload, mtime=0)
        if len(compressed) > max_bytes:
            if len(lines) == 1:
                raise ValueError("A single canonical record exceeds the archive byte limit")
            middle = len(lines) // 2
            emit(lines[:middle])
            emit(lines[middle:])
            return
        filename = f"catalogue-{len(parts) + 1:05d}.jsonl.gz"
        (output / filename).write_bytes(compressed)
        parts.append({"file": filename, "count": len(lines), "bytes": len(compressed), "payloadSha256": hashlib.sha256(payload).hexdigest(), "compressedSha256": hashlib.sha256(compressed).hexdigest()})

    for record in records:
        line = (dump_json(record) + "\n").encode("utf-8")
        digest.update(line)
        total += 1
        buffered.append(line)
        raw_bytes += len(line)
        if raw_bytes >= 32 * 1024 * 1024:
            emit(buffered)
            buffered, raw_bytes = [], 0
    if buffered or not parts:
        emit(buffered)
    if len(parts) == 1:
        (output / parts[0]["file"]).rename(output / "catalogue.jsonl.gz")
        parts[0]["file"] = "catalogue.jsonl.gz"
    index = {"schemaVersion": VERSION, "sourceRecords": total, "countUnit": "source records, not deduplicated unique academic problems", "payloadSha256": digest.hexdigest(), "maxArchiveBytes": max_bytes, "deterministicGzipMtime": 0, "archives": parts}
    (output / "catalogue.index.json").write_text(json.dumps(index, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return index


def build(records, context, output, as_of=None):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    archive_index = write_bounded_catalogue(records, output)
    prizes = context["prizes"]
    offers = prizes.get("offers", [])
    when = as_of or prizes.get("checkedAt")
    summary = {
        "schemaVersion": VERSION, "sourceRecords": len(records),
        "countUnit": "source records; not deduplicated unique academic problems",
        "inputOccurrences": context["inputOccurrences"],
        "repeatedNativeInputOccurrences": len(context["repeatedNativeIds"]),
        "sourceCount": len({r["source"]["key"] for r in records}),
        "byDiscipline": dict(sorted(Counter(d for r in records for d in r["classification"]["disciplines"]).items())),
        "byKind": dict(sorted(Counter(r["classification"]["kind"] for r in records).items())),
        "byResearchStatus": dict(sorted(Counter(r["research"]["status"] for r in records).items())),
        "byFormalizationStage": dict(sorted(Counter(r["formalization"]["stage"] for r in records).items())),
        "byReuse": dict(sorted(Counter(r["source"]["reuse"] for r in records).items())),
        "prizes": {"uniqueOffers": len({p["id"] for p in offers}), "linkedRecords": sum(bool(r["prizeIds"]) for r in records),
                   "availability": dict(sorted(Counter(p["availability"] for p in offers).items())),
                   "globalOpenOffers": sum(offer_is_available(p, when, True) for p in offers), "asOf": when,
                   "advertisedAmountTotal": None,
                   "amountNote": "Amounts are not summed: currencies, shared pools, conditional awards, allocations of another offer and variable rewards are not additive. One offer is not duplicated for each linked record."},
        "possibleDuplicateTitleGroups": len(context["duplicateCandidates"]),
        "payloadSha256": archive_index["payloadSha256"], "deterministicGzipMtime": 0,
        "archiveIndex": "catalogue.index.json", "archives": archive_index["archives"],
        "inputCounts": context["inputCounts"],
        "limitations": ["No Lean build or independent scientific verification was performed.", "Source assertions and catalogue review overlays are attributed separately.", "Title matches are review candidates only; source IDs remain distinct.", "Broad discipline assignments for native rows are conservative routing aids, not expert reviews."],
    }
    for name, value in [("summary.json", summary), ("sources.json", source_index(records, context)),
                        ("duplicate-candidates.json", {"schemaVersion": VERSION, "groups": context["duplicateCandidates"]}),
                        ("input-overlap.json", {"schemaVersion": VERSION, "repeatedNativeIds": context["repeatedNativeIds"]})]:
        (output / name).write_text(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    return summary


def export_csv(records, output):
    columns = ["id", "title", "disciplines", "subjects", "kind", "research_status", "research_basis", "formalization_stage", "input_format", "compiled", "proof_dispatch_ready", "source_key", "source_id", "source_url", "source_revision", "source_license", "source_reuse", "source_original_status", "prize_ids", "statement_format", "statement"]
    with Path(output).open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        for r in records:
            writer.writerow({"id": r["id"], "title": r["title"], "disciplines": ";".join(r["classification"]["disciplines"]), "subjects": ";".join(r["classification"]["subjects"]), "kind": r["classification"]["kind"], "research_status": r["research"]["status"], "research_basis": r["research"]["basis"], "formalization_stage": r["formalization"]["stage"], "input_format": r["formalization"]["inputFormat"], "compiled": r["formalization"]["compiled"], "proof_dispatch_ready": r["formalization"]["proofDispatchReady"], "source_key": r["source"]["key"], "source_id": r["source"]["id"], "source_url": r["source"]["url"], "source_revision": r["source"]["revision"], "source_license": r["source"]["license"], "source_reuse": r["source"]["reuse"], "source_original_status": dump_json(r["source"]["originalStatus"]), "prize_ids": ";".join(r["prizeIds"]), "statement_format": r["statement"]["format"], "statement": r["statement"]["text"]})


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="Repository root (default: this checkout)")
    sub = parser.add_subparsers(dest="command", required=True)
    check = sub.add_parser("validate", help="Validate canonical schema and semantic/reference invariants")
    check.add_argument("--without-jsonschema", action="store_true", help="Explicitly run semantic checks only (does not claim JSON Schema validation)")
    make = sub.add_parser("build", help="Create a deterministic complete projection and reports")
    make.add_argument("--output-dir", type=Path)
    make.add_argument("--as-of", help="Prize availability date/time; defaults to prize snapshot checkedAt for reproducibility")
    query = sub.add_parser("query", help="Query source records without merging mathematical formulations")
    export = sub.add_parser("export", help="Export canonical records as JSONL or a flat CSV view")
    export.add_argument("--format", choices=["jsonl", "csv"], default="jsonl")
    export.add_argument("--output", type=Path, required=True)
    for command in [query, export]:
        command.add_argument("--discipline", action="append", default=[], choices=sorted(DISCIPLINES))
        command.add_argument("--source", action="append", default=[], help="Exact source key; may be repeated")
        command.add_argument("--research-status", action="append", default=[], choices=sorted(RESEARCH_STATUSES))
        command.add_argument("--formalization", action="append", default=[], choices=sorted(STAGES))
        command.add_argument("--has-prize", action="store_true", help="Linked to any recorded offer, including closed/historical awards")
        command.add_argument("--active-prize", action="store_true", help="Linked to an open offer with an unexpired stated deadline")
        command.add_argument("--global-prize", action="store_true", help="Open, unexpired offer with explicitly global eligibility")
        command.add_argument("--as-of", help="Eligibility evaluation date/time; defaults to current UTC")
    query.add_argument("--limit", type=int, default=20)
    query.add_argument("--json", action="store_true", help="Print the same canonical record schema as the complete export")
    args = parser.parse_args(argv)
    records, context = load_records(args.root)
    if args.command in {"validate", "build"}:
        errors = validate_records(records, context["prizes"], args.root, use_schema=args.command == "validate" and not args.without_jsonschema)
        if errors:
            for error in errors[:100]:
                print(error, file=sys.stderr)
            print(f"FAILED: {len(errors)} validation error(s).", file=sys.stderr)
            return 1
        if args.command == "validate":
            print(dump_json({"schemaVersion": VERSION, "valid": True, "validation": "semantic-only" if args.without_jsonschema else "JSON Schema and semantic invariants", "sourceRecords": len(records), "prizeOffers": len(context["prizes"].get("offers", []))}))
        else:
            summary = build(records, context, args.output_dir or args.root / "data/academic", args.as_of)
            print(json.dumps(summary, ensure_ascii=False, sort_keys=True, indent=2))
        return 0
    selected = filter_records(records, context["prizes"], disciplines=args.discipline, sources=args.source, statuses=args.research_status, stages=args.formalization, has_prize=args.has_prize, global_prize=args.global_prize, active_prize=args.active_prize, as_of=args.as_of)
    if args.command == "query":
        import itertools
        limited = list(itertools.islice(selected, max(0, args.limit)))
        if args.json:
            print(json.dumps(limited, ensure_ascii=False, indent=2))
        else:
            for r in limited:
                print(f"{r['id']}\t{r['research']['status']}\t{r['formalization']['stage']}\t{r['title']}")
        return 0
    args.output.parent.mkdir(parents=True, exist_ok=True)
    if args.format == "csv":
        export_csv(selected, args.output)
    else:
        write_jsonl(selected, args.output)
    print(str(args.output))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, RuntimeError, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        raise SystemExit(1)
