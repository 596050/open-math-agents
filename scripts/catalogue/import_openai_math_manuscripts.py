#!/usr/bin/env python3
"""Build the published-results catalogue from a pinned, locally retained source inventory.

No upstream code, proof build, model output or PDF is executed. Publications are source
claims; no entry is inserted into the local proof ledger or status overrides.
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
from snapshot_artifacts import check_artifacts
import re
import tempfile
from urllib.parse import quote, urlparse

ROOT = Path(__file__).resolve().parents[2]
STATUSES = {"published_claim", "withdrawn", "superseded", "uncatalogued_artifact"}
SOURCE_KEY = "openai-math-manuscripts"


def read_json(path: Path):
    if path.suffix == ".gz":
        return json.loads(gzip.decompress(path.read_bytes()))
    return json.loads(path.read_text())


def write_json(path: Path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n")


def install_taxonomy(root: Path) -> list[str]:
    """Add exactly one result kind to either/both existing catalogue contracts.

    Prepare every change before writing. Existing types, validation rules, prize
    definitions and checker routing remain unchanged; unknown code shapes fail.
    """
    plans = []
    for relative, keys, value in [
        ("data/catalogue-taxonomy.json", ("recordTypes",), {"research-result": "Published research result"}),
        ("data/schemas/problem.schema.json", ("properties", "recordType", "enum"), "research-result"),
        ("catalogue/taxonomy.json", ("kinds",), {"research-result": "A source-published research result; its claims and formalization evidence are distinct from verification here."}),
        ("catalogue/schemas/problem.schema.json", ("properties", "classification", "properties", "kind", "enum"), "research-result"),
    ]:
        path = root / relative
        if not path.exists():
            continue
        before = path.read_text()
        data = json.loads(before)
        target = data
        for key in keys:
            target = target[key]
        if isinstance(value, dict):
            for key, label in value.items():
                target.setdefault(key, label)
        elif value not in target:
            target.append(value)
        after = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
        if data != json.loads(before):
            plans.append((path, before, after))

    projector = root / "scripts/catalogue/academic_catalogue.py"
    if projector.exists():
        before = projector.read_text()
        parsed = ast.parse(before)
        assignment = next((n for n in parsed.body if isinstance(n, ast.Assign)
                           and any(isinstance(t, ast.Name) and t.id == "KINDS" for t in n.targets)), None)
        if not assignment or not isinstance(assignment.value, ast.Set):
            raise ValueError("Academic KINDS registry shape changed; review the additive result-type integration.")
        if "research-result" not in ast.literal_eval(assignment.value):
            lines = before.splitlines(keepends=True)
            insertion = sum(len(s) for s in lines[:assignment.value.end_lineno - 1]) + assignment.value.end_col_offset - 1
            if before[insertion] != "}":
                raise ValueError("Cannot locate the academic KINDS literal safely")
            after = before[:insertion] + '    "research-result",\n' + before[insertion:]
            ast.parse(after)
            plans.append((projector, before, after))
    if not any((root / name).exists() for name in ["data/catalogue-taxonomy.json", "catalogue/taxonomy.json"]):
        raise ValueError("Shared catalogue taxonomy is not installed yet; merge its integration before adding the result type.")
    for path, before, after in plans:
        with tempfile.NamedTemporaryFile("w", dir=path.parent, prefix=".result-type-", delete=False) as stream:
            stream.write(after)
            temporary = Path(stream.name)
        try:
            if path.read_text() != before:
                raise ValueError(f"Concurrent change detected in {path}; inspect before retrying")
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)
    return [str(path.relative_to(root)) for path, _, _ in plans]


def build(inventory: dict) -> tuple[dict, list[dict], dict]:
    source = inventory["source"]
    revision = source["commit"]
    if not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise ValueError("source must identify an immutable repository commit")
    repository = source["repository_url"].rstrip("/")
    if repository != "https://github.com/openai/math":
        raise ValueError("unexpected source repository")

    def url(path, *, directory=False):
        if not path:
            return None
        if str(path).startswith("https://"):
            allowed = [f"{repository}/blob/{revision}/", f"{repository}/tree/{revision}/",
                       f"https://raw.githubusercontent.com/openai/math/{revision}/"]
            if not any(str(path).startswith(prefix) for prefix in allowed):
                raise ValueError(f"evidence URL must use the pinned openai/math revision: {path}")
            return path
        path = str(path).lstrip("/")
        if ".." in path.split("/"):
            raise ValueError("evidence path traversal")
        return f"{repository}/{'tree' if directory else 'blob'}/{revision}/{quote(path, safe='/._-')}"

    def urls(paths):
        return sorted({url(p) for p in (paths or []) if p})

    def identifier(source_id):
        return f"ext-{SOURCE_KEY}-" + hashlib.sha256(source_id.encode()).hexdigest()[:24]

    families = []
    for family in inventory["families"]:
        if family.get("source_revision") != revision:
            raise ValueError("family source revision differs from the pinned repository")
        family_id = str(family["id"])
        families.append({
            "id": family_id,
            "title": family["title"],
            "discipline": family.get("discipline") or "Mathematics",
            "sourceUrl": url(family.get("source_catalogue_url") or "CONTENTS.md"),
            "summary": family.get("source_claim_summary") or "",
            "manuscriptIds": [identifier(p) for p in family["manuscript_ids"]],
            "leanEvidence": {
                "documentationUrl": url(family.get("lean_doc_path")),
                "scope": family.get("lean_scope_text") or "",
                "statementUrls": urls(family.get("comparator_statement_paths")),
                "configurationUrls": urls(family.get("comparator_config_paths")),
            },
        })
    families.sort(key=lambda f: f["id"])
    family_by_id = {f["id"]: f for f in families}
    if len(family_by_id) != len(families):
        raise ValueError("duplicate family ID")

    manuscripts = []
    imported = []
    for manuscript in inventory["manuscripts"]:
        if manuscript.get("source_revision") != revision:
            raise ValueError("manuscript source revision differs from the pinned repository")
        source_id = manuscript["id"]
        family_ids = sorted(set(manuscript["family_ids"]))
        if any(f not in family_by_id for f in family_ids):
            raise ValueError(f"unknown family in {source_id}")
        status = manuscript["source_status"]
        active = manuscript["active_catalogue_member"]
        if status not in STATUSES or not isinstance(active, bool):
            raise ValueError(f"invalid publication status in {source_id}")
        if active != (status == "published_claim"):
            raise ValueError(f"active/source-status mismatch in {source_id}")
        if manuscript["proof_verification"] != {"status": "not_run", "certificate": None}:
            raise ValueError("source import must not assert local verification")
        lean = manuscript.get("lean_evidence", {})
        documentation = urls(lean.get("coverage_doc_paths"))
        # Coverage notes are attached to families. Even a direct catalogue association
        # does not certify all claims in this individual manuscript.
        has_lean = bool(documentation or lean.get("source_catalogue_listed") or lean.get("comparator_statement_paths"))
        disciplines = sorted(set(manuscript.get("disciplines", [])) | {family_by_id[f]["discipline"] for f in family_ids}) or ["Mathematics"]
        row = {
            "id": identifier(source_id), "sourceId": source_id,
            "title": manuscript["title"], "familyIds": family_ids,
            "disciplines": disciplines, "active": active, "sourceStatus": status,
            "sourceUrl": url(source_id, directory=True),
            "readmeUrl": url(manuscript.get("readme_path")),
            "pdfUrls": urls(manuscript.get("pdf_paths")),
            "date": (manuscript.get("dates") or {}).get("directory_date"),
            "abstract": manuscript.get("source_abstract") or "",
            "hasAssociatedLean": has_lean,
            "statusEvidence": [{"url": url(e["path"]), "note": e.get("note", "")} for e in manuscript.get("source_status_evidence", [])],
            "publicationHistory": [{"type": e["type"], "targetId": identifier(e["target_manuscript_id"]),
                "targetUrl": url(e["target_manuscript_id"], directory=True)} for e in manuscript.get("relationships", []) if e.get("target_manuscript_id")],
            "leanEvidence": {
                "documentationUrls": documentation,
                "statementUrls": urls(lean.get("comparator_statement_paths")),
                "configurationUrls": urls(lean.get("comparator_config_paths")),
                "association": "family-level" if has_lean else "none",
                "directlyNamedInCoverage": bool(lean.get("directly_named_in_coverage_doc")),
                "sourceCatalogueListed": bool(lean.get("source_catalogue_listed")),
                "formalizationCatalogueUrl": url("lean/formalization.yaml") if lean.get("source_catalogue_listed") else None,
            },
            "verification": {"state": "not-run", "certificate": None, "checkedHere": False},
        }
        manuscripts.append(row)
        imported.append({
            "id": row["id"], "sourceId": source_id, "sourceKey": SOURCE_KEY,
            "source": "OpenAI mathematics research results", "sourceRepository": repository,
            "sourceRevision": revision, "sourceUrl": row["sourceUrl"],
            "title": row["title"], "recordType": "research-result",
            "researchStatus": "claimed-solved" if active else "archived",
            "sourceStatus": status,
            "disciplines": ["mathematics"] + (["physics"] if any("physics" in d.lower() for d in disciplines) else []),
            "fields": disciplines, "tags": ["published-result", "source-claim", *(["associated-lean"] if has_lean else [])],
            "authors": ["OpenAI; see the individual manuscript citation"],
            "statement": row["abstract"], "statementFormat": "latex",
            "references": sorted(set([*row["pdfUrls"], *(documentation or []), *([row["readmeUrl"]] if row["readmeUrl"] else [])])),
            "rights": {
                "mode": "full-text", "license": "Apache-2.0", "licenseUrl": url("LICENSE"),
                "attribution": "OpenAI; individual manuscript citation and revision retained at the linked source.",
                "changes": "Publication metadata and source abstracts indexed; associated family-level Lean evidence recorded without an independent proof check.",
            },
            "verification": {"method": "none", "state": "unverified",
                "note": "Source-reported research result. Family-level formalization evidence can be partial or weaker than the paper. No proof was rechecked here; no solver credit or certificate is awarded."},
            "sourceMetadata": {
                "sourcePath": source_id, "familyIds": family_ids, "activeCatalogueMember": active,
                "recordUnit": "manuscript",
                "familyCatalogueIds": [f"ext-openai-math-family-{f}" for f in family_ids],
                "relatedProblemIds": [f"ext-openai-math-family-{f}" for f in family_ids],
                "relationshipNote": "The source assigns this manuscript to the linked result family. Membership does not establish statement equivalence or complete Lean coverage.",
                "familyLinkBasis": "Explicit membership in the same pinned upstream manuscript map; family and manuscript are different record units, and no theorem equivalence is asserted.",
                "publicationStatus": status, "sourceDates": manuscript.get("dates", {}),
                "sourceCatalogueListedForLean": bool(lean.get("source_catalogue_listed")),
                "leanEvidence": row["leanEvidence"], "proofDispatchReady": False,
                "publicationHistory": manuscript.get("relationships", []),
                "sourceObservation": manuscript,
            },
        })
    manuscripts.sort(key=lambda p: (p["familyIds"] or ["999"], not p["active"], p["sourceId"]))
    imported.sort(key=lambda p: p["id"])
    ids = {p["id"] for p in manuscripts}
    if len(ids) != len(manuscripts):
        raise ValueError("duplicate manuscript identity")
    if any(mid not in ids for f in families for mid in f["manuscriptIds"]):
        raise ValueError("dangling family/manuscript relationship")

    counts = {
        "activeManuscripts": sum(p["active"] for p in manuscripts),
        "families": len(families), "historicalArtifacts": sum(not p["active"] for p in manuscripts),
        "activeManuscriptsWithAssociatedLean": sum(p["active"] and p["hasAssociatedLean"] for p in manuscripts),
        "familiesWithLeanDocumentation": sum(bool(f["leanEvidence"]["documentationUrl"]) for f in families),
        "locallyVerified": 0,
    }
    catalogue = {
        "schemaVersion": 1,
        "source": {"id": SOURCE_KEY, "name": "openai/math", "repositoryUrl": repository,
            "revision": revision, "commitDate": source.get("commit_date", ""),
            "retrievedAt": source["retrieved_at"], "catalogueUrl": url("CONTENTS.md"),
            "license": "Apache-2.0", "licenseUrl": url("LICENSE"),
            "attribution": "OpenAI; consult each manuscript’s citation and revision history",
            "reviewStatus": source.get("review_status", "unchecked")},
        "counts": counts, "families": families, "manuscripts": manuscripts,
    }
    payload = ("\n".join(json.dumps(r, ensure_ascii=False, sort_keys=True, separators=(",", ":")) for r in imported) + "\n").encode()
    manifest = {
        "sourceKey": SOURCE_KEY, "source": "OpenAI mathematics research results", "sourceRepository": repository,
        "revision": revision, "retrievedAt": source["retrieved_at"], "importedCount": len(imported), "rawCount": len(imported),
        "countsByStatus": dict(Counter(p["researchStatus"] for p in imported)),
        "countsByType": {"research-result": len(imported)}, "publicationCounts": counts,
        "sourceReportedCounts": inventory.get("counts", {}),
        "payloadSha256": hashlib.sha256(payload).hexdigest(), "deterministicGzipMtime": 0,
        "licenses": ["Apache-2.0"], "URLs": [repository, url("CONTENTS.md"), url("LICENSE"), url("lean/formalization.yaml")],
        "requiredTaxonomy": {"recordTypes": {"research-result": "Published research result"}},
        "limitations": [
            "Counts refer to manuscripts and families, not distinct independently solved problems.",
            "Source claims and linked Lean artifacts remain unverified here; source review status is unchecked.",
            "Family-level Lean coverage may be partial or weaker than a manuscript; direct formalization-catalogue membership is preserved separately.",
            "Withdrawn and superseded source artifacts remain identifiable and are excluded from active publication counts.",
        ],
    }
    return catalogue, imported, manifest


def build_artifacts(catalogue, rows, manifest) -> dict[Path, bytes]:
    def encoded(value):
        return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf8")

    payload = ("\n".join(json.dumps(r, ensure_ascii=False, sort_keys=True, separators=(",", ":")) for r in rows) + "\n").encode()
    return {
        Path("data/published/openai-math.json"): encoded(catalogue),
        Path("data/published/openai-math-summary.json"): encoded({"source": catalogue["source"], "counts": catalogue["counts"]}),
        Path(f"data/imported/{SOURCE_KEY}.jsonl.gz"): gzip.compress(payload, mtime=0),
        Path(f"data/imported/{SOURCE_KEY}.manifest.json"): encoded(manifest),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--inventory", type=Path)
    parser.add_argument("--check", action="store_true", help="Verify regenerated payloads and sidecars without writing; accepts manifest-declared shards")
    parser.add_argument("--install-taxonomy", action="store_true", help="Add the research-result label to an existing shared taxonomy without changing other labels")
    args = parser.parse_args()
    if args.check and args.install_taxonomy:
        parser.error("--check cannot be combined with --install-taxonomy")
    inventory_path = args.inventory or args.root / "catalogue/snapshots/openai-math-manuscripts/inventory.json.gz"
    catalogue, rows, manifest = build(read_json(inventory_path))
    artifacts = build_artifacts(catalogue, rows, manifest)
    if args.check:
        check_artifacts(args.root, artifacts)
    else:
        for relative, content in artifacts.items():
            destination = args.root / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(content)
    if args.install_taxonomy:
        print(json.dumps({"taxonomyFilesUpdated": install_taxonomy(args.root)}))
    print(json.dumps({"sourceRevision": catalogue["source"]["revision"], **catalogue["counts"]}, indent=2))


if __name__ == "__main__":
    main()
