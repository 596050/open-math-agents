#!/usr/bin/env python3
"""Reproduce imported catalogue snapshots from the revisions in their manifests.

Offline by default. --fetch may create missing, pinned Git clones and fetch
missing public HTTP snapshots. Existing repositories and HTTP caches are never
reset or overwritten. Only this project's import adapters are executed.
"""
from __future__ import annotations

import argparse
import ast
import gzip
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from typing import Any

from shard import shard_source
from snapshot_artifacts import check_artifacts


ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts" / "catalogue"
REPOSITORY = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
GIT_REVISION = re.compile(r"^[0-9a-f]{40,64}$")
# These adapters read committed objects, including from --no-checkout clones.
OBJECT_READERS = {"import_cs.py", "import_lean.py", "import_openai_math.py"}
# These adapters use versioned source snapshots already retained in this checkout.
COMMITTED_SNAPSHOT_READERS = {
    "import_mathfin.py": ("--snapshots", "catalogue/snapshots/mathfin"),
    "import_additional_sources.py": ("--snapshots", "catalogue/snapshots/additional"),
    "import_lean_sources.py": ("--snapshots-dir", "catalogue/snapshots/lean"),
    "import_standard_sources.py": ("--snapshots", "catalogue/snapshots/standard"),
}
# These adapters consume the reviewed snapshots retained in this repository.
# Their upstream URLs are provenance, not instructions to fetch or run code.
OFFLINE_ADAPTERS = {
    "clay-physics": "import_physics_supplement.py",
    "formal-conjectures-physics-assets": "import_physics_supplement.py",
    "kerrproblems": "import_physics_supplement.py",
    "physlib-api-maps": "import_physics_supplement.py",
    "princeton-mathphys": "import_physics_supplement.py",
    "openai-math-manuscripts": "import_openai_math_manuscripts.py",
}


def adapter_sources() -> dict[str, tuple[Path, str | None]]:
    """Read trusted adapter declarations without importing them or running code."""
    sources: dict[str, tuple[Path, str | None]] = {
        key: (SCRIPTS / filename, None) for key, filename in OFFLINE_ADAPTERS.items()
    }
    for script in sorted(SCRIPTS.glob("import_*.py")):
        tree = ast.parse(script.read_text(encoding="utf8"), filename=str(script))
        declaration = next((node.value for node in tree.body if isinstance(node, ast.Assign)
                            and any(isinstance(t, ast.Name) and t.id == "SOURCES" for t in node.targets)), None)
        if declaration is None:
            continue
        specs = ast.literal_eval(declaration)
        for key, spec in specs.items():
            if key in sources:
                raise ValueError(f"Source {key!r} is declared by more than one adapter")
            if isinstance(spec, dict):
                repository = spec.get("repository")
            else:
                repository = next((value for value in spec if isinstance(value, str) and REPOSITORY.fullmatch(value)), None)
            if repository is not None and not REPOSITORY.fullmatch(repository):
                raise ValueError(f"Invalid repository in {script.name}: {repository!r}")
            sources[key] = (script, repository)
    return sources


def git(repo: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(repo), *args], text=True, env={**os.environ, "GIT_NO_LAZY_FETCH": "1"}).strip()


def read_lock(key: str) -> dict[str, Any]:
    path = ROOT / "data" / "imported" / f"{key}.manifest.json"
    if not path.is_file():
        raise ValueError(f"{key}: no recorded manifest; run its adapter once and review the new source before syncing")
    lock = json.loads(path.read_text(encoding="utf8"))
    if lock.get("sourceKey") != key or not (lock.get("sourceRevision") or lock.get("revision")):
        raise ValueError(f"{path}: source key or pinned revision missing")
    return lock


