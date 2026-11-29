#!/usr/bin/env python3
"""Validate proposed academic contributions without executing artifacts or fetching URLs.

Usage: python3 scripts/work/validate.py --package work/submissions/<UUID> --json
       python3 scripts/work/validate.py --all --json

Reviews record repository review of an exact manifest digest, not scientific
verification. Repository policy must separately authenticate reviewer authority.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import math
import os
import re
import stat
import sys
from datetime import datetime
from pathlib import Path, PurePosixPath
from typing import Any, Mapping
from urllib.parse import urlsplit

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[2]
SCHEMAS = ROOT / "catalogue/schemas"
VERSION = "1.0.0"
MAX_MANIFEST = 256 * 1024
MAX_REPORT = 2 * 1024 * 1024
MAX_ARTIFACT = 5 * 1024 * 1024
MAX_PACKAGE = 20 * 1024 * 1024
MAX_FILES = 100
MAX_DIRECTORIES = 100
UUID_RE = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[1-8][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$")
PART_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,79}$")
TRACKS = {"research", "specify", "formalize", "benchmark", "reproduce", "review"}
SETTLED = {"solved", "proved", "disproved", "refuted", "settled", "independent"}
BENCHMARK = {"benchmark", "benchmark-task", "computational-challenge", "evaluation-task"}
TEXT_SUFFIXES = {".txt", ".md", ".json", ".jsonl", ".csv", ".tsv", ".tex", ".lean", ".py", ".r", ".rmd", ".qmd", ".jl", ".js", ".mjs", ".ts", ".c", ".cpp", ".h", ".rs", ".hs", ".sh", ".bash", ".smt2", ".p", ".tptp", ".cnf", ".dimacs", ".log", ".yaml", ".yml", ".toml", ".ipynb", ".thy", ".v"}
BINARY_SIGNATURES = {".pdf": b"%PDF-", ".png": b"\x89PNG\r\n\x1a\n", ".jpg": b"\xff\xd8\xff", ".jpeg": b"\xff\xd8\xff", ".npy": b"\x93NUMPY"}


class ValidationError(ValueError):
    """An invalid package, manifest or review. No submitted code has been run."""


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValidationError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def parse_json(data: bytes, label: str = "JSON") -> Any:
    def bad_constant(value):
        raise ValidationError(f"Non-finite JSON number: {value}")
    try:
        result = json.loads(data.decode("utf-8"), object_pairs_hook=_unique_object, parse_constant=bad_constant)
    except (ValueError, UnicodeError, RecursionError) as exc:
        raise ValidationError(f"{label}: invalid UTF-8 JSON: {exc}") from exc
    stack = [(result, 0)]
    while stack:
        value, depth = stack.pop()
        if depth > 32:
            raise ValidationError(f"{label}: excessive JSON nesting")
        if isinstance(value, dict):
            stack.extend((item, depth + 1) for item in value.values())
        elif isinstance(value, list):
            stack.extend((item, depth + 1) for item in value)
        elif isinstance(value, float) and not math.isfinite(value):
            # JSON's numeric grammar permits an exponent that overflows the
            # host float parser; parse_constant only catches literal NaN/Infinity.
            raise ValidationError(f"{label}: non-finite JSON number from exponent overflow")
        elif isinstance(value, str) and any(ord(c) < 32 and c not in "\n\r\t" for c in value):
            raise ValidationError(f"{label}: forbidden control character")
    return result


def _read_regular(path: Path, limit: int) -> bytes:
    """No symlink following, device/FIFO reads, unbounded reads or executable artifacts."""
    try:
        before = path.lstat()
        if not stat.S_ISREG(before.st_mode) or before.st_nlink != 1:
            raise ValidationError(f"{path.name}: must be a regular, non-linked file")
        if before.st_mode & 0o111:
            raise ValidationError(f"{path.name}: executable file modes are not permitted in contribution packages")
        if before.st_size > limit:
            raise ValidationError(f"{path.name}: exceeds {limit} byte limit")
        flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
        fd = os.open(path, flags)
        with os.fdopen(fd, "rb") as stream:
            current = os.fstat(stream.fileno())
            if not stat.S_ISREG(current.st_mode) or (current.st_dev, current.st_ino) != (before.st_dev, before.st_ino):
                raise ValidationError(f"{path.name}: file changed during validation")
            data = stream.read(limit + 1)
        if len(data) > limit or len(data) != before.st_size:
            raise ValidationError(f"{path.name}: file size changed or exceeds limit")
        return data
    except OSError as exc:
        raise ValidationError(f"{path.name}: cannot read regular file: {exc.strerror}") from exc


def _no_symlinks(path: Path, root: Path) -> None:
    try:
        rel = path.relative_to(root)
    except ValueError as exc:
        raise ValidationError("Path is outside the repository") from exc
    current = root
    for part in rel.parts:
        current /= part
        try:
            mode = current.lstat().st_mode
        except OSError as exc:
            raise ValidationError(f"Missing path: {current.relative_to(root)}") from exc
        if stat.S_ISLNK(mode):
            raise ValidationError(f"Symlink is not permitted: {current.relative_to(root)}")


def _within_root(path: Path | str, root: Path) -> Path:
    given = Path(path)
    if ".." in given.parts:
        raise ValidationError("Parent traversal is not permitted")
    if not given.is_absolute():
        return root / given
    try:
        given.relative_to(root)
        return given
    except ValueError:
        # The workspace itself may be a symlink. Permit only a root alias, never
        # resolve symlinks inside work/ before checking them.
        parts = given.parts
        if "work" in parts:
            split = parts.index("work")
            prefix = Path(*parts[:split])
            if prefix.resolve() == root:
                return root.joinpath(*parts[split:])
        raise ValidationError("Path is outside the repository")


def _safe_relative(value: str) -> str:
    if "\\" in value or "%" in value or len(value) > 220:
        raise ValidationError(f"Unsafe artifact path: {value}")
    parts = value.split("/")
    if len(parts) > 8 or any(part in {".", ".."} or not PART_RE.fullmatch(part) for part in parts):
        raise ValidationError(f"Unsafe artifact path: {value}")
    if value != "report.md" and (len(parts) < 2 or parts[0] != "artifacts"):
        raise ValidationError("Local evidence must be report.md or a file under artifacts/")
    return str(PurePosixPath(value))


def _check_url(value: str, label: str) -> None:
    try:
        parsed = urlsplit(value)
        if parsed.scheme not in {"http", "https"} or not parsed.hostname or parsed.username is not None or parsed.password is not None:
            raise ValueError("expected HTTP(S) URL without credentials")
        _ = parsed.port
        if any(c.isspace() or ord(c) < 32 for c in value) or "\\" in value:
            raise ValueError("whitespace, controls or backslashes")
    except ValueError as exc:
        raise ValidationError(f"{label}: invalid URL ({exc})") from exc


def _schema(value: Any, filename: str) -> None:
    schema = json.loads((SCHEMAS / filename).read_text(encoding="utf-8"))
    errors = list(Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(value))
    if errors:
        messages = [f"{'.'.join(map(str, e.absolute_path)) or '<root>'}: {e.message}" for e in errors[:15]]
        raise ValidationError("Schema validation failed: " + "; ".join(messages))


def allowed_tracks(problem: Mapping[str, Any]) -> set[str]:
    """Mirror workflow-core.ts; cross-kind tests keep this dispatch policy aligned."""
    tracks = set(TRACKS)
    record_type = problem.get("recordType", "research-question")
    if record_type not in BENCHMARK:
        tracks.remove("benchmark")
    if problem.get("researchStatus") in SETTLED or record_type in {"research-result", "dataset-membership"}:
        tracks.remove("research")
    return tracks


def _source_checks(submission: dict, problem: Mapping[str, Any]) -> None:
    source = submission["source"]
    known = {"name": problem.get("source"), "key": problem.get("sourceKey"), "id": problem.get("sourceId"), "revision": problem.get("sourceRevision")}
    for key, value in known.items():
        if isinstance(value, str) and value and source[key] != value:
            raise ValidationError(f"source.{key} does not match the referenced catalogue record")
    urls = {value for value in [problem.get("sourceUrl"), problem.get("ref"), problem.get("problemSpec", {}).get("statement", {}).get("sourceUrl")] if isinstance(value, str) and value}
    urls.update(f["url"] for f in problem.get("formalization", {}).get("files", []) if isinstance(f, dict) and isinstance(f.get("url"), str))
    if urls and source["url"] not in urls:
        raise ValidationError("source.url does not match an identified source link for this catalogue record")
    if source["url"] is not None:
        _check_url(source["url"], "source.url")
    if submission["track"] not in allowed_tracks(problem):
        raise ValidationError(f"Track {submission['track']} is not offered for record type/status {problem.get('recordType')}/{problem.get('researchStatus')}")


def _check_content(path: str, data: bytes) -> None:
    suffix = PurePosixPath(path).suffix.lower()
    if suffix in TEXT_SUFFIXES:
        try:
            decoded = data.decode("utf-8")
        except UnicodeError as exc:
            raise ValidationError(f"{path}: text artifacts must be UTF-8") from exc
        if "\0" in decoded:
            raise ValidationError(f"{path}: NUL bytes are not valid text artifacts")
    elif suffix in BINARY_SIGNATURES:
        if not data.startswith(BINARY_SIGNATURES[suffix]):
            raise ValidationError(f"{path}: content does not match its file type")
    else:
        raise ValidationError(f"{path}: unsupported local artifact type; use an immutable external evidence URL")


def _package_files(package: Path, root: Path) -> dict[str, bytes]:
    files: dict[str, bytes] = {}
    total = directories = 0
    for current, dirs, names in os.walk(package, followlinks=False):
        current_path = Path(current)
        directories += 1
        if directories > MAX_DIRECTORIES:
            raise ValidationError("Too many artifact directories")
        for name in dirs:
            path = current_path / name
            _no_symlinks(path, root)
            rel = path.relative_to(package).as_posix()
            if rel != "artifacts":
                _safe_relative(rel)
        for name in names:
            path = current_path / name
            rel = path.relative_to(package).as_posix()
            if rel not in {"submission.json", "report.md"}:
                _safe_relative(rel)
            _no_symlinks(path, root)
            limit = MAX_MANIFEST if rel == "submission.json" else MAX_REPORT if rel == "report.md" else MAX_ARTIFACT
            data = _read_regular(path, limit)
            _check_content(rel, data)
            files[rel] = data
            total += len(data)
            if len(files) > MAX_FILES or total > MAX_PACKAGE:
                raise ValidationError("Contribution exceeds package file-count or total-size limit")
    if not {"submission.json", "report.md"} <= files.keys():
        raise ValidationError("Package requires submission.json and report.md")
    if len(files["report.md"].strip()) < 80:
        raise ValidationError("report.md must contain a substantive report (at least 80 bytes)")
    return files


def validate_package(package: Path | str, problems: Mapping[str, Mapping[str, Any]], *, root: Path = ROOT) -> dict:
    root = Path(root).resolve()
    package = _within_root(package, root)
    rel = package.relative_to(root)
    if len(rel.parts) != 3 or rel.parts[:2] != ("work", "submissions") or not UUID_RE.fullmatch(rel.parts[2]):
        raise ValidationError("Package path must be work/submissions/<lowercase UUID>")
    _no_symlinks(package, root)
    if not package.is_dir():
        raise ValidationError("Submission package must be a directory")
    files = _package_files(package, root)
    submission = parse_json(files["submission.json"], "submission.json")
    _schema(submission, "contribution.schema.json")
    if submission["id"] != package.name:
        raise ValidationError("Submission ID does not match its package directory")
    problem = problems.get(submission["problemId"])
    if problem is None:
        raise ValidationError(f"Unknown problemId: {submission['problemId']}")
    _source_checks(submission, problem)
    if digest(files["report.md"]) != submission["report"]["sha256"]:
        raise ValidationError("report.md SHA-256 does not match the manifest; refresh the declared hash after editing")
    listed = {"submission.json", "report.md"}
    seen = set()
    for item in submission["evidence"]:
        if "url" in item:
            _check_url(item["url"], "evidence.url")
        if "path" in item:
            path = _safe_relative(item["path"])
            if path in seen:
                raise ValidationError(f"Duplicate local evidence path: {path}")
            seen.add(path)
            if path not in files:
                raise ValidationError(f"Missing local evidence file: {path}")
            if digest(files[path]) != item["sha256"]:
                raise ValidationError(f"SHA-256 mismatch for {path}")
            listed.add(path)
    if files.keys() != listed:
        raise ValidationError("Unlisted artifact files: " + ", ".join(sorted(files.keys() - listed)))
    return {
        "id": submission["id"], "problemId": submission["problemId"], "sha256": digest(files["submission.json"]),
        "files": [str(rel / name) for name in sorted(files)], "manifest": submission,
    }


def validate_review(path: Path | str, submissions: Mapping[str, dict], *, root: Path = ROOT) -> dict:
    root = Path(root).resolve()
    path = _within_root(path, root)
    rel = path.relative_to(root)
    if len(rel.parts) != 3 or rel.parts[:2] != ("work", "reviews") or path.suffix != ".json" or not UUID_RE.fullmatch(path.stem):
        raise ValidationError("Review path must be work/reviews/<lowercase UUID>.json")
    _no_symlinks(path, root)
    review = parse_json(_read_regular(path, MAX_MANIFEST), path.name)
    _schema(review, "review.schema.json")
    if review["id"] != path.stem:
        raise ValidationError("Review ID does not match its filename")
    target = submissions.get(review["submissionId"])
    if target is None:
        raise ValidationError("Review references an unknown or invalid submission")
    if review["submissionSha256"] != target["sha256"]:
        raise ValidationError("Stale review: submissionSha256 does not match the exact current manifest")
    if review["verdict"] == "accepted-contribution" and review["reviewer"].casefold() == target["manifest"]["author"].casefold():
        raise ValidationError("A contributor cannot accept their own contribution")
    if _date(review["createdAt"]) < _date(target["manifest"]["createdAt"]):
        raise ValidationError("Review date precedes the submission")
    for item in review["evidence"]:
        _check_url(item["url"], "review evidence.url")
    return {"id": review["id"], "submissionId": review["submissionId"], "path": rel.as_posix(), "review": review}


def _date(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def _fixture(path: Path) -> dict[str, dict]:
    data = parse_json(path.read_bytes(), "problem fixtures")
    if isinstance(data, dict) and "problems" in data:
        data = data["problems"]
    rows = list(data.values()) if isinstance(data, dict) else data
    if not isinstance(rows, list) or any(not isinstance(row, dict) or not isinstance(row.get("id"), str) for row in rows):
        raise ValidationError("Problem fixture must be an ID map, list or {problems: [...]} of problem objects")
    result = {row["id"]: row for row in rows}
    if len(result) != len(rows):
        raise ValidationError("Duplicate fixture problem ID")
    return result


def load_problems(root: Path, wanted: set[str]) -> dict[str, dict]:
    """Load only requested source records. Never reads proof files or executes importers."""
    found: dict[str, dict] = {}
    if not wanted:
        return found
    native = {ident for ident in wanted if not ident.startswith("ext-")}
    meta = {}
    for filename in ("data/catalog.json", "data/extra.json"):
        if not native - found.keys():
            break
        path = root / filename
        if not path.exists():
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        if filename == "data/catalog.json":
            meta = data.get("meta", {})
        for row in data.get("problems", []):
            if row.get("id") in native:
                found[row["id"]] = dict(row)
    # Packed native records use fixed column layouts already checked by catalogue CI.
    if native - found.keys() and (root / "data/extra2.json").exists():
        data = json.loads((root / "data/extra2.json").read_text(encoding="utf-8"))
        for row in data.get("rows", []):
            if row[0] in native and row[0] not in found:
                found[row[0]] = {"id": row[0], "title": row[1], "source": data["sources"][row[2]], "ref": row[5], "kind": "unformalized"}
    remaining_mo = {ident for ident in native - found.keys() if re.fullmatch(r"mo-\d+", ident)}
    if remaining_mo and (root / "data/extra3.json.gz").exists():
        with gzip.open(root / "data/extra3.json.gz", "rt", encoding="utf-8") as stream:
            data = json.load(stream)
        for row in data.get("rows", []):
            ident = f"mo-{row[0]}"
            if ident in remaining_mo:
                found[ident] = {"id": ident, "title": row[1], "source": "MathOverflow (not formalized)", "ref": f"https://mathoverflow.net/questions/{row[0]}", "kind": "unformalized"}
        del data
    for manifest_path in sorted((root / "data/imported").glob("*.manifest.json")):
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        key = manifest.get("sourceKey") or manifest_path.name.removesuffix(".manifest.json")
        prefix = manifest.get("idPrefix") or f"ext-{key}-"
        ids = {ident for ident in wanted - found.keys() if ident.startswith(prefix)}
        if not ids:
            continue
        archives = manifest.get("archives") or [{"file": manifest.get("dataFile") or f"{key}.jsonl.gz"}]
        for archive in archives:
            name = archive["file"]
            if not re.fullmatch(r"[A-Za-z0-9._-]+\.jsonl\.gz", name):
                raise ValidationError("Unsafe catalogue archive path")
            with gzip.open(manifest_path.parent / name, "rt", encoding="utf-8") as stream:
                for line in stream:
                    row = json.loads(line)
                    if row.get("id") in ids:
                        found[row["id"]] = row
            if ids <= found.keys():
                break
    # Match the native catalogue's kind normalization without opening proof
    # contents. Presence checks and curated status records carry no new proof
    # assertion from a contribution. Existing generated cards, when present,
    # provide the final displayed type/status after the same catalogue build.
    statements = {}
    if any(p.get("kind") == "unformalized" for ident, p in found.items() if ident in native):
        path = root / "data/statements.json"
        if path.exists():
            statements = json.loads(path.read_text(encoding="utf-8"))
    known = set()
    path = root / "content/open_review.json"
    if native and path.exists():
        known.update(json.loads(path.read_text(encoding="utf-8")).get("known", {}))
    elsewhere_paths = [root / "data/settled_elsewhere.json", *sorted((root / "data/settled_elsewhere").glob("*.json"))] if native else []
    for path in elsewhere_paths:
        if path.exists():
            known.update(json.loads(path.read_text(encoding="utf-8")).get("entries", {}))
    for ident, problem in found.items():
        if ident in native:
            if problem.get("kind") == "warmup" and problem.get("category") == "textbook" and ident not in {"ComplexityTheory.coP_eq_P", "ComplexityTheory.P_subset_BPP"}:
                problem["kind"] = "known"
            if problem.get("kind") == "open" and re.match(r"^(proved|disproved|solved)\b", problem.get("erdosState") or "") and not re.search(r"\.variants?\.", problem.get("decl", "")) and not (root / "proofs" / f"{ident}.lean").exists():
                problem["kind"] = "known"
            if problem.get("kind") == "unformalized" and ident in statements:
                problem.update({key: statements[ident][key] for key in ("decl", "module", "lean", "file") if key in statements[ident]})
                problem["kind"] = "open"
            if ident in known and problem.get("kind") in {"open", "unformalized"}:
                problem["kind"] = "known"
        problem.setdefault("recordType", "formalization-task" if problem.get("kind") in {"known", "warmup"} else "research-question")
        problem.setdefault("researchStatus", "solved" if problem.get("kind") in {"known", "warmup"} else "open" if problem.get("kind") in {"open", "unformalized"} else "not-applicable")
        if ident in native and ident not in statements and not problem.get("ref") and problem.get("file") and meta.get("upstream") and meta.get("upstreamCommit"):
            problem["problemSpec"] = {"statement": {"sourceUrl": f"{meta['upstream']}/blob/{meta['upstreamCommit']}/{problem['file']}"}}
    cards_path = root / "data/gen/cards.json"
    if cards_path.exists():
        cards = json.loads(cards_path.read_text(encoding="utf-8"))
        for group in ("rows", "workOnlyRows"):
            for row in cards.get(group, []):
                if row[0] in found and len(row) >= 17:
                    found[row[0]]["kind"] = cards["kinds"][row[3]]
                    found[row[0]]["recordType"] = cards["recordTypes"][row[14]]
                    found[row[0]]["researchStatus"] = "solved" if group == "workOnlyRows" else cards["researchStatuses"][row[15]]
    editorial = root / "catalogue/status-overrides.json"
    if editorial.exists():
        for row in json.loads(editorial.read_text(encoding="utf-8")).get("entries", []):
            if row.get("id") in found:
                found[row["id"]]["researchStatus"] = row["status"]
    # A published source-status override affects task routing, not a contribution's claim status.
    override = root / "data/status_overrides.json"
    if override.exists():
        for row in json.loads(override.read_text(encoding="utf-8")).get("entries", []):
            if row.get("id") in found and row.get("status") in {"solved", "claimed", "open"}:
                found[row["id"]]["researchStatus"] = {"claimed": "claimed-solved"}.get(row["status"], row["status"])
    return found


def package_paths(root: Path) -> list[Path]:
    directory = root / "work/submissions"
    if not directory.exists() and not directory.is_symlink():
        return []
    _no_symlinks(directory, root)
    result = []
    for entry in sorted(directory.iterdir()):
        if not UUID_RE.fullmatch(entry.name):
            raise ValidationError(f"Unexpected path in work/submissions: {entry.name}")
        result.append(entry)
    return result


def review_paths(root: Path) -> list[Path]:
    directory = root / "work/reviews"
    if not directory.exists() and not directory.is_symlink():
        return []
    _no_symlinks(directory, root)
    result = []
    for entry in sorted(directory.iterdir()):
        if entry.suffix != ".json" or not UUID_RE.fullmatch(entry.stem):
            raise ValidationError(f"Unexpected path in work/reviews: {entry.name}")
        result.append(entry)
    return result


def validate_all(*, root: Path = ROOT, packages: list[Path] | None = None, problems: Mapping[str, dict] | None = None, include_reviews: bool = True, catalogue_root: Path | None = None) -> dict:
    root = Path(root).resolve()
    paths = package_paths(root) if packages is None else [_within_root(path, root) for path in packages]
    errors = []
    wanted = set()
    for path in paths:
        try:
            _no_symlinks(path, root)
            raw = parse_json(_read_regular(path / "submission.json", MAX_MANIFEST), "submission.json")
            if isinstance(raw, dict) and isinstance(raw.get("problemId"), str):
                wanted.add(raw["problemId"])
        except ValidationError as exc:
            errors.append(f"{path.name}: {exc}")
    if problems is None:
        problems = load_problems(Path(catalogue_root).resolve() if catalogue_root is not None else root, wanted)
    submissions = []
    for path in paths:
        try:
            submissions.append(validate_package(path, problems, root=root))
        except ValidationError as exc:
            message = f"{path.name}: {exc}"
            if message not in errors:
                errors.append(message)
    by_id = {item["id"]: item for item in submissions}
    if len(by_id) != len(submissions):
        errors.append("Duplicate submission ID")
    reviews = []
    if include_reviews:
        for path in review_paths(root):
            try:
                reviews.append(validate_review(path, by_id, root=root))
            except ValidationError as exc:
                errors.append(f"{path.name}: {exc}")
    return {"ok": not errors, "submissions": submissions, "reviews": reviews, "errors": errors}


def public_result(result: dict) -> dict:
    return {
        "ok": result["ok"],
        "submissions": [{key: item[key] for key in ("id", "problemId", "sha256", "files")} for item in result["submissions"]],
        "reviews": [{key: item[key] for key in ("id", "submissionId", "path")} for item in result["reviews"]],
        "errors": result["errors"],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--package", type=Path)
    group.add_argument("--all", action="store_true")
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--catalogue-root", type=Path, help="Trusted catalogue checkout; schemas always come from the validator's own checkout")
    parser.add_argument("--problems", type=Path, help="Explicit local problem fixtures for tests; no network calls")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        result = validate_all(root=args.root, packages=[args.package] if args.package else None,
                              problems=_fixture(args.problems) if args.problems else None, include_reviews=args.package is None,
                              catalogue_root=args.catalogue_root)
    except (ValidationError, OSError, ValueError) as exc:
        result = {"ok": False, "submissions": [], "reviews": [], "errors": [str(exc)]}
    output = public_result(result)
    if args.json:
        print(json.dumps(output, ensure_ascii=False))
    elif output["ok"]:
        print(f"Validated {len(output['submissions'])} proposed contributions and {len(output['reviews'])} scoped reviews. No artifacts executed; no scientific or proof verdict issued.")
    else:
        for error in output["errors"]:
            print(error, file=sys.stderr)
    return 0 if output["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
