#!/usr/bin/env python3
"""Rebuild Lean catalogue imports from pinned, checksum-verified snapshots.

Run from any directory, without network access or third-party Python packages:
    python3 scripts/catalogue/import_lean_sources.py

No Lean file, upstream generator, package manager or downloaded code is executed.
These imports describe formalisation work and benchmark membership. A `sorry`
is never treated as evidence that the underlying mathematics is an open problem.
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
SOURCES = {
    "lean-eval": ("leanprover/lean-eval", "Lean Eval formalisation benchmark"),
    "lean-sorrydb": ("SorryDB/SorryDB", "SorryDB pinned proof tasks"),
    "lean-mathlib1000": ("leanprover-community/mathlib4", "Mathlib 1000+ formalisation tracker"),
    "lean-millennium": ("lean-dojo/LeanMillenniumPrizeProblems", "Millennium Lean formulation variants"),
    "lean-open-problems": ("epoch-research/LeanOpenProblems", "LeanOpenProblems benchmark memberships"),
    "lean-proximity": ("proximity-prize/proximity-prize", "Proximity Prize Lean benchmark targets"),
}


def encode(value) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()


def slug(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9._~-]+", "-", value).strip("-")


def load_snapshot(folder: Path, key: str) -> tuple[dict, dict]:
    meta = json.loads((folder / f"{key}.snapshot.json").read_text())
    if meta["sourceKey"] != key or meta["repository"] != SOURCES[key][0]:
        raise ValueError(f"Unexpected snapshot identity for {key}")
    if not re.fullmatch(r"[0-9a-f]{40}", meta["revision"]):
        raise ValueError(f"Unpinned revision for {key}")
    payload = gzip.decompress((folder / meta["snapshotFile"]).read_bytes())
    if hashlib.sha256(payload).hexdigest() != meta["snapshotSha256"]:
        raise ValueError(f"Snapshot checksum mismatch for {key}")
    return json.loads(payload), meta


def base(key: str, sid: str, meta: dict, title: str, path: str) -> dict:
    repo, label = SOURCES[key]
    url = f"https://github.com/{repo}/blob/{meta['revision']}/{path}"
    return {
        "id": f"ext-{key}-{slug(sid)}", "sourceKey": key, "sourceId": sid,
        "source": label, "sourceUrl": url,
        "sourceRepository": f"https://github.com/{repo}",
        "sourceRevision": meta["revision"], "title": title,
        "statement": "", "statementFormat": "text", "recordType": "formalization-task",
        "researchStatus": "unknown", "sourceStatus": "unknown",
        "disciplines": ["mathematics"], "fields": [], "tags": ["lean4", "formalization"],
        "authors": [], "references": [url],
        "rights": {
            "license": "Apache-2.0", "mode": "full-text",
            "licenseUrl": f"https://github.com/{repo}/blob/{meta['revision']}/LICENSE",
            "attribution": f"{repo} contributors; source revision {meta['revision']}.",
            "changes": "Source metadata mapped to the consolidated catalogue; task descriptions added; no proof claims added.",
        },
        "verification": {
            "method": "lean", "state": "unverified",
            "note": "Static metadata import only. No Lean compilation, proof checking or semantic-equivalence audit was run.",
        },
        "sourceMetadata": {"sourcePath": path, "retrievedAt": meta["retrievedAt"]},
    }


def formalization(record: dict, *, file: str | None, declarations: list[str],
                  toolchain: str | None, stage: str = "statement-available", source_url: str | None = None) -> dict:
    return {
        "format": "lean4", "stage": stage, "toolchain": toolchain,
        "declaration": declarations[0] if len(declarations) == 1 else None,
        "declarations": declarations, "file": file,
        "sourceUrl": source_url or record["sourceUrl"], "compiled": False,
        "semanticAlignment": "unreviewed",
    }


def url_refs(text: str) -> list[str]:
    return sorted({u.rstrip(".,;:)]`'") for u in re.findall(r"https?://[^\s<>\"]+", text)})


def infer_subject(text: str) -> tuple[list[str], list[str]]:
    """Coarse, explicitly documented routing; not a mathematical classification."""
    lower = text.lower()
    if any(t in lower for t in ["physics", "physlean", "physlib", "quantuminfo", "quantum info", "wigner–eckart", "spin-statistics", "spin–statistics", "noether's theorem", "equipartition", "virial", "bell's theorem", "kochen", "coleman", "haag", "bosegases"]):
        return ["mathematics", "physics"], ["Mathematical physics"]
    if any(t in lower for t in ["programverification", "arklib", "vcv", "dalek", "zkevm", "cryptograph", "clap", "formale-systeme", "safeverify", "smt", "leanr", "chomsky", "cook's", "kraft", "halting"]):
        return ["mathematics", "computer-science"], ["Formal verification"]
    if any(t in lower for t in ["modigliani", "gibbard", "welfare", "fisher separation", "folk theorem", "nash equilibrium", "arrow's"]):
        return ["mathematics", "economics"], ["Economic theory"]
    return ["mathematics"], ["Mathematics"]


def import_eval(data: dict, meta: dict, native: dict) -> tuple[list[dict], list[str]]:
    rows = []
    for item in data["index"]:
        manifest = data["manifests"][item["id"]]
        path = item["module"].replace(".", "/") + ".lean"
        r = base("lean-eval", item["id"], meta, item["title"], path)
        r["recordType"] = "benchmark"
        # A benchmark group/lifecycle is not a research-status assessment.
        # Preserve source notes and use only explicitly reviewed exceptions.
        research_assessment = {
            "hopf_s6_complex_structure": {
                "status": "claimed-solved",
                "note": "The pinned source manifest records a claimed affirmative construction and explicitly does not assume its correctness.",
            },
        }.get(item["id"], {
            "status": "unknown",
            "note": "The source benchmark group, lifecycle and presence of an informal solution do not by themselves establish mathematical acceptance; no separate research-status review was performed.",
        })
        r["researchStatus"] = research_assessment["status"]
        r["sourceStatus"] = item["status"]
        r["disciplines"], r["fields"] = infer_subject(item["module"])
        r["fields"] = [re.sub(r"(?<=[a-z])(?=[A-Z])", " ", item["module"].split(".")[1])]
        r["tags"] = sorted({"lean4", "formalization", "benchmark", item["group"], *item.get("tags", [])})
        r["authors"] = [item["submitter"]] if item.get("submitter") else ["Lean Eval contributors"]
        r["statement"] = (
            f"Complete the Lean benchmark target(s) {', '.join(item['holes'])} in {item['module']}. "
            f"The exact trusted definitions and target types are in the pinned source module. "
            f"This is a {item['group']} task; source lifecycle status: {item['status']}."
        )
        r["references"] += url_refs(manifest.get("source", ""))
        r["sourceMetadata"].update({
            "benchmarkGroup": item["group"], "statementRevision": item["statement_revision"],
            "visible": item["visible"], "manifestPath": f"manifests/problems/{item['id']}.toml",
            "sourceCitation": manifest.get("source"), "sourceNotes": manifest.get("notes"),
            "sourceHasInformalSolution": bool(manifest.get("informal_solution")),
            "statusHistory": manifest.get("status_history", []),
            "primaryStatusEvidence": {
                **research_assessment,
                "url": f"https://github.com/leanprover/lean-eval/blob/{meta['revision']}/manifests/problems/{item['id']}.toml",
            },
            "primaryStatusCheckedAt": meta["retrievedAt"], "statusBasis": research_assessment["note"],
            "module": item["module"], "targets": item["holes"],
            "sourceModuleSha256": hashlib.sha256(data["modules"][path].encode()).hexdigest(),
            "formalization": formalization(r, file=path, declarations=item["holes"], toolchain=data["toolchain"]),
            "taskAvailability": "active-in-source" if item["status"] == "active" else "not-active-in-source",
            "statementScope": "Task description; full trusted Lean module retained in the pinned snapshot and linked upstream.",
        })
        rows.append(r)
    return rows, [
        "Active, draft and archived are benchmark lifecycle states, not research-open statuses.",
        "Research status is unknown unless an explicit source-evidence assessment is recorded. Formalisation benchmark membership and an informal-solution field do not establish accepted mathematics. The Hopf S6 target is claimed-solved because its manifest explicitly records an unaccepted claim.",
        "The stored Lean modules and dependency pin were not compiled. Exact source target names are retained; namespace elaboration and comparator acceptance are not asserted.",
    ]


def import_sorrydb(data: dict, meta: dict, native: dict) -> tuple[list[dict], list[str]]:
    rows = []
    benchmark_repos = {"yangky11/miniF2F-lean4", "google-deepmind/formal-imo", "jsm28/IMOLean", "dwrensha/compfiles"}
    educational_repos = {"fpvandoorn/LeanCourse25", "djvelleman/HTPILeanPackage", "PatrickMassot/GlimpseOfLean", "AlexKontorovich/RealAnalysisGame", "pitmonticone/ItaLean2025"}
    for item in data["sorries"]:
        loc, repo = item["location"], item["repo"]
        source_repo = repo["remote"].removesuffix(".git").removeprefix("https://github.com/")
        title = f"Lean proof task: {loc['path']}:{loc['start_line']}"
        r = base("lean-sorrydb", item["id"], meta, title, data["sourcePath"])
        r["sourceUrl"] = item["sourceUrl"]
        r["references"] = [item["sourceUrl"], r["sourceRepository"]]
        r["sourceStatus"] = "sorry-in-pinned-snapshot"
        r["recordType"] = "benchmark" if source_repo in benchmark_repos else "formalization-task"
        r["disciplines"], r["fields"] = infer_subject(source_repo + " " + loc["path"])
        r["tags"] = ["lean4", "formalization", "snapshot-task"]
        if source_repo in educational_repos:
            r["tags"].append("educational")
        r["authors"] = [f"{source_repo} contributors", "SorryDB contributors"]
        r["rights"].update({
            "license": "Apache-2.0 (catalogue); source project licenses vary", "mode": "metadata-only",
            "note": "Only identifiers, repository coordinates, version and dates exported. Goal text, source code and hashed author emails are omitted.",
        })
        r["sourceMetadata"].update({
            "upstreamTaskRepository": repo["remote"], "upstreamTaskRevision": repo["commit"],
            "upstreamTaskBranch": repo["branch"], "location": loc,
            "includedAt": item.get("inclusionDate"), "sourceBlameDate": item.get("blameDate"),
            "taskAvailability": "historical-snapshot-needs-recheck",
            "formalization": formalization(r, file=loc["path"], declarations=[], toolchain=repo["lean_version"]),
            "statusBasis": "A missing local proof at the recorded source commit; current source status and mathematical novelty are unassessed.",
            "classificationBasis": "Coarse routing from repository and path; not expert subject classification.",
        })
        rows.append(r)
    return rows, [
        "The pinned file contains 5,663 records from 78 repositories, although the upstream README describes this snapshot as 2,601; the actual JSON count is used.",
        "SorryDB's January 2026 task snapshot is historical. These tasks may have since been completed, changed or withdrawn.",
        "A sorry is not evidence of an unsolved mathematical question. Research status is unknown for every imported task.",
        "Goal text and source snippets are omitted because each originating project has its own license. Some tasks belong to teaching or competition repositories and are labelled accordingly.",
        "Formal-conjectures and other indexed projects overlap with native sources; task provenance is retained rather than claiming distinct new research questions.",
    ]


def import_mathlib1000(data: dict, meta: dict, native: dict) -> tuple[list[dict], list[str]]:
    rows = []
    for sid, item in sorted(data["theorems"].items()):
        if item.get("decl") or item.get("decls") or item.get("url"):
            continue
        r = base("lean-mathlib1000", sid, meta, item["title"], data["sourcePath"])
        r["researchStatus"] = "solved"
        r["sourceStatus"] = "statement-only" if item.get("statement") else "formalization-not-recorded"
        r["disciplines"], r["fields"] = infer_subject(item["title"])
        r["tags"].append("known-theorem")
        # Some source identifiers have an X suffix to distinguish related results.
        if re.fullmatch(r"Q[0-9]+", sid):
            r["references"].append(f"https://www.wikidata.org/wiki/{sid}")
        r["references"].append("https://leanprover-community.github.io/1000-missing.html")
        r["authors"] = ["Lean community contributors", "Freek Wiedijk (1000+ theorem tracker)"]
        r["sourceMetadata"].update({
            "trackerId": sid, "trackerRecord": item,
            "formalization": formalization(r, file=None, declarations=[item["statement"]] if item.get("statement") else [],
                toolchain=None, stage="statement-available" if item.get("statement") else "not-stated"),
            "taskAvailability": "tracker-missing-needs-literature-check",
            "statusBasis": "Known theorem lacking a recorded Lean proof in this tracker; it may already be formalised elsewhere or have an unrecorded proof.",
            "conversionReadiness": "A title and optional source comments are not a precise mathematical statement; retrieve authoritative hypotheses before formalising.",
            "classificationBasis": "Coarse title routing, not expert subject classification.",
        })
        rows.append(r)
    return rows, [
        "Only records without decl, decls or external proof url are imported; completed tracker entries are excluded.",
        "These are known results, not open mathematical conjectures. Missing from this tracker does not establish absence of a formal proof worldwide.",
        "Most entries supply only a title and Wikidata-style identifier. Exact hypotheses must be sourced and reviewed before conversion to Lean.",
    ]


def import_millennium(data: dict, meta: dict, native: dict) -> tuple[list[dict], list[str]]:
    rows = []
    files = {"p_versus_np": "PVersusNP", "riemann_hypothesis": "RiemannHypothesis", "navier_stokes": "NavierStokes",
             "hodge_conjecture": "Hodge", "birch_swinnerton_dyer": "BirchSwinnertonDyer", "yang_mills": "YangMills", "poincare": "Poincare"}
    parts = list(re.finditer(r"^def (\w+) : ClayProblem where\n", data["registry"], re.M))
    for i, match in enumerate(parts):
        sid = match[1]
        block = data["registry"][match.end():parts[i+1].start() if i+1 < len(parts) else data["registry"].find("/-! ## Derived")]
        def string(name):
            found = re.search(rf"\b{name}\s*:=\s*(\"(?:[^\"\\]|\\.)*\")", block)
            return json.loads(found[1]) if found else None
        decl = string("statement_declaration")
        alternatives = re.search(r"alternative_statement_declarations\s*:=\s*\[([^]]*)\]", block, re.S)
        declarations = [decl] + (re.findall(r'"([^\"]+)"', alternatives[1]) if alternatives else [])
        source_status = re.search(r"status := ProblemStatus\.(\w+)", block)[1]
        path = f"Problems/{files[sid]}/Millennium.lean"
        r = base("lean-millennium", sid, meta, string("title"), path)
        r["sourceStatus"] = source_status
        r["researchStatus"] = "solved" if sid == "poincare" else "open"
        evidence = data["statusEvidence"].get(sid, data["statusEvidence"]["remaining"])
        if "status" in evidence:
            r["researchStatus"] = evidence["status"]
        r["references"] += [evidence["url"], "https://www.claymath.org/millennium-problems/"]
        if sid == "p_versus_np":
            r["disciplines"].append("computer-science")
        if sid in {"navier_stokes", "yang_mills"}:
            r["disciplines"].append("physics")
        r["fields"] = [{"p_versus_np":"Computational complexity", "riemann_hypothesis":"Number theory", "navier_stokes":"Partial differential equations", "hodge_conjecture":"Algebraic geometry", "birch_swinnerton_dyer":"Number theory", "yang_mills":"Mathematical physics", "poincare":"Topology"}[sid]]
        r["tags"] += ["millennium", "formulation-variant"]
        r["authors"] = ["LeanMillenniumPrizeProblems contributors"]
        incomplete = source_status == "statement_incomplete"
        r["statement"] = f"Lean formulation work for {r['title']}. " + (string("resolution_note") or "")
        r["sourceMetadata"].update({
            "registryPath": data["sourcePath"], "registryId": sid,
            "formalizationNote": string("formalization_note"), "resolutionNote": string("resolution_note"),
            "statementUsableAsResearchTarget": not incomplete,
            "formalization": formalization(r, file=path, declarations=declarations, toolchain=data["toolchain"],
                stage="statement-incomplete" if incomplete else "statement-available"),
            "primaryStatusEvidence": evidence, "primaryStatusCheckedAt": data["statusEvidence"]["retrievedAt"],
            "taskAvailability": "statement-repair-required" if incomplete else "formulation-review-required",
            "relationNote": "Alternative formulation of the named classical problem. No canonical equivalence or native problem ID asserted without comparing exact types.",
        })
        rows.append(r)
    if len(rows) != 7:
        raise ValueError(f"Expected seven registry entries, found {len(rows)}")
    return rows, [
        "These are formulation variants, not seven newly discovered research problems, and are never made automatic solver targets by this import.",
        "Hodge and Yang-Mills have explicitly incomplete or invalid source statements; they require repair before proof work.",
        "Riemann's mathematical solved status follows the 21 November 2026 Lean FRO/Mathlib announcement; Navier-Stokes is claimed-solved under Clay's evaluation. Upstream's stale open labels remain in sourceStatus.",
        "No prize eligibility, award outcome, compilation or equivalence of the alternate formulations was independently established.",
    ]


def import_open_problems(data: dict, meta: dict, native: dict) -> tuple[list[dict], list[str]]:
    rows = []
    labels = {"erdos":"Erdős", "fc100open":"FC 100 open snapshot", "oeis":"OEIS Open", "personal_corresp":"Personal-correspondence conjectures"}
    for sid, dataset in sorted(data["datasets"].items()):
        path = f"apn/data/{sid}/samples.jsonl"
        r = base("lean-open-problems", sid, meta, f"LeanOpenProblems: {labels[sid]} dataset membership", path)
        r["recordType"] = "benchmark"
        r["sourceStatus"] = "pinned-benchmark-membership"
        r["tags"] = ["lean4", "benchmark", "membership-only"]
        r["authors"] = ["Epoch AI", "Formal Conjectures contributors"]
        r["rights"].update({"license":"MIT AND Apache-2.0", "mode":"metadata-only",
            "note":"Dataset membership and provenance only; source problem statements are not duplicated. Personal-correspondence source rights require per-file review."})
        members = []
        for sample in dataset["samples"]:
            member = dict(sample)
            member["sourceFile"] = f"apn/data/{sid}/{sample['source']}"
            member["isolatedFile"] = f"apn/data/{sid}/{sample.get('statement', 'Isolated/' + sample['id'] + '.lean')}"
            if sample["id"] in native:
                member["relatedNativeProblemId"] = native[sample["id"]]["id"]
                member["relationshipBasis"] = "Exact declaration-name match only; pins and isolated statement transformations may differ. Not an equivalence assertion."
            members.append(member)
        r["sourceMetadata"].update({
            "memberCount":len(members), "members":members,
            "matchedNativeDeclarations": sum("relatedNativeProblemId" in x for x in members),
            "formalConjecturesRevision":dataset["formalConjecturesRevision"],
            "underlyingSource":"personal-correspondence" if sid=="personal_corresp" else "formal-conjectures",
            "taskAvailability":"benchmark-membership-only",
            "transformationNote":"Isolated tasks remove sibling theorems and rewrite answer(...) forms; the collection is a frozen evaluation snapshot, not a current status authority.",
        })
        rows.append(r)
    return rows, [
        "Four dataset membership records describe 762 sample memberships. These are not counted as 762 new independent open problems.",
        "Exact declaration-name matches establish related catalogue records, not semantic equivalence across different source pins or isolated-statement rewrites.",
        "Historical category_at_pin labels, exclusions and IDs are retained. They do not override current primary research status.",
        "The three personal-correspondence samples are not declared to originate in formal-conjectures; that dataset's FC pin is a proving-library dependency only.",
    ]


def import_proximity(data: dict, meta: dict, native: dict) -> tuple[list[dict], list[str]]:
    rows = []
    for item in data["challenges"]:
        binary, upper = "binary" in item["slug"], item["slug"].endswith("upper")
        filename = ("Binary" if binary else "") + ("TargetUpper.lean" if upper else "TargetLower.lean")
        path = "ProximityPrize/Benchmark/" + filename
        declaration = "ProximityPrize.Benchmark." + ("Binary." if binary else "") + ("Upper.ProtocolClaimUpper" if upper else "ProtocolClaim")
        profile = "binary-field" if binary else "KoalaBear"
        direction = "upper" if upper else "lower"
        r = base("lean-proximity", item["slug"], meta, f"Proximity Prize: {profile} IRS threshold {direction} bound", path)
        r["recordType"] = "benchmark"
        r["sourceStatus"] = "repository-defined-verifier-registration-needs-confirmation"
        r["disciplines"] = ["mathematics", "computer-science"]
        r["fields"] = ["Coding theory", "Cryptography"]
        r["tags"] += ["optimization", "interleaved-reed-solomon", "prize-associated"]
        r["authors"] = ["Proximity Prize contributors", "Yukon", "zkSecurity"]
        r["statement"] = data["targets"][filename]
        r["statementFormat"] = "lean"
        r["references"] += ["https://better.codes/", "https://better.codes/program-terms"]
        r["sourceMetadata"].update({
            "challengeVersion": item["version"], "submissionRoot": item["submission_root"],
            "optimizationDirection": "minimize" if upper else "maximize", "scoreUnit":"centibits",
            "formalization":formalization(r,file=path,declarations=[declaration],toolchain=data["toolchain"]),
            "rewardProgramUrl":"https://better.codes/program-terms",
            "taskAvailability":"independent-verifier-registration-needs-confirmation",
            "scopeNote":"Threshold bounds for a specified Toy IOP profile; neither the score nor a proof establishes full-protocol security.",
            "availabilityNote":"Source README requires independent-verifier registration for the binary and migrated Koala profiles. Repository main is insufficient evidence that all four tracks currently accept ranked submissions.",
            "awardNote":"Companion discretionary research rewards; no numeric amount, guaranteed payout or entitlement to the separate Proximity grand-prize pool is asserted.",
        })
        rows.append(r)
    return rows, [
        "Four parameterised Lean benchmark targets, not four solved theorems or four guaranteed cash prizes.",
        "The benchmark source's independent-verifier registration and migration caveats are retained; current submission availability must be confirmed.",
        "The scores concern a certified threshold in the specified Toy IOP and are not full-protocol security claims.",
    ]


IMPORTERS = {"lean-eval":import_eval, "lean-sorrydb":import_sorrydb, "lean-mathlib1000":import_mathlib1000,
             "lean-millennium":import_millennium, "lean-open-problems":import_open_problems, "lean-proximity":import_proximity}


def write_output(folder: Path, key: str, records: list[dict], meta: dict, limitations: list[str], raw_count: int) -> dict:
    records.sort(key=lambda x:x["id"])
    if len({r["id"] for r in records}) != len(records):
        raise ValueError(f"Duplicate IDs in {key}")
    for r in records:
        if not re.fullmatch(r"[A-Za-z0-9._~-]+", r["id"]):
            raise ValueError(f"Unsafe record ID {r['id']}")
        if r["rights"]["mode"] == "metadata-only" and r["statement"]:
            raise ValueError(f"Metadata-only source exports prose: {r['id']}")
        if key in {"lean-sorrydb","lean-mathlib1000","lean-eval","lean-open-problems"} and r["researchStatus"] == "open":
            raise ValueError(f"A proof task was incorrectly classified as open research: {r['id']}")
    folder.mkdir(parents=True, exist_ok=True)
    payload = b"".join(encode(r) for r in records)
    (folder/f"{key}.jsonl.gz").write_bytes(gzip.compress(payload,mtime=0))
    manifest = {
        "sourceKey":key,"source":SOURCES[key][1],"sourceRepository":f"https://github.com/{SOURCES[key][0]}",
        "revision":meta["revision"],"retrievedAt":meta["retrievedAt"],"rawCount":raw_count,"importedCount":len(records),
        "countsByType":dict(sorted(Counter(r["recordType"] for r in records).items())),
        "countsByStatus":dict(sorted(Counter(r["researchStatus"] for r in records).items())),
        "countsBySourceStatus":dict(sorted(Counter(r["sourceStatus"] for r in records).items())),
        "licenses":sorted({r["rights"]["license"] for r in records}),
        "URLs":[f"https://github.com/{SOURCES[key][0]}"],"limitations":limitations,
        "snapshotSha256":meta["snapshotSha256"],"payloadSha256":hashlib.sha256(payload).hexdigest(),"deterministicGzipMtime":0,
    }
    (folder/f"{key}.manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,sort_keys=True,indent=2)+"\n")
    return manifest


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshots-dir",type=Path,default=ROOT/"catalogue/snapshots/lean")
    parser.add_argument("--output-dir",type=Path,default=ROOT/"data/imported")
    parser.add_argument("--native-catalog",type=Path,default=ROOT/"data/catalog.json")
    parser.add_argument("--source",choices=tuple(SOURCES),action="append")
    args=parser.parse_args()
    native_document=json.loads(args.native_catalog.read_text())
    native={r.get("decl",r["id"]):r for r in native_document["problems"]}
    results=[]
    for key in args.source or SOURCES:
        data,meta=load_snapshot(args.snapshots_dir,key)
        records,limitations=IMPORTERS[key](data,meta,native)
        raw_count=len(data["theorems"]) if key=="lean-mathlib1000" else len(records)
        results.append(write_output(args.output_dir,key,records,meta,limitations,raw_count))
    print(json.dumps([{k:m[k] for k in ["sourceKey","rawCount","importedCount","countsByType","countsByStatus","revision"]} for m in results],indent=2))


if __name__ == "__main__":
    main()
