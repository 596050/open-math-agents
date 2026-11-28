"""Adapt the pinned physics source observations without duplicating existing imports.

This is an offline, standard-library-only transformation. It never executes source
JavaScript, Lean, source build tools, or downloaded code. Source assertions remain
unverified; exact source identity is different from mathematical equivalence.
"""
from __future__ import annotations

import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[2]
SNAPSHOT_REL = Path("catalogue/snapshots/physics")
SCHEMA_VERSION = "physics-supplement/1"
EXPECTED_COUNTS = {
    "clay-millennium-physics": 2,
    "formal_conjectures_physics": 5,
    "jgmcm-physics-2026": 84,
    "kerrproblems": 160,
    "open_quantum_problems": 242,
    "physlib_api_maps": 92,
    "princeton-aizenman-1998-1999": 13,
    "qiqcop": 217,
}

# Source authorities are namespaced. A short number in one catalogue is never
# treated as the same problem number in another catalogue.
# This is an internal observation registry, not the generic sync.py adapter
# registration contract (which scans a top-level constant named SOURCES).
PHYSICS_SOURCES = {
    "open_quantum_problems": {
        "key": "oqp", "existing": True,
        "authority": "github:jpbruneton/open_quantum_problems",
        "repository": "https://github.com/jpbruneton/open_quantum_problems",
    },
    "qiqcop": {
        "key": "qiqcop", "existing": True,
        "authority": "github:naixu-guo/quantum-open-problems",
        "repository": "https://github.com/Naixu-Guo/quantum-open-problems",
    },
    "jgmcm-physics-2026": {
        "key": "physics-open-problems", "existing": True,
        "authority": "github:jgmcm/problems",
        "repository": "https://github.com/jgmcm/problems",
    },
    "kerrproblems": {
        "key": "kerrproblems", "existing": False,
        "authority": "github:kerrproblems/kerrproblems",
        "repository": "https://github.com/kerrproblems/Kerrproblems",
        "name": "Kerr Problems source observations",
        "url": "https://kerrproblems.com/",
        "attribution": "Kerr Problems contributors; original authors and references are credited at the linked source.",
    },
    "physlib_api_maps": {
        "key": "physlib-api-maps", "existing": False,
        "authority": "github:leanprover-community/physlib",
        "repository": "https://github.com/leanprover-community/physlib",
        "name": "Physlib API-map gap candidates",
        "url": "https://github.com/leanprover-community/physlib",
        "attribution": "Physlib contributors",
    },
    "princeton-aizenman-1998-1999": {
        "key": "princeton-mathphys", "existing": False,
        "authority": "https://web.math.princeton.edu/~aizenman/OpenProblems_MathPhys/",
        "name": "Princeton Open Problems in Mathematical Physics: historical topics",
        "url": "https://web.math.princeton.edu/~aizenman/OpenProblems_MathPhys/",
        "attribution": "Michael Aizenman and the named contributing researchers",
    },
    "clay-millennium-physics": {
        "key": "clay-physics", "existing": False,
        "authority": "https://www.claymath.org/millennium-problems/",
        "name": "Clay Millennium physics problem metadata",
        "url": "https://www.claymath.org/millennium-problems/",
        "attribution": "Clay Mathematics Institute and the named statement authors",
    },
    "formal_conjectures_physics": {
        "key": "formal-conjectures-physics-assets", "existing": False,
        "authority": "github:google-deepmind/formal-conjectures",
        "repository": "https://github.com/google-deepmind/formal-conjectures",
        "name": "Formal Conjectures physics source-file assets",
        "url": "https://github.com/google-deepmind/formal-conjectures",
        "attribution": "The Formal Conjectures Authors",
    },
}


def canonical_json(value) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def json_bytes(value) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()


def jsonl_bytes(rows) -> bytes:
    return "".join(canonical_json(row) + "\n" for row in rows).encode()


def read_json(path: Path):
    data = path.read_bytes()
    return json.loads(gzip.decompress(data) if path.suffix == ".gz" else data)


