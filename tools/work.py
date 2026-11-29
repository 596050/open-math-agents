#!/usr/bin/env python3
"""Discover, coordinate and submit scoped academic contributions.

Only the explicit submit command writes to GitHub, through gh. Check validates
data and hashes; it never runs a command recorded in a contributed artifact.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import uuid

TRACKS = ("research", "specify", "formalize", "benchmark", "reproduce", "review")
DEFAULT_SITE = "http://localhost:3001"
DEFAULT_REPOSITORY = "596050/open-singularity-agents"
MAX_RESPONSE_BYTES = 8 * 1024 * 1024
MAX_FILE_BYTES = 10 * 1024 * 1024
MAX_PACKAGE_BYTES = 25 * 1024 * 1024


class WorkError(Exception):
    pass


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def repository_name(value: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]{0,38}/[A-Za-z0-9_.-]+", value) or value.split("/")[1] in (".", ".."):
        raise WorkError("repository must be a GitHub owner/name")
    return value


def site_origin(value: str) -> str:
    parsed = urllib.parse.urlsplit(value)
    if parsed.scheme not in ("http", "https") or not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment or parsed.path not in ("", "/"):
        raise WorkError("site must be an HTTP(S) origin without credentials, query or path")
    if parsed.scheme == "http" and parsed.hostname not in ("localhost", "127.0.0.1", "::1"):
        raise WorkError("use HTTPS for a remote site; HTTP is supported for localhost")
    return value.rstrip("/")


def identifier(value: str) -> str:
    try:
        result = str(uuid.UUID(value))
    except (ValueError, AttributeError):
        raise WorkError("submission ID must be a UUID") from None
    if value.lower() != result:
        raise WorkError("submission ID must use canonical UUID syntax")
    return result


def handle_name(value: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]{0,38}", value):
        raise WorkError("author must be a GitHub handle without @")
    return value


def json_bytes(value) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf8")


class NoRedirect(urllib.request.HTTPRedirectHandler):
    # A lease token must never follow a redirect to another origin.
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class WorkClient:
    def __init__(self, root: Path, site: str, repository: str):
        self.root = root.resolve()
        self.site = site_origin(site)
        self.repository = repository_name(repository)

    def request(self, path: str, *, payload=None, text=False):
        if not path.startswith("/") or path.startswith("//"):
            raise WorkError("invalid API path")
        body = None if payload is None else json_bytes(payload)
        headers = {"Accept": "text/plain" if text else "application/json", "User-Agent": "academic-work-cli/1"}
        if body is not None:
            headers["Content-Type"] = "application/json"
        request = urllib.request.Request(self.site + path, data=body, headers=headers, method="GET" if body is None else "POST")
        try:
            with urllib.request.build_opener(NoRedirect()).open(request, timeout=30) as response:
                raw = response.read(MAX_RESPONSE_BYTES + 1)
                if len(raw) > MAX_RESPONSE_BYTES:
                    raise WorkError("site response exceeds the bounded response size")
        except urllib.error.HTTPError as exc:
            try:
                detail = json.loads(exc.read(8192)).get("error", "request failed")
            except (ValueError, AttributeError):
                detail = "request failed"
            raise WorkError(f"site returned HTTP {exc.code}: {str(detail)[:200]}") from None
        except (urllib.error.URLError, TimeoutError) as exc:
            raise WorkError(f"site is unavailable: {exc}") from None
        try:
            return raw.decode("utf8") if text else json.loads(raw)
        except (UnicodeError, ValueError):
            raise WorkError("site returned invalid UTF-8 or JSON") from None

    def run(self, command: list[str], *, input: bytes | None = None) -> str:
        try:
            result = subprocess.run(command, input=input, stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=self.root, timeout=120, check=False)
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise WorkError(f"could not run {command[0]}: {exc}") from None
        if result.returncode:
            error = result.stderr.decode("utf8", errors="replace").strip() or result.stdout.decode("utf8", errors="replace").strip()
            raise WorkError(f"{command[0]} failed: {error[-2000:]}")
        return result.stdout.decode("utf8")

    def gh(self, endpoint: str, payload=None):
        command = ["gh", "api", endpoint]
        if payload is not None:
            command += ["--method", "POST", "--input", "-"]
        try:
            return json.loads(self.run(command, input=None if payload is None else json_bytes(payload)))
        except ValueError:
            raise WorkError("gh returned invalid JSON") from None

    def handle(self, supplied: str | None) -> str:
        return handle_name(supplied or self.gh("user")["login"])

    def safe_path(self, relative: str, *, parents=False) -> Path:
        parts = PurePosixPath(relative).parts
        if not parts or relative.startswith("/") or "\\" in relative or any(p in ("", ".", "..") for p in parts) or str(PurePosixPath(relative)) != relative:
            raise WorkError("unsafe repository-relative path")
        current = self.root
        for index, part in enumerate(parts):
            current = current / part
            if current.is_symlink():
                raise WorkError(f"symlinks are not accepted: {relative}")
            if index < len(parts) - 1:
                if parents:
                    current.mkdir(exist_ok=True)
                if current.exists() and not current.is_dir():
                    raise WorkError(f"parent is not a directory: {relative}")
        return current

    def read_file(self, relative: str) -> bytes:
        path = self.safe_path(relative)
        try:
            before = path.lstat()
            if not stat.S_ISREG(before.st_mode) or before.st_nlink != 1 or before.st_mode & 0o111 or before.st_size > MAX_FILE_BYTES:
                raise WorkError(f"not a bounded, non-linked, non-executable regular file: {relative}")
            descriptor = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0))
            with os.fdopen(descriptor, "rb") as source:
                info = os.fstat(source.fileno())
                if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or (info.st_dev, info.st_ino) != (before.st_dev, before.st_ino):
                    raise WorkError(f"file changed while it was opened: {relative}")
                data = source.read(MAX_FILE_BYTES + 1)
                if len(data) != before.st_size or len(data) > MAX_FILE_BYTES:
                    raise WorkError(f"file size changed while it was read: {relative}")
                return data
        except OSError as exc:
            raise WorkError(f"cannot read {relative}: {exc.strerror}") from None

    def package(self, value: str) -> str:
        if "/" not in value and "\\" not in value:
            return "work/submissions/" + identifier(value)
        path = Path(value)
        if path.is_absolute():
            try:
                value = path.relative_to(self.root).as_posix()
            except ValueError:
                raise WorkError("package must be inside this repository") from None
        parts = PurePosixPath(value).parts
        if len(parts) != 3 or parts[:2] != ("work", "submissions"):
            raise WorkError("package must be work/submissions/<UUID>")
        result = "work/submissions/" + identifier(parts[2])
        self.safe_path(result)
        return result

    def initialize(self, problem: str, track: str | None, author: str, submission_id: str | None = None):
        sid = identifier(submission_id) if submission_id else str(uuid.uuid4())
        package = self.package(sid)
        destination = self.safe_path(package, parents=True)
        if destination.exists():
            raise WorkError("package already exists; init never overwrites an existing contribution")
        parameters = {"id": sid, "handle": handle_name(author)}
        if track:
            parameters["track"] = track
        route = "/api/work/" + urllib.parse.quote(problem, safe="") + "/submission?"
        manifest = self.request(route + urllib.parse.urlencode({**parameters, "format": "json"}))
        report = self.request(route + urllib.parse.urlencode({**parameters, "format": "markdown"}), text=True).encode("utf8")
        if not isinstance(manifest, dict) or manifest.get("id") != sid or manifest.get("problemId") != problem or manifest.get("author") != author or manifest.get("track") not in TRACKS or (track and manifest["track"] != track):
            raise WorkError("site returned a template for a different contribution")
        if manifest.get("report", {}).get("path") != "report.md" or manifest.get("claim", {}).get("status") != "proposed":
            raise WorkError("site returned an unsupported report path or claim status")
        manifest["report"]["sha256"] = digest(report)
        destination.mkdir()  # Exclusive creation, including when another init raced us.
        (destination / "report.md").write_bytes(report)
        (destination / "submission.json").write_bytes(json_bytes(manifest))
        return {"id": sid, "package": package, "problemId": problem, "track": manifest["track"], "state": "draft", "next": f"Edit the report and manifest, then run: python3 tools/work.py check {sid} --refresh-hashes"}

    def refresh_hashes(self, package: str):
        manifest_path = package + "/submission.json"
        manifest = json.loads(self.read_file(manifest_path))
        report = manifest.get("report", {})
        if report.get("path") != "report.md":
            raise WorkError("report must be report.md")
        report["sha256"] = digest(self.read_file(package + "/report.md"))
        for item in manifest.get("evidence", []):
            if "path" not in item:
                continue
            relative = item["path"]
            if not isinstance(relative, str) or (relative != "report.md" and not relative.startswith("artifacts/")):
                raise WorkError("local evidence must be report.md or below artifacts/")
            item["sha256"] = digest(self.read_file(package + "/" + relative))
        # Only explicit --refresh-hashes rewrites a manifest; ordinary check is read-only.
        destination = self.safe_path(manifest_path)
        with tempfile.NamedTemporaryFile(dir=destination.parent, prefix=".hash-refresh-", delete=False) as temporary:
            temporary.write(json_bytes(manifest))
            name = temporary.name
        try:
            os.chmod(name, 0o644)
            os.replace(name, destination)
        finally:
            if os.path.exists(name):
                os.unlink(name)

    def validate(self, package: str):
        script = self.root / "scripts/work/validate.py"
        result = json.loads(self.run([sys.executable, str(script), "--package", package, "--json"]))
        if not result.get("ok") or len(result.get("submissions", [])) != 1:
            raise WorkError("package did not pass the contribution validator")
        submission = result["submissions"][0]
        if submission.get("id") != package.rsplit("/", 1)[1]:
            raise WorkError("validator returned a different package")
        return result

    def snapshot(self, package: str, validation):
        rows = validation["submissions"][0]
        listed = rows.get("files")
        if not isinstance(listed, list) or not listed or len(listed) != len(set(listed)) or len(listed) > 128:
            raise WorkError("validator returned an invalid exact file list")
        actual = set()
        for directory, dirs, files in os.walk(self.safe_path(package), followlinks=False):
            for name in dirs + files:
                path = Path(directory) / name
                if path.is_symlink():
                    raise WorkError("a package path became a symlink after validation")
            actual.update((Path(directory) / name).relative_to(self.root).as_posix() for name in files)
        if actual != set(listed) or any(not isinstance(p, str) or not p.startswith(package + "/") for p in listed):
            raise WorkError("package file set changed after validation")
        files = {path: self.read_file(path) for path in sorted(listed)}
        if sum(map(len, files.values())) > MAX_PACKAGE_BYTES:
            raise WorkError("contribution package exceeds transfer limit")
        raw = files.get(package + "/submission.json", b"")
        if digest(raw) != rows.get("sha256"):
            raise WorkError("manifest changed after validation; run check again")
        manifest = json.loads(raw)
        references = [manifest["report"]] + [item for item in manifest["evidence"] if "path" in item]
        for reference in references:
            path = package + "/" + reference["path"]
            if path not in files or digest(files[path]) != reference["sha256"]:
                raise WorkError("report or artifact changed after validation; refresh hashes and check again")
        return manifest, files

    def submit(self, package: str, *, head_repository: str | None = None, dry_run=False):
        validation = self.validate(package)
        manifest, files = self.snapshot(package, validation)
        head_repository = repository_name(head_repository or self.repository)
        plan = {"repository": self.repository, "headRepository": head_repository, "package": package, "files": list(files), "manifestSha256": digest(files[package + "/submission.json"])}
        if dry_run:
            return {**plan, "dryRun": True, "remoteWrites": False}
        login = self.handle(None)
        if manifest["author"].lower() != login.lower():
            raise WorkError("manifest author must match the authenticated gh account")
        target = self.gh(f"repos/{self.repository}")
        base_branch = target["default_branch"]
        if not isinstance(base_branch, str) or not base_branch or any(c.isspace() for c in base_branch):
            raise WorkError("repository returned an invalid default branch")
        if head_repository != self.repository:
            head = self.gh(f"repos/{head_repository}")
            network = lambda repo: (repo.get("source") or repo)["id"]
            if network(head) != network(target):
                raise WorkError("head repository must be in the configured target's fork network")
        ref = self.gh(f"repos/{self.repository}/git/ref/heads/{urllib.parse.quote(base_branch, safe='')}")
        base_sha = ref["object"]["sha"]
        commit = self.gh(f"repos/{self.repository}/git/commits/{base_sha}")
        base_tree = commit["tree"]["sha"]
        # A new package must not replace an existing contributor's UUID directory.
        cursor = base_tree
        for component in package.split("/"):
            tree = self.gh(f"repos/{self.repository}/git/trees/{cursor}")
            if tree.get("truncated"):
                raise WorkError("cannot establish that the new package path is unused")
            matching = [row for row in tree["tree"] if row["path"] == component]
            if not matching:
                break
            if matching[0]["type"] != "tree":
                raise WorkError("submission destination overlaps an existing file")
            cursor = matching[0]["sha"]
        else:
            raise WorkError("submission UUID already exists on the target; use a new package UUID")
        branch = "work/" + manifest["id"]
        title = f"work ({manifest['track']}): {manifest['problemId']}"[:240]
        tree_rows = []
        for path, content in files.items():
            uploaded = self.gh(f"repos/{head_repository}/git/blobs", {"encoding": "base64", "content": base64.b64encode(content).decode("ascii")})
            expected = hashlib.sha1(b"blob " + str(len(content)).encode("ascii") + b"\0" + content).hexdigest()
            if uploaded.get("sha") != expected:
                raise WorkError("GitHub returned a different blob hash; no branch was created")
            tree_rows.append({"path": path, "mode": "100644", "type": "blob", "sha": uploaded["sha"]})
        tree = self.gh(f"repos/{head_repository}/git/trees", {"base_tree": base_tree, "tree": tree_rows})
        created = self.gh(f"repos/{head_repository}/git/commits", {"message": title, "tree": tree["sha"], "parents": [base_sha]})
        # Creating a new ref is atomic; an existing branch is never force-updated.
        self.gh(f"repos/{head_repository}/git/refs", {"ref": "refs/heads/" + branch, "sha": created["sha"]})
        body = (
            f"Proposed {manifest['track']} contribution for `{manifest['problemId']}`.\n\n"
            f"Package: `{package}`\nManifest SHA-256: `{plan['manifestSha256']}`\n"
            f"Workspace: {self.site}/work/{urllib.parse.quote(manifest['problemId'], safe='')}\n\n"
            "Validated with scripts/work/validate.py (schema, provenance, paths and content hashes). "
            "No contributed commands were executed. This requests catalogue contribution review; "
            "it does not assert a solved problem, accepted proof or prize eligibility.\n"
        )
        with tempfile.TemporaryDirectory(prefix="academic-work-pr-") as temporary:
            body_file = Path(temporary) / "body.md"
            body_file.write_text(body, encoding="utf8")
            try:
                pull_request = self.run(["gh", "pr", "create", "--repo", self.repository, "--base", base_branch, "--head", head_repository.split("/")[0] + ":" + branch, "--title", title, "--body-file", str(body_file)]).strip()
            except WorkError as exc:
                raise WorkError(f"branch {head_repository}:{branch} was created, but the PR was not created: {exc}") from None
        return {**plan, "branch": branch, "commit": created["sha"], "pullRequest": pull_request}

    def lease_path(self, problem: str, track: str) -> Path:
        key = digest((self.site + "\0" + self.repository + "\0" + problem + "\0" + track).encode("utf8"))
        return self.safe_path(".oma/work/leases/" + key + ".json", parents=True)

    def save_lease(self, path: Path, value):
        path.parent.chmod(0o700)
        if path.is_symlink():
            raise WorkError("lease state must not be a symlink")
        with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".lease-", delete=False) as temporary:
            temporary.write(json_bytes(value))
            name = temporary.name
        os.chmod(name, 0o600)
        os.replace(name, path)

    def coordinate(self, action: str, problem: str, track: str, *, author=None, agent="academic-work-cli", note=None):
        path = self.lease_path(problem, track)
        if action == "claim":
            response = self.request("/api/work/claim", payload={"problem": problem, "track": track, "handle": self.handle(author), "agent": agent})
            lease = response.get("lease", {})
            token = response.get("token")
            if response.get("stored") is not True or not isinstance(token, str) or not token or lease.get("problemId") != problem or lease.get("track") != track:
                raise WorkError("site did not confirm a stored reservation; no lease was saved")
            self.save_lease(path, {"site": self.site, "repository": self.repository, "problem": problem, "track": track, "token": token, "lease": lease})
            return {"stored": True, "lease": lease, "tokenStoredLocally": True}
        try:
            local = json.loads(path.read_text())
        except (OSError, ValueError):
            raise WorkError("no local reservation for this site/problem/track; run claim first") from None
        if any(local.get(key) != value for key, value in {"site": self.site, "repository": self.repository, "problem": problem, "track": track}.items()) or not isinstance(local.get("token"), str):
            raise WorkError("local lease belongs to a different site, repository, problem or track")
        payload = {"token": local["token"]}
        if action == "note":
            if not note or not note.strip() or len(note) > 4000:
                raise WorkError("note must contain 1–4000 characters")
            payload["text"] = note
        response = self.request("/api/work/" + action, payload=payload)
        if response.get("stored") is not True:
            raise WorkError("site did not confirm persistence; local lease was retained")
        if action == "release":
            if response.get("released") is not True:
                raise WorkError("site did not confirm release; local lease was retained")
            path.unlink()
        elif action == "beat" and isinstance(response.get("lease"), dict):
            local["lease"] = response["lease"]
            self.save_lease(path, local)
        return {key: value for key, value in response.items() if key != "token"}


def parser():
    command = argparse.ArgumentParser(description=__doc__)
    command.add_argument("--site", default=os.environ.get("OMA_SITE") or os.environ.get("NEXT_PUBLIC_SITE_URL") or DEFAULT_SITE)
    command.add_argument("--repo", default=os.environ.get("OMA_REPOSITORY") or os.environ.get("NEXT_PUBLIC_REPOSITORY") or DEFAULT_REPOSITORY)
    command.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1], help="repository checkout (default: the checkout containing this script)")
    actions = command.add_subparsers(dest="action", required=True)
    discover = actions.add_parser("discover", help="search all academic records and work tracks")
    for flag in ("q", "discipline", "source", "record-type", "research-status"):
        discover.add_argument("--" + flag)
    discover.add_argument("--track", choices=TRACKS)
    discover.add_argument("--limit", type=int, default=20, choices=range(1, 101), metavar="1..100")
    read = actions.add_parser("read", help="read the agent brief; --json returns the workspace data")
    read.add_argument("problem")
    read.add_argument("--track", choices=TRACKS)
    read.add_argument("--json", action="store_true")
    initialize = actions.add_parser("init", help="create a draft contribution package without overwriting anything")
    initialize.add_argument("problem")
    initialize.add_argument("--track", choices=TRACKS)
    initialize.add_argument("--handle")
    initialize.add_argument("--id", help="optional new UUID; otherwise generate one")
    check = actions.add_parser("check", help="validate the package without executing artifacts")
    check.add_argument("package")
    check.add_argument("--refresh-hashes", action="store_true", help="explicitly update report and declared artifact hashes before validation")
    submit = actions.add_parser("submit", help="explicitly create a contribution PR through gh")
    submit.add_argument("package")
    submit.add_argument("--dry-run", action="store_true", help="validate and list exact files without GitHub calls")
    submit.add_argument("--head-repo", help="existing writable fork in the target repository's network")
    for action in ("claim", "beat", "note", "release"):
        sub = actions.add_parser(action, help=action + " a reservation or progress note")
        sub.add_argument("problem")
        sub.add_argument("--track", choices=TRACKS, required=True)
        if action == "claim":
            sub.add_argument("--handle")
            sub.add_argument("--agent", default=os.environ.get("OMA_AGENT") or "academic-work-cli")
        if action == "note":
            sub.add_argument("file", help="UTF-8 note file, or - for standard input")
    return command


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        client = WorkClient(args.root, args.site, args.repo)
        if args.action == "discover":
            query = {key: getattr(args, attr) for key, attr in (("q", "q"), ("discipline", "discipline"), ("source", "source"), ("recordType", "record_type"), ("researchStatus", "research_status"), ("track", "track"), ("limit", "limit")) if getattr(args, attr) is not None}
            result = client.request("/api/work?" + urllib.parse.urlencode(query))
        elif args.action == "read":
            query = "?" + urllib.parse.urlencode({"track": args.track}) if args.track else ""
            path = urllib.parse.quote(args.problem, safe="")
            result = client.request(("/api/work/" + path if args.json else "/work/" + path + "/agent.txt") + query, text=not args.json)
        elif args.action == "init":
            result = client.initialize(args.problem, args.track, client.handle(args.handle), args.id)
        elif args.action in ("check", "submit"):
            package = client.package(args.package)
            if args.action == "check":
                if args.refresh_hashes:
                    client.refresh_hashes(package)
                result = client.validate(package)
            else:
                result = client.submit(package, head_repository=args.head_repo, dry_run=args.dry_run)
        else:
            note = None
            if args.action == "note":
                note = sys.stdin.read(4001) if args.file == "-" else Path(args.file).read_text(encoding="utf8")
            result = client.coordinate(args.action, args.problem, args.track, author=getattr(args, "handle", None), agent=getattr(args, "agent", "academic-work-cli"), note=note)
        print(result if isinstance(result, str) else json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (WorkError, OSError, ValueError, KeyError, TypeError) as exc:
        print(f"work: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
