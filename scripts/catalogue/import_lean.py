#!/usr/bin/env python3
"""Import exact, source-provided Lean targets without running upstream code.

The native files, project configuration and licences needed by these targets are
copied unchanged into corpus/lean. Dependencies in Mathlib remain pinned by each
source lake-manifest.json; no proof or statement-equivalence verification is
claimed by this importer.
"""
from __future__ import annotations

import argparse
import configparser
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import unicodedata
from typing import Any

from import_cs import GitSource, extract_urls, write_records


ROOT = Path(__file__).resolve().parents[2]
SOURCES = {
    "open-conjecture-formalizations": {
        "repository": "SamuelSchlesinger/open-conjecture-formalizations",
        "label": "Open Conjecture Formalizations",
        "license": "MIT",
    },
    "open-problems-lab": {
        "repository": "BrettKnox/open-problems-lab",
        "label": "Open Problems Lab",
        "license": "Apache-2.0",
    },
    "equational-theories": {
        "repository": "teorth/equational_theories",
        "label": "Equational Theories: unproved declarations",
        "license": "Apache-2.0",
    },
}

# Exact primary targets from the source's twelve-row problem index.
LAB_TARGETS = {
    "IntegerComplexity": ("conjecture", "number-theory"),
    "SeparatingWords": ("logConjecture", "automata-theory"),
    "ErdosGyarfas": ("conjecture", "graph-theory"),
    "TauTrajectories": ("trajectoriesMerge", "number-theory"),
    "Superpermutations": ("sixSymbols872", "combinatorics"),
    "Antimagic": ("conjecture", "graph-theory"),
    "GracefulTrees": ("conjecture", "graph-theory"),
    "VanDerWaerden": ("w27Improvement", "ramsey-theory"),
    "OddCovering": ("noOddCovering", "number-theory"),
    "DistinctSubsetSums": ("conjecture", "additive-combinatorics"),
    "ErdosMoser": ("conjecture", "number-theory"),
    "LehmerTotient": ("conjecture", "number-theory"),
}

# These nine projects have native Lean files in the indexed repository itself.
NATIVE_PROJECTS = {
    "dittert-conjecture": ("combinatorics/dittert", "Dittert", "dittert_conjecture"),
    "frankl-conjecture": ("combinatorics/frankl", "Frankl", "frankl_conjecture"),
    "gold-partition-conjecture": ("combinatorics/gold-partition", "GoldPartition", "goldPartition_conjecture"),
    "singmasters-conjecture": ("combinatorics/singmaster", "Singmaster", "singmaster_conjecture"),
    "tuzas-conjecture": ("graph-theory/tuza", "Tuza", "tuza_conjecture"),
    "catalans-mersenne-conjecture": ("number-theory/catalan-mersenne", "CatalanMersenne", "catalanMersenne_cutoff_conjecture"),
    "fortunes-conjecture": ("number-theory/fortune", "Fortune", "fortune_conjecture"),
    "new-mersenne-conjecture": ("number-theory/new-mersenne", "NewMersenne", "newMersenne_conjecture"),
    "1-3-2-3-conjecture": ("order-theory/one-third-two-thirds", "OneThirdTwoThirds", "oneThirdTwoThirds_conjecture"),
}
SUBPROJECTS = {
    "agoh-giuga-conjecture": "number-theory/ago-giuga",
    "hadamard-conjecture": "combinatorics/hadamard-conjecture",
    "reconstruction-conjecture": "graph-theory/reconstruction-conjecture",
    "sensitivity-conjecture": "combinatorics/sensitivity",
    "collatz-conjecture": "number-theory/collatz",
    "erdos-straus-conjecture": "number-theory/erdos-straus",
    "herzog-schonheim-conjecture": "algebra/herzog-schonheim",
    "carmichael-totient-conjecture": "number-theory/carmichael-totient",
    "goldbachs-conjecture": "number-theory/goldbach",
    "legendres-conjecture": "number-theory/legendre",
    "twin-prime-conjecture": "number-theory/twin-prime",
    "oppermanns-conjecture": "number-theory/oppermann",
}


def slug(text: str) -> str:
    text = re.sub(r"[\u2010-\u2015\u2212]", "-", text).replace("’", "'")
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    text = text.replace("'", "").replace("!", "-factorial")
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


def title_text(text: str) -> str:
    text = re.sub(r"\[([^]]+)\]\([^\s]+\)", r"\1", text)
    return text.replace("**", "").replace("`", "").strip()