def read_jsonl(path: Path) -> list[dict]:
    data = path.read_bytes()
    if path.suffix == ".gz":
        data = gzip.decompress(data)
    return [json.loads(line) for line in data.decode().splitlines() if line.strip()]


def source_identity(observation: dict) -> tuple[str, str]:
    return PHYSICS_SOURCES[observation["source_id"]]["authority"], observation["source_record_id"]


def repository_authority(url: str) -> str:
    parsed = urlsplit(url)
    if parsed.hostname != "github.com":
        raise ValueError(f"Unsupported repository authority: {url}")
    return "github:" + parsed.path.strip("/").removesuffix(".git").lower()


def reject_unlicensed_prose(value, location: str = "metadata") -> None:
    """Do not let a future metadata snapshot acquire source statement fields."""
    prose_fields = {
        "statement", "statement_text", "full_statement", "formal_statement",
        "description", "abstract", "definition", "progress", "comment",
        "comments", "claim", "claim_text", "latex", "lean",
    }
    if isinstance(value, dict):
        for key, item in value.items():
            if key.lower() in prose_fields and item not in (None, "", [], {}):
                raise ValueError(f"Unlicensed source prose at {location}.{key}")
            reject_unlicensed_prose(item, f"{location}.{key}")
    elif isinstance(value, list):
        for index, item in enumerate(value):
            reject_unlicensed_prose(item, f"{location}[{index}]")


def imported_id(source_key: str, source_record_id: str) -> str:
    slug = re.sub(r"[^A-Za-z0-9._'-]+", "-", source_record_id).strip("-")
    if not slug:
        raise ValueError("Empty source identifier")
    result = f"ext-{source_key}-{slug}"
    if len(result) > 300:
        raise ValueError(f"Identifier exceeds importer limit: {result}")
    return result


def normalize_status(observation: dict) -> tuple[str, str]:
    """Normalize source labels, without deciding whether their claims are true."""
    source = observation["source_id"]
    raw = observation["source_claim"]["status"]
    if source == "kerrproblems":
        mapping = {
            "open": "open", "partial": "partially-solved", "solved": "solved",
            "conditional": "unknown", "needs_review": "unknown",
        }
        if raw not in mapping:
            raise ValueError(f"Unreviewed Kerr status: {raw}")
        return mapping[raw], (
            "Literal normalization of the source theorem-status label. Conditional and "
            "needs_review do not establish a resolution. Provisional collection membership "
            "is retained separately as research-proposal; no source claim is verified here."
        )
    if source == "princeton-aizenman-1998-1999":
        mapping = {
            "historical_open_not_revalidated": "unknown",
            "mixed_with_solved_subclaims": "partially-solved",
            "source_reports_solved": "solved",
        }
        if raw not in mapping:
            raise ValueError(f"Unreviewed Princeton status: {raw}")
        return mapping[raw], (
            "Historical topic pages require current subclaim-level review. An old open "
            "label becomes unknown; explicit source resolution annotations remain source "
            "claims, not independently verified results."
        )
    if source == "clay-millennium-physics":
        if raw not in {"Active", "Unsolved"}:
            raise ValueError(f"Unreviewed Clay status: {raw}")
        return "open", "Official source label Active/Unsolved normalized to open at the recorded observation date."
    if source == "physlib_api_maps" and raw == "source_TODO":
        return "unknown", "A TODO paragraph indicates candidate library work, not an unsolved scientific result or an atomic theorem."
    if source == "formal_conjectures_physics" and raw == "mixed_source_annotations_unchecked":
        return "unknown", "A source-file asset can contain many targets and known results; no single scientific status is inferred."
    raise ValueError(f"No reviewed status mapping for {source}: {raw}")


def record_type(observation: dict) -> str:
    return {
        "catalogue_entry": "research-question",
        "provisional_catalogue_entry": "research-proposal",
        "official_problem": "research-question",
        "historical_topic": "research-agenda",
        "library_gap_candidate": "formalization-task",
        "formal_source_file": "formalization-task",
    }[observation["record_kind"]]


