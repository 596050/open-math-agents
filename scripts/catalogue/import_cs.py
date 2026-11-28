#!/usr/bin/env python3
"""Import five research catalogues from pinned, local Git objects.

Requires PyYAML. No upstream code is executed and no network access is used.
Git objects are read directly, so a source checkout is not required. In
particular, a large We-Solve repository can be cloned with --no-checkout.
"""

from __future__ import annotations

import argparse
import collections
import datetime as dt
import gzip
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
from typing import Any, Iterable, Iterator

import yaml


SOURCES = {
    "we-solve": {
        "repository": "We-Solve/research",
        "label": "we-solve",
        "url": "https://we-solve.github.io/",
        "limitations": [
            "Source statements and statuses are attributed records, not independently verified results.",
            "Some records describe overlapping catalogue appearances; stable source IDs are retained.",
            "Statements are complete LaTeX documents and can contain editorial or model-generated drafts.",
            "Biology entries explicitly do not certify their current open status.",
            "Contributions and reviews are linked upstream; they are not counted as additional problems.",
        ],
    },
    "ai-research": {
        "repository": "samyama-ai/ai_research",
        "label": "Samyama AI Research",
        "url": "https://github.com/samyama-ai/ai_research",
        "limitations": [
            "No content reuse licence was identified; only metadata and source links are imported.",
            "This is a synthesized study aid; its research claims and current status need primary-source review.",
            "Empirically open, methodologically blocked, and solved-but-impractical qualifiers are retained in sourceStatus.",
        ],
    },
    "dbms-research": {
        "repository": "samyama-ai/dbms_research",
        "label": "Samyama DBMS Research",
        "url": "https://github.com/samyama-ai/dbms_research",
        "limitations": [
            "This is a synthesized study aid; its research claims and current status need primary-source review.",
            "Empirically open and solved-but-impractical qualifiers are retained in sourceStatus.",
        ],
    },
    "dl-open-problems": {
        "repository": "WhenWen/dl-open-problems",
        "label": "Deep Learning Open Problems",
        "url": "https://github.com/WhenWen/dl-open-problems",
        "limitations": [
            "Candidate proposals are preserved as candidates, not promoted to established open problems.",
            "The source's evidence qualifications and bibliography reading depths are retained.",
        ],
    },
    "topp": {
        "repository": "edemaine/topp",
        "label": "The Open Problems Project",
        "url": "https://topp.openproblem.net/",
        "limitations": [
            "The repository licence names code files, not the problem prose; statements are linked rather than copied.",
            "Individual entries can have old revision dates; their current research status was not independently checked.",
            "Unstructured or ambiguous status descriptions normalize to unknown; the full status discussion is available only at its source link.",
        ],
    },
}

DISCIPLINES = {
    "mathematics", "physics", "computer-science", "machine-learning",
    "economics", "biology", "chemistry", "materials-science", "medicine",
    "earth-science", "engineering", "astronomy", "statistics",
}
RESEARCH_STATUSES = {
    "open", "partially-solved", "claimed-solved", "solved", "proved",
    "disproved", "unknown", "candidate", "archived", "ongoing", "independent",
}
PERMITTED_TEXT_LICENSES = {"CC-BY-4.0", "CC-BY-SA-4.0", "CC0-1.0", "MIT", "Apache-2.0"}
YAML_LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)


class GitSource:
    """Read only committed source data; never run scripts or checkout filters."""

    def __init__(self, directory: Path, spec: dict[str, Any]):
        self.directory = directory
        self.spec = spec
        self.revision = subprocess.check_output(
            ["git", "-C", str(directory), "rev-parse", "HEAD"], text=True
        ).strip()
        if not re.fullmatch(r"[0-9a-f]{40,64}", self.revision):
            raise ValueError(f"Invalid source revision: {self.revision!r}")
        names = subprocess.check_output(
            ["git", "-C", str(directory), "ls-tree", "-rz", "--name-only", self.revision]
        )
        self.paths = sorted(p.decode("utf-8") for p in names.split(b"\0") if p)
        self._path_set = set(self.paths)
        self._batch = subprocess.Popen(
            ["git", "-C", str(directory), "cat-file", "--batch"],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
        )

    def read(self, path: str) -> str:
        if path not in self._path_set or "\n" in path or "\r" in path:
            raise ValueError(f"Untracked or invalid source path: {path!r}")
        assert self._batch.stdin is not None and self._batch.stdout is not None
        self._batch.stdin.write(f"{self.revision}:{path}\n".encode("utf-8"))
        self._batch.stdin.flush()
        header = self._batch.stdout.readline().decode("ascii").split()
        if len(header) != 3 or header[1] != "blob":
            raise ValueError(f"Expected Git blob for {path}: {header!r}")
        size = int(header[2])
        content = self._batch.stdout.read(size)
        delimiter = self._batch.stdout.read(1)
        if len(content) != size or delimiter != b"\n":
            raise ValueError(f"Truncated Git blob for {path}")
        return content.decode("utf-8")

    def has(self, path: str) -> bool:
        return path in self._path_set

    def url(self, path: str) -> str:
        return f"https://github.com/{self.spec['repository']}/blob/{self.revision}/{path}"

    def close(self) -> None:
        if self._batch.stdin:
            self._batch.stdin.close()
        if self._batch.stdout:
            self._batch.stdout.close()
        self._batch.wait(timeout=10)

    def __enter__(self) -> "GitSource":
        return self

    def __exit__(self, *_: Any) -> None:
        self.close()