def prepare_repository(sources_root: Path, repository: str, revision: str, *, fetch: bool, object_reader: bool) -> None:
    if not GIT_REVISION.fullmatch(revision):
        raise ValueError(f"{repository}: expected a pinned Git commit, got {revision!r}")
    directory = sources_root / repository.replace("/", "__")
    if not directory.exists():
        if not fetch:
            raise ValueError(f"Missing source {directory}; prepare its pinned clone or repeat with --fetch")
        sources_root.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix=f".{directory.name}.fetch-", dir=sources_root) as temporary:
            temporary = Path(temporary)
            subprocess.run(["git", "init", "--quiet", str(temporary)], check=True)
            git(temporary, "remote", "add", "origin", f"https://github.com/{repository}.git")
            sparse_nla = repository == "ajt60gaibb/OpenProblemsInNLA"
            fetch_flags = ["--filter=blob:none"] if sparse_nla else []
            git(temporary, "fetch", "--quiet", "--depth", "1", *fetch_flags, "origin", revision)
            if sparse_nla:
                git(temporary, "config", "remote.origin.promisor", "true")
                git(temporary, "config", "remote.origin.partialclonefilter", "blob:none")
                git(temporary, "update-ref", "--no-deref", "HEAD", revision)
                # Trusted local adapter selects registered inputs, excluding duplicated proof archives.
                from import_science import prepare_nla_checkout
                prepare_nla_checkout(temporary)
            elif object_reader:
                git(temporary, "update-ref", "--no-deref", "HEAD", revision)
            else:
                git(temporary, "-c", "core.hooksPath=/dev/null", "checkout", "--quiet", "--detach", revision)
            temporary.rename(directory)
    actual = git(directory, "rev-parse", "HEAD")
    if actual != revision:
        raise ValueError(f"{repository}: HEAD is {actual}, manifest pins {revision}; use a separate pinned clone (existing checkouts are never reset)")
    if not object_reader and git(directory, "status", "--porcelain"):
        raise ValueError(f"{repository}: source checkout has local changes; file-based adapters require a clean pinned checkout")


def validate_staged(key: str, staging: Path, lock: dict[str, Any]) -> dict[str, Any]:
    """Check the generated artifact against both its manifest and the reviewed pin."""
    path = staging / f"{key}.manifest.json"
    manifest = json.loads(path.read_text(encoding="utf8"))
    if manifest.get("sourceKey") != key:
        raise ValueError(f"{key}: staged manifest source key mismatch")
    revision = manifest.get("sourceRevision") or manifest.get("revision")
    expected = lock.get("sourceRevision") or lock.get("revision")
    if revision != expected:
        raise ValueError(f"{key}: input snapshot changed ({revision} != {expected}); preserve the pinned cache, or run its adapter directly and review an intentional source update")
    if manifest.get("importedCount") != lock["importedCount"]:
        raise ValueError(f"{key}: imported count changed at the pinned revision; review the adapter update before publishing")
    artifact = staging / f"{key}.jsonl.gz"
    if not artifact.is_file():
        raise ValueError(f"{key}: adapter did not produce a gzip snapshot")
    digest = hashlib.sha256()
    count = 0
    prefix = manifest.get("idPrefix") or f"ext-{key}-"
    revisions = {revision, *manifest.get("recordRevisions", [])}
    with gzip.open(artifact, "rb") as stream:
        for line in stream:
            digest.update(line)
            if not line.strip():
                continue
            row = json.loads(line)
            if row.get("sourceKey") != key or not row.get("id", "").startswith(prefix):
                raise ValueError(f"{key}: generated record source key or namespace mismatch")
            if row.get("sourceRevision") not in revisions:
                raise ValueError(f"{key}: generated record revision differs from its manifest")
            count += 1
    if count != manifest["importedCount"]:
        raise ValueError(f"{key}: gzip payload count does not match its manifest")
    payload_hash = digest.hexdigest()
    if manifest.get("payloadSha256") and manifest["payloadSha256"] != payload_hash:
        raise ValueError(f"{key}: gzip payload checksum does not match its manifest")
    if lock.get("payloadSha256") and lock["payloadSha256"] != payload_hash:
        raise ValueError(f"{key}: payload changed at the pinned revision; run the adapter directly and review the intentional update")
    if manifest.get("compressedSha256"):
        compressed_hash = hashlib.sha256()
        with artifact.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                compressed_hash.update(chunk)
        if compressed_hash.hexdigest() != manifest["compressedSha256"]:
            raise ValueError(f"{key}: gzip file checksum does not match its manifest")
    return manifest