def references(observation: dict) -> list[str]:
    metadata = observation["source_metadata"]
    urls = list(metadata.get("reference_urls", []))
    urls.extend(x["url"] for x in metadata.get("references", []) if isinstance(x, dict) and x.get("url"))
    for key in ["official_statement_url", "source_code_url"]:
        if metadata.get(key):
            urls.append(metadata[key])
    return sorted(set(url for url in urls if urlsplit(url).scheme in {"https", "http"}))


def make_row(observation: dict, snapshot: Path, revision: str, native: dict) -> dict:
    source = PHYSICS_SOURCES[observation["source_id"]]
    status, status_reason = normalize_status(observation)
    asset_only = observation["record_kind"] == "formal_source_file"
    statement = ""
    statement_format = "markdown"
    if observation["reuse"]["mode"] == "licensed_source_content":
        if observation["statement"] is not None:
            statement = observation["statement"]["text"]
            statement_format = observation["statement"]["format"]
        elif asset_only:
            rel = Path(observation["snapshot_path"]).relative_to("snapshots")
            statement = (snapshot / rel).read_text(encoding="utf-8")
            statement_format = "lean"
    elif observation["statement"] is not None:
        raise ValueError(f"Metadata-only input carries a statement: {observation['id']}")
    metadata = observation["source_metadata"]
    native_refs = [
        {**item, "sourceRevision": native["upstreamCommit"],
         "relation": "same_source_file_path_at_different_revision",
         "statementEquivalenceReviewed": False, "proofVerificationPerformed": False}
        for item in native["declarations"]
        if asset_only and item["file"] == observation["source_record_id"]
    ]
    rights = {
        "mode": "full-text" if observation["reuse"]["mode"] == "licensed_source_content" else "metadata-only",
        "license": observation["reuse"]["licence"] or "unspecified-content-license",
        "attribution": observation["reuse"]["attribution"] or source["attribution"],
        "changes": "Source metadata normalized and namespaced; no scientific statement or source status independently verified.",
    }
    if rights["mode"] == "metadata-only":
        rights["note"] = "Factual identifiers, titles, labels, dates, authors and links only; full source statement prose is excluded."
    else:
        rights["licenseUrl"] = "https://www.apache.org/licenses/LICENSE-2.0"
        rights["note"] = "Apache-2.0 source content retained with attribution and local licence copies; original source wording is unchanged."
    disciplines = ["mathematics", "physics"]
    if observation["source_id"] == "kerrproblems":
        disciplines.append("astronomy")
    row = {
        "id": imported_id(source["key"], observation["source_record_id"]),
        "sourceKey": source["key"], "sourceId": observation["source_record_id"],
        "source": source["name"], "sourceRevision": revision,
        "sourceUrl": observation["source_url"], "title": observation["title"],
        "recordType": record_type(observation), "researchStatus": status,
        "sourceStatus": observation["source_claim"]["status"],
        "disciplines": disciplines, "fields": sorted(set(observation["topics"])),
        "tags": sorted(set(observation["topics"] + ["physics-supplement", observation["record_kind"]])),
        "authors": metadata.get("authors", []), "references": references(observation),
        "statement": statement, "statementFormat": statement_format,
        "rights": rights,
        "verification": {
            "method": "none", "state": "unverified",
            "note": "Source observation only. No target equivalence, novelty, proof, Lean build or accepted result is certified by this import.",
        },
        "sourceMetadata": {
            **metadata,
            "physicsSupplement": {
                "schemaVersion": SCHEMA_VERSION,
                "observationId": observation["id"], "registrySourceId": observation["source_id"],
                "sourceIdentity": list(source_identity(observation)),
                "originalRecordKind": observation["record_kind"],
                "retrievedAt": observation["retrieved_at"], "sourceClaim": observation["source_claim"],
                "sourceRevisionOrigin": "upstream-git-commit" if observation["source_revision"] else "local-normalized-metadata-sha256",
                "upstreamSourceRevision": observation["source_revision"],
                "scientificStatus": observation["scientific_status"],
                "formalizationStatus": observation["formalization_status"],
                "proofVerification": observation["proof_verification"],
                "canonicalProblemId": None, "proofDispatchReady": False,
                "availableWork": observation["available_work"],
                "originalReuseObservation": observation["reuse"],
                "statusNormalizationReason": status_reason,
                "assetOnly": asset_only, "nativeDeclarationReferences": native_refs,
            },
        },
    }
    if source.get("repository"):
        row["sourceRepository"] = source["repository"]
    if asset_only:
        if "formalization" in metadata:
            raise ValueError(f"Source-file asset already has formalization metadata requiring review: {observation['id']}")
        row["sourceMetadata"]["formalization"] = {
            "stage": "not-applicable",
            "inputFormat": "lean",
            "sourceUrl": observation["source_url"],
            "scope": "source-file-asset",
            "note": "A complete source-file snapshot can contain many targets and known results. Select and review an individual declaration before creating a proof target; this file is not one Lean statement.",
            "proofDispatchReady": False,
        }
    return row


