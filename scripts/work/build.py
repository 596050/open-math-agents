#!/usr/bin/env python3
"""Build the deterministic read index of validated proposed contributions and scoped reviews."""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
_spec = importlib.util.spec_from_file_location("academic_work_validator", Path(__file__).with_name("validate.py"))
_validator = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_validator)
ROOT, VERSION, ValidationError = _validator.ROOT, _validator.VERSION, _validator.ValidationError
_date, _fixture, validate_all = _validator._date, _validator._fixture, _validator.validate_all


def build_index(result: dict) -> dict:
    if not result["ok"]:
        raise ValidationError("Cannot build an index with invalid submissions/reviews: " + "; ".join(result["errors"]))
    reviews: dict[str, list[dict]] = {}
    for item in result["reviews"]:
        review = item["review"]
        reviews.setdefault(review["submissionId"], []).append({key: review[key] for key in (
            "id", "verdict", "reviewer", "createdAt", "scope", "rationale", "submissionSha256", "evidence",
        )})
    rows = []
    for item in result["submissions"]:
        submission = item["manifest"]
        history = sorted(reviews.get(submission["id"], []), key=lambda row: (_date(row["createdAt"]), row["id"]))
        row = {key: submission[key] for key in ("id", "problemId", "track", "title", "summary", "author", "createdAt", "claim", "evidence")}
        row.update({
            "submissionSha256": item["sha256"], "path": f"work/submissions/{submission['id']}/submission.json",
            "reportPath": f"work/submissions/{submission['id']}/report.md",
            "state": history[-1]["verdict"] if history else "recorded", "reviews": history,
        })
        rows.append(row)
    rows.sort(key=lambda row: (_date(row["createdAt"]), row["id"]), reverse=True)
    return {"schemaVersion": VERSION, "submissions": rows}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--problems", type=Path, help="Local fixtures for tests")
    parser.add_argument("--output", type=Path, help="Default: <root>/data/gen/work-contributions.json")
    args = parser.parse_args()
    try:
        result = validate_all(root=args.root, problems=_fixture(args.problems) if args.problems else None)
        index = build_index(result)
        output = args.output or args.root / "data/gen/work-contributions.json"
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(index, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        print(f"Indexed {len(index['submissions'])} academic contributions; source claims remain proposed.")
        return 0
    except (ValidationError, OSError, ValueError) as exc:
        print(str(exc))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
