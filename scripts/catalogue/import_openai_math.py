#!/usr/bin/env python3
"""Index documented OpenAI result families without executing upstream code.

Requires PyYAML. Reads committed Git objects, including in --no-checkout clones.
The complete upstream tree is preserved by a separately registered Git submodule;
this adapter copies a manageable set of documented statement and solution files.
"""
from __future__ import annotations

import argparse
from collections import Counter
import gzip
import hashlib
import html
import json
from pathlib import Path, PurePosixPath
import posixpath
import re
import subprocess
from typing import Any
from urllib.parse import quote

import yaml

SOURCES = {"openai-math": {"repository": "openai/math", "label": "OpenAI Mathematics Results",
                          "url": "https://github.com/openai/math"}}
KEY = "openai-math"
REPOSITORY = "https://github.com/openai/math"
ROOT = Path(__file__).resolve().parents[2]
CORPUS_PREFIX = "corpus/solved/openai-math"
COPY_LIMIT = 2_000_000
TOTAL_COPY_LIMIT = 80_000_000


class GitSource:
    """Read the pinned Git tree and blobs, never its executable configuration."""
    def __init__(self, path: Path):
        self.path = path
        self.revision = subprocess.check_output(["git", "-C", str(path), "rev-parse", "HEAD"], text=True).strip()
        if not re.fullmatch(r"[a-f0-9]{40,64}", self.revision):
            raise ValueError("Invalid source revision")
        tree = subprocess.check_output(["git", "-C", str(path), "ls-tree", "-rz", "--full-tree", self.revision])
        self.files = {}
        for item in tree.split(b"\0"):
            if not item:
                continue
            metadata, name = item.split(b"\t", 1)
            mode, kind, sha = metadata.decode().split()
            if kind == "blob":
                self.files[name.decode()] = {"mode": mode, "gitBlob": sha}
        self.batch = subprocess.Popen(["git", "-C", str(path), "cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        if self.batch.stdin:
            self.batch.stdin.close()
        if self.batch.stdout:
            self.batch.stdout.close()
        self.batch.wait()

    def read(self, path: str) -> bytes:
        if path not in self.files or self.files[path]["mode"] not in {"100644", "100755"}:
            raise ValueError(f"Source is not a regular committed file: {path}")
        if "\n" in path or "\r" in path or ".." in PurePosixPath(path).parts or path.startswith("/"):
            raise ValueError(f"Unsafe source path: {path}")
        assert self.batch.stdin and self.batch.stdout
        self.batch.stdin.write(f"{self.revision}:{path}\n".encode())
        self.batch.stdin.flush()
        header = self.batch.stdout.readline().decode().split()
        if len(header) != 3 or header[1] != "blob":
            raise ValueError(f"Missing Git blob: {path}")
        value = self.batch.stdout.read(int(header[2]))
        if len(value) != int(header[2]) or self.batch.stdout.read(1) != b"\n":
            raise ValueError(f"Incomplete Git blob: {path}")
        return value

    def text(self, path: str) -> str:
        return self.read(path).decode("utf-8")

    def url(self, path: str, *, tree: bool = False) -> str:
        return f"{REPOSITORY}/{'tree' if tree else 'blob'}/{self.revision}/{quote(path, safe='/')}"


def prose(value: str) -> str:
    """Remove source table markup without executing or trusting it as HTML."""
    value = re.sub(r"<sup>(.*?)</sup>", r"^{\1}", value, flags=re.S)
    value = re.sub(r"<sub>(.*?)</sub>", r"_{\1}", value, flags=re.S)
    value = re.sub(r"<[^>]*>", "", value)
    return html.unescape(value).replace("$`", "$").replace("`$", "$").strip()


def families_from_contents(contents: str) -> list[dict[str, Any]]:
    """One record per documented family, with every manuscript retained."""
    families = []
    for block in re.findall(r"<td>(.*?)</td>", contents, flags=re.S):
        block = block.strip()
        header = re.match(r'(?:<a\b[^>]*></a>\s*)?\*\*(\d{3})\.\s*(.*?)\*\*\s*(.*)', block, re.S)
        if header:
            identifier, title, summary = header.groups()
            families.append({"familyId": identifier, "title": prose(title).rstrip("."),
                             "summary": prose(re.sub(r"\s*\(\[Lean\]\(lean/docs/\d+\.md\)\)\s*$", "", summary)),
                             "manuscripts": []})
            continue
        manuscript = re.match(r"&emsp;\[(.+?)\]\((preprints/[^\n]+?\.pdf)\)\s*(.*)", block, re.S)
        if manuscript and families:
            title, path, abstract = manuscript.groups()
            families[-1]["manuscripts"].append({"title": prose(title), "path": path, "abstract": prose(abstract)})
            continue
        raise ValueError(f"Unrecognized manuscript-map block: {block[:100]!r}")
    declared = re.search(r"\*\*(\d+) manuscripts covering (\d+) result families\.\*\*", contents)
    if not declared:
        raise ValueError("Source manuscript-map count declaration missing")
    papers = [p for family in families for p in family["manuscripts"]]
    if len(families) != int(declared[2]) or len(papers) != int(declared[1]):
        raise ValueError("Extracted family/manuscript counts differ from the source declaration")
    if len({f["familyId"] for f in families}) != len(families) or len({p["path"] for p in papers}) != len(papers):
        raise ValueError("Duplicate family or manuscript identifiers")
    if any(not f["manuscripts"] for f in families):
        raise ValueError("Family has no documented manuscript")
    return families


def family_subjects(overview: str) -> dict[str, str]:
    section = None
    result = {}
    for match in re.finditer(r"\\cataloguesection\{([^{}]+)\}\{\d+\}|\\resultentry\{(\d{3})\}", overview):
        if match[1]:
            section = match[1]
        else:
            if not section or match[2] in result:
                raise ValueError("Ambiguous family subject in overview")
            result[match[2]] = section
    return result


def normalize_relative(base: str, target: str) -> str:
    result = posixpath.normpath(posixpath.join(posixpath.dirname(base), target))
    if result.startswith(("../", "/")):
        raise ValueError(f"Source link escapes repository: {target}")
    return result


def discipline_for(subject: str) -> list[str]:
    values = ["mathematics"]
    if subject == "Theoretical computer science":
        values.append("computer-science")
    elif subject == "Mathematical physics":
        values.append("physics")
    elif subject == "Probability and statistical mechanics":
        values += ["statistics", "physics"]
    return values


def import_repository(repo: Path, output: Path, corpus: Path):
    records, artifacts, copied_bytes = [], {}, 0
    with GitSource(repo) as source:
        contents = source.text("CONTENTS.md")
        overview = source.text("overview.tex")
        families = families_from_contents(contents)
        subjects = family_subjects(overview)
        if set(subjects) != {f["familyId"] for f in families}:
            raise ValueError("Overview and manuscript-map families differ")
        formal_yaml = source.text("lean/formalization.yaml")
        formal = yaml.safe_load(formal_yaml)
        if formal["project"]["license"] != "Apache-2.0":
            raise ValueError("Source formalization licence requires review")
        review = formal.get("review", {}).get("status", "unspecified")
        toolchain = source.text("lean/lean-toolchain").strip()
        formal_papers = {normalize_relative("lean/formalization.yaml", p["id"]): p for p in formal.get("sources", [])}
        all_papers = {p["path"] for f in families for p in f["manuscripts"]}
        unlisted_formal_papers = sorted(set(formal_papers) - all_papers)
        if any(path not in source.files for path in formal_papers):
            raise ValueError("Formalization catalogue cites a missing source manuscript")
        main_results = formal.get("status", {}).get("main_results", [])
        by_config = {}
        for target in main_results:
            config = "lean/" + target["comparator_config"]
            by_config.setdefault(config, []).append(target)
        configs_by_statement = {}
        for path in sorted(p for p in source.files if p.startswith("lean/ComparatorChallenges/") and p.endswith(".json")):
            config = json.loads(source.text(path))
            if "challenge_module" in config:
                statement_path = "lean/" + config["challenge_module"].replace(".", "/") + ".lean"
                configs_by_statement.setdefault(statement_path, []).append((path, config))

        def artifact(path: str, role: str) -> dict[str, str]:
            nonlocal copied_bytes
            if path not in artifacts:
                content = source.read(path)
                relative = f"source/{path}"
                copied = len(content) <= COPY_LIMIT and copied_bytes + len(content) <= TOTAL_COPY_LIMIT
                if copied:
                    target = corpus / relative
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(content)
                    copied_bytes += len(content)
                artifacts[path] = {"sourcePath": path, "path": f"{CORPUS_PREFIX}/{relative if copied else 'upstream/' + path}",
                    "url": source.url(path), "sha256": hashlib.sha256(content).hexdigest(),
                    "gitBlob": source.files[path]["gitBlob"], "bytes": len(content),
                    "storage": "copied-source" if copied else "pinned-git-submodule"}
            a = artifacts[path]
            return {k: a[k] for k in ("path", "url", "sha256")} | {"role": role}

        corpus.mkdir(parents=True, exist_ok=True)
        license_text = source.read("LICENSE")
        if b"Apache License" not in license_text or b"Version 2.0" not in license_text:
            raise ValueError("Repository content licence requires review")
        (corpus / "LICENSE").write_bytes(license_text)
        for path in ["README.md", "CONTENTS.md", "overview.tex", "history.md", "lean/README.md", "lean/LICENSE",
                     "lean/formalization.yaml", "lean/lean-toolchain", "lean/lakefile.lean", "lean/lake-manifest.json"]:
            artifact(path, "metadata")
        for path in sorted(p for p in source.files if p.startswith("lean/patches/")):
            artifact(path, "context")

        configs_seen, targets_seen = set(), set()
        for family in families:
            identifier, subject = family["familyId"], subjects[family["familyId"]]
            family_papers = []
            for paper in family["manuscripts"]:
                if paper["path"] not in source.files:
                    raise ValueError(f"Manuscript missing at pinned revision: {paper['path']}")
                family_papers.append({**paper, "url": source.url(paper["path"]),
                                     "listedInFormalizationCatalogue": paper["path"] in formal_papers})
            scope_path = f"lean/docs/{identifier}.md"
            scope_text = source.text(scope_path) if scope_path in source.files else ""
            files, targets, configs, family_main = [], [], [], []
            if scope_text:
                files.append(artifact(scope_path, "context"))
                challenge_links = re.findall(r"\]\((\.\./ComparatorChallenges/[^)]+\.lean)(?:#[^)]*)?\)", scope_text)
                if not challenge_links:
                    raise ValueError(f"No comparator links in documented scope: {scope_path}")
                for link in dict.fromkeys(challenge_links):
                    statement_path = normalize_relative(scope_path, link)
                    statement_text = source.text(statement_path)
                    files.append(artifact(statement_path, "statement"))
                    # Preserve the entire challenge module, including imports, namespaces,
                    # definitions, assumptions and deliberate proof placeholders.
                    targets.append({"role": "statement", "statement": statement_text})
                    candidates = configs_by_statement.get(statement_path, [])
                    if not candidates:
                        raise ValueError(f"Comparator configuration missing: {statement_path}")
                    for config_path, config in candidates:
                        files.append(artifact(config_path, "metadata"))
                        configs.append({"path": config_path, "url": source.url(config_path), **config})
                        configs_seen.add(config_path)
                        explicit = by_config.get(config_path, [])
                        family_main.extend(explicit)
                        for item in explicit:
                            solution_path = "lean/" + item["file"]
                            files.append(artifact(solution_path, "solution"))
                            targets_seen.add((item["comparator_config"], item["declaration"], item["file"]))
                        solution_module = config.get("solution_module")
                        if solution_module:
                            solution_path = "lean/" + solution_module.replace(".", "/") + ".lean"
                            if solution_path in source.files:
                                files.append(artifact(solution_path, "solution"))
                        for declaration in config.get("theorem_names", []):
                            targets.append({"declaration": declaration, "role": "solution"})
                        for declaration in config.get("definition_names", []):
                            targets.append({"declaration": declaration, "role": "definitions"})
            formal_paper_count = sum(p["listedInFormalizationCatalogue"] for p in family_papers)
            availability = "proof" if any(f["role"] == "solution" for f in files) else "statement" if targets else "none"
            files.append({"path": f"{CORPUS_PREFIX}/upstream/lean", "url": source.url("lean", tree=True), "role": "context"})
            files = list({(f["path"], f["role"]): f for f in files}.values())
            statement = family["summary"] + "\n\n## Manuscripts in this result family\n\n" + "\n\n".join(
                f"### {p['title']}\n\n{p['abstract']}\n\nSource: {p['url']}" for p in family_papers)
            note = ("The solved category records source-presented results, not an independent verification. "
                    f"The upstream formalization catalogue says review.status={review!r}. "
                    "Challenge modules can deliberately contain sorry placeholders; separate solution modules and the full pinned source context are retained. "
                    "No Lean compilation, Comparator run, axiom audit or mathematical correspondence review was performed.")
            records.append({
                "id": f"ext-openai-math-family-{identifier}", "sourceKey": KEY, "sourceId": identifier,
                "source": SOURCES[KEY]["label"], "sourceUrl": source.url("CONTENTS.md"),
                "sourceRepository": REPOSITORY, "sourceRevision": source.revision,
                "title": family["title"], "statement": statement, "statementFormat": "markdown",
                "recordType": "research-question", "researchStatus": "solved", "sourceStatus": f"Upstream review: {review}",
                "disciplines": discipline_for(subject), "fields": [subject],
                "tags": ["source-presented-result", "result-family", "unreviewed", "formalization-available" if scope_text else "manuscript-only"],
                "authors": ["OpenAI"], "references": [source.url("README.md"), *(p["url"] for p in family_papers),
                    *([source.url(scope_path)] if scope_text else [])],
                "rights": {"license": "Apache-2.0", "mode": "full-text", "attribution": "OpenAI; openai/math manuscript collection and proof artifacts; source-presented results.",
                           "licenseUrl": source.url("LICENSE"), "licensePath": f"{CORPUS_PREFIX}/LICENSE"},
                "verification": {"method": "lean" if scope_text else "external-review", "state": "unverified", "note": note},
                "formalization": {"language": "Lean 4", "availability": availability, "files": files, "targets": targets,
                    "toolchain": toolchain, "libraryRevision": source.revision,
                    "scope": "selected-statements" if scope_text else "not-assessed", "review": "unreviewed"},
                "sourceMetadata": {"familyId": identifier, "familySubject": subject, "manuscriptCount": len(family_papers),
                    "manuscripts": family_papers, "sourceSummary": family["summary"],
                    "formalization": {"review": formal.get("review"), "catalogueScope": formal.get("status", {}).get("scope"),
                        "scopeDocument": scope_text, "scopeDocumentPath": scope_path if scope_text else None,
                        "listedMainResultManuscripts": formal_paper_count,
                        "hasManuscriptInMainResultCatalogue": bool(formal_paper_count),
                        "familyWideFormalizationAssessed": False, "mainResults": family_main, "comparatorConfigurations": configs,
                        "statementRole": "Comparator challenge statements may contain deliberate proof placeholders; they are not the solution implementation."},
                    "corpusPath": CORPUS_PREFIX, "completeContext": f"{CORPUS_PREFIX}/upstream",
                    "statusBasis": "Source-presented result collection; solved category does not override upstream unchecked review."},
            })

        expected_targets = {(t["comparator_config"], t["declaration"], t["file"]) for t in main_results}
        if not targets_seen <= expected_targets:
            raise ValueError("A family contains an undeclared main-result target")
        # The source YAML can lag behind updated scope documents. Preserve every
        # declared target without inventing a link to a current family headline.
        unassigned_targets = []
        for config_name, declaration, solution_file in sorted(expected_targets - targets_seen):
            config_path = "lean/" + config_name
            config = json.loads(source.text(config_path))
            statement_path = "lean/" + config["challenge_module"].replace(".", "/") + ".lean"
            unassigned_targets.append({"declaration": declaration, "comparatorConfiguration": config,
                "association": "Not linked by any current family scope document; no family-level claim inferred.",
                "files": [artifact(config_path, "metadata"), artifact(statement_path, "statement"),
                          artifact("lean/" + solution_file, "solution")]})
        output.mkdir(parents=True, exist_ok=True)
        payload = "".join(json.dumps(r, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n" for r in sorted(records, key=lambda x: x["id"])).encode()
        (output / f"{KEY}.jsonl.gz").write_bytes(gzip.compress(payload, mtime=0))
        manifest = {"schemaVersion": 1, "sourceKey": KEY, "source": SOURCES[KEY]["label"], "sourceUrl": REPOSITORY,
            "sourceRepository": REPOSITORY, "sourceRevision": source.revision, "revision": source.revision,
            "rawCount": len(families), "importedCount": len(records), "countUnit": "documented result family",
            "rawCountUnit": "documented result family", "manuscriptCount": len(all_papers), "complete": True,
            "scopeDocumentCount": sum(bool(r["sourceMetadata"]["formalization"]["scopeDocument"]) for r in records),
            "formalizationCatalogueManuscripts": len(formal_papers), "declaredMainResultTargets": len(main_results),
            "mainResultTargetsLinkedByScope": len(targets_seen), "unassignedMainResults": unassigned_targets,
            "formalizationManuscriptsOutsideCurrentMap": [{"path": path, "url": source.url(path), **formal_papers[path]} for path in unlisted_formal_papers],
            "familiesWithMainResultManuscripts": sum(r["sourceMetadata"]["formalization"]["hasManuscriptInMainResultCatalogue"] for r in records),
            "comparatorConfigurationCount": len(configs_seen), "upstreamReview": formal.get("review"),
            "licenses": ["Apache-2.0"], "rightsModes": {"full-text": len(records)},
            "recordTypes": {"research-question": len(records)}, "researchStatuses": {"solved": len(records)},
            "disciplines": dict(sorted(Counter(d for r in records for d in r["disciplines"]).items())),
            "formalizationAvailability": dict(sorted(Counter(r["formalization"]["availability"] for r in records).items())),
            "dataFile": f"{KEY}.jsonl.gz", "payloadSha256": hashlib.sha256(payload).hexdigest(),
            "urls": [source.url("README.md"), source.url("CONTENTS.md"), source.url("lean/formalization.yaml"), source.url("LICENSE")],
            "limitations": [
                "Solved is the source-presented result category; upstream review is unchecked, and this import independently verifies no mathematical claim or proof.",
                "One catalogue record represents a documented result family. Every manuscript is retained inside its family; helper lemmas are not counted as independent research problems.",
                "A family scope document or a listed formalized manuscript does not establish that the entire family or every manuscript is formalized.",
                "The formalization YAML still cites two historical manuscripts absent from the current manuscript map; their exact references remain in the manifest and full source rather than being conflated with revised manuscripts.",
                "One historical main-result target is not linked by the current family scope documents. Its complete configuration, statement and source module are retained separately without implying that it proves a current family headline.",
                "Comparator challenge modules can contain deliberate sorry placeholders. Separate source solution modules, permitted-axiom configurations and exact scope descriptions are preserved.",
                "The complete Lean library and its module context are pinned by a Git submodule; the local corpus copies selected documented source files without executing builds or upstream hooks.",
            ], "corpusPath": CORPUS_PREFIX,
        }
        (output / f"{KEY}.manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
        provenance = {"schemaVersion": 1, "sourceRepository": REPOSITORY, "sourceRevision": source.revision,
            "license": "Apache-2.0", "verification": {"state": "unverified", "review": review, "executedUpstreamCode": False},
            "completeSource": {"storage": "git-submodule", "path": f"{CORPUS_PREFIX}/upstream", "revision": source.revision},
            "counts": {k: manifest[k] for k in ("importedCount", "manuscriptCount", "scopeDocumentCount", "formalizationCatalogueManuscripts", "declaredMainResultTargets", "comparatorConfigurationCount")},
            "upstreamLeanFileCount": sum(p.startswith("lean/") and p.endswith(".lean") for p in source.files),
            "copiedFileCount": sum(a["storage"] == "copied-source" for a in artifacts.values()), "copiedBytes": copied_bytes,
            "unassignedMainResults": unassigned_targets,
            "artifacts": [artifacts[p] for p in sorted(artifacts)],
        }
        (corpus / "provenance.json").write_text(json.dumps(provenance, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
        return manifest, provenance


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources-root", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--corpus-dir", type=Path, default=ROOT / CORPUS_PREFIX)
    parser.add_argument("--source", choices=[KEY], action="append")
    args = parser.parse_args()
    manifest, provenance = import_repository(args.sources_root / "openai__math", args.output_dir, args.corpus_dir)
    print(json.dumps({k: manifest[k] for k in ("sourceRevision", "rawCount", "importedCount", "manuscriptCount", "scopeDocumentCount", "formalizationCatalogueManuscripts", "declaredMainResultTargets", "familiesWithMainResultManuscripts", "comparatorConfigurationCount", "formalizationAvailability")}, indent=2))
    print(json.dumps({k: provenance[k] for k in ("upstreamLeanFileCount", "copiedFileCount", "copiedBytes")}, indent=2))


if __name__ == "__main__":
    main()