def validate_record(row: dict, taxonomy: dict) -> None:
    """Check the external-import contract without depending on another branch."""
    if not row["id"].startswith(f"ext-{row['sourceKey']}-") or not re.fullmatch(r"[A-Za-z0-9._'-]{1,300}", row["id"]):
        raise ValueError("Invalid imported identifier")
    for key in ["sourceId", "source", "sourceRevision", "title"]:
        if not isinstance(row[key], str) or not row[key].strip():
            raise ValueError(f"Missing {key}")
    for key in ["recordType", "researchStatus"]:
        if row[key] not in taxonomy[key + "es" if key.endswith("Status") else key + "s"]:
            raise ValueError(f"Unregistered taxonomy value {key}: {row[key]}")
    if not row["disciplines"] or any(x not in taxonomy["disciplines"] for x in row["disciplines"]):
        raise ValueError("Unregistered discipline")
    for key in ["fields", "tags", "authors", "references"]:
        if not isinstance(row[key], list) or any(not isinstance(x, str) for x in row[key]):
            raise ValueError(f"Invalid {key}")
    urls = [row["sourceUrl"], *row["references"]]
    if row.get("sourceRepository"):
        urls.append(row["sourceRepository"])
    if any(urlsplit(url).scheme not in {"https", "http"} or not urlsplit(url).netloc for url in urls):
        raise ValueError("Invalid source/reference URL")
    if row["statementFormat"] not in {"markdown", "latex", "text", "lean"}:
        raise ValueError("Invalid statement format")
    if not isinstance(row["statement"], str) or not isinstance(row["sourceStatus"], str):
        raise ValueError("Invalid statement/source status")
    rights = row["rights"]
    if rights["mode"] not in {"metadata-only", "full-text"} or not rights["license"] or not rights["attribution"]:
        raise ValueError("Missing rights")
    if rights["mode"] == "metadata-only" and row["statement"]:
        raise ValueError("Metadata-only record contains a statement")
    if rights["mode"] == "metadata-only":
        reject_unlicensed_prose(row["sourceMetadata"])
    if row["verification"]["state"] != "unverified" or row["verification"]["method"] != "none":
        raise ValueError("Imported observation cannot certify a proof")
    if row["sourceMetadata"]["physicsSupplement"]["proofDispatchReady"]:
        raise ValueError("Unreviewed observation is not a proof-dispatch target")