def index_references(cell: str) -> list[str]:
    # A complete Markdown link can contain parentheses in its URL. Remove only
    # the Markdown delimiter, not balanced URL punctuation such as (L-functions).
    link = re.fullmatch(r"\[[^]]+\]\((https?://.+)\)", cell.strip())
    return [link.group(1)] if link else extract_urls(cell)


def mask_comments(text: str) -> str:
    """Keep source offsets while ignoring nested Lean comments and string literals."""
    chars = list(text)
    i, depth = 0, 0
    while i < len(text):
        if depth:
            if text.startswith("/-", i):
                chars[i:i + 2] = "  "; depth += 1; i += 2
            elif text.startswith("-/", i):
                chars[i:i + 2] = "  "; depth -= 1; i += 2
            else:
                if text[i] != "\n": chars[i] = " "
                i += 1
        elif text.startswith("/-", i):
            chars[i:i + 2] = "  "; depth = 1; i += 2
        elif text.startswith("--", i):
            end = text.find("\n", i)
            if end < 0: end = len(text)
            chars[i:end] = " " * (end - i); i = end
        elif text[i] == '"':
            chars[i] = " "; i += 1
            while i < len(text):
                c = text[i]
                if c != "\n": chars[i] = " "
                i += 1
                if c == "\\" and i < len(text):
                    chars[i] = " "; i += 1
                elif c == '"': break
        else:
            i += 1
    if depth:
        raise ValueError("Unterminated Lean block comment")
    return "".join(chars)


def declaration(text: str, name: str) -> dict[str, Any]:
    masked = mask_comments(text)
    match = re.search(r"^(?:(?:noncomputable|private|protected|unsafe)\s+)*(def|abbrev|theorem|conjecture)\s+" + re.escape(name) + r"\b", masked, re.M)
    if not match:
        raise ValueError(f"Missing exact Lean declaration {name!r}")
    # All selected declarations use one paragraph; retain every line of that paragraph.
    end = re.search(r"\n[ \t]*\n|\n(?:end|namespace|section|def|theorem|conjecture|@\[)\b", masked[match.end():])
    stop = match.end() + end.start() if end else len(text)
    code = text[match.start():stop].rstrip()
    namespaces = re.findall(r"^namespace\s+([^\s]+)", masked[:match.start()], re.M)
    qualified = ".".join([*namespaces, name])
    target = code.split(":=", 1)[0].rstrip() if match.group(1) == "theorem" else code
    return {"declaration": qualified, "statement": target, "sourceText": code, "line": text.count("\n", 0, match.start()) + 1}


class Reader(GitSource):
    def __init__(self, directory: Path, spec: dict[str, Any]):
        super().__init__(directory, spec)
        self.cache: dict[str, str] = {}

    def read(self, path: str) -> str:
        if path not in self.cache:
            self.cache[path] = super().read(path)
        return self.cache[path]


def base(source: Reader, key: str, identifier: str, title: str, path: str, *, status: str = "open", topic: str = "mathematics") -> dict[str, Any]:
    return {
        "id": f"ext-{key}-{identifier}", "sourceKey": key, "sourceId": identifier,
        "source": source.spec["label"], "sourceUrl": source.url(path),
        "sourceRepository": f"https://github.com/{source.spec['repository']}", "sourceRevision": source.revision,
        "title": title, "statement": "", "statementFormat": "text", "recordType": "research-question",
        "researchStatus": status, "sourceStatus": status, "disciplines": ["mathematics"],
        "fields": [topic], "tags": [], "authors": [], "references": [],
        "rights": {"license": source.spec["license"], "mode": "full-text",
                   "attribution": f"{source.spec['repository']} contributors; native source files retain their copyright notices.",
                   "licenseUrl": source.url("LICENSE"), "modified": "Catalogue metadata and extracted declaration blocks; copied native files are unchanged."},
        "verification": {"method": "lean", "state": "unverified", "note": "Upstream Lean target; not compiled, proof-checked or reviewed for statement equivalence by this import."},
        "formalization": {"language": "Lean 4", "availability": "none", "files": [], "targets": [], "scope": "not-assessed", "review": "unreviewed"},
    }


def imports(text: str) -> list[str]:
    return re.findall(r"^import\s+([A-Za-z0-9_.]+)", mask_comments(text), re.M)


