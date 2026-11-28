#!/usr/bin/env python3
"""Reproduce the static Progressions dependency audit; does not compile Lean."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

PIN = "adc7f1241b42e322a6451854ab7e4b4c146bf78a"
TARGET = "OAI.Combinatorics.Progressions.Results.Conclusions"
SOURCE_DIR = "lean/OAI/Combinatorics/Progressions"
FORBIDDEN = (
    "sorry admit axiom unsafe implemented_by native_decide sorryAx addDecl "
    "ofReduceBool trustCompiler skipKernelTC opaque extern elab macro syntax "
    "initialize run_cmd run_tac partial builtin_initialize local_elab set_option"
).split()
IMPORT = re.compile(
    r"^[ \t]*(?:(?:public|private|meta)[ \t]+)*import[ \t]+([^\n]+)", re.M
)
TOKENS = re.compile(r"\b(?:" + "|".join(FORBIDDEN) + r")\b")


def git(root: Path, *args: str) -> str:
    return subprocess.check_output(
        ["git", "-C", str(root), *args], text=True
    ).strip()


def masked_code(source: str) -> str:
    """Mask nested comments and double-quoted strings, preserving line numbers."""
    result = []
    pos = 0
    depth = 0
    quoted = False
    while pos < len(source):
        ch = source[pos]
        if depth:
            if source.startswith("/-", pos):
                depth += 1
                result.extend("  ")
                pos += 2
            elif source.startswith("-/", pos):
                depth -= 1
                result.extend("  ")
                pos += 2
            else:
                result.append("\n" if ch == "\n" else " ")
                pos += 1
        elif quoted:
            if ch == "\\" and pos + 1 < len(source):
                result.extend("\n" if c == "\n" else " " for c in source[pos:pos + 2])
                pos += 2
            else:
                quoted = ch != '"'
                result.append("\n" if ch == "\n" else " ")
                pos += 1
        elif source.startswith("--", pos):
            stop = source.find("\n", pos)
            stop = len(source) if stop == -1 else stop
            result.extend(" " * (stop - pos))
            pos = stop
        elif source.startswith("/-", pos):
            depth = 1
            result.extend("  ")
            pos += 2
        elif ch == '"':
            quoted = True
            result.append(" ")
            pos += 1
        else:
            result.append(ch)
            pos += 1
    if depth or quoted:
        raise ValueError("Unterminated comment or quoted string")
    return "".join(result)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path, help="Clean openai/math checkout at the audited pin")
    parser.add_argument("--manifest", type=Path, help="Optionally write per-source SHA-256 values")
    args = parser.parse_args()
    root = args.checkout.resolve()
    if git(root, "rev-parse", "HEAD") != PIN:
        raise SystemExit("Checkout HEAD does not match the audited commit")
    subprocess.run(
        ["git", "-C", str(root), "diff", "--exit-code", "HEAD", "--", SOURCE_DIR],
        check=True, stdout=subprocess.DEVNULL,
    )

    modules = {}
    external = set()
    missing = set()
    hits = []
    pending = [TARGET]
    while pending:
        name = pending.pop()
        if name in modules:
            continue
        relative = "lean/" + name.replace(".", "/") + ".lean"
        path = root / relative
        if not path.is_file():
            missing.add(name)
            continue
        raw = path.read_bytes()
        source = raw.decode("utf-8")
        code = masked_code(source)
        imports = [word for line in IMPORT.findall(code) for word in line.split()]
        local = [item for item in imports if item.startswith("OAI.")]
        external.update(set(imports) - set(local))
        for match in TOKENS.finditer(code):
            hits.append({"path": relative, "line": code.count("\n", 0, match.start()) + 1,
                         "token": match.group()})
        modules[name] = {"path": relative, "bytes": len(raw), "lines": len(source.splitlines()),
                         "imports": imports, "local": local,
                         "sha256": hashlib.sha256(raw).hexdigest()}
        pending.extend(local)

    visiting = set()
    depths = {}
    cycles = []

    def depth(name: str) -> int:
        if name in visiting:
            cycles.append(name)
            return 0
        if name in depths:
            return depths[name]
        if name not in modules:
            return 0
        visiting.add(name)
        value = 1 + max((depth(child) for child in modules[name]["local"]), default=0)
        visiting.remove(name)
        depths[name] = value
        return value

    max_depth = depth(TARGET)
    manifest = "".join(
        f'{item["sha256"]}  {item["path"]}\n'
        for item in sorted(modules.values(), key=lambda item: item["path"])
    )
    if args.manifest:
        args.manifest.write_text(manifest)
    output = {
        "kind": "static source audit, not Lean compilation or kernel verification",
        "commit": PIN,
        "target": TARGET,
        "modules": len(modules),
        "bytes": sum(item["bytes"] for item in modules.values()),
        "lines": sum(item["lines"] for item in modules.values()),
        "import_occurrences": sum(len(item["imports"]) for item in modules.values()),
        "max_module_depth_including_endpoint": max_depth,
        "missing_modules": sorted(missing),
        "cycle_entries": cycles,
        "external_imports": sorted(external),
        "masked_token_hits": hits,
        "manifest_sha256": hashlib.sha256(manifest.encode()).hexdigest(),
    }
    print(json.dumps(output, indent=2))
    if missing or cycles or hits:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