def existing_pack_rows(key: str, directory: Path) -> list[dict]:
    """Read one existing logical source, including manifest-declared shards."""
    manifest_path = directory / f"{key}.manifest.json"
    manifest = read_json(manifest_path) if manifest_path.is_file() else {}
    if manifest and manifest.get("sourceKey") != key:
        raise ValueError(f"Existing manifest source key mismatch: {key}")
    archives = manifest.get("archives")
    if archives is None:
        archives = [{"file": f"{key}.jsonl.gz"}]
    if not isinstance(archives, list) or not archives:
        raise ValueError(f"Invalid existing source archive list: {key}")
    rows = []
    payload_digest = hashlib.sha256()
    seen_files = set()
    for archive in archives:
        name = archive.get("file")
        if not isinstance(name, str) or Path(name).name != name or not name.startswith(key + ".") or not name.endswith(".jsonl.gz") or name in seen_files:
            raise ValueError(f"Invalid or repeated existing source archive: {name!r}")
        seen_files.add(name)
        path = directory / name
        if not path.is_file():
            raise ValueError(f"Missing required existing source pack: {path}")
        compressed = path.read_bytes()
        payload = gzip.decompress(compressed)
        chunk = [json.loads(line) for line in payload.decode().splitlines() if line.strip()]
        if archive.get("count") is not None and archive["count"] != len(chunk):
            raise ValueError(f"Existing archive count mismatch: {path}")
        if archive.get("payloadSha256") and archive["payloadSha256"] != digest(payload):
            raise ValueError(f"Existing archive payload checksum mismatch: {path}")
        if archive.get("compressedSha256") and archive["compressedSha256"] != digest(compressed):
            raise ValueError(f"Existing archive compressed checksum mismatch: {path}")
        if any(row.get("sourceKey") != key for row in chunk):
            raise ValueError(f"Existing archive record source mismatch: {path}")
        payload_digest.update(payload)
        rows.extend(chunk)
    if manifest.get("importedCount") is not None and manifest["importedCount"] != len(rows):
        raise ValueError(f"Existing logical source count mismatch: {key}")
    if manifest.get("payloadSha256") and manifest["payloadSha256"] != payload_digest.hexdigest():
        raise ValueError(f"Existing logical source payload checksum mismatch: {key}")
    return rows


def validate_existing_imports(crosswalk: list[dict], directory: Path) -> None:
    """Fail closed if a frozen alias no longer names the same upstream record."""
    existing = {}
    for key in sorted({x["targetSourceKey"] for x in crosswalk if x["disposition"] == "existing-import"}):
        for row in existing_pack_rows(key, directory):
            identity = (repository_authority(row["sourceRepository"]), row["sourceId"])
            if identity in existing:
                raise ValueError(f"Duplicate existing source identity: {identity}")
            existing[identity] = row
    for alias in crosswalk:
        if alias["disposition"] != "existing-import":
            continue
        identity = tuple(alias["sourceIdentity"])
        row = existing.get(identity)
        if row is None or row["id"] != alias["targetId"] or row["sourceRevision"] != alias["sourceRevision"] or row["title"] != alias["title"]:
            raise ValueError(f"Existing source identity/revision/title drift requires review: {alias['observationId']}")