def context_files(source: Reader, roots: list[str], prefix: str = "") -> list[str]:
    queue, seen = list(roots), set()
    while queue:
        path = queue.pop()
        if path in seen: continue
        seen.add(path)
        for module in imports(source.read(path)):
            dependency = (prefix + "/" if prefix else "") + module.replace(".", "/") + ".lean"
            if source.has(dependency): queue.append(dependency)
    for name in ["lean-toolchain", "lake-manifest.json", "lakefile.toml", "lakefile.lean"]:
        path = (prefix + "/" if prefix else "") + name
        if source.has(path): seen.add(path)
    return sorted(seen)


def attach(source: Reader, record: dict[str, Any], paths: list[str], targets: list[dict[str, Any]], main_paths: set[str], *, prefix: str = "", scope: str = "full-source-question") -> None:
    files = []
    for path in paths:
        role = "statement" if path in main_paths else "context" if path.endswith(".lean") else "metadata"
        if path.endswith("/Defs.lean"): role = "definitions"
        files.append({"path": path, "url": source.url(path), "role": role,
                      "sha256": hashlib.sha256(source.read(path).encode()).hexdigest()})
    formalization = {"language": "Lean 4", "availability": "statement", "files": files,
                     "targets": [{"declaration": t["declaration"], "statement": t["statement"], "role": "source target"} for t in targets],
                     "scope": scope, "review": "unreviewed"}
    toolchain = (prefix + "/" if prefix else "") + "lean-toolchain"
    manifest = (prefix + "/" if prefix else "") + "lake-manifest.json"
    if source.has(toolchain): formalization["toolchain"] = source.read(toolchain).strip()
    if source.has(manifest):
        packages = json.loads(source.read(manifest)).get("packages", [])
        mathlib = next((p for p in packages if p.get("name", "").lower() == "mathlib"), {})
        if mathlib.get("rev"): formalization["libraryRevision"] = mathlib["rev"]
    record["formalization"] = formalization
    record["statement"] = "\n\n".join(t["sourceText"] for t in targets)
    record["statementFormat"] = "lean"
    record["tags"] = sorted(set(record["tags"] + ["lean4", "source-provided-statement"]))


def lab_records(source: Reader) -> tuple[list[dict[str, Any]], set[str], list[str]]:
    readme = source.read("README.md")
    table = readme.split("## The list", 1)[1].split("## Results", 1)[0]
    records, native = [], {"LICENSE", "README.md", "OpenProblemsLab.lean"}
    for line in table.splitlines():
        match = re.match(r"^\|\s*(\d+)\s*\|\s*(.*?)\s*\|\s*([ABC])\s*\|\s*\[[^]]+\]\((OpenProblemsLab/[^)]+\.lean)\)\s*\|", line)
        if not match: continue
        number, title, tier, path = match.groups()
        module = PurePosixPath(path).stem
        name, topic = LAB_TARGETS[module]
        target = declaration(source.read(path), name)
        record = base(source, "open-problems-lab", module, title_text(title), path, topic=topic)
        record["sourceUrl"] += f"#L{target['line']}"
        record["references"] = extract_urls(line)
        if module == "SeparatingWords": record["disciplines"].append("computer-science")
        paths = context_files(source, [path])
        attach(source, record, paths, [target], {path}, scope="selected-statements" if module == "VanDerWaerden" else "full-source-question")
        record["sourceMetadata"] = {"indexNumber": int(number), "sourceTier": tier, "sourceIndex": source.url("README.md"),
                                    "nativeFilesRoot": "corpus/lean/open-problems-lab/files", "imports": imports(source.read(path))}
        if module == "VanDerWaerden":
            record["sourceMetadata"]["formalizationScopeNote"] = "The source target is a lower-bound improvement for W(2,7); it is not a formal statement of its exact unknown value."
        records.append(record); native.update(paths)
    if len(records) != len(LAB_TARGETS): raise ValueError("The Open Problems Lab index changed; review target mappings")
    return records, native, ["Twelve source-indexed research questions; supporting lemmas and computational outputs are context, not additional problem records.",
                             "Source compilation and progress claims are preserved through links and are not independent verification.",
                             "The W(2,7) record exposes the source's partial-progress target with selected-statements scope."]


def submodules(source: Reader) -> dict[str, dict[str, str]]:
    config = configparser.ConfigParser()
    config.read_string(source.read(".gitmodules"))
    tree = subprocess.check_output(["git", "-C", str(source.directory), "ls-tree", "-rz", source.revision])
    revisions = {}
    for entry in tree.split(b"\0"):
        if not entry: continue
        metadata, path = entry.decode().split("\t", 1)
        mode, _, revision = metadata.split()
        if mode == "160000": revisions[path] = revision
    result = {}
    for section in config.sections():
        path = config[section]["path"]
        repository = re.sub(r"^git@github.com:|^https://github.com/", "", config[section]["url"]).removesuffix(".git")
        result[path] = {"path": path, "repository": f"https://github.com/{repository}", "revision": revisions[path],
                        "url": f"https://github.com/{repository}/tree/{revisions[path]}"}
    return result


