#!/usr/bin/env python3
"""Authorize work review/attribution changes using only a trusted base checkout.

Run THIS SCRIPT FROM THE TRUSTED BASE, never from pull-request code:
  python3 trusted/scripts/work/review_policy.py --base trusted \
      --candidate candidate --author "$PR_AUTHOR" --json

PR_AUTHOR must come from GitHub's event, not a manifest or candidate workflow.
This helper reads files only. It does not run candidate scripts, fetch artifacts,
approve a scientific claim, or create a native proof verdict.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True
_spec = importlib.util.spec_from_file_location("trusted_work_validator", Path(__file__).with_name("validate.py"))
validator = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(validator)
ValidationError = validator.ValidationError
HANDLE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})$")
POLICY = "work/reviewers.json"


def read_file(root: Path, relative: str, *, optional: bool = False) -> bytes | None:
    path = root / relative
    if optional and not path.exists() and not path.is_symlink():
        return None
    validator._no_symlinks(path, root)
    return validator._read_regular(path, validator.MAX_MANIFEST)


def policy_value(data: bytes) -> dict:
    value = validator.parse_json(data, "review policy")
    if not isinstance(value, dict) or set(value) != {"schemaVersion", "repository", "reviewers"}:
        raise ValidationError("Review policy requires exactly schemaVersion, repository and reviewers")
    if value["schemaVersion"] != "1.0.0" or not isinstance(value["repository"], str) or not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", value["repository"]):
        raise ValidationError("Invalid review policy version or repository")
    people = value["reviewers"]
    if not isinstance(people, list) or not 1 <= len(people) <= 100 or any(not isinstance(person, str) or not HANDLE.fullmatch(person) for person in people):
        raise ValidationError("Review policy requires 1–100 GitHub reviewer handles")
    if len({person.casefold() for person in people}) != len(people):
        raise ValidationError("Duplicate reviewer handle")
    return value


def file_map(root: Path, relative: str, reviews: bool) -> dict[str, bytes]:
    directory = root / relative
    if not directory.exists() and not directory.is_symlink():
        return {}
    validator._no_symlinks(directory, root)
    result = {}
    if reviews:
        for path in validator.review_paths(root):
            name = path.relative_to(root).as_posix()
            result[name] = read_file(root, name)
    else:
        for package in validator.package_paths(root):
            name = (package / "submission.json").relative_to(root).as_posix()
            result[name] = read_file(root, name)
    return result


def check_policy(base: Path, candidate: Path, author: str) -> dict:
    base, candidate = Path(base).resolve(), Path(candidate).resolve()
    if not HANDLE.fullmatch(author):
        raise ValidationError("Trusted PR author must be a GitHub login")
    base_bytes = read_file(base, POLICY, optional=True)
    if base_bytes is None:
        raise ValidationError("Trusted base has no reviewer policy; bootstrap must be handled by the trusted workflow with no submission/review files")
    policy = policy_value(base_bytes)
    authorized = author.casefold() in {person.casefold() for person in policy["reviewers"]}
    errors = []
    changes = []
    candidate_bytes = read_file(candidate, POLICY, optional=True)
    if candidate_bytes != base_bytes:
        changes.append(POLICY)
        if not authorized:
            errors.append("Only reviewers listed in the trusted base policy may change the reviewer policy")
        if candidate_bytes is None:
            errors.append("The reviewer policy cannot be deleted")
        else:
            try:
                policy_value(candidate_bytes)
            except ValidationError as exc:
                errors.append(str(exc))

    base_reviews = file_map(base, "work/reviews", True)
    candidate_reviews = file_map(candidate, "work/reviews", True)
    reviewed_ids = set()
    for path, data in base_reviews.items():
        review = validator.parse_json(data, path)
        validator._schema(review, "review.schema.json")
        reviewed_ids.add(review["submissionId"])
    for path in sorted(base_reviews.keys() | candidate_reviews.keys()):
        old, new = base_reviews.get(path), candidate_reviews.get(path)
        if old == new:
            continue
        changes.append(path)
        if not authorized:
            errors.append(f"{path}: PR author is not an authorized reviewer in the trusted base policy")
        if old is not None:
            errors.append(f"{path}: reviews are append-only; add a new review instead of editing or deleting one")
        if new is None:
            continue
        try:
            review = validator.parse_json(new, path)
            validator._schema(review, "review.schema.json")
            if review["id"] != Path(path).stem:
                raise ValidationError("Review ID does not match filename")
            if review["reviewer"].casefold() != author.casefold():
                errors.append(f"{path}: declared reviewer must match the trusted PR author")
        except ValidationError as exc:
            errors.append(f"{path}: {exc}")

    # The attribution check makes submission.author trustworthy for later
    # self-approval checks. A listed reviewer may curate an existing package,
    # but cannot silently replace its recorded contributor identity.
    base_submissions = file_map(base, "work/submissions", False)
    candidate_submissions = file_map(candidate, "work/submissions", False)
    for path in sorted(base_submissions.keys() | candidate_submissions.keys()):
        old, new = base_submissions.get(path), candidate_submissions.get(path)
        if old == new:
            continue
        changes.append(path)
        old_value = validator.parse_json(old, path) if old is not None else None
        new_value = validator.parse_json(new, path) if new is not None else None
        for value in (old_value, new_value):
            if value is not None and (not isinstance(value, dict) or not isinstance(value.get("author"), str) or not HANDLE.fullmatch(value["author"])):
                raise ValidationError(f"{path}: invalid submission author")
        if old_value is None:
            if new_value["author"].casefold() != author.casefold():
                errors.append(f"{path}: new submission author must match the trusted PR author")
        else:
            if old_value.get("id") in reviewed_ids:
                errors.append(f"{path}: reviewed packages are immutable; create a new submission UUID for revised work and retain the earlier reviews")
            if not authorized and old_value["author"].casefold() != author.casefold():
                errors.append(f"{path}: only its contributor or a base-policy reviewer may change this contribution")
            if new_value is not None and new_value["author"].casefold() != old_value["author"].casefold():
                errors.append(f"{path}: existing contribution author cannot be replaced")

    # A report/artifact edit changes its manifest hash declarations when valid;
    # candidate validation enforces this. Validate all packages separately after
    # this policy gate so source/schema/integrity failures also fail CI.
    return {"ok": not errors, "author": author, "policySource": "trusted-base", "authorizedReviewer": authorized,
            "protectedChanges": changes, "errors": errors}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--author", required=True)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        result = check_policy(args.base, args.candidate, args.author)
    except (ValidationError, OSError, ValueError) as exc:
        result = {"ok": False, "author": args.author, "policySource": "trusted-base", "errors": [str(exc)]}
    if args.json:
        print(json.dumps(result, ensure_ascii=False))
    elif result["ok"]:
        print("Review policy and contribution attribution authorized by the trusted base; no scientific verdict issued.")
    else:
        for error in result["errors"]:
            print(error, file=sys.stderr)
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