def build(snapshot: Path) -> tuple[dict[Path, bytes], dict, list[dict]]:
    observations = read_jsonl(snapshot / "observations.jsonl.gz")
    counts = dict(Counter(x["source_id"] for x in observations))
    if counts != EXPECTED_COUNTS or len({x["id"] for x in observations}) != 815:
        raise ValueError(f"Unexpected observation coverage: {counts}")
    for observation in observations:
        if observation["proof_dispatch_ready"] or observation["proof_verification"] != {"status": "not_run", "certificate": None}:
            raise ValueError(f"Unexpected proof claim: {observation['id']}")
        if observation["reuse"]["mode"] == "metadata_only":
            if observation["statement"] is not None:
                raise ValueError(f"Metadata-only observation contains statement text: {observation['id']}")
            reject_unlicensed_prose(observation["source_metadata"], observation["id"])
    registry = read_json(snapshot / "source-registry.json")
    source_links = read_json(snapshot / "source-links.json.gz")
    if len(registry["sources"]) != 24 or len(source_links["links"]) != 1352:
        raise ValueError("Original source registry/link coverage changed")
    existing_rows = read_jsonl(snapshot / "existing-source-identities.jsonl.gz")
    existing = {x["originalObservationId"]: x for x in existing_rows}
    if len(existing_rows) != 543 or len(existing) != 543:
        raise ValueError("Expected 543 unique existing source identities")
    native = read_json(snapshot / "native-declaration-links.json")
    if len(native["declarations"]) != 52:
        raise ValueError("Expected 52 native declaration references")
    taxonomy = read_json(snapshot / "target-taxonomy.json")
    revisions = {}
    for source_id, source in PHYSICS_SOURCES.items():
        group = sorted((x for x in observations if x["source_id"] == source_id), key=lambda x: x["id"])
        values = {x["source_revision"] for x in group}
        if len(values) != 1:
            raise ValueError(f"Mixed source revisions: {source_id}")
        revisions[source_id] = next(iter(values)) or "metadata-snapshot-sha256:" + digest(jsonl_bytes(group))

    packs = {}
    crosswalk = []
    for observation in sorted(observations, key=lambda x: x["id"]):
        source = PHYSICS_SOURCES[observation["source_id"]]
        alias = {
            "observationId": observation["id"], "registrySourceId": observation["source_id"],
            "sourceRecordId": observation["source_record_id"],
            "sourceIdentity": list(source_identity(observation)),
            "sourceRevision": observation["source_revision"],
            "sourceClaim": observation["source_claim"], "title": observation["title"],
            "targetSourceKey": source["key"],
            "scientificEquivalenceAsserted": False, "proofDispatchReady": False,
        }
        if source["existing"]:
            match = existing.get(observation["id"])
            if match is None or match["sourceKey"] != source["key"] or match["sourceId"] != observation["source_record_id"] or repository_authority(match["sourceRepository"]) != source["authority"] or match["sourceRevision"] != observation["source_revision"] or match["title"] != observation["title"]:
                raise ValueError(f"Invalid exact-source alias: {observation['id']}")
            alias.update({
                "disposition": "existing-import", "targetId": match["id"],
                "identityEvidence": ["same authority", "same upstream identifier", "same pinned revision", "same title"],
                "existingSourceStatus": match["sourceStatus"],
                "existingResearchStatus": match["researchStatus"],
                "existingSourceMetadata": match["sourceMetadata"],
                "existingRecordSha256": match["existingRecordSha256"],
                "normalizationNote": "The existing import is unchanged. Both raw status observations are retained; archival flags and more precise existing status dates are not overwritten.",
            })
        else:
            row = make_row(observation, snapshot, revisions[observation["source_id"]], native)
            validate_record(row, taxonomy)
            packs.setdefault(source["key"], []).append(row)
            alias.update({"disposition": "supplement", "targetId": row["id"],
                          "targetSourceRevision": row["sourceRevision"], "researchStatus": row["researchStatus"]})
        crosswalk.append(alias)
    if len({x["targetId"] for x in crosswalk}) != 815 or sum(len(x) for x in packs.values()) != 272:
        raise ValueError("Unexpected target collision or supplement coverage")

    aliases = {x["observationId"]: x["targetId"] for x in crosswalk}
    mapped_links = []
    for link in source_links["links"]:
        if link["from"] not in aliases or (link.get("to") and link["to"] not in aliases) or link.get("equivalence_asserted") is not False:
            raise ValueError(f"Unresolved local relationship or unsupported equivalence: {link}")
        mapped = {**link, "fromImportedId": aliases[link["from"]]}
        if link.get("to"):
            mapped["toImportedId"] = aliases[link["to"]]
        mapped_links.append(mapped)

    artifacts = {}
    for key, rows in sorted(packs.items()):
        rows.sort(key=lambda x: x["id"])
        payload = jsonl_bytes(rows)
        source_id = rows[0]["sourceMetadata"]["physicsSupplement"]["registrySourceId"]
        source = PHYSICS_SOURCES[source_id]
        artifacts[Path(f"data/imported/{key}.jsonl.gz")] = gzip.compress(payload, mtime=0)
        manifest = {
            "sourceKey": key, "source": source["name"], "sourceUrl": source["url"],
            "sourceRevision": revisions[source_id], "revision": revisions[source_id],
            "revisionKind": "upstream-git-commit" if not revisions[source_id].startswith("metadata-snapshot-") else "local-normalized-metadata-sha256",
            "dataFile": f"{key}.jsonl.gz", "rawCount": len(rows), "importedCount": len(rows),
            "payloadSha256": digest(payload), "deterministicGzipMtime": 0,
            "complete": False, "completeWithinSelectedSnapshot": True,
            "originalRegistrySourceId": source_id,
            "observationSnapshot": str(SNAPSHOT_REL / "observations.jsonl.gz"),
            "observedAt": "2026-11-28", "retrievedAt": "2026-11-28",
            "countsMean": "Source observations, not unique unsolved scientific problems or accepted proof targets.",
            "countsByType": dict(sorted(Counter(x["recordType"] for x in rows).items())),
            "countsByStatus": dict(sorted(Counter(x["researchStatus"] for x in rows).items())),
            "rightsModes": dict(sorted(Counter(x["rights"]["mode"] for x in rows).items())),
            "licenses": sorted({x["rights"]["license"] for x in rows}),
            "URLs": sorted({source["url"], *(x["sourceUrl"] for x in rows)}),
            "limitations": [
                "Source status, dates, formalization suitability and publication flags are source observations, not independent verification.",
                "Metadata-only records contain no full statements. Unknown reuse rights have not been inferred from repository code licences.",
                "API-map paragraphs and source-file assets are not atomic proof targets. Source-file path links do not establish equivalence across revisions.",
                "No Lean compilation, proof acceptance, scientific novelty decision or cross-catalogue mathematical-equivalence review was performed.",
            ],
        }
        if source.get("repository"):
            manifest["sourceRepository"] = source["repository"]
        artifacts[Path(f"data/imported/{key}.manifest.json")] = json_bytes(manifest)
    artifacts[SNAPSHOT_REL / "crosswalk.jsonl.gz"] = gzip.compress(jsonl_bytes(crosswalk), mtime=0)
    artifacts[SNAPSHOT_REL / "mapped-source-links.jsonl.gz"] = gzip.compress(jsonl_bytes(mapped_links), mtime=0)
    report = {
        "schemaVersion": SCHEMA_VERSION, "asOf": "2026-11-28",
        "originalObservations": 815, "sourceRegistryEntries": 24,
        "exactSourceAliases": 543, "newSourceObservations": 272,
        "supplementCounts": {key: len(rows) for key, rows in sorted(packs.items())},
        "preservedSourceRelationships": len(mapped_links),
        "sourceRelationshipsResolvedToImportedIds": sum("toImportedId" in x for x in mapped_links),
        "nativeDeclarationReferences": 52, "nativeCatalogueUpstreamCommit": native["upstreamCommit"],
        "scientificallyDistinctProblemCount": None, "independentlyVerifiedProofs": 0,
        "proofDispatchReady": 0, "existingImportMutations": 0,
        "statusObservationDifferences": dict(sorted(Counter(x["targetSourceKey"] for x in crosswalk if x["disposition"] == "existing-import" and x["sourceClaim"]["status"] != x["existingSourceStatus"]).items())),
        "countSemantics": "The original 815 observations resolve to 543 existing import identities and 272 additional source observations. The latter include 5 source-file assets, 92 gap paragraphs and 13 historical topic pages. These are not a count of distinct open problems.",
        "sourceIdentityRule": ["authority namespace", "upstream record identifier"],
        "observationRevisionRule": "Pinned source revision is matched separately; a different revision requires review rather than silent replacement.",
        "newSourcesWithoutUpstreamRevision": ["clay-millennium-physics", "princeton-aizenman-1998-1999"],
        "localRevisionNote": "metadata-snapshot-sha256 values hash sorted normalized observations; they do not claim to be an upstream HTML/PDF revision or a source-content hash.",
    }
    artifacts[SNAPSHOT_REL / "integration-report.json"] = json_bytes(report)
    return artifacts, report, crosswalk


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="Destination repository (default: this checkout)")
    parser.add_argument("--snapshot", type=Path, help="Pinned source snapshot directory")
    parser.add_argument("--existing-imports", type=Path, help="Validate all 543 aliases against the existing three source packs")
    parser.add_argument("--check", action="store_true", help="Compare generated bytes without writing")
    args = parser.parse_args()
    snapshot = args.snapshot or args.root / SNAPSHOT_REL
    artifacts, report, crosswalk = build(snapshot)
    if args.existing_imports:
        validate_existing_imports(crosswalk, args.existing_imports)
    for relative, content in artifacts.items():
        destination = args.root / relative
        if args.check:
            if not destination.is_file() or destination.read_bytes() != content:
                raise SystemExit(f"Generated artifact is missing or stale: {relative}")
        else:
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(content)
    print(json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