def conjecture_records(source: Reader) -> tuple[list[dict[str, Any]], set[str], list[str]]:
    records, native = [], {"LICENSE", ".gitmodules"}
    subprojects = submodules(source)
    indexes = sorted(p for p in source.paths if p.startswith("open-problems/") and p.endswith(".md") and p != "open-problems/README.md")
    indexes += ["proved.md", "disproved.md"]
    for path in indexes:
        text = source.read(path)
        status = "proved" if path == "proved.md" else "disproved" if path == "disproved.md" else "open"
        topic = PurePosixPath(path).stem if path.startswith("open-problems/") else "mathematics"
        for line in text.splitlines():
            if not re.match(r"^\|\s*\d+\s*\|", line): continue
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            title_cell = cells[3] if status == "proved" else cells[1]
            title = title_text(title_cell)
            identifier = slug(title)
            record = base(source, "open-conjecture-formalizations", identifier, title, path, status=status, topic=topic)
            record["rights"].update({"license": "MIT repository; Wikipedia-derived index metadata", "mode": "metadata-only"})
            record["verification"]["method"] = "none"
            record["verification"]["note"] = "Index status is source-reported; no native statement is imported for this entry."
            record["references"] = index_references(title_cell)
            record["sourceMetadata"] = {"sourceIndex": source.url(path), "indexNumber": int(cells[0]), "sourceStatusRepresentation": "Index grouping, not independently reviewed."}
            if status == "proved": record["sourceMetadata"].update({"sourceYear": cells[1], "provedBy": cells[2]})
            if identifier in SUBPROJECTS:
                subproject = subprojects[SUBPROJECTS[identifier]]
                record["sourceMetadata"]["linkedSubproject"] = subproject
                record["references"].append(subproject["url"])
            if identifier in NATIVE_PROJECTS:
                prefix, module, name = NATIVE_PROJECTS[identifier]
                target_path = f"{prefix}/{module}/Conjecture.lean"
                text = source.read(target_path)
                targets = [declaration(text, name), declaration(text, name + "_expanded")]
                paths = context_files(source, [target_path], prefix)
                attach(source, record, paths, targets, {target_path}, prefix=prefix)
                record["rights"].update({"license": "MIT", "mode": "full-text"})
                record["sourceUrl"] = source.url(target_path) + f"#L{targets[0]['line']}"
                record["verification"] = {"method": "lean", "state": "unverified", "note": "Native open conjecture contains an intentional sorry; supporting theorems do not prove the general statement. No Lean build was run for this import."}
                record["sourceMetadata"]["nativeFilesRoot"] = "corpus/lean/open-conjecture-formalizations/files"
                record["sourceMetadata"]["imports"] = imports(text)
                native.update(paths)
            records.append(record)
        if path == "proved.md":
            for match in re.finditer(r"^- \*\*(.+?)\*\*", source.read(path), re.M):
                title = match.group(1)
                identifier = slug(title)
                record = base(source, "open-conjecture-formalizations", identifier, title, path, status="proved")
                record["rights"].update({"license": "MIT repository; Wikipedia-derived index metadata", "mode": "metadata-only"})
                record["verification"]["method"] = "none"
                record["verification"]["note"] = "Index status is source-reported; no native statement is imported for this entry."
                if identifier in SUBPROJECTS:
                    subproject = subprojects[SUBPROJECTS[identifier]]
                    record["sourceMetadata"] = {"linkedSubproject": subproject}
                    record["references"] = [subproject["url"]]
                records.append(record)
    present = {r["sourceId"] for r in records if r["formalization"]["availability"] == "statement"}
    if present != NATIVE_PROJECTS.keys(): raise ValueError(f"Native project mapping drift: {present ^ NATIVE_PROJECTS.keys()}")
    return records, native, ["All entries in the seven subject indexes and the proved/disproved lists are retained; historical background essays are not counted as research problems.",
                             "The index describes itself as transcribed from Wikipedia. Only names, links and factual index metadata are copied unless a native MIT Lean target is present.",
                             "Twelve linked submodule projects retain exact gitlink revisions; their code is linked, not copied or independently checked.",
                             "Native conjectures with sorry are statements, not verified proofs; source-reported open and settled statuses can be outdated."]