def jsonable(value: Any) -> Any:
    """Preserve native YAML dates as ISO strings without unsafe YAML tags."""
    if isinstance(value, (dt.date, dt.datetime)):
        return value.isoformat()
    if isinstance(value, dict):
        return {str(k): jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [jsonable(v) for v in value]
    return value


def unique(values: Iterable[Any]) -> list[str]:
    return list(dict.fromkeys(str(v) for v in values if v is not None and str(v).strip()))


def stable_slug(value: Any) -> str:
    slug = re.sub(r"[^A-Za-z0-9._~-]+", "-", str(value)).strip("-")
    if not slug:
        raise ValueError(f"Source ID cannot be represented as an ASCII URL-safe ID: {value!r}")
    return slug


def extract_urls(text: str) -> list[str]:
    return unique(u.rstrip(".,;)]") for u in re.findall(r'https?://[^\s<>"{}\\]+', text))


def normalize_status(status: Any) -> str:
    value = str(status or "unknown").strip().lower().replace("_", "-")
    aliases = {
        "partially solved": "partially-solved",
        "empirically-open": "open",
        "theoretically-open": "open",
        "solved-but-impractical": "solved",
        "methodologically-blocked": "unknown",
        "proposed": "candidate",
        "other": "unknown",
    }
    value = aliases.get(value, value)
    return value if value in RESEARCH_STATUSES else "unknown"


def record_base(source: GitSource, key: str, source_id: Any, title: str, path: str) -> dict[str, Any]:
    if not title.strip():
        raise ValueError(f"Missing title in {key}:{path}")
    return {
        "id": f"ext-{key}-{stable_slug(source_id)}",
        "sourceKey": key,
        "sourceId": str(source_id),
        "source": source.spec["label"],
        "sourceUrl": source.url(path),
        "sourceRepository": f"https://github.com/{source.spec['repository']}",
        "sourceRevision": source.revision,
        "title": title.strip(),
        "statement": "",
        "statementFormat": "text",
        "recordType": "research-question",
        "researchStatus": "unknown",
        "sourceStatus": "unknown",
        "disciplines": [],
        "fields": [],
        "tags": [],
        "authors": [],
        "references": [],
        "rights": {},
        "verification": {
            "method": "external-review",
            "state": "unverified",
            "note": "Imported source claim; no proof, novelty claim, or experimental result was independently verified.",
        },
    }


def parse_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    match = re.match(r"\A\ufeff?---\s*\n(.*?)\n---\s*\n", text, re.S)
    if not match:
        raise ValueError("Expected YAML frontmatter")
    metadata = yaml.load(match.group(1), Loader=YAML_LOADER)
    if not isinstance(metadata, dict):
        raise ValueError("Frontmatter must be a mapping")
    return jsonable(metadata), text[match.end():].strip()


def we_solve_records(source: GitSource) -> Iterator[dict[str, Any]]:
    for path in source.paths:
        if not re.fullmatch(r"problems/[^/]+/[^/]+/problem\.yaml", path):
            continue
        metadata = jsonable(yaml.load(source.read(path), Loader=YAML_LOADER))
        record = record_base(source, "we-solve", metadata["problem_id"], metadata["title"], path)
        native_sources = metadata.get("sources") or []
        statuses = unique(normalize_status(s.get("normalised_status")) for s in native_sources)
        record["researchStatus"] = statuses[0] if len(statuses) == 1 else "unknown"
        raw_statuses = unique(s.get("raw_status", s.get("normalised_status", "unknown")) for s in native_sources)
        record["sourceStatus"] = " | ".join(raw_statuses) if raw_statuses else "unknown"
        if metadata.get("kind") == "proposed":
            record["recordType"] = "research-proposal"
            if not native_sources:
                record["researchStatus"] = "candidate"
        record["disciplines"] = unique(
            d["discipline"] for d in metadata.get("disciplines", [])
            if d.get("discipline") in DISCIPLINES
        )
        if not record["disciplines"]:
            raise ValueError(f"No recognized source discipline in {path}")
        classifications = metadata.get("classifications") or []
        record["fields"] = unique([
            *(metadata.get("topics") or []),
            *(f"{c.get('scheme', '').upper()} {c.get('code', '')}".strip() for c in classifications),
        ])
        record["tags"] = unique([metadata.get("kind")])
        if any(m.get("role") == "generated_draft" for m in metadata.get("model_uses") or []):
            record["tags"].append("ai-generated-draft")
        record["authors"] = unique(metadata.get("authors") or [])
        rights = metadata.get("rights") or {}
        license_id = rights.get("licence") or rights.get("license") or "NOASSERTION"
        may_copy = rights.get("redistribution") == "permitted" and license_id in PERMITTED_TEXT_LICENSES
        holders = unique(rights.get("holders") or [])
        record["rights"] = {
            **rights,
            "license": license_id,
            "mode": "full-text" if may_copy else "metadata-only",
            "attribution": "; ".join(holders) or "we-solve contributors; see the original rights record",
            "source": source.url(path),
        }
        statement_file = (metadata.get("statement_artifact") or {}).get("path")
        if statement_file:
            candidate = PurePosixPath(statement_file)
            if candidate.is_absolute() or ".." in candidate.parts:
                raise ValueError(f"Invalid statement artifact path in {path}")
            statement_path = str(PurePosixPath(path).parent / candidate)
            if not source.has(statement_path):
                raise ValueError(f"Missing statement artifact: {statement_path}")
            statement = source.read(statement_path)
            record["statementFormat"] = "latex" if statement_path.endswith(".tex") else "markdown" if statement_path.endswith(".md") else "text"
            if may_copy:
                record["statement"] = statement
            record["references"] = extract_urls(statement)
        record["references"] = unique([
            *(s.get("source_url") for s in native_sources),
            *record["references"],
            *(r.get("source_url") for r in rights.get("third_party") or []),
        ])
        record["sourceMetadata"] = metadata
        yield record


def topic_names(source: GitSource) -> dict[str, str]:
    labels = {}
    for path in source.paths:
        if re.fullmatch(r"topics/[^/]+/README\.md", path):
            text = source.read(path)
            heading = re.search(r"^#\s+(.+)$", text, re.M)
            topic = path.split("/")[1]
            labels[topic] = heading.group(1).strip() if heading else re.sub(r"^\d+-", "", topic).replace("-", " ")
    return labels


def samyama_records(source: GitSource, key: str) -> Iterator[dict[str, Any]]:
    labels = topic_names(source)
    full_text = key == "dbms-research"
    for path in source.paths:
        if not re.fullmatch(r"topics/[^/]+/[^/]+\.md", path) or path.endswith("/README.md"):
            continue
        metadata, body = parse_frontmatter(source.read(path))
        source_id = metadata.get("id") or path.removeprefix("topics/").removesuffix(".md")
        record = record_base(source, key, source_id, metadata["title"], path)
        record["sourceStatus"] = str(metadata.get("status", "unknown"))
        record["researchStatus"] = normalize_status(record["sourceStatus"])
        if record["sourceStatus"] == "methodologically-blocked":
            record["recordType"] = "research-agenda"
        record["statementFormat"] = "markdown"
        if full_text:
            record["statement"] = body
        record["disciplines"] = ["computer-science"] + ([] if full_text else ["machine-learning"])
        topic = str(metadata.get("topic", path.split("/")[1]))
        record["fields"] = [labels.get(topic, re.sub(r"^\d+-", "", topic).replace("-", " "))]
        record["tags"] = unique([metadata.get("provenance"), metadata.get("status")])
        record["references"] = extract_urls(body)
        record["rights"] = {
            "license": "CC-BY-4.0" if full_text else "NOASSERTION",
            "mode": "full-text" if full_text else "metadata-only",
            "attribution": f"{source.spec['repository']} contributors; original source and revision linked",
            "source": source.url(path),
            "licenseEvidence": source.url("README.md") if full_text else None,
        }
        record["verification"]["note"] = (
            "Synthesized source catalogue; its stated research status and citations require primary-source review. "
            "No mathematical or empirical claim was independently verified during import."
        )
        record["sourceMetadata"] = metadata
        yield record


def dl_records(source: GitSource) -> Iterator[dict[str, Any]]:
    bibliography = json.loads(source.read("bibliography.json"))
    bibliography = {row["id"]: row for row in bibliography}
    for path in source.paths:
        if not re.fullmatch(r"problems/DLOP-[^/]+/metadata\.json", path):
            continue
        metadata = json.loads(source.read(path))
        record = record_base(source, "dl-open-problems", metadata["id"], metadata["title"], path)
        record["sourceStatus"] = str(metadata.get("status", "unknown"))
        record["researchStatus"] = normalize_status(record["sourceStatus"])
        if record["researchStatus"] == "candidate":
            record["recordType"] = "research-proposal"
        body_path = str(PurePosixPath(path).parent / "README.md")
        record["statement"] = source.read(body_path)
        record["statementFormat"] = "markdown"
        record["disciplines"] = ["computer-science", "machine-learning"]
        record["fields"] = unique(metadata.get("topics") or [])
        record["tags"] = unique([*(metadata.get("phenomena") or []), *(metadata.get("gaps") or [])])
        record["authors"] = unique(metadata.get("contributors") or [])
        references = [bibliography[k] for k in metadata.get("sources") or [] if k in bibliography]
        record["references"] = unique([*(r.get("url") for r in references), *extract_urls(record["statement"])])
        record["rights"] = {
            "license": "MIT", "mode": "full-text",
            "attribution": "Copyright (c) 2026 WhenWen and contributors",
            "licenseEvidence": source.url("LICENSE"),
        }
        record["sourceMetadata"] = {**metadata, "bibliography": references}
        yield record


def parse_topp(text: str) -> dict[str, str]:
    headers = list(re.finditer(r"^\* ([^:\n]+):[ \t]*", text, re.M))
    fields = {}
    for index, match in enumerate(headers):
        end = headers[index + 1].start() if index + 1 < len(headers) else len(text)
        value = text[match.end():end]
        value = re.sub(r"\n-{10,}\s*\Z", "", value).strip()
        fields[match.group(1)] = value
    return fields


def topp_status(raw: str) -> str:
    status = re.sub(r"\s+", " ", raw).strip().lower()
    if status.startswith(("settled negatively", "now closed: false")):
        return "disproved"
    if status.startswith(("partially closed", "partially solved", "a partial solution")):
        return "partially-solved"
    if status.startswith("open"):
        return "open"
    if status.startswith(("solved", "just solved", "settled", "now settled", "now closed")) or "solved now:" in status:
        return "solved"
    return "unknown"


def topp_records(source: GitSource) -> Iterator[dict[str, Any]]:
    for path in source.paths:
        if not re.fullmatch(r"Problems/P\.\d{6}", path):
            continue
        text = source.read(path)
        native = parse_topp(text)
        source_id = native["Number"]
        record = record_base(source, "topp", source_id, native["Problem"], path)
        status = native.get("Status/Conjectures", native.get("Status", "unknown"))
        record["researchStatus"] = topp_status(status)
        # TOPP status fields sometimes contain several paragraphs of source
        # prose. Keep a factual label, not that prose, in metadata-only output.
        record["sourceStatus"] = record["researchStatus"]
        record["disciplines"] = ["computer-science", "mathematics"]
        record["fields"] = unique(c.strip().rstrip(".") for c in re.split(r"[;,]", native.get("Categories", "")))
        record["tags"] = ["computational-geometry"]
        record["references"] = unique([f"https://topp.openproblem.net/p{source_id}", *extract_urls(text)])
        record["rights"] = {
            "license": "NOASSERTION", "mode": "metadata-only",
            "attribution": "The Open Problems Project; edited by Erik D. Demaine, Joseph S. B. Mitchell and Joseph O'Rourke",
            "source": source.url(path),
            "notes": "The repository's LICENSE names specific code files; no licence for problem prose is asserted here.",
        }
        record["sourceMetadata"] = {
            "number": source_id,
            "categories": native.get("Categories", ""),
            "entryRevisionHistory": native.get("Entry Revision History", ""),
            "statusField": "Status/Conjectures" if "Status/Conjectures" in native else "Status",
            "sourceStatusRepresentation": "Normalized factual label; the full status discussion remains at the linked source.",
            "sourceStatusUrl": source.url(path),
        }
        yield record


def iter_records(source: GitSource, key: str) -> Iterator[dict[str, Any]]:
    if key == "we-solve":
        yield from we_solve_records(source)
    elif key in {"ai-research", "dbms-research"}:
        yield from samyama_records(source, key)
    elif key == "dl-open-problems":
        yield from dl_records(source)
    elif key == "topp":
        yield from topp_records(source)
    else:
        raise ValueError(f"Unknown source key {key!r}")


def write_records(records: Iterable[dict[str, Any]], output_path: Path) -> dict[str, Any]:
    """Atomically publish deterministic gzip JSONL and count its actual records."""
    counts = {name: collections.Counter() for name in ("licenses", "rightsModes", "researchStatuses", "disciplines", "recordTypes")}
    ids = set()
    temporary = output_path.with_suffix(output_path.suffix + ".tmp")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with temporary.open("wb") as raw:
            with gzip.GzipFile(filename="", mode="wb", compresslevel=6, fileobj=raw, mtime=0) as compressed:
                for record in records:
                    identifier = record["id"]
                    if identifier in ids:
                        raise ValueError(f"Duplicate imported ID: {identifier}")
                    ids.add(identifier)
                    if not re.fullmatch(r"[A-Za-z0-9._~-]+", identifier):
                        raise ValueError(f"Non-URL-safe ID: {identifier}")
                    if record["rights"]["mode"] == "metadata-only" and record["statement"]:
                        raise ValueError(f"Metadata-only record unexpectedly contains a statement: {identifier}")
                    if record["verification"]["state"] != "unverified":
                        raise ValueError(f"Import cannot certify verification: {identifier}")
                    counts["licenses"][record["rights"]["license"]] += 1
                    counts["rightsModes"][record["rights"]["mode"]] += 1
                    counts["researchStatuses"][record["researchStatus"]] += 1
                    counts["recordTypes"][record["recordType"]] += 1
                    counts["disciplines"].update(record["disciplines"])
                    line = json.dumps(jsonable(record), ensure_ascii=False, sort_keys=True, separators=(",", ":"))
                    compressed.write((line + "\n").encode("utf-8"))
        os.replace(temporary, output_path)
    finally:
        temporary.unlink(missing_ok=True)
    return {"rawCount": len(ids), "importedCount": len(ids), **{name: dict(sorted(values.items())) for name, values in counts.items()}}


def import_all(sources_root: Path | str, output_dir: Path | str, source_keys: Iterable[str] | None = None) -> list[dict[str, Any]]:
    sources_root, output_dir = Path(sources_root), Path(output_dir)
    manifests = []
    for key in source_keys or SOURCES:
        spec = SOURCES[key]
        directory = sources_root / spec["repository"].replace("/", "__")
        with GitSource(directory, spec) as source:
            output_path = output_dir / f"{key}.jsonl.gz"
            counts = write_records(iter_records(source, key), output_path)
            manifest = {
                "schemaVersion": 1,
                "sourceKey": key,
                "source": spec["label"],
                "sourceUrl": spec["url"],
                "sourceRepository": f"https://github.com/{spec['repository']}",
                "sourceRevision": source.revision,
                "revision": source.revision,
                "dataFile": output_path.name,
                "adapter": "scripts/catalogue/import_cs.py",
                **counts,
                "limitations": spec["limitations"],
                "sourceUrls": [spec["url"], source.url("README.md")],
            }
            if key == "dl-open-problems":
                manifest["licenseNotice"] = source.read("LICENSE")
            if key == "dbms-research":
                manifest["licenseEvidence"] = {
                    "url": source.url("README.md"),
                    "declaration": "Content released under CC BY 4.0 — share and adapt with attribution.",
                }
            manifest_path = output_dir / f"{key}.manifest.json"
            temporary = manifest_path.with_suffix(".json.tmp")
            temporary.write_text(json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
            os.replace(temporary, manifest_path)
            manifests.append(manifest)
    return manifests


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources-root", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, default=Path("data/imported"))
    parser.add_argument("--source", action="append", choices=sorted(SOURCES), help="Limit import to a named source; repeatable")
    args = parser.parse_args()
    for manifest in import_all(args.sources_root, args.output_dir, args.source):
        print(json.dumps({k: manifest[k] for k in ("sourceKey", "sourceRevision", "rawCount", "importedCount", "rightsModes")}, sort_keys=True))


if __name__ == "__main__":
    main()
