#!/usr/bin/env python3
"""Import science catalogues from pinned Git checkouts and cached public responses.

Dependencies: PyYAML and lxml. Upstream code is never executed. Default operation
is offline. ``--fetch`` downloads missing HTTP snapshots, resumes pagination and
honours Retry-After; ``--source`` selects one or more catalogues. Raw website
snapshots are private inputs, not redistributed with the catalogue. Statements
are imported only where a content licence is explicit.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import datetime as dt
import email.utils
import gzip
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import time
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urljoin, urlparse
from urllib.request import Request, urlopen

from lxml import html
import yaml


SOURCES = {
    "openproblems-bio": ("OpenProblems in Single-Cell Analysis", "https://openproblems.bio/tasks", "openproblems-bio/results"),
    "matbench-discovery": ("Matbench Discovery", "https://matbench-discovery.materialsproject.org/", "janosh/matbench-discovery"),
    "miplib2017": ("MIPLIB 2017", "https://miplib.zib.de/set_collection.html", None),
    "dream": ("DREAM Challenges", "https://dreamchallenges.org/", None),
    "iahs23": ("IAHS: 23 Unsolved Problems in Hydrology", "https://iahs.info/Initiatives/Working-Groups/IAHS-UPH/The-23-Unsolved-Questions/", None),
    "plant100": ("100 Questions Facing Plant Science (2023)", "https://doi.org/10.1111/nph.18771", None),
    "nsucrypto": ("NSUCRYPTO Unsolved Problems", "https://nsucrypto.nsu.ru/unsolved-problems/", None),
    "colt2025": ("COLT 2025 Open Problems", "https://proceedings.mlr.press/v291/", "mlresearch/v291"),
    "openfrontiers": ("OpenFrontiers", "https://openfrontiers.vercel.app/", None),
    "shoal": ("Shoal", "https://shoal.club/problems", None),
    "iqoqi": ("IQOQI Open Quantum Problems", "https://oqp.iqoqi.oeaw.ac.at/open-quantum-problems", None),
    "aim": ("AIM — Open Applied Problems", "https://github.com/MColbrook/AIM", "MColbrook/AIM"),
    "lpbench": ("LPBench", "https://lp-bench.github.io/", "lp-bench/lp-bench"),
    "nla": ("Open Problems in Numerical Linear Algebra", "https://github.com/ajt60gaibb/OpenProblemsInNLA", "ajt60gaibb/OpenProblemsInNLA"),
}
DISCIPLINES = {
    "mathematics", "physics", "computer-science", "machine-learning", "economics",
    "biology", "chemistry", "materials-science", "medicine", "earth-science",
    "engineering", "astronomy", "statistics",
}
STATIC_SNAPSHOTS = {
    "miplib-collection.html": "https://miplib.zib.de/set_collection.html",
    "miplib-download.html": "https://miplib.zib.de/download.html",
    "nsucrypto-unsolved.html": SOURCES["nsucrypto"][1],
    "iqoqi-open.html": SOURCES["iqoqi"][1],
    "iqoqi-solved.html": "https://oqp.iqoqi.oeaw.ac.at/solved-problems",
    "iahs23.html": SOURCES["iahs23"][1],
    "iahs23-crossref.json": "https://api.crossref.org/works/10.1080/02626667.2019.1620507",
    "plant100-crossref.json": "https://api.crossref.org/works/10.1111/nph.18771",
    "dream-open.html": "https://dreamchallenges.org/open-challenges/",
    "dream-closed.html": "https://dreamchallenges.org/closed-challenges/",
    "openfrontiers-fields.json": "https://openfrontiers.vercel.app/api/v1/fields",
}
SNAPSHOTS_BY_SOURCE = {
    "miplib2017": ["miplib-collection.html", "miplib-download.html"],
    "nsucrypto": ["nsucrypto-unsolved.html"],
    "iqoqi": ["iqoqi-open.html", "iqoqi-solved.html"],
    "iahs23": ["iahs23.html", "iahs23-crossref.json"],
    "plant100": ["plant100-crossref.json"],
    "dream": ["dream-open.html", "dream-closed.html"],
    "openfrontiers": ["openfrontiers-fields.json"],
}


def clean(value: Any) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()


def text(node: Any) -> str:
    return clean(node.text_content())


def unique(values: Any) -> list[str]:
    return list(dict.fromkeys(clean(v) for v in values if clean(v)))


def slug(value: Any) -> str:
    result = re.sub(r"[^A-Za-z0-9._~-]+", "-", str(value)).strip("-")
    if not result:
        raise ValueError(f"Cannot create a stable ID from {value!r}")
    return result


def class_nodes(node: Any, class_name: str) -> list[Any]:
    return node.xpath('.//*[contains(concat(" ", normalize-space(@class), " "), $cls)]', cls=f" {class_name} ")


def snapshot_hash(paths: list[Path]) -> str:
    digest = hashlib.sha256()
    for path in sorted(paths, key=lambda p: (p.parent.name, p.name)):
        digest.update(path.name.encode())
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return "sha256:" + digest.hexdigest()


def git_revision(directory: Path) -> str:
    revision = subprocess.check_output(["git", "-C", str(directory), "rev-parse", "HEAD"], text=True).strip()
    if not re.fullmatch(r"[0-9a-f]{40,64}", revision):
        raise ValueError(f"Invalid Git revision: {revision}")
    # A modified checkout would make HEAD an inaccurate provenance assertion.
    if subprocess.check_output(["git", "-C", str(directory), "status", "--porcelain"], text=True):
        raise ValueError(f"Source checkout has local modifications: {directory}")
    return revision


def prepare_nla_checkout(directory: Path) -> None:
    """Materialize the complete catalogue without duplicated proof-audit archives.

    Intended for a newly created clone whose HEAD is already pinned. Git handles
    fetching missing blobs from its promisor remote; no upstream program runs.
    """
    paths = subprocess.check_output(["git", "-C", str(directory), "ls-tree", "-r", "--name-only", "HEAD"], text=True).splitlines()
    registry = json.loads(subprocess.check_output(["git", "-C", str(directory), "show", "HEAD:problem_ids.json"], text=True))
    selected = {"README.md", "CATALOG.md", "RESOLVED.md", "problem_ids.json", "CONTRIBUTING.md", ".gitattributes", ".gitignore", *registry.values()}
    blocked = {"reviews", "verification", "proof-plans", "evidence", "artifacts", "source", "snapshots", ".lake", ".tools"}
    project_roots = {p.rsplit("/", 1)[0] + "/lean/" for p in registry.values()}
    metadata_names = {"formalization.yaml", "LICENSE", "lean-toolchain", "lake-manifest.json", "lakefile.toml", "README.md", "comparator.json"}
    for path in paths:
        if path.startswith("lean-statements/") or re.fullmatch(r"docs/lean/statements/[^/]+/(statement.json|NUMERICAL_TARGETS.md)", path):
            selected.add(path)
            continue
        parts = path.split("/")
        prefix = "/".join(parts[:3]) + "/"
        if prefix in project_roots and not blocked.intersection(parts[3:]) and (path.endswith(".lean") or parts[-1] in metadata_names):
            selected.add(path)
    patterns = "\n".join("/" + path for path in sorted(selected)) + "\n"
    subprocess.run(["git", "-C", str(directory), "-c", "core.hooksPath=/dev/null", "sparse-checkout", "set", "--no-cone", "--stdin"], input=patterns, text=True, check=True)
    subprocess.run(["git", "-C", str(directory), "-c", "core.hooksPath=/dev/null", "read-tree", "-mu", "HEAD"], check=True)


def make_record(key: str, source_id: Any, title: str, url: str, revision: str,
                disciplines: list[str], *, statement: str = "", fields: list[str] | None = None,
                tags: list[str] | None = None, authors: list[str] | None = None,
                references: list[str] | None = None, kind: str = "research-question",
                status: str = "unknown", source_status: str = "unknown",
                license_name: str = "unspecified", metadata: dict[str, Any] | None = None,
                method: str = "external-review", attribution: str | None = None) -> dict[str, Any]:
    if not set(disciplines) <= DISCIPLINES:
        raise ValueError(f"Unknown disciplines: {disciplines}")
    label, home, repository = SOURCES[key]
    result = {
        "id": f"ext-{key}-{slug(source_id)}", "sourceKey": key, "sourceId": str(source_id),
        "source": label, "sourceUrl": url, "sourceRevision": revision, "title": clean(title),
        "statement": statement.strip(), "statementFormat": "markdown" if statement else "text",
        "recordType": kind, "researchStatus": status, "sourceStatus": clean(source_status),
        "disciplines": unique(disciplines), "fields": unique(fields or []), "tags": unique(tags or []),
        "authors": unique(authors or []), "references": unique([url, *(references or [])]),
        "rights": {"license": license_name, "mode": "full-text" if statement else "metadata-only",
                   "attribution": attribution or f"{label}; original authors and contributors; {home}"},
        "verification": {"method": method, "state": "unverified",
                         "note": "Imported source metadata; no proof, scientific claim, solution, or benchmark result was independently verified."},
    }
    if repository:
        result["sourceRepository"] = f"https://github.com/{repository}"
    if metadata:
        result["sourceMetadata"] = metadata
    return result


def result(key: str, records: list[dict[str, Any]], revision: str, raw_count: int,
           limitations: list[str], *, complete: bool = True, **extra: Any) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    label, url, repository = SOURCES[key]
    if len({r["id"] for r in records}) != len(records):
        raise ValueError(f"Duplicate stable identifiers in {key}")
    manifest = {
        "sourceKey": key, "source": label, "sourceUrl": url, "sourceRevision": revision,
        "rawCount": raw_count, "importedCount": len(records), "complete": complete,
        "licenses": sorted({r["rights"]["license"] for r in records}),
        "rightsModes": dict(sorted(Counter(r["rights"]["mode"] for r in records).items())),
        "researchStatuses": dict(sorted(Counter(r["researchStatus"] for r in records).items())),
        "recordTypes": dict(sorted(Counter(r["recordType"] for r in records).items())),
        "disciplines": dict(sorted(Counter(d for r in records for d in r["disciplines"]).items())),
        "limitations": limitations, "urls": [url], **extra,
    }
    if repository:
        manifest["sourceRepository"] = f"https://github.com/{repository}"
    return records, manifest


def crossref_authors(path: Path) -> list[str]:
    message = json.loads(path.read_text())["message"]
    return unique(" ".join(filter(None, (a.get("given"), a.get("family")))) for a in message.get("author", []))


def parse_openproblems(sources: Path, snapshots: Path):
    key = "openproblems-bio"
    repo = sources / "openproblems-bio__results"
    revision = git_revision(repo)
    paths = sorted(repo.glob("*/*/task_info.json"))
    groups: dict[str, list[tuple[Path, dict[str, Any]]]] = defaultdict(list)
    for path in paths:
        groups[path.relative_to(repo).parts[0]].append((path, json.loads(path.read_text())))
    records = []
    for family, releases in sorted(groups.items()):
        config_path = repo / family / "config.json"
        config = json.loads(config_path.read_text()) if config_path.exists() else {}
        # A family is one catalogue task. Every release and distinct subtask remains linked.
        def rank(item):
            path, data = item
            version = tuple(int(n) for n in re.findall(r"\d+", str(data.get("version") or path.parent.name))[:3])
            stable = not data.get("is_prerelease", bool(re.search(r"rc|alpha|beta", path.parent.name)))
            return stable, version, str(data.get("timestamp") or ""), path.parent.name
        chosen_path, chosen = max(releases, key=rank)
        raw_license = str(chosen.get("license") or "unspecified")
        licensed = raw_license in {"MIT", "Apache-2.0", "CC-BY-4.0", "CC0-1.0"}
        statement = "\n\n".join(s for s in [chosen.get("summary", ""), chosen.get("description", "")] if s) if licensed else ""
        source_status = config.get("status", "unknown")
        bibliography = chosen.get("references") or {}
        refs = ["https://doi.org/" + v for v in bibliography.get("doi", [])]
        refs += [str(d.get("repository")) for _, d in releases if d.get("repository")]
        release_metadata = []
        for path, data in releases:
            relative = path.relative_to(repo).as_posix()
            release_metadata.append({
                "release": path.parent.name, "version": data.get("version"), "commit": data.get("commit"),
                "isPrerelease": data.get("is_prerelease"), "timestamp": data.get("timestamp"),
                "license": data.get("license"), "sourcePath": relative,
                "url": f"https://github.com/openproblems-bio/results/blob/{revision}/{relative}",
                "repository": data.get("repository"),
            })
        selected_url = f"https://github.com/openproblems-bio/results/blob/{revision}/{chosen_path.relative_to(repo).as_posix()}"
        records.append(make_record(key, family, chosen.get("label") or family, f"https://openproblems.bio/tasks/{family}", revision,
            ["biology", "machine-learning"], statement=statement, kind="benchmark", fields=["single-cell-analysis", family.replace("_", "-")],
            tags=config.get("tags", []), authors=[a.get("name", "") for a in chosen.get("authors", [])],
            references=refs + [selected_url] + [r["url"] for r in release_metadata],
            status="candidate" if source_status == "development" else "ongoing" if source_status == "active" else "unknown",
            source_status=source_status, license_name=raw_license, method="benchmark",
            metadata={"selectedRelease": chosen_path.parent.name, "releases": release_metadata, "taskRepository": chosen.get("repository"),
                      "licenseEvidence": selected_url, "descriptionIsSourceDraft": source_status == "development"}))
    notices_path = snapshots / "openproblems-licenses.json"
    licence_notices = json.loads(notices_path.read_text()) if notices_path.exists() else {}
    required_repos = {"/".join(r["sourceMetadata"]["taskRepository"].split("/")[:5]) for r in records if r["rights"]["mode"] == "full-text"}
    missing_notices = required_repos - set(licence_notices)
    if missing_notices:
        raise ValueError(f"Missing MIT copyright notices: {sorted(missing_notices)}; acquire openproblems-licenses.json with --fetch")
    return result(key, records, revision, len(paths), [
        "Release snapshots are grouped into task families; all release paths, including distinct cell-communication subtasks, are preserved.",
        "These are computational benchmarks, not claims that the underlying scientific questions are unsolved.",
        "Development tasks can contain placeholder descriptions; they are candidates, not production benchmarks.",
        "One legacy task has no explicit licence in its task metadata; its statement is not redistributed.",
        "Datasets, methods, scores, and private or controlled-access biological data are linked rather than bundled.",
    ], countUnit="task family", rawCountUnit="task release snapshot", taskFamilyCount=len(groups),
        licenseEvidence="Each selected task_info.json explicitly records its own content licence.",
        licenseNotices={repo: licence_notices[repo] for repo in sorted(required_repos)})


def parse_matbench(sources: Path, snapshots: Path):
    key = "matbench-discovery"
    repo = sources / "janosh__matbench-discovery"
    revision = git_revision(repo)
    relative = "matbench_discovery/modeling-tasks.yml"
    tasks = yaml.safe_load((repo / relative).read_text())
    records = []
    for identifier, task in tasks.items():
        if identifier == "cps":
            continue  # A combined score is not an additional modelling problem.
        statement = task["description"]
        for sub_id, sub in task.get("subtasks", {}).items():
            label = html.fromstring(sub["label"]).text_content() if "<" in sub["label"] else sub["label"]
            statement += f"\n\n### {label} ({sub_id})\n\n{sub['description']}"
        records.append(make_record(key, identifier, f"Matbench Discovery: {task['label']}",
            SOURCES[key][1] + "benchmarks/" + identifier.replace("_", "-"), revision,
            ["materials-science", "machine-learning", "physics"], statement=statement, fields=["atomistic-modeling", identifier.replace("_", "-")],
            kind="benchmark", status="ongoing", source_status="Benchmark task", license_name="MIT", method="benchmark",
            references=[f"https://github.com/janosh/matbench-discovery/blob/{revision}/{relative}"],
            attribution="Copyright (c) 2022 Janosh Riebesell; Matbench Discovery contributors; MIT licence.",
            metadata={"subtasks": task.get("subtasks", {}), "sourcePath": relative}))
    license_path = next(p for p in [repo / "license", repo / "LICENSE"] if p.exists())
    return result(key, records, revision, len(tasks), [
        "All modelling task families are included; the Combined Performance Score is excluded because it aggregates other tasks.",
        "Reference-computation agreement is a benchmark result, not experimental confirmation of materials synthesis.",
        "Model submissions, per-structure evaluation rows, and reference datasets are not separate open problems.",
    ], excludedCount=1, excludedRecords=[{"sourceId": "cps", "reason": "Combined Performance Score; aggregate metric"}],
        countUnit="modelling task family", licenseNotice=license_path.read_text())


def parse_miplib(sources: Path, snapshots: Path):
    key = "miplib2017"
    path = snapshots / "miplib-collection.html"
    revision = snapshot_hash([path])
    document = html.parse(str(path))
    records = []
    for row in document.xpath("//table//tr[td]"):
        cells = row.xpath("./td")
        if len(cells) != 11 or not cells[0].xpath("./a[@href]"):
            raise ValueError("Unexpected MIPLIB collection table structure")
        values = [text(c) for c in cells]
        identifier = values[0]
        url = urljoin(SOURCES[key][1], cells[0].xpath("./a/@href")[0])
        status = values[9].lower()
        records.append(make_record(key, identifier, f"MIPLIB 2017: {identifier}", url, revision,
            ["mathematics", "computer-science"], fields=["mixed-integer-programming", "optimization"],
            authors=[values[7]], tags=[status], kind="benchmark", status="open" if status == "open" else "unknown",
            source_status=status, license_name="per-instance terms", method="benchmark",
            references=["https://miplib.zib.de/download.html"], metadata={
                "variables": values[1], "binaries": values[2], "integers": values[3], "continuous": values[4],
                "constraints": values[5], "nonzeros": values[6], "group": values[8], "objective": values[10],
                "sourceDifficulty": status,
            }))
    return result(key, records, revision, len(records), [
        "All collection instances are indexed, including easy and hard instances; this is not an open-conjecture list.",
        "Only the source's 'open' difficulty category maps to open; easy/hard do not independently establish a research solution status.",
        "Instance licences vary. Only instance identifiers, numerical metadata, submitters and links are redistributed.",
        "Large instance files and best-known solutions are available from the upstream download page, not bundled here.",
    ], countUnit="optimization instance", urls=[SOURCES[key][1], "https://miplib.zib.de/download.html"])


def normalize_historical_status(raw: str) -> str:
    value = raw.lower()
    if "partially" in value or "partial" in value:
        return "partially-solved"
    if re.search(r"\bsolved\b", value) and "unsolved" in value:
        return "partially-solved"
    if "unsolved" in value or re.match(r"open(?:\b|,)", value):
        return "open"
    if "solved" in value:
        return "solved"
    return "unknown"


def parse_nsucrypto(sources: Path, snapshots: Path):
    key = "nsucrypto"
    path = snapshots / "nsucrypto-unsolved.html"
    revision = snapshot_hash([path])
    records = []
    for row in html.parse(str(path)).xpath("//table//tr[td]"):
        cells = row.xpath("./td")
        if len(cells) != 3:
            raise ValueError("Unexpected NSUCRYPTO table structure")
        year, title, raw_status = map(text, cells)
        url = urljoin(SOURCES[key][1], cells[1].xpath(".//a/@href")[0])
        identifier = urlparse(url).path.strip("/")
        records.append(make_record(key, identifier, title, url, revision, ["computer-science", "mathematics"],
            fields=["cryptography"], tags=[year], status=normalize_historical_status(raw_status), source_status=raw_status,
            references=[urljoin(SOURCES[key][1], a) for a in cells[2].xpath(".//a/@href")], metadata={"year": int(year)}))
    return result(key, records, revision, len(records), [
        "The entire unsolved-problem history is indexed, including subsequently solved and partially solved entries.",
        "Statuses are organizer-reported. Problem statements and solution articles retain their source rights and are linked only.",
    ], countUnit="historical problem")


def parse_iqoqi(sources: Path, snapshots: Path):
    key = "iqoqi"
    paths = [snapshots / "iqoqi-open.html", snapshots / "iqoqi-solved.html"]
    revision = snapshot_hash(paths)
    records = []
    for path, status in zip(paths, ["open", "solved"]):
        for row in html.parse(str(path)).xpath("//table//tr[td]"):
            cells = row.xpath("./td")
            if len(cells) != (6 if status == "open" else 7):
                raise ValueError("Unexpected IQOQI table structure")
            values = [text(c) for c in cells]
            url = cells[1].xpath(".//a/@href")[0]
            records.append(make_record(key, values[0], values[1], url, revision, ["physics"],
                fields=["quantum-information", values[-1]], authors=[values[2]], status=status, source_status=status,
                metadata={"problemNumber": int(values[0]), "date": values[3], "lastProgress": values[4],
                          "solvedBy": values[5] if status == "solved" else None}))
    return result(key, records, revision, len(records), [
        "Both open and solved tables are included with the original numbering and source-reported status.",
        "No reuse licence was identified for the problem prose; only bibliographic metadata and links are included.",
    ], countUnit="numbered problem", urls=[SOURCES[key][1], STATIC_SNAPSHOTS["iqoqi-solved.html"]])


# These are original, short editorial topic labels, not copies of the question
# sentences. Numbering refers to the cited editions, and is deliberately retained.
HYDROLOGY_TOPICS = [
    "Water-cycle change", "Cold-region runoff", "Arid-region water", "Land-cover effects",
    "Spatial heterogeneity", "Catchment scaling", "Preferential flow", "Water transit times",
    "Flood-drought cycles", "Runoff sensitivity", "Rain-on-snow", "Hydrologic connectivity",
    "Groundwater exchange", "Persistent pollution", "Contaminants and pathogens", "Measurement methods",
    "Observation value", "Sociohydrologic data", "Model adaptation", "Uncertainty separation",
    "Uncertainty communication", "Water-management tradeoffs", "Water and society",
]
PLANT_TOPICS = [
    "Climate effects", "Societal needs", "Crop resilience", "Ecosystem diversity", "Defence priming",
    "Plant interactions", "Emerging pathogens", "Microbiomes", "Epigenetic plasticity", "Combined stress",
    "Biomaterials", "Plant awareness", "Genetic engineering", "Inclusion", "Medicinal compounds",
    "Biodiversity monitoring", "Space agriculture", "Novel materials", "Conservation funding", "Indigenous knowledge",
    "Urban greenspaces", "Urban restoration", "Urban farming", "Recruitment", "Collections", "Mental health",
    "Extinction awareness", "Public engagement", "Biofuels", "Food technology", "Science policy", "Plant poaching",
    "Aquatic plants", "Pollution", "Informatics", "Food security", "Climate disease", "Growing ranges", "Food supply",
    "Fertiliser", "Soil carbon", "Monocultures", "Productivity limits", "Seaweed farming", "Staple crops",
    "Carbon feedbacks", "Climate evolution", "Sustainable breeding", "Crop geography", "Cultivar deployment",
    "Resource efficiency", "Crop diversity", "Pollination", "Climate competition", "Long-term monitoring",
    "Domestication", "Regional food risk", "Land allocation", "Agricultural microbiomes", "Cultured meat",
    "Pollinator habitat", "Biotechnology", "Yield stability", "Agroecology", "Wild relatives", "Flood mitigation",
    "Digital agriculture", "Habitat restoration", "Plant-based diets", "Protein crops", "Farming comparisons",
    "Bioremediation", "Stress adaptation", "Fungal benefits", "Viral pandemics", "Fungal compatibility",
    "Multitrophic breeding", "Growth tradeoffs", "Invasive ornamentals", "Host jumps", "Pathogen virulence",
    "Pest control", "Seed banks", "CRISPR", "Photosynthesis", "Carbon storage", "Stress inheritance",
    "Floral evolution", "Bioactive compounds", "Phylogeny", "Plasticity", "Global pathogens",
    "Community prediction", "Scale bridging", "Gene transfer", "Model transfer", "Genome size",
    "Metabolome variation", "Nutrient signalling", "Nitrogen fixation",
]


def parse_agenda(key: str, sources: Path, snapshots: Path):
    plant = key == "plant100"
    topics = PLANT_TOPICS if plant else HYDROLOGY_TOPICS
    expected = 100 if plant else 23
    if len(topics) != expected:
        raise ValueError("Editorial topic index does not reconcile with published numbering")
    crossref = snapshots / f"{key}-crossref.json"
    paths = [crossref]
    evidence = "Numbered questions 1–100 in Armstrong et al. (2023), publisher article DOI 10.1111/nph.18771."
    if not plant:
        path = snapshots / "iahs23.html"
        paths.append(path)
        full_text = "\n".join(html.parse(str(path)).xpath("//p//text()"))
        numbers = [int(n) for n in re.findall(r"(?:^|\n)\s*(\d+)\.\s", full_text)]
        if numbers != list(range(1, 24)):
            raise ValueError(f"IAHS numbered question coverage mismatch: {numbers}")
        evidence = "The official IAHS page contains every question numbered 1 through 23."
    elif (snapshots / "plant100.extracted.txt").exists():
        # Optional publisher extraction is used to check coverage, never copied.
        extraction = (snapshots / "plant100.extracted.txt").read_text()
        numbers = {int(n) for n in re.findall(r"L\d+:\s*(\d+)\.\s", extraction)}
        if not set(range(1, 101)) <= numbers:
            raise ValueError("Publisher extraction is missing numbered plant-science questions")
    revision = snapshot_hash(paths)
    authors = crossref_authors(crossref)
    license_name = "publisher terms; no open reuse licence identified" if plant else "CC-BY-NC-ND-4.0"
    year = 2023 if plant else 2019
    records = []
    for number, topic in enumerate(topics, 1):
        if plant:
            category = "Global priority themes" if number <= 11 else "Plants and society" if number <= 35 else "Climate and food" if number <= 71 else "Environment interactions" if number <= 82 else "Fundamental biology"
        else:
            category = "Time variability and change" if number <= 4 else "Space variability and scaling" if number <= 8 else "Extremes" if number <= 11 else "Interfaces" if number <= 15 else "Measurements and data" if number <= 18 else "Modelling" if number <= 20 else "Society"
        records.append(make_record(key, str(number).zfill(3 if plant else 2),
            f"{'Plant science' if plant else 'IAHS UPH'} {number}: {topic}", SOURCES[key][1], revision,
            ["biology"] if plant else ["earth-science"], fields=["plant-science" if plant else "hydrology", category],
            authors=authors, kind="research-agenda", status="unknown", source_status=f"Research agenda ({year})",
            license_name=license_name, references=[f"https://doi.org/{'10.1111/nph.18771' if plant else '10.1080/02626667.2019.1620507'}"],
            metadata={"questionNumber": number, "publicationYear": year, "titleIsEditorialTopicLabel": True, "category": category}))
    return result(key, records, revision, expected, [
        "Every numbered question in the cited edition is indexed; titles are short editorial topic labels, not the source question text.",
        "Current solution status has not been re-reviewed since the agenda's publication; entries therefore normalize to unknown.",
        "Full question text is linked rather than redistributed because its reuse rights are restricted or unspecified.",
    ], countUnit="numbered research-agenda question", coverageEvidence=evidence,
        licenseEvidence=json.loads(crossref.read_text())["message"].get("license", []))


def parse_colt(sources: Path, snapshots: Path):
    key = "colt2025"
    repo = sources / "mlresearch__v291"
    revision = git_revision(repo)
    records = []
    inspected = 0
    for path in sorted((repo / "_posts").glob("*.md")):
        pieces = path.read_text().split("---", 2)
        if len(pieces) < 3:
            continue
        data = yaml.safe_load(pieces[1])
        inspected += 1
        if not str(data.get("title", "")).lower().startswith("open problem:") and data.get("section") != "Open Problems":
            continue
        identifier = data["id"]
        records.append(make_record(key, identifier, data["title"], f"https://proceedings.mlr.press/v291/{identifier}.html", revision,
            ["machine-learning", "computer-science", "statistics"], fields=["learning-theory"],
            authors=[" ".join(filter(None, (a.get("given"), a.get("family")))) for a in data.get("author", [])],
            references=[data["pdf"]], status="open", source_status="Open Problem (COLT 2025)",
            metadata={"sourcePath": path.relative_to(repo).as_posix(), "pages": data.get("page"), "publicationDate": str(data.get("date")), "volume": "291"}))
    return result(key, records, revision, len(records), [
        "All papers labelled Open Problem by title or section are included, including the paper missing its section tag.",
        "Each record is one proceedings problem paper; internal subquestions are retained at the linked full paper, not artificially counted as separate records.",
        "Only bibliographic metadata is redistributed; no statement-prose reuse licence was confirmed in this source snapshot.",
    ], countUnit="open-problem paper", inspectedProceedingsPapers=inspected)


def parse_openfrontiers(sources: Path, snapshots: Path):
    key = "openfrontiers"
    paths = sorted((snapshots / "openfrontiers-pages").glob("[0-9][0-9][0-9].json"))
    if not paths:
        raise ValueError("No OpenFrontiers pages; use --fetch or supply complete cached API responses")
    first = json.loads(paths[0].read_text())
    expected, page_count = first["meta"]["total"], first["meta"]["page_count"]
    if len(paths) != page_count:
        raise ValueError(f"OpenFrontiers pagination incomplete: {len(paths)}/{page_count} pages")
    taxonomy_path = snapshots / "openfrontiers-fields.json"
    taxonomy = json.loads(taxonomy_path.read_text())["data"]
    source_registry = {s["key"]: s for s in taxonomy.get("sources", [])}
    revision = snapshot_hash(paths + [taxonomy_path])
    records = []
    status_map = {"open": "open", "partially-solved": "partially-solved", "solved": "solved", "withdrawn": "archived", "disproved": "disproved", "proved": "proved", "claimed-solved": "claimed-solved", "independent": "independent"}
    unknown_disciplines = Counter()
    raw_count = 0
    for index, path in enumerate(paths, 1):
        page = json.loads(path.read_text())
        if page["meta"]["page"] != index or page["meta"]["total"] != expected:
            raise ValueError("OpenFrontiers page numbering/total changed; reacquire a consistent snapshot")
        for item in page["data"]:
            raw_count += 1
            discipline = item.get("discipline")
            canonical_discipline = {"geoscience": "earth-science"}.get(discipline, discipline)
            disciplines = [canonical_discipline] if canonical_discipline in DISCIPLINES else []
            if not disciplines:
                unknown_disciplines[str(discipline)] += 1
            original = source_registry.get(item.get("source"), {})
            raw_status = item.get("status", "unassessed")
            posed_by = item.get("posed_by")
            authors = posed_by if isinstance(posed_by, list) else [posed_by] if posed_by else []
            records.append(make_record(key, item["ref"], item["title"], item["url"], revision, disciplines,
                fields=[item.get("field")], tags=[item.get("difficulty"), item.get("horizon"), item.get("source_type")],
                authors=authors, references=[original["url"]] if original.get("url") else [],
                status=status_map.get(raw_status, "unknown"), source_status=raw_status, license_name="mixed-source terms",
                metadata={"upstreamSource": item.get("source"), "upstreamSourceUrl": original.get("url"),
                    "upstreamLicenseNote": original.get("license"), "sourceType": item.get("source_type"),
                    "msc": item.get("msc", []), "posedYear": item.get("posed_year"), "prizeUSD": item.get("prize_usd"),
                    "apiUrl": item.get("api_url"), "sourceDiscipline": discipline}))
    if raw_count != expected:
        raise ValueError(f"OpenFrontiers count mismatch: {raw_count} != {expected}")
    return result(key, records, revision, raw_count, [
        "All API catalogue pages are imported, including solved, withdrawn and unassessed entries.",
        "Source rights are mixed. Statements, teasers, submissions and discussion text are not redistributed.",
        "The same mathematical question can occur in other imported catalogues; each provenance is retained rather than fuzzy-merged.",
        "OpenFrontiers source statuses and prize metadata are imported claims, not independent verification.",
    ], countUnit="catalogue entry", declaredTotal=expected, pageCount=page_count,
        unclassifiedDisciplines=dict(unknown_disciplines), urls=[SOURCES[key][1], "https://openfrontiers.vercel.app/api/v1/problems", "https://openfrontiers.vercel.app/api/v1/fields"])


def parse_shoal(sources: Path, snapshots: Path):
    key = "shoal"
    paths = sorted((snapshots / "shoal-pages").glob("[0-9][0-9][0-9].html"))
    if not paths:
        raise ValueError("No Shoal pages; use --fetch or supply a complete HTML snapshot")
    revision = snapshot_hash(paths)
    first = html.parse(str(paths[0]))
    tally_nodes = class_nodes(first, "ptally")
    match = re.search(r"([\d,]+) problems", text(tally_nodes[0]) if tally_nodes else "")
    if not match:
        raise ValueError("Shoal declared problem count not found")
    expected = int(match.group(1).replace(",", ""))
    domain_map = {"mathematics": ["mathematics"], "computer-science": ["computer-science"],
                  "physics-astronomy": ["physics", "astronomy"], "life-health": ["biology", "medicine"],
                  "earth-environment": ["earth-science"], "engineering-energy": ["engineering"]}
    records = []
    for index, path in enumerate(paths, 1):
        document = html.parse(str(path))
        next_links = [a.get("href") for a in document.xpath("//a[@href]") if text(a) == "Next"]
        if index < len(paths) and f"/problems?page={index + 1}" not in next_links:
            raise ValueError("Shoal pagination is not sequential")
        if index == len(paths) and next_links:
            raise ValueError("Shoal pagination incomplete: final page still has a next link")
        for article in class_nodes(document, "prow"):
            title_link = class_nodes(article, "prow-title")[0].xpath("./a")[0]
            url = urljoin(SOURCES[key][1], title_link.get("href"))
            identifier = urlparse(url).path.strip("/")
            facets: dict[str, list[str]] = defaultdict(list)
            for a in article.xpath('.//a[starts-with(@href,"/problems?")]'):
                for facet, values in parse_qs(urlparse(a.get("href")).query).items():
                    facets[facet].extend(values)
            source_status_nodes = class_nodes(article, "prow-said")
            raw_status = text(source_status_nodes[0].xpath("./b")[0]) if source_status_nodes else "No research status in catalogue listing"
            source_as_of = text(source_status_nodes[0]) if source_status_nodes else None
            progress = class_nodes(article, "prow-prog")
            originals = [a.get("href") for a in class_nodes(article, "prow-src-id")]
            kind = "benchmark" if "instances" in facets["structure"] else "research-agenda" if "agenda" in raw_status else "research-question"
            disciplines = unique(d for domain in facets["domain"] for d in domain_map.get(domain, []))
            editorial_classification = None
            if not disciplines and identifier == "cogito/yang-mills-blueprint":
                # This one source entry has no domain facet. Its title explicitly
                # identifies Yang–Mills existence and a Lean proof blueprint.
                disciplines = ["physics", "mathematics"]
                editorial_classification = "Yang–Mills existence / Lean blueprint, identified from the source title; the source has no domain facet."
            if not disciplines:
                raise ValueError(f"Shoal entry needs reviewed classification: {identifier}")
            records.append(make_record(key, identifier, text(title_link), url, revision,
                disciplines, fields=facets["topic"],
                tags=facets["type"] + facets["structure"] + facets["verify"], references=originals,
                kind=kind, status=normalize_historical_status(raw_status), source_status=raw_status, license_name="mixed or unspecified source terms",
                method="benchmark" if kind == "benchmark" else "external-review", metadata={
                    "sourceDomain": facets["domain"], "upstreamSources": facets["source"], "sourceStatusAsOf": source_as_of,
                    "sourceProgress": text(progress[0]) if progress else None, "sourceVerificationMethods": facets["verify"],
                    "repositoryUrl": url + ".git",
                    "editorialClassification": editorial_classification,
                }))
    if len(records) != expected:
        raise ValueError(f"Shoal count mismatch: {len(records)} != {expected}")
    return result(key, records, revision, len(records), [
        "All paginated problem listings are indexed. The search API is not used because its pagination repeated the first 100 entries.",
        "Source-reported progress and checked-instance counts do not mark the imported record verified or its research problem solved.",
        "Problem descriptions, files, agent instructions and repository contents retain their own rights and are linked only.",
        "Broad source domains can map to two catalogue disciplines; the original domain is retained for review.",
    ], countUnit="problem repository", declaredTotal=expected, pageCount=len(paths), sourceTally=text(tally_nodes[0]))


def parse_dream(sources: Path, snapshots: Path):
    key = "dream"
    paths = [snapshots / "dream-open.html", snapshots / "dream-closed.html"]
    paths += sorted((snapshots / "dream-closed-pages").glob("*.html"))
    registry_path = snapshots / "dream-sage-dream-registry.json"
    if registry_path.exists():
        paths.append(registry_path)
    revision = snapshot_hash(paths)
    records = []
    seen = set()
    next_links = []
    for path in paths:
        if path == registry_path:
            continue
        document = html.parse(str(path))
        archived = path.name != "dream-open.html"
        for article in document.xpath("//article"):
            title_links = article.xpath(".//h2/a[@href] | .//h3/a[@href]")
            if not title_links:
                continue
            a = title_links[0]
            url = a.get("href")
            if url in seen:
                continue
            seen.add(url)
            classes = article.get("class", "").split()
            identifier = next((c[5:] for c in classes if re.fullmatch(r"post-\d+", c)), urlparse(url).path.strip("/"))
            tags = [c.removeprefix("category-") for c in classes if c.startswith("category-")]
            tags += [c.removeprefix("tag-") for c in classes if c.startswith("tag-")]
            records.append(make_record(key, identifier, text(a), url, revision, ["biology", "medicine", "machine-learning"],
                fields=["biomedical-modeling"], tags=tags, kind="benchmark", status="archived" if archived else "ongoing",
                source_status="Past challenge" if archived else "Listed as open challenge", method="benchmark"))
        if archived:
            next_links = [a.get("href") for a in document.xpath("//a[@href]") if text(a) == "Next"]
    site_count = len(records)
    registry_count = 0
    if registry_path.exists():
        registry = json.loads(registry_path.read_text())
        if len(registry["hits"]) != registry["totalHits"]:
            raise ValueError("DREAM Sage registry pagination is incomplete")
        for hit in registry["hits"]:
            fields = {f["name"]: f.get("value") for f in hit["fields"]}
            communities = json.loads(fields.get("organizingCommunity", "[]"))
            if "DREAM" not in communities:
                raise ValueError("Non-DREAM record in filtered Sage registry snapshot")
            registry_count += 1
            raw_status = fields.get("status", "unknown")
            normalized_status = {"Closed": "archived", "Submissions open": "ongoing", "Registration open": "ongoing", "Coming soon": "candidate"}.get(raw_status, "unknown")
            url = fields.get("learnMoreLink") or "https://challenges.synapse.org/OpenChallenges"
            keywords = json.loads(fields.get("keywords", "[]"))
            record = make_record(key, f"sage-{hit['rowId']}", fields["title"], url, revision,
                ["biology", "medicine", "machine-learning"], fields=["biomedical-modeling"], tags=keywords,
                kind="benchmark", status=normalized_status, source_status=raw_status, method="benchmark",
                references=["https://challenges.synapse.org/OpenChallenges", "https://www.synapse.org/Synapse:syn71324868"],
                attribution="Sage Bionetworks OpenChallenges registry; DREAM organizers and challenge contributors.",
                metadata={"registry": "Sage Bionetworks OpenChallenges", "registryRowId": hit["rowId"],
                    "registryRowVersion": hit.get("rowVersion"), "organizingCommunity": communities,
                    "startDate": fields.get("startDate"), "endDate": fields.get("endDate"),
                    "startYear": fields.get("startYear"), "platform": fields.get("platform"),
                    "dataAccessType": fields.get("dataAccessType"), "dataLicense": fields.get("dataLicense"),
                    "submissionLicense": fields.get("submissionLicense"), "metadataCompletenessTier": fields.get("metadataCompletenessTier"),
                    "hasChallengeSpecificLink": bool(fields.get("learnMoreLink"))})
            # Same exact title is an explicit relationship, not a fuzzy merge.
            same_title = [r["id"] for r in records[:site_count] if r["title"] == record["title"]]
            if same_title:
                record["sourceMetadata"]["sameTitleCatalogueRecords"] = same_title
            records.append(record)
    complete = not next_links
    limitations = [
        "DREAM challenges are benchmark competitions, not a catalogue of proven-unsolved conjectures.",
        "Past challenge status means the competition is archived; it does not mean the scientific problem was solved.",
        "Challenge-specific data access and reuse terms remain with the organizer; no data, statements or submissions are bundled.",
    ]
    if not complete:
        limitations.append("The complete DREAM-tagged Sage registry is included when available. The separate DREAM website archive remains partial: its next archive page and WordPress API returned HTTP 403.")
    limitations.append("Registry rows and DREAM website appearances retain separate provenance and can describe the same challenge; this count is catalogue entries, not unique challenges. Upstream statuses can differ and are preserved.")
    return result(key, records, revision, len(records), limitations, complete=complete,
        countUnit="challenge catalogue entry", blockedUrls=next_links, coverage="complete" if complete else "partial",
        subcatalogues=[{"source": "Sage OpenChallenges DREAM-tagged registry", "importedCount": registry_count, "complete": registry_path.exists()},
                      {"source": "DREAM website", "importedCount": site_count, "complete": complete}],
        urls=[STATIC_SNAPSHOTS["dream-open.html"], STATIC_SNAPSHOTS["dream-closed.html"], "https://challenges.synapse.org/OpenChallenges", "https://www.synapse.org/Synapse:syn75465136"])


def extract_reference_urls(value: str) -> list[str]:
    return unique(u.rstrip(".,;:)]}") for u in re.findall(r'https?://[^\s<>"{}\\]+', value))


def parse_aim(sources: Path, snapshots: Path):
    key = "aim"
    repo = sources / "MColbrook__AIM"
    revision = git_revision(repo)
    catalogue = json.loads((repo / "catalogue.json").read_text())
    citation = yaml.safe_load((repo / "CITATION.cff").read_text())
    authors = [" ".join(filter(None, (a.get("given-names"), a.get("family-names")))) for a in citation.get("authors", [])]
    group_labels = {g["key"]: g["title"] for g in catalogue["groups"]}
    base = f"https://github.com/MColbrook/AIM/blob/{revision}/"
    entries = []
    for group in catalogue["groups"]:
        path = f"data/{group['key']}.json"
        entries.extend(("active", group["key"], path, d) for d in json.loads((repo / path).read_text()))
    for section in ("retired", "cut", "editorial_archive", "further_archive"):
        entries.extend((section, d.get("group"), "catalogue.json", d) for d in catalogue.get(section, []))
    records = []
    missing_paths = 0
    counts = Counter()
    status_map = {"Open": "open", "Partially resolved": "partially-solved", "Solved": "solved",
                  "Lean verified": "proved", "Solution claimed": "claimed-solved", "Counterexample": "disproved"}
    for section, group, index_path, entry in entries:
        counts[section] += 1
        raw_id = entry.get("id") or entry.get("source_key")
        if not raw_id:
            raise ValueError("AIM entry has neither a numeric ID nor a source key")
        # Editorial replacements reuse numeric IDs; historical metadata must not
        # overwrite the different mathematical target currently occupying that ID.
        source_id = raw_id if section in ("active", "retired") else f"{section}-{raw_id}"
        problem_path = entry.get("file") or entry.get("record")
        exists = bool(problem_path and (repo / problem_path).is_file())
        if problem_path and not (repo / problem_path).resolve().is_relative_to(repo.resolve()):
            raise ValueError("AIM entry contains a path outside the source repository")
        if not exists:
            missing_paths += 1
        statement_text = (repo / problem_path).read_text() if exists else ""
        refs = extract_reference_urls(statement_text)
        for field in ("proof", "review", "verification_record"):
            value = entry.get(field)
            if value:
                refs.append(value if value.startswith("https://") or value.startswith("http://") else base + value if (repo / value).is_file() else base + index_path)
        url = base + (problem_path if exists else index_path)
        raw_status = entry.get("status", "unknown")
        metadata = {
            "numericId": entry.get("id"), "upstreamSourceKey": entry.get("source_key"), "catalogueSection": section,
            "group": group, "area": entry.get("area"), "lastReviewed": entry.get("last_checked"),
            "sourcePath": problem_path, "sourceIndexPath": index_path, "statementFileAvailable": exists,
            "outcome": entry.get("outcome"), "originalFile": entry.get("original_file"),
            "replacement": entry.get("replacement"), "archiveDate": entry.get("archived_on") or entry.get("cut_date"),
            "reviewUrl": entry.get("review"), "sourceVerificationLabel": raw_status if "Lean" in raw_status else None,
            "formalizationReadiness": "precise-source-statement" if exists else "metadata-only",
            "currentProblemWithSameNumericId": f"ext-aim-{raw_id}" if section in ("cut", "editorial_archive") else None,
        }
        if entry.get("proof", "").endswith(".lean"):
            metadata["leanArtifactUrl"] = entry["proof"] if entry["proof"].startswith("https://") else base + entry["proof"]
        record = make_record(key, source_id, entry["title"], url, revision, ["mathematics"],
            fields=[group_labels.get(group), entry.get("area")], tags=[section], authors=authors, references=refs,
            status=status_map.get(raw_status, "unknown"), source_status=raw_status,
            method="lean" if "Lean" in raw_status else "external-review", metadata=metadata,
            attribution="AIM — Open Applied Problems; Steve Brunton, Matthew J. Colbrook, Maarten V. de Hoop, George Stepaniants, Alex Townsend, Rachel Ward; individual problem and proof authors retain their rights.")
        if metadata.get("leanArtifactUrl"):
            record["formalization"] = {"language": "Lean 4", "availability": "proof",
                "files": [{"path": urlparse(metadata["leanArtifactUrl"]).path.rsplit("/", 1)[-1],
                           "url": metadata["leanArtifactUrl"], "role": "solution"}],
                "targets": [], "scope": "not-assessed", "review": "unreviewed"}
        partial_package = repo / "research/lean/114"
        if section == "active" and raw_id == "114" and (partial_package / "formalization.yaml").is_file():
            formal = yaml.safe_load((partial_package / "formalization.yaml").read_text())
            main_results = formal.get("status", {}).get("main_results", [])
            formal_files = []
            selected_paths = set(r["file"] for r in main_results)
            selected_paths.update(p.name for p in partial_package.glob("*Challenge.lean"))
            selected_paths.update(["formalization.yaml", "lean-toolchain", "lake-manifest.json", "lakefile.toml", "LICENSE"])
            for relative in sorted(selected_paths):
                file_path = partial_package / relative
                if not file_path.is_file() or not file_path.resolve().is_relative_to(partial_package.resolve()):
                    raise ValueError(f"Invalid AIM 114 formalization file: {relative}")
                full_path = file_path.relative_to(repo).as_posix()
                role = "statement" if "Challenge" in relative else "solution" if relative.endswith(".lean") else "metadata"
                formal_files.append({"path": full_path, "url": base + full_path, "role": role,
                                     "sha256": hashlib.sha256(file_path.read_bytes()).hexdigest()})
            record["formalization"] = {"language": "Lean 4", "availability": "proof", "files": formal_files,
                "targets": [{"declaration": r["declaration"], "role": "supporting-result"} for r in main_results],
                "toolchain": (partial_package / "lean-toolchain").read_text().strip(),
                "scope": "selected-statements", "review": "unreviewed"}
            metadata["formalizationReadiness"] = "partial-lean-supporting-results"
            metadata["leanArtifactLicense"] = formal.get("project", {}).get("license")
            metadata["formalizationScopeNote"] = "Supporting blocks only; these Lean declarations do not prove or refute the full source question."
        records.append(record)
    return result(key, records, revision, len(entries), [
        "All active, retired, cut and editorial/further archive metadata entries are included, with distinct IDs where an editorial replacement reused a number.",
        "No repository-wide content licence was found. Licences in schema and verification-tool subdirectories do not license the problem statements; statements are linked only.",
        "Some archived records refer to local directories not published in Git. Their committed catalogue metadata remains linked, with statementFileAvailable=false.",
        "Source labels such as Solved and Lean verified are retained as attributed statuses. This import did not review proofs, compile Lean, or elevate AI mathematical audits into human peer review.",
        "AIM here is the authors' Open Applied Problems project, not the American Institute of Mathematics.",
    ], countUnit="current or historical catalogue target", sections=dict(counts), missingStatementFiles=missing_paths,
        licenseEvidence="No root licence; scoped licences only in docs/lean/schema, research/lean/114 and tools/lean.")


def parse_lpbench(sources: Path, snapshots: Path):
    key = "lpbench"
    repo = sources / "lp-bench__lp-bench"
    revision = git_revision(repo)
    path = "ProofBench/DATABASE/Database.json"
    data = json.loads((repo / path).read_text())
    base = f"https://github.com/lp-bench/lp-bench/blob/{revision}/"
    toolchain = (repo / "lean-toolchain").read_text().strip()
    packages = json.loads((repo / "lake-manifest.json").read_text())["packages"]
    mathlib_revision = next(p["rev"] for p in packages if p["name"] == "mathlib")
    records = []
    categories = Counter()
    negation_files = 0
    for item in data:
        identifier = "P" + str(item["id"]).zfill(3)
        statement_path = f"ProofBench/PROBLEMS/{identifier}/{identifier}.lean"
        negation_path = f"ProofBench/PROBLEMS/{identifier}/{identifier}_DISPROVE.lean"
        code = (repo / statement_path).read_text()
        has_negation = (repo / negation_path).is_file()
        is_open = item["difficulty"] == "Open"
        if has_negation != is_open:
            raise ValueError(f"LPBench category/negation mismatch: {identifier}")
        negation_files += int(has_negation)
        calibration = item["difficulty"].startswith("Calibration") or item["difficulty"] == "Undergraduate"
        category = "open" if is_open else "calibration" if calibration else "literature"
        categories[category] += 1
        # The record is a proving benchmark when the source says the mathematical
        # result is known. A sorry is a missing benchmark proof, not evidence that
        # the mathematical question remains open.
        research_status = "open" if is_open else "disproved" if identifier in {"P001", "P004", "P008"} else "proved"
        informal = "\n".join(item.get("informal_statement", []))
        refs = [base + path, base + statement_path, "https://doi.org/10.5281/zenodo.24195212"]
        refs.extend(extract_reference_urls(informal))
        if has_negation:
            refs.append(base + negation_path)
        source_status = f"{category}: {item['difficulty']}"
        if identifier in {"P001", "P004", "P008"}:
            source_status += "; source reports original conjecture refuted; current target is its negation"
        record = make_record(key, identifier, item["name"], base + statement_path, revision,
            ["mathematics"] + (["computer-science"] if re.search(r"\b68[A-Z]", item.get("msc", "")) else []),
            fields=[item.get("msc")], tags=["lean4", category], references=refs,
            authors=["Vaibhav Bajpai", "Nathan Bowler", "Johannes Carmesin", "Jinghua Groppe", "Sven Groppe", "Utku Okur"],
            kind="research-question" if is_open else "benchmark", status=research_status, source_status=source_status,
            method="lean", metadata={
                "category": category, "difficulty": item["difficulty"], "msc": item.get("msc"),
                "sourcePath": statement_path, "databasePath": path, "leanToolchain": toolchain,
                "formalizationReadiness": "lean-statement", "leanArtifactUrl": base + statement_path,
                "negationArtifactUrl": base + negation_path if has_negation else None,
                "declarations": re.findall(r"(?m)^\s*(?:theorem|lemma)\s+([^\s:(]+)", code),
                "statementSha256": hashlib.sha256(code.encode()).hexdigest(),
                "imports": re.findall(r"(?m)^\s*import\s+([^\s]+)", code),
                "permittedAxioms": item.get("permitted_axioms"),
                "statementDirection": "negation of original conjecture" if identifier in {"P001", "P004", "P008"} else "source target",
                "referenceProofsPublic": False,
            })
        formal_files = []
        pending_paths = [(statement_path, "statement")]
        if has_negation:
            pending_paths.append((negation_path, "statement"))
        pending_paths += [(context, "metadata") for context in (path, "lean-toolchain", "lake-manifest.json", "lakefile.toml")]
        included_paths = set()
        while pending_paths:
            relative, role = pending_paths.pop(0)
            if relative in included_paths:
                continue
            included_paths.add(relative)
            file_path = repo / relative
            if not file_path.is_file() or not file_path.resolve().is_relative_to(repo.resolve()):
                raise ValueError(f"Invalid LPBench context file: {relative}")
            formal_files.append({"path": relative, "url": base + relative, "role": role,
                                 "sha256": hashlib.sha256(file_path.read_bytes()).hexdigest()})
            if file_path.suffix == ".lean":
                for module in re.findall(r"(?m)^\s*import\s+([^\s]+)", file_path.read_text()):
                    imported_path = module.replace(".", "/") + ".lean"
                    if (repo / imported_path).is_file():
                        pending_paths.append((imported_path, "definitions"))
        targets = [{"declaration": d, "role": "statement"} for d in record["sourceMetadata"]["declarations"]]
        if has_negation:
            negation_code = (repo / negation_path).read_text()
            targets += [{"declaration": d, "role": "negation"} for d in re.findall(r"(?m)^\s*(?:theorem|lemma)\s+([^\s:(]+)", negation_code)]
        record["formalization"] = {"language": "Lean 4", "availability": "statement", "files": formal_files,
            "targets": targets, "toolchain": toolchain, "libraryRevision": mathlib_revision,
            "scope": "not-assessed", "review": "unreviewed"}
        records.append(record)
    actual_problem_dirs = {p.name for p in (repo / "ProofBench/PROBLEMS").iterdir() if p.is_dir() and re.fullmatch(r"P\d{3}", p.name)}
    if actual_problem_dirs != {r["sourceId"] for r in records}:
        raise ValueError("LPBench database IDs do not reconcile with the problem directories")
    return result(key, records, revision, len(data), [
        "Every database problem and its statement path is indexed; all open entries have a linked negation statement.",
        "Open research, literature reproduction, and calibration tasks are distinguished. A sorry placeholder does not make a known theorem an open research problem.",
        "No source-wide reuse licence was found; the exact Lean and informal statements are linked rather than copied.",
        "The source keeps reference proofs and theorem-sandwich checks private. This import did not compile Lean, run Comparator, inspect hidden proofs, or independently check reported recent resolutions.",
        "Some legacy informal summaries describe earlier targets; pinned current Lean statement links and the source's correction notes take priority.",
    ], countUnit="formalized problem", categories=dict(categories), negationStatementCount=negation_files,
        leanToolchain=toolchain, databasePath=path, licenseEvidence="No LICENSE/COPYING file or licence notice found in the repository snapshot.")


def parse_nla(sources: Path, snapshots: Path):
    key = "nla"
    repo = sources / "ajt60gaibb__OpenProblemsInNLA"
    revision = git_revision(repo)
    tracked = set(subprocess.check_output(["git", "-C", str(repo), "ls-tree", "-r", "--name-only", revision], text=True).splitlines())
    registry = json.loads((repo / "problem_ids.json").read_text())
    base = f"https://github.com/ajt60gaibb/OpenProblemsInNLA/blob/{revision}/"
    records, notices = [], {}
    project_count = statement_count = copied_challenges = 0
    status_map = {"Open": "open", "Partially resolved": "partially-solved", "Solved": "solved",
                  "Lean verified": "solved", "Solution claimed": "claimed-solved"}

    def field(markdown: str, name: str) -> str:
        match = re.search(r"(?m)^\*\*" + re.escape(name) + r":\*\*\s*([^\r\n]+)", markdown)
        return clean(match.group(1)) if match else ""

    def local(path: str) -> Path:
        file = repo / path
        if path not in tracked or not file.resolve().is_relative_to(repo.resolve()):
            raise ValueError(f"Untracked or unsafe NLA source path: {path}")
        if not file.is_file():
            raise ValueError(f"NLA sparse checkout is missing {path}; include canonical README, lean projects and docs/lean/statements metadata")
        return file

    for identifier, readme_path in sorted(registry.items()):
        markdown = local(readme_path).read_text()
        heading = re.search(r"(?m)^#\s+(.+)$", markdown)
        if not heading:
            raise ValueError(f"Missing NLA problem title: {identifier}")
        title = re.sub(r"^" + re.escape(identifier) + r"\s*[—–:-]\s*", "", heading.group(1))
        raw_status = field(markdown, "Status")
        if raw_status not in status_map:
            raise ValueError(f"Unrecognized NLA status for {identifier}: {raw_status}")
        category = readme_path.split("/")[0]
        problem_dir = readme_path.rsplit("/", 1)[0]
        project_dir = problem_dir + "/lean"
        project_metadata_path = project_dir + "/formalization.yaml"
        shared_metadata_path = f"docs/lean/statements/{identifier}/statement.json"
        source_files, targets, pending = [], [], []
        refs = extract_reference_urls(markdown)
        copied_statement, licence = "", "unspecified"
        formal_authors, project_scope, toolchain, library_revision = [], None, None, None
        has_project = project_metadata_path in tracked
        has_shared_statement = shared_metadata_path in tracked
        if has_project:
            project_count += 1
            project = yaml.safe_load(local(project_metadata_path).read_text())
            project_licence = project.get("project", {}).get("license", "unspecified")
            formal_authors = project.get("project", {}).get("authors", [])
            project_scope = project.get("status", {}).get("scope", "")
            pending.append((project_metadata_path, "metadata", project_dir))
            for target in project.get("status", {}).get("main_results", []):
                targets.append({"declaration": target["declaration"], "role": "source-result"})
                pending.append((project_dir + "/" + target["file"], "solution", project_dir))
            challenge_path = project_dir + "/Challenge.lean"
            if challenge_path in tracked:
                pending.append((challenge_path, "statement", project_dir))
            notice_path = project_dir + "/LICENSE"
            # The original prose has no blanket licence. Copy only the complete
            # Lean challenge file inside an explicitly Apache-licensed project.
            if project_licence == "Apache-2.0" and notice_path in tracked and challenge_path in tracked:
                notice = local(notice_path).read_text()
                if "Apache License" not in notice or "Version 2.0" not in notice:
                    raise ValueError(f"NLA licence metadata and licence file disagree: {identifier}")
                licence = "Apache-2.0"
                copied_statement = local(challenge_path).read_text()
                copied_challenges += 1
                notice_hash = hashlib.sha256(notice.encode()).hexdigest()
                notices.setdefault(notice_hash, {"license": licence, "text": notice, "sourceFiles": []})["sourceFiles"].append(base + notice_path)
                pending.append((notice_path, "metadata", project_dir))
            for name in ("lean-toolchain", "lake-manifest.json", "lakefile.toml", "comparator.json"):
                path = project_dir + "/" + name
                if path in tracked:
                    pending.append((path, "metadata", project_dir))
                    if name == "lean-toolchain":
                        toolchain = local(path).read_text().strip()
                    elif name == "lake-manifest.json":
                        dependencies = json.loads(local(path).read_text()).get("packages", [])
                        library_revision = next((p.get("rev") for p in dependencies if p.get("name") == "mathlib"), None)
        if has_shared_statement:
            statement_count += 1
            shared = json.loads(local(shared_metadata_path).read_text())
            if shared["id"] != identifier or shared["canonical_readme"] != readme_path:
                raise ValueError(f"NLA statement registry identity mismatch: {identifier}")
            shared_path = "lean-statements/" + shared["module"].replace(".", "/") + ".lean"
            pending.extend([(shared_metadata_path, "metadata", "lean-statements"),
                            (shared_path, "statement", "lean-statements")])
            targets.append({"declaration": shared["declaration"], "role": "statement-definition"})
            for name in ("lean-toolchain", "lake-manifest.json", "lakefile.toml"):
                path = "lean-statements/" + name
                pending.append((path, "metadata", "lean-statements"))
                if toolchain is None and name == "lean-toolchain":
                    toolchain = local(path).read_text().strip()
                if library_revision is None and name == "lake-manifest.json":
                    dependencies = json.loads(local(path).read_text()).get("packages", [])
                    library_revision = next((p.get("rev") for p in dependencies if p.get("name") == "mathlib"), None)
        included = set()
        while pending:
            path, role, project_root = pending.pop(0)
            if path in included:
                continue
            included.add(path)
            file = local(path)
            source_files.append({"path": path, "url": base + path, "role": role,
                                 "sha256": hashlib.sha256(file.read_bytes()).hexdigest()})
            if file.suffix == ".lean":
                for module in re.findall(r"(?m)^\s*import\s+([^\s]+)", file.read_text()):
                    relative = module.replace(".", "/") + ".lean"
                    for candidate in (project_root + "/" + relative, "lean-statements/" + relative):
                        if candidate in tracked:
                            pending.append((candidate, "definitions", project_root if candidate.startswith(project_root + "/") else "lean-statements"))
                            break
        # Keep immutable external formal artifacts visible for entries whose proof
        # lives in an author/release repository. Unpinned links remain references.
        external_lean = [u for u in refs if ".lean" in u and re.search(r"github\.com/[^/]+/[^/]+/(?:blob|tree)/[0-9a-f]{40}/", u)]
        for url in external_lean:
            if not any(f["url"] == url for f in source_files):
                relative = "/".join(urlparse(url).path.split("/")[5:])
                source_files.append({"path": relative, "url": url, "role": "context"})
        record = make_record(key, identifier, title, base + readme_path, revision,
            ["mathematics"] + (["computer-science"] if category == "arithmetic-and-complexity" else []),
            statement=copied_statement, fields=["numerical-linear-algebra", category, field(markdown, "Topic")],
            tags=[field(markdown, "Difficulty"), field(markdown, "Importance")], references=refs + [base + "problem_ids.json"],
            status=status_map[raw_status], source_status=raw_status, license_name=licence,
            method="lean" if source_files else "external-review", metadata={
                "sourcePath": readme_path, "category": category, "lastReviewed": field(markdown, "Last checked"),
                "difficulty": field(markdown, "Difficulty"), "importance": field(markdown, "Importance"),
                "sourceVerificationLabel": raw_status, "formalizationAuthors": formal_authors,
                "hasCanonicalLeanProject": has_project, "hasRegisteredLeanStatement": has_shared_statement,
                "statementSourcePath": project_dir + "/Challenge.lean" if copied_statement else None,
                "proseRedistributed": False,
            }, attribution="OpenProblemsInNLA; Alex Townsend and contributors; original mathematical and formalization authors are credited on the canonical problem page and in the linked project metadata.")
        if copied_statement:
            record["statement"] = copied_statement  # Preserve the licensed file byte-for-byte in UTF-8.
            record["statementFormat"] = "lean"
            record["rights"]["scope"] = "The copied Lean challenge file only; the original problem prose is linked, not redistributed."
            record["rights"]["licenseEvidence"] = base + project_dir + "/LICENSE"
        if source_files:
            scope = "selected-statements" if project_scope and re.search(r"\bpartial\b|supporting (?:results|blocks)|selected (?:results|statements)", str(project_scope), re.I) else "not-assessed"
            formalization = {"language": "Lean 4", "availability": "proof" if has_project or raw_status == "Lean verified" else "statement",
                "files": source_files, "targets": targets, "scope": scope, "review": "unreviewed"}
            if toolchain:
                formalization["toolchain"] = toolchain
            if library_revision:
                formalization["libraryRevision"] = library_revision
            record["formalization"] = formalization
        records.append(record)
    return result(key, records, revision, len(registry), [
        "All permanent IDs in problem_ids.json are included, including solved and claimed-solved targets; proof-audit copies are not counted as new problems.",
        "Original README and TeX prose has no blanket reuse licence and is linked. Complete Lean challenge files are copied only when their project declares Apache-2.0 and carries its matching licence text.",
        "Source labels such as Lean verified describe upstream evidence. This importer did not execute Lean, Comparator, numerical checks or upstream scripts, and did not independently certify source-to-theorem correspondence.",
        "A formal statement definition does not prove the question. Challenge files deliberately contain proof placeholders, while proof and definition context is linked separately.",
        "Lean-verified resolutions can be affirmative or counterexamples; their normalized research status is solved rather than automatically asserting the original conjecture true.",
        "Immutable external Lean links are retained as context. Dependencies, large proof archives and duplicated verification snapshots remain upstream.",
    ], countUnit="permanent problem ID", canonicalLeanProjects=project_count, registeredLeanStatements=statement_count,
        copiedLicensedChallengeFiles=copied_challenges, licenseNotices=notices,
        sparseCheckoutSupported=True, registryPath="problem_ids.json")


PARSERS = {
    "openproblems-bio": parse_openproblems, "matbench-discovery": parse_matbench,
    "miplib2017": parse_miplib, "dream": parse_dream,
    "iahs23": lambda s, h: parse_agenda("iahs23", s, h),
    "plant100": lambda s, h: parse_agenda("plant100", s, h),
    "nsucrypto": parse_nsucrypto, "colt2025": parse_colt,
    "openfrontiers": parse_openfrontiers, "shoal": parse_shoal, "iqoqi": parse_iqoqi,
    "aim": parse_aim, "lpbench": parse_lpbench,
    "nla": parse_nla,
}


class SnapshotFetcher:
    """Public, read-only downloads with resume and conservative per-host pacing."""
    def __init__(self):
        self.last_request: dict[str, float] = {}

    def fetch(self, url: str, path: Path | None, interval: float = 1.0, body: dict[str, Any] | None = None) -> bytes:
        if path is not None and path.exists():
            return path.read_bytes()
        host = urlparse(url).netloc
        if path is not None:
            path.parent.mkdir(parents=True, exist_ok=True)
        for attempt in range(4):
            delay = interval - (time.monotonic() - self.last_request.get(host, 0))
            if delay > 0:
                time.sleep(delay)
            self.last_request[host] = time.monotonic()
            try:
                headers = {"User-Agent": "OpenResearchCatalogue/1.0 (public metadata importer)"}
                if body is not None:
                    headers["Content-Type"] = "application/json"
                request = Request(url, data=json.dumps(body).encode() if body is not None else None, headers=headers)
                with urlopen(request, timeout=45) as response:
                    payload = response.read()
                if path is not None:
                    temporary = path.with_suffix(path.suffix + ".tmp")
                    temporary.write_bytes(payload)
                    os.replace(temporary, path)
                return payload
            except HTTPError as error:
                if error.code not in (429, 500, 502, 503, 504) or attempt == 3:
                    raise
                retry_after = error.headers.get("Retry-After", "")
                try:
                    delay = float(retry_after)
                except ValueError:
                    try:
                        date = email.utils.parsedate_to_datetime(retry_after)
                        delay = max(0, (date - dt.datetime.now(dt.timezone.utc)).total_seconds())
                    except (TypeError, ValueError):
                        delay = 5 * (2 ** attempt)
                # Do not silently hammer a service that asks for a long pause.
                if delay > 60:
                    raise RuntimeError(f"{host} requested Retry-After {delay:.0f}s; rerun after that interval to resume") from error
                time.sleep(max(interval, delay))
            except (URLError, TimeoutError):
                if attempt == 3:
                    raise
                time.sleep(5 * (2 ** attempt))
        raise RuntimeError("Unreachable download retry state")


def fetch_sage_dream_registry(fetcher: SnapshotFetcher, root: Path) -> None:
    """Query the public registry used by Sage's own OpenChallenges page.

    POST starts a read-only search job; it does not create or alter catalogue data.
    The API caps responses at 100 hits, so counts and offsets are checked explicitly.
    """
    target = root / "dream-sage-dream-registry.json"
    if target.exists():
        return
    endpoint = "https://repo-prod.prod.sagebase.org/repo/v1/search/query/async/"
    hits, offset, expected = [], 0, None
    pages = root / "dream-sage-query-pages"
    pages.mkdir(parents=True, exist_ok=True)
    while expected is None or offset < expected:
        cached = pages / f"{offset:05d}.json"
        if cached.exists():
            page = json.loads(cached.read_text())
        else:
            query = {"concreteType": "org.sagebionetworks.repo.model.search.table.SearchIndexQuery",
                     "searchIndexId": "syn75465136", "searchQuery": {
                         "query": {"terms": {"organizingCommunity": ["DREAM"]}}, "size": 100, "from": offset},
                     "responseParts": ["HITS", "TOTAL_HITS", "SELECT_COLUMNS"]}
            start = json.loads(fetcher.fetch(endpoint + "start", None, body=query))
            for attempt in range(20):
                response = fetcher.fetch(endpoint + "get/" + start["token"], None, interval=2)
                page = json.loads(response)
                if "hits" in page:
                    cached.write_bytes(response)
                    break
            else:
                raise RuntimeError("Sage public search is still pending; rerun to resume cached result pages")
        if expected is not None and page["totalHits"] != expected:
            raise ValueError("Sage registry changed during pagination; reacquire a consistent snapshot")
        expected = page["totalHits"]
        if not page["hits"] and offset < expected:
            raise ValueError("Sage returned an empty page before its declared total")
        hits.extend(page["hits"])
        offset += len(page["hits"])
    if len({h["rowId"] for h in hits}) != expected:
        raise ValueError("Sage registry page IDs do not reconcile")
    target.write_text(json.dumps({"totalHits": expected, "hits": hits}, ensure_ascii=False) + "\n")


def fetch_snapshots(root: Path, selected: list[str], sources_root: Path | None = None) -> None:
    fetcher = SnapshotFetcher()
    for key in selected:
        for filename in SNAPSHOTS_BY_SOURCE.get(key, []):
            fetcher.fetch(STATIC_SNAPSHOTS[filename], root / filename)
        if key == "openproblems-bio":
            path = root / "openproblems-licenses.json"
            notices = json.loads(path.read_text()) if path.exists() else {}
            source = (sources_root or root.parent) / "openproblems-bio__results"
            repositories = {"/".join(json.loads(p.read_text())["repository"].split("/")[:5]) for p in source.glob("*/*/task_info.json")}
            for repository in sorted(repositories):
                if repository in notices:
                    continue
                url = repository.replace("https://github.com/", "https://raw.githubusercontent.com/") + "/main/LICENSE"
                try:
                    notice = fetcher.fetch(url, None).decode()
                except HTTPError as error:
                    if error.code == 404:
                        continue  # Only selected, redistributed tasks require a notice.
                    raise
                notices[repository] = {"url": url, "text": notice}
                path.write_text(json.dumps(notices, ensure_ascii=False, indent=2) + "\n")
        elif key == "openfrontiers":
            base = "https://openfrontiers.vercel.app/api/v1/problems?per_page=100&page="
            first = json.loads(fetcher.fetch(base + "1", root / "openfrontiers-pages/001.json", 2.2))
            for page in range(2, first["meta"]["page_count"] + 1):
                fetcher.fetch(base + str(page), root / f"openfrontiers-pages/{page:03d}.json", 2.2)
        elif key == "shoal":
            page, url = 1, SOURCES[key][1]
            while True:
                payload = fetcher.fetch(url, root / f"shoal-pages/{page:03d}.html")
                document = html.fromstring(payload)
                next_links = [a.get("href") for a in document.xpath("//a[@href]") if text(a) == "Next"]
                if not next_links:
                    break
                url = urljoin(url, next_links[0])
                if urlparse(url).netloc != "shoal.club":
                    raise ValueError("Unexpected Shoal pagination host")
                page += 1
        elif key == "dream":
            fetch_sage_dream_registry(fetcher, root)
            # Follow only the explicitly advertised public archive navigation.
            document = html.parse(str(root / "dream-closed.html"))
            page = 2
            while True:
                links = [a.get("href") for a in document.xpath("//a[@href]") if text(a) == "Next"]
                if not links:
                    break
                if urlparse(links[0]).netloc != "dreamchallenges.org":
                    raise ValueError("Unexpected DREAM pagination host")
                try:
                    payload = fetcher.fetch(links[0], root / f"dream-closed-pages/{page:03d}.html")
                except HTTPError as error:
                    if error.code == 403:
                        break  # The resulting manifest explicitly declares partial coverage.
                    raise
                document = html.fromstring(payload)
                page += 1


def write_output(output: Path, key: str, records: list[dict[str, Any]], manifest: dict[str, Any]) -> dict[str, Any]:
    output.mkdir(parents=True, exist_ok=True)
    records.sort(key=lambda record: record["id"])
    payload = "".join(json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n" for record in records).encode()
    target = output / f"{key}.jsonl.gz"
    temporary = target.with_suffix(".gz.tmp")
    with temporary.open("wb") as raw:
        with gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0) as stream:
            stream.write(payload)
    os.replace(temporary, target)
    manifest["dataFile"] = target.name
    manifest["dataSha256"] = hashlib.sha256(target.read_bytes()).hexdigest()
    manifest["uncompressedSha256"] = hashlib.sha256(payload).hexdigest()
    path = output / f"{key}.manifest.json"
    temp_manifest = path.with_suffix(".json.tmp")
    temp_manifest.write_text(json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    os.replace(temp_manifest, path)
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources-root", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--snapshots-root", type=Path)
    parser.add_argument("--source", choices=sorted(SOURCES), action="append")
    parser.add_argument("--fetch", action="store_true", help="Fetch missing public HTTP snapshots; cached files are never overwritten")
    args = parser.parse_args()
    snapshots = args.snapshots_root or args.sources_root / "external-snapshots"
    selected = args.source or list(SOURCES)
    if args.fetch:
        fetch_snapshots(snapshots, selected, args.sources_root)
    for key in selected:
        records, manifest = PARSERS[key](args.sources_root, snapshots)
        write_output(args.output_dir, key, records, manifest)
        print(json.dumps({k: manifest[k] for k in ("sourceKey", "rawCount", "importedCount", "complete")}, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