def equational_records(source: Reader) -> tuple[list[dict[str, Any]], set[str], list[str]]:
    entries = json.loads(source.read("data/full_entries.json"))
    pending = [entry for entry in entries if entry.get("proven") is False]
    records, native = [], {"LICENSE", "README.md", "data/README.md"}
    for entry in pending:
        path, name = entry["filename"], entry["name"]
        target = declaration(source.read(path), name.rsplit(".", 1)[-1])
        # The structured source supplies the authoritative fully qualified name.
        target["declaration"] = name
        record = base(source, "equational-theories", name, name.split(".")[-1].replace("_", " "), path, status="unknown", topic="universal-algebra")
        record["recordType"] = "formalization-task"
        record["sourceStatus"] = "conjecture: not proved in the source Lean project"
        record["sourceUrl"] += f"#L{target['line']}"
        record["references"] = [source.url("data/full_entries.json"), source.url("data/README.md")]
        paths = context_files(source, [path])
        attach(source, record, paths, [target], {path}, scope="selected-statements")
        record["sourceMetadata"] = {"sourceEntry": entry, "sourceInventorySize": len(entries),
                                    "nativeFilesRoot": "corpus/lean/equational-theories/files", "imports": imports(source.read(path))}
        record["verification"]["note"] = "The source's proven:false marks an unproved conjecture declaration. It does not establish that the mathematical result is unknown in the literature."
        records.append(record); native.update(paths)
    return records, native, ["Imports every proven:false declaration from the pinned structured data/full_entries.json; no Cartesian product of equation pairs is generated.",
                             "Older frontend unknown-pair snapshots are not treated as current unresolved research questions.",
                             "Not proved in this Lean project does not imply globally open; these are formalization tasks with unknown research status.",
                             "All required in-repository Lean imports are copied unchanged; external dependencies remain pinned by lake-manifest.json."]


PARSERS = {"open-conjecture-formalizations": conjecture_records, "open-problems-lab": lab_records, "equational-theories": equational_records}


def import_all(sources_root: Path, output_dir: Path, keys: list[str] | None = None, corpus_dir: Path | None = None) -> list[dict[str, Any]]:
    output_dir.mkdir(parents=True, exist_ok=True)
    corpus_dir = corpus_dir or ROOT / "corpus" / "lean"
    manifests = []
    for key in keys or SOURCES:
        spec = SOURCES[key]
        with Reader(sources_root / spec["repository"].replace("/", "__"), spec) as source:
            records, native, limitations = PARSERS[key](source)
            counts = write_records(records, output_dir / f"{key}.jsonl.gz")
            native_files = []
            for path in sorted(native):
                if PurePosixPath(path).is_absolute() or ".." in PurePosixPath(path).parts: raise ValueError(f"Unsafe native source path: {path}")
                content = source.read(path).encode()
                target = corpus_dir / key / "files" / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(content)
                native_files.append({"path": path, "sha256": hashlib.sha256(content).hexdigest(), "bytes": len(content)})
            license_dir = output_dir / "licenses"
            license_dir.mkdir(exist_ok=True)
            (license_dir / f"{key}-LICENSE.txt").write_text(source.read("LICENSE"), encoding="utf8")
            manifest = {"schemaVersion": 1, "sourceKey": key, "source": spec["label"],
                        "sourceRepository": f"https://github.com/{spec['repository']}", "sourceUrl": source.url("README.md"),
                        "sourceRevision": source.revision, "revision": source.revision, "adapter": "scripts/catalogue/import_lean.py",
                        **counts, "complete": True, "limitations": limitations,
                        "nativeFilesRoot": f"corpus/lean/{key}/files", "nativeFiles": native_files,
                        "formalizationAvailability": {state: sum(r["formalization"]["availability"] == state for r in records) for state in ["none", "statement", "proof"]},
                        "licenseNotice": source.read("LICENSE"), "sourceUrls": [source.url("README.md"), source.url("LICENSE")]}
            (output_dir / f"{key}.manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf8")
            manifests.append(manifest)
    return manifests


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources-root", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--corpus-dir", type=Path)
    parser.add_argument("--source", choices=sorted(SOURCES), action="append")
    args = parser.parse_args()
    for manifest in import_all(args.sources_root, args.output_dir, args.source, args.corpus_dir):
        print(json.dumps({key: manifest[key] for key in ["sourceKey", "sourceRevision", "importedCount", "formalizationAvailability"]}, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