def sync(sources_root: Path, snapshots_root: Path, output_dir: Path, selected: list[str] | None = None, *, fetch: bool = False) -> list[dict[str, Any]]:
    available = adapter_sources()
    keys = list(dict.fromkeys(selected or sorted(available)))
    unknown = sorted(set(keys) - available.keys())
    if unknown:
        raise ValueError(f"Unknown source(s): {', '.join(unknown)}")
    locks = {key: read_lock(key) for key in keys}
    prepared: set[str] = set()
    groups: dict[Path, list[str]] = {}
    for key in keys:
        script, repository = available[key]
        groups.setdefault(script, []).append(key)
        if repository:
            lock = locks[key]
            if lock.get("sourceRepository") != f"https://github.com/{repository}":
                raise ValueError(f"{key}: adapter repository differs from recorded manifest")
            if script.name in COMMITTED_SNAPSHOT_READERS:
                continue
            revision = lock.get("sourceRevision") or lock["revision"]
            signature = f"{repository}@{revision}"
            if signature not in prepared:
                prepare_repository(sources_root, repository, revision, fetch=fetch, object_reader=script.name in OBJECT_READERS)
                prepared.add(signature)
    output_dir.mkdir(parents=True, exist_ok=True)
    manifests = []
    # Validate all sources before publishing any changed outputs.
    with tempfile.TemporaryDirectory(prefix=".catalogue-sync-", dir=output_dir.parent) as temporary:
        staging = Path(temporary)
        for script, group in groups.items():
            if script.name in OFFLINE_ADAPTERS.values():
                offline_root = staging / ".offline" / script.stem
                command = [sys.executable, str(script), "--root", str(offline_root)]
                if script.name == "import_physics_supplement.py":
                    command.extend(["--snapshot", str(ROOT / "catalogue/snapshots/physics"),
                                    "--existing-imports", str(ROOT / "data/imported")])
                else:
                    command.extend(["--inventory", str(ROOT / "catalogue/snapshots/openai-math-manuscripts/inventory.json.gz")])
                subprocess.run(command, check=True, env={**os.environ, "GIT_NO_LAZY_FETCH": "1"})
                # All sidecars and source observations must reproduce exactly.
                # Publishing a subset must not replace global crosswalks/catalogues.
                artifacts = {p.relative_to(offline_root): p.read_bytes()
                             for p in offline_root.rglob("*") if p.is_file()}
                check_artifacts(ROOT, artifacts)
                for key in group:
                    for suffix in [".jsonl.gz", ".manifest.json"]:
                        shutil.copyfile(offline_root / "data/imported" / f"{key}{suffix}", staging / f"{key}{suffix}")
                continue
            command = [sys.executable, str(script), "--output-dir", str(staging)]
            committed = COMMITTED_SNAPSHOT_READERS.get(script.name)
            if committed:
                flag, relative = committed
                command.extend([flag, str(ROOT / relative)])
            else:
                command.extend(["--sources-root", str(sources_root)])
            for key in group:
                command.extend(["--source", key])
            if script.name == "import_science.py":
                command.extend(["--snapshots-root", str(snapshots_root)])
                if fetch:
                    command.append("--fetch")
            subprocess.run(command, check=True, env={**os.environ, **({} if fetch else {"GIT_NO_LAZY_FETCH": "1"})})
        for key in keys:
            manifest = validate_staged(key, staging, locks[key])
            if locks[key].get("archives"):
                limits = locks[key].get("archiveLimits", {})
                manifest = shard_source(staging, key, max_bytes=limits.get("maxCompressedBytes", 512 * 1024), max_records=limits.get("maxRecords", 1000))
                if locks[key].get("payloadSha256") and manifest["payloadSha256"] != locks[key]["payloadSha256"]:
                    raise ValueError(f"{key}: normalized records changed at the pinned revision; review the adapter update before publishing")
            manifests.append(manifest)
        for key, manifest in zip(keys, manifests):
            data_files = [item["file"] for item in manifest.get("archives", [])] or [f"{key}.jsonl.gz"]
            for name in [*data_files, f"{key}.manifest.json"]:
                source = staging / name
                destination = output_dir / source.name
                # Keep existing file timestamps when the reproducible output is identical.
                if not destination.exists() or source.read_bytes() != destination.read_bytes():
                    shutil.copyfile(source, destination)
            keep = set(data_files)
            pattern = re.compile(re.escape(key) + r"\.part-\d{5,}\.jsonl\.gz")
            for old in output_dir.iterdir():
                if old.is_file() and pattern.fullmatch(old.name) and old.name not in keep: old.unlink()
            if manifest.get("archives"): (output_dir / f"{key}.jsonl.gz").unlink(missing_ok=True)
        if (staging / "licenses").is_dir():
            (output_dir / "licenses").mkdir(exist_ok=True)
            for notice in (staging / "licenses").iterdir():
                if notice.is_file(): shutil.copyfile(notice, output_dir / "licenses" / notice.name)
    return manifests


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources-root", type=Path, required=True)
    parser.add_argument("--snapshots-root", type=Path)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "data" / "imported")
    parser.add_argument("--source", choices=sorted(adapter_sources()), action="append", help="Import one source; repeatable")
    parser.add_argument("--fetch", action="store_true", help="Create missing pinned clones and fetch missing public HTTP snapshots")
    args = parser.parse_args()
    snapshots = args.snapshots_root or args.sources_root / "external-snapshots"
    try:
        manifests = sync(args.sources_root, snapshots, args.output_dir, args.source, fetch=args.fetch)
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"catalogue sync: {error}\n")
    print(json.dumps({"sources": len(manifests), "records": sum(m["importedCount"] for m in manifests), "network": args.fetch}, sort_keys=True))


if __name__ == "__main__":
    main()
