"""Import physics catalogues from pinned local source checkouts.

No upstream JavaScript, Lean, build script, or proof is executed. Sources with
unclear or partial redistribution grants contribute metadata and links only.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import re
import subprocess
from collections import Counter
from pathlib import Path


class LiteralError(ValueError):
    pass


class JSLiteral:
    """A deliberately small parser for data literals in the upstream catalogue.

    Supports JSON-like literals, quoted/raw-template strings, literal constants,
    and string concatenation. Function calls, getters, methods, and arbitrary
    JavaScript expressions are rejected rather than executed.
    """

    def __init__(self, text: str, offset: int = 0, constants: dict | None = None):
        self.text, self.i = text, offset
        self.constants = constants or {}

    def fail(self, why: str):
        raise LiteralError(f"{why} at offset {self.i}: {self.text[self.i:self.i+80]!r}")

    def skip(self):
        while self.i < len(self.text):
            m = re.match(r"\s+|//[^\n]*(?:\n|$)|/\*[\s\S]*?\*/", self.text[self.i:])
            if not m:
                return
            self.i += m.end()

    def expect(self, token: str):
        self.skip()
        if not self.text.startswith(token, self.i):
            self.fail(f"Expected {token!r}")
        self.i += len(token)

    def identifier(self) -> str:
        self.skip()
        m = re.match(r"[A-Za-z_$][A-Za-z0-9_$]*", self.text[self.i:])
        if not m:
            self.fail("Expected identifier")
        self.i += m.end()
        return m.group()

    def escape(self) -> str:
        if self.i >= len(self.text):
            self.fail("Unterminated escape")
        c = self.text[self.i]
        self.i += 1
        short = {"n": "\n", "r": "\r", "t": "\t", "b": "\b", "f": "\f", "v": "\v", "0": "\0"}
        if c in short:
            return short[c]
        if c == "\n":
            return ""
        if c == "\r":
            if self.text[self.i:self.i+1] == "\n":
                self.i += 1
            return ""
        if c in ("x", "u"):
            if c == "u" and self.text[self.i:self.i+1] == "{":
                end = self.text.find("}", self.i + 1)
                if end < 0:
                    self.fail("Unterminated unicode escape")
                val = int(self.text[self.i+1:end], 16)
                self.i = end + 1
                return chr(val)
            length = 2 if c == "x" else 4
            val = int(self.text[self.i:self.i+length], 16)
            self.i += length
            return chr(val)
        return c

    def string(self, raw: bool = False) -> str:
        quote = self.text[self.i]
        self.i += 1
        out = []
        while self.i < len(self.text):
            c = self.text[self.i]
            self.i += 1
            if c == quote:
                return "".join(out)
            if c == "\\":
                if raw:
                    if self.i >= len(self.text):
                        self.fail("Unterminated raw template")
                    out.extend([c, self.text[self.i]])
                    self.i += 1
                else:
                    out.append(self.escape())
            elif quote == "`" and c == "$" and self.text[self.i:self.i+1] == "{":
                self.i += 1
                name = self.identifier()
                self.expect("}")
                if name not in self.constants or not isinstance(self.constants[name], str):
                    self.fail(f"Unknown template constant {name}")
                out.append(self.constants[name])
            else:
                out.append(c)
        self.fail("Unterminated string")

    def atom(self):
        self.skip()
        c = self.text[self.i:self.i+1]
        if c in ('"', "'", "`"):
            return self.string()
        if c == "{":
            self.i += 1
            result = {}
            while True:
                self.skip()
                if self.text[self.i:self.i+1] == "}":
                    self.i += 1
                    return result
                key = self.string() if self.text[self.i:self.i+1] in ('"', "'") else self.identifier()
                self.expect(":")
                result[key] = self.value()
                self.skip()
                if self.text[self.i:self.i+1] != "}":
                    self.expect(",")
        if c == "[":
            self.i += 1
            result = []
            while True:
                self.skip()
                if self.text[self.i:self.i+1] == "]":
                    self.i += 1
                    return result
                result.append(self.value())
                self.skip()
                if self.text[self.i:self.i+1] != "]":
                    self.expect(",")
        if re.match(r"[-0-9]", c):
            m = re.match(r"-?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?", self.text[self.i:])
            if not m:
                self.fail("Bad number")
            self.i += m.end()
            return float(m.group()) if any(x in m.group() for x in ".eE") else int(m.group())
        name = self.identifier()
        self.skip()
        if name == "r" and self.text[self.i:self.i+1] == "`":
            return self.string(raw=True)
        if name in {"true", "false", "null"}:
            return {"true": True, "false": False, "null": None}[name]
        if name in self.constants:
            return self.constants[name]
        self.fail(f"Unsupported expression or unknown constant {name}")

    def value(self):
        value = self.atom()
        self.skip()
        while self.text[self.i:self.i+1] == "+":
            self.i += 1
            right = self.atom()
            if not isinstance(value, str) or not isinstance(right, str):
                self.fail("Only string concatenation is supported")
            value += right
            self.skip()
        return value


def literal_constants(text: str) -> dict:
    constants = {}
    for m in re.finditer(r"^(?:export\s+)?const\s+([A-Za-z_$][A-Za-z0-9_$]*)\s*=\s*(?=[\"'`])", text, re.M):
        constants[m[1]] = JSLiteral(text, m.end(), constants).value()
    return constants


def js_records(path: Path) -> list[dict]:
    """Find complete record literals, without importing any upstream module."""
    text = path.read_text(encoding="utf-8")
    constants = literal_constants(text)
    records = []
    consumed = -1
    for m in re.finditer(r"\{\s*(?:id|key)\s*:\s*[\"']", text):
        if m.start() < consumed:
            continue
        parser = JSLiteral(text, m.start(), constants)
        record = parser.value()
        consumed = parser.i
        if isinstance(record, dict) and record.get("title") and (record.get("statement") or record.get("note")):
            record["_path"] = str(path)
            record["_line"] = text.count("\n", 0, m.start()) + 1
            records.append(record)
    return records


OQP_CATEGORIES = {
    "M": ("spectral", "Mathematical QM and spectral theory"),
    "B": ("many-body", "Quantum many-body theory"),
    "QF": ("qft", "Mathematical quantum field theory"),
    "E": ("entanglement", "Entanglement theory"),
    "N": ("nonlocality", "Nonlocality and measurement geometry"),
    "C": ("channels", "Quantum channels and Shannon theory"),
    "A": ("complexity", "Quantum algorithms and complexity"),
    "U": ("undecidability", "Computability and undecidability"),
    "O": ("open-systems", "Open systems and quantum thermodynamics"),
    "F": ("foundations", "Quantum foundations and operational frameworks"),
    "G": ("semiclassical-gravity", "Black holes and semiclassical gravity"),
    "H": ("holography", "Holography and gravitational complexity"),
    "QG": ("quantum-gravity", "Quantum gravity and cosmology"),
    "R": ("renormalization", "Renormalization group and critical phenomena"),
}

SOURCES = {
    "oqp": ("jpbruneton/open_quantum_problems", "Open Quantum Problems"),
    "qiqcop": ("Naixu-Guo/quantum-open-problems", "QIQCOP Zoo"),
    "physics-open-problems": ("jgmcm/problems", "Physics Open Problems"),
    "physlib": ("leanprover-community/physlib", "Physlib formalization tasks"),
}


def revision(path: Path) -> str:
    sha = subprocess.check_output(["git", "-C", str(path), "rev-parse", "HEAD"], text=True).strip()
    if not re.fullmatch(r"[0-9a-f]{40}", sha):
        raise ValueError(f"Invalid source revision: {sha!r}")
    return sha


def urls(value) -> list[str]:
    if isinstance(value, dict):
        text = "\n".join(str(v) for v in value.values())
    elif isinstance(value, list):
        text = "\n".join(str(v) for v in value)
    else:
        text = str(value or "")
    found = re.findall(r"https?://[^\s<>\"{}\\]+", text)
    return sorted({u.rstrip(".,;:)]'") for u in found if u})


def slug(value: str) -> str:
    safe = re.sub(r"[^A-Za-z0-9_.~-]+", "-", value).strip("-")
    if not safe:
        safe = hashlib.sha256(value.encode()).hexdigest()[:20]
    return safe


def base_record(key: str, source_id: str, sha: str, source_url: str, title: str) -> dict:
    repo, label = SOURCES[key]
    return {
        "id": f"ext-{key}-{slug(source_id)}",
        "sourceKey": key,
        "sourceId": source_id,
        "source": label,
        "sourceUrl": source_url,
        "sourceRepository": f"https://github.com/{repo}",
        "sourceRevision": sha,
        "title": title,
        "statement": "",
        "statementFormat": "text",
        "recordType": "research-question",
        "researchStatus": "unknown",
        "sourceStatus": "unknown",
        "disciplines": ["physics"],
        "fields": [],
        "tags": [],
        "authors": [],
        "references": [],
        "rights": {},
        "verification": {
            "method": "external-review",
            "state": "unverified",
            "note": "Source status is attributed to its catalogue; no solution or proof was independently verified during import.",
        },
    }


def named_literal(path: Path, name: str):
    text = path.read_text(encoding="utf-8")
    match = re.search(rf"(?:export\s+)?const\s+{re.escape(name)}\s*=\s*", text)
    if not match:
        raise LiteralError(f"Missing literal {name} in {path}")
    constants = literal_constants(text[:match.start()])
    for prior in re.finditer(r"^(?:export\s+)?const\s+([A-Za-z_$][A-Za-z0-9_$]*)\s*=\s*(?=\[)", text[:match.start()], re.M):
        constants[prior[1]] = JSLiteral(text, prior.end(), constants).value()
    return JSLiteral(text, match.end(), constants).value()


def import_oqp(root: Path, sha: str) -> tuple[list[dict], list[str]]:
    catalogue, proposals = [], []
    for path in sorted(root.glob("app/data/cat-*.js")):
        catalogue.extend(js_records(path))
    for path in sorted(root.glob("app/data/proposals*.js")):
        proposals.extend(js_records(path))
    if not catalogue or not proposals:
        raise ValueError("Open Quantum Problems source layout yielded an empty collection")
    crossrefs = named_literal(root / "app/data/crossrefs.js", "CROSSREFS")
    lean = named_literal(root / "app/data/lean-formulations.js", "LEAN_FORMULATIONS")
    records = []
    for raw, is_proposal in [(r, False) for r in catalogue] + [(r, True) for r in proposals]:
        sid = raw["key" if is_proposal else "id"]
        code = re.sub(r"\d+$", "", sid[1:] if is_proposal else sid)
        cat, field = OQP_CATEGORIES.get(code, (raw.get("cat", "other"), "Quantum physics"))
        record = base_record("oqp", sid, sha,
                             f"https://openquantumproblems.com/{'np' if is_proposal else 'p'}/{sid}", raw["title"])
        status = raw.get("status", "open")
        if is_proposal:
            record["recordType"] = "research-proposal"
            record["researchStatus"] = "archived" if raw.get("withdrawal") else "candidate"
            record["sourceStatus"] = "withdrawn" if raw.get("withdrawal") else "proposed"
        else:
            record["sourceStatus"] = "archived" if raw.get("archive") else status
            record["researchStatus"] = ("archived" if raw.get("archive") else
                                         {"improved": "partially-solved"}.get(status, status))
        record["statement"] = raw.get("statement") or raw.get("note", "")
        record["statementFormat"] = "markdown"
        record["fields"] = [field]
        if cat in {"complexity", "undecidability"}:
            record["disciplines"].append("computer-science")
        record["tags"] = sorted({cat, raw.get("horizon", "unrated"),
                                 *(["ai-proposal"] if is_proposal else [])})
        record["authors"] = ["Jean-Philippe Bruneton", "Open Quantum Problems contributors"]
        record["references"] = urls([raw.get("refs", []), raw.get("evidence", []),
                                     raw.get("baseline", "")])
        record["rights"] = {
            "license": "CC-BY-4.0", "mode": "full-text",
            "attribution": "Jean-Philippe Bruneton and Open Quantum Problems contributors; original research sources retain their own terms.",
            "licenseUrl": f"https://github.com/jpbruneton/open_quantum_problems/blob/{sha}/LICENSE-CONTENT",
            "changes": "Source fields mapped to a common catalogue schema; original statements preserved.",
        }
        meta = {k: v for k, v in raw.items() if k not in {"_path", "_line", "id", "key", "title", "statement", "note"}}
        meta.update({"sourcePath": str(Path(raw["_path"]).relative_to(root)), "sourceLine": raw["_line"]})
        if is_proposal:
            meta["proposalTier"] = "secondary" if sid.startswith("S") else "priority"
            meta["noveltyAssessment"] = "AI-proposed candidate, not an established open research question."
        else:
            meta["catalogues"] = [*raw.get("catalogues", []), *crossrefs.get(sid, [])]
            meta["leanFormulations"] = lean.get(sid, [])
        record["sourceMetadata"] = meta
        records.append(record)
    return records, [
        "Research statuses, claimed resolutions, and linked Lean proofs are source assertions, not independent verification.",
        "Archived entries and withdrawn proposals are retained with archived status; AI proposals remain research-proposal records.",
        "Static literal parsing rejects executable JavaScript; no upstream module or proof build runs.",
    ]


def import_qiqcop(root: Path, sha: str) -> tuple[list[dict], list[str]]:
    paths = sorted(root.glob("database/problems_json/*.json"))
    records = []
    for path in paths:
        raw = json.loads(path.read_text(encoding="utf-8"))
        sid = raw["id"]
        record = base_record("qiqcop", sid, sha, f"https://qiqc-op.com/problem/{sid}/", raw["title"])
        record["researchStatus"] = {"Unsolved": "open", "Solved": "solved"}.get(raw["status"], "unknown")
        record["sourceStatus"] = raw["status"]
        record["fields"] = raw.get("fields", [])
        if any(f.lower() in {"quantum algorithm", "quantum cryptography", "quantum error correction"}
               for f in record["fields"]):
            record["disciplines"].append("computer-science")
        record["tags"] = raw.get("topics", [])
        record["references"] = urls(raw.get("references", []))
        record["authors"] = ["QIQCOP Zoo contributors"]
        record["rights"] = {
            "license": "mixed; earlier content permissions unconfirmed", "mode": "metadata-only",
            "attribution": "QIQCOP Zoo; individual mathematical results belong to their cited authors.",
            "licenseUrl": f"https://github.com/Naixu-Guo/quantum-open-problems/blob/{sha}/LICENSING.md",
            "note": "No statement, progress narrative, reference prose, or commentary copied: CC BY 4.0 does not cover the entire earlier catalogue.",
        }
        metadata = raw.get("metadata", {})
        record["sourceMetadata"] = {
            "sourcePath": str(path.relative_to(root)), "ulid": raw.get("ulid"),
            "aliases": raw.get("aliases", []), "createdAt": metadata.get("createdAt"),
            "revision": metadata.get("revision"), "relatedProblemIds": metadata.get("relatedProblemIds", []),
            "difficulty": metadata.get("difficulty", "unrated"),
        }
        records.append(record)
    if not records:
        raise ValueError("QIQCOP catalogue is empty")
    return records, [
        "Metadata and links only: the upstream grant explicitly excludes earlier contributed research text unless permission is confirmed for the exact revision.",
        "Solved/Unsolved is a maintainer catalogue designation; upstream does not certify proofs and this import does not verify results.",
    ]


def problem_sections(text: str) -> dict[str, str]:
    labels = ["AREA", "TAGS", "CROSS-REFERENCES", "SOURCE / ATTRIBUTION", "STATUS CHECKED", "DIFFICULTY",
              "FORMALIZABILITY", "MACHINE-READABLE STATEMENT", "FORMALIZATION HOME", "PROBLEM", "GENERAL REMARKS",
              "FORMALIZABILITY NOTES", "SOME SPECULATION ON THE PROBLEM'S DIFFICULTY", "COMMENTS ON INTEREST",
              "VERIFICATION TARGET", "REFERENCES"]
    pattern = re.compile(r"^(" + "|".join(re.escape(x) for x in labels) + r")\s*$", re.M)
    matches = list(pattern.finditer(text))
    return {m[1]: text[m.end():matches[i+1].start() if i+1 < len(matches) else len(text)].strip()
            for i, m in enumerate(matches)}


def import_physics_open(root: Path, sha: str) -> tuple[list[dict], list[str]]:
    records = []
    for path in sorted(root.glob("catalogue/problems/*.txt")):
        text = path.read_text(encoding="utf-8")
        match = re.search(r"^#(\d{3})\s+(.+)$", text, re.M)
        if not match:
            raise ValueError(f"Missing physics problem identifier in {path}")
        sid, title = match.groups()
        sections = problem_sections(text)
        machine = json.loads(sections["MACHINE-READABLE STATEMENT"])
        if machine["id"] != sid:
            raise ValueError(f"Conflicting physics problem identifiers in {path}")
        record = base_record("physics-open-problems", sid, sha,
                             f"https://jgmcm.github.io/problems/#problem-{sid}", title)
        record["researchStatus"] = {"partial": "partially-solved"}.get(machine["status"], machine["status"])
        record["sourceStatus"] = text.splitlines()[0].strip()
        record["fields"] = [sections["AREA"]]
        record["tags"] = [t.strip() for t in sections["TAGS"].split(";") if t.strip()]
        record["authors"] = ["James G. McHugh / Physics Open Problems"]
        refs = sections.get("REFERENCES", "")
        record["references"] = sorted(set(urls(refs) + ["https://arxiv.org/abs/" + x
            for x in re.findall(r"arXiv:\s*([0-9]{4}\.[0-9]{4,5}(?:v\d+)?)", refs)]))
        record["rights"] = {
            "license": "unspecified", "mode": "metadata-only",
            "attribution": "Physics Open Problems, jgmcm/problems; source statements remain on the original site.",
            "note": "No repository-wide content license found; only identifiers, titles, classifications, source status, and links are imported.",
        }
        record["sourceMetadata"] = {
            "sourcePath": str(path.relative_to(root)), "statusChecked": sections.get("STATUS CHECKED"),
            "statusProvisional": True, "difficulty": sections.get("DIFFICULTY"),
            "formalizability": sections.get("FORMALIZABILITY"), "targetKind": machine.get("kind"),
            "relatedSourceIds": re.findall(r"\b\d{3}\b", sections.get("CROSS-REFERENCES", "")),
        }
        records.append(record)
    if not records:
        raise ValueError("Physics Open Problems source catalogue is empty")
    return records, [
        "Metadata and links only because no content redistribution license was found.",
        "The upstream open-status assessment is explicitly provisional and dated 20–21 July 2026.",
    ]


def lean_lex(text: str) -> tuple[str, dict[int, tuple[int, str]], list[tuple[int, int, str]]]:
    """Mask nested comments and strings, preserving offsets and line numbers."""
    mask = list(text)
    strings, docs = {}, []
    i = 0
    while i < len(text):
        start = i
        if text.startswith("--", i):
            end = text.find("\n", i)
            i = len(text) if end < 0 else end
        elif text.startswith("/-", i):
            is_doc = text.startswith("/--", i)
            depth, i = 1, i + 2
            while i < len(text) and depth:
                if text.startswith("/-", i):
                    depth, i = depth + 1, i + 2
                elif text.startswith("-/", i):
                    depth, i = depth - 1, i + 2
                else:
                    i += 1
            if depth:
                raise ValueError("Unterminated Lean block comment")
            if is_doc:
                docs.append((start, i, text[start+3:i-2].strip()))
        elif text[i] == '"':
            p = JSLiteral(text, i)
            value = p.string()
            i = p.i
            strings[start] = (i, value)
        else:
            i += 1
            continue
        for j in range(start, i):
            if mask[j] not in "\r\n":
                mask[j] = " "
    return "".join(mask), strings, docs


DECLARATION = re.compile(
    r"(?m)^[ \t]*(?:(?:public|private|protected|noncomputable|unsafe|partial|nonrec)\s+)*"
    r"(informal_lemma|informal_definition|semiformal_result|theorem|lemma|def|abbrev|instance)\b")


def lean_tasks(path: Path) -> list[dict]:
    text = path.read_text(encoding="utf-8")
    mask, strings, docs = lean_lex(text)
    declarations = list(DECLARATION.finditer(mask))
    tasks = []
    for match in re.finditer(r"(?m)^[ \t]*TODO\b", mask):
        pos = match.end()
        while pos < len(text) and text[pos].isspace():
            pos += 1
        if pos not in strings:
            continue
        end, content = strings[pos]
        tasks.append({"kind": "todo", "name": None, "tag": None, "content": content,
                      "declaration": text[match.start():end].strip(),
                      "line": text.count("\n", 0, match.start()) + 1})
    for i, match in enumerate(declarations):
        end = declarations[i+1].start() if i+1 < len(declarations) else len(text)
        kind = match[1]
        segment, code = text[match.start():end], mask[match.start():end]
        if kind not in {"informal_lemma", "informal_definition", "semiformal_result"}:
            if not re.search(r"\b(?:sorry|admit)\b", code):
                continue
            if "Meta" in path.parts:
                continue  # Quoted tactic syntax is implementation, not a missing physics proof.
            kind = "sorryful-result"
        pos = match.end()
        while pos < len(text) and text[pos].isspace():
            pos += 1
        tag = None
        if match[1] == "semiformal_result":
            if pos not in strings:
                raise ValueError(f"Semiformal result without a string tag in {path}")
            pos, tag = strings[pos]
        ident = re.match(r"\s*([^\s(:{=]+)", text[pos:])
        name = ident[1] if ident else "anonymous"
        if kind in {"informal_lemma", "informal_definition"}:
            tag_match = re.search(r'\btag\s*:=\s*"([^"\n]+)"', segment)
            tag = tag_match[1] if tag_match else None
        doc = ""
        for _, doc_end, content in reversed(docs):
            if doc_end <= match.start():
                between = mask[doc_end:match.start()].strip()
                if not between or re.fullmatch(r"(?:@\[[\s\S]*?\]\s*)+", between):
                    doc = content
                break
        # Stop display text at a following documentation block/namespace boundary;
        # missing-proof detection used the complete declaration interval above.
        display_end = len(segment)
        for boundary in re.finditer(r"(?m)^\s*(?:/--|/-!|namespace\s|end(?:\s|$)|section(?:\s|$))", segment):
            if boundary.start() > 0:
                display_end = boundary.start()
                break
        tasks.append({"kind": kind, "name": name, "tag": tag, "content": doc,
                      "declaration": segment[:display_end].strip(),
                      "line": text.count("\n", 0, match.start()) + 1})
    return sorted(tasks, key=lambda x: (x["line"], x["kind"]))


def import_physlib(root: Path, sha: str) -> tuple[list[dict], list[str]]:
    records = []
    for folder in ("Physlib", "PhyslibAlpha", "QuantumInfo"):
        for path in sorted((root / folder).rglob("*.lean")):
            relative = path.relative_to(root)
            module = str(relative.with_suffix("")).replace("/", ".")
            field = "Quantum information" if folder == "QuantumInfo" else re.sub(r"(?<=[a-z])(?=[A-Z])", " ", relative.parts[1])
            text = path.read_text(encoding="utf-8")
            author_match = re.search(r"Authors:\s*([^\n]+)", text[:1800])
            authors = [a.strip() for a in author_match[1].split(",")] if author_match else ["Physlib contributors"]
            for task in lean_tasks(path):
                identity = task["name"] or task["content"]
                digest = hashlib.sha256((module + "\0" + task["kind"] + "\0" + identity).encode()).hexdigest()[:24]
                sid = f"{module}::{task['name']}" if task["name"] else f"{module}::TODO:{digest}"
                title = (" ".join(task["content"].split())[:160] if task["kind"] == "todo" else
                         f"{task['kind'].replace('_', ' ').replace('-', ' ').capitalize()}: {task['name']}")
                source_url = f"https://github.com/leanprover-community/physlib/blob/{sha}/{relative}#L{task['line']}"
                record = base_record("physlib", sid, sha, source_url, title)
                record["id"] = f"ext-physlib-{task['kind'].replace('_', '-')}-{digest}"
                record["recordType"] = "formalization-task"
                record["researchStatus"] = "unknown"
                record["sourceStatus"] = task["kind"]
                record["statement"] = task["content"] or task["declaration"]
                record["statementFormat"] = "markdown" if task["content"] else "lean"
                record["fields"] = [field]
                record["tags"] = ["formalization", task["kind"], folder]
                record["authors"] = authors
                record["references"] = urls(record["statement"])
                record["rights"] = {
                    "license": "Apache-2.0", "mode": "full-text",
                    "attribution": f"Physlib contributors; source file authors: {', '.join(authors)}.",
                    "licenseUrl": f"https://github.com/leanprover-community/physlib/blob/{sha}/LICENSE",
                    "changes": "Task markers and documentation statically extracted; source code and proof checks were not executed.",
                }
                record["verification"] = {
                    "method": "lean", "state": "unverified",
                    "note": "An unfinished formalization or library task, not a claim of a novel unsolved physics problem. Lean builds and proof dependencies were not checked.",
                }
                record["sourceMetadata"] = {"sourcePath": str(relative), "sourceLine": task["line"],
                    "module": module, "declaration": task["declaration"], "upstreamTag": task["tag"],
                    "taskStatus": "unfinished-marker", "extraction": "static-source-scan"}
                records.append(record)
    if not records:
        raise ValueError("No current Physlib task markers found")
    return records, [
        "Formalization/library tasks are not classified as novel open scientific questions; researchStatus is unknown.",
        "Static scan of explicit TODO, informal, semiformal, and sorry/admit declaration markers; no Lean compiler or upstream generator was executed.",
        "The scan does not infer missing proofs through transitive dependencies and may include library maintenance tasks. Source links are pinned to the imported commit.",
    ]


IMPORTERS = {"oqp": import_oqp, "qiqcop": import_qiqcop,
             "physics-open-problems": import_physics_open, "physlib": import_physlib}


def write_output(output: Path, key: str, records: list[dict], sha: str, limitations: list[str]):
    records.sort(key=lambda r: r["id"])
    ids = [r["id"] for r in records]
    if len(ids) != len(set(ids)):
        raise ValueError(f"Duplicate record IDs in {key}: {[i for i, c in Counter(ids).items() if c > 1]}")
    for record in records:
        if not re.fullmatch(r"[A-Za-z0-9._~-]+", record["id"]):
            raise ValueError(f"Non-URL-safe record ID: {record['id']}")
        if record["rights"]["mode"] == "metadata-only" and record["statement"]:
            raise ValueError("Metadata-only source must not export a statement")
    output.mkdir(parents=True, exist_ok=True)
    payload = "".join(json.dumps(r, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n" for r in records).encode()
    (output / f"{key}.jsonl.gz").write_bytes(gzip.compress(payload, mtime=0))
    manifest = {"sourceKey": key, "source": SOURCES[key][1], "sourceRepository": f"https://github.com/{SOURCES[key][0]}",
        "revision": sha, "sourceRevision": sha, "rawCount": len(records), "importedCount": len(records),
        "dataFile": f"{key}.jsonl.gz", "complete": True,
        "licenses": sorted({r["rights"]["license"] for r in records}), "limitations": limitations,
        "URLs": [f"https://github.com/{SOURCES[key][0]}", *sorted({r["rights"].get("licenseUrl") for r in records if r["rights"].get("licenseUrl")})],
        "rightsModes": dict(sorted(Counter(r["rights"]["mode"] for r in records).items())),
        "disciplines": dict(sorted(Counter(d for r in records for d in r["disciplines"]).items())),
        "countsByType": dict(sorted(Counter(r["recordType"] for r in records).items())),
        "countsByStatus": dict(sorted(Counter(r["researchStatus"] for r in records).items())),
        "payloadSha256": hashlib.sha256(payload).hexdigest(), "deterministicGzipMtime": 0,
    }
    (output / f"{key}.manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources-root", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--source", choices=tuple(SOURCES), action="append")
    args = parser.parse_args()
    manifests = []
    for key in args.source or list(SOURCES):
        root = args.sources_root / SOURCES[key][0].replace("/", "__")
        sha = revision(root)
        records, limitations = IMPORTERS[key](root, sha)
        manifests.append(write_output(args.output_dir, key, records, sha, limitations))
    print(json.dumps([{k: m[k] for k in ("sourceKey", "rawCount", "importedCount", "countsByType", "countsByStatus", "revision")}
                      for m in manifests], indent=2))


if __name__ == "__main__":
    main()
