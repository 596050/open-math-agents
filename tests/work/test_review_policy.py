import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("work_review_policy_tests", ROOT / "scripts/work/review_policy.py")
policy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(policy)
SID = "95bb957c-04e6-4878-853a-451674638852"
RID = "e9bdb6ef-30d6-43f9-95d3-f40a9e80c3cb"


class ReviewPolicyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name) / "base"; self.candidate = Path(self.temp.name) / "candidate"
        self.base.mkdir(); self.candidate.mkdir()
        self.write_policy(self.base, ["maintainer"]); self.write_policy(self.candidate, ["maintainer"])

    def write_policy(self, root, people):
        path = root / "work/reviewers.json"; path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps({"schemaVersion": "1.0.0", "repository": "owner/repository", "reviewers": people}))

    def review(self, root, reviewer="maintainer"):
        value = {"schemaVersion": "1.0.0", "id": RID, "submissionId": SID, "submissionSha256": "a" * 64,
                 "verdict": "accepted-contribution", "reviewer": reviewer, "createdAt": "2026-01-02T00:00:00Z",
                 "scope": "Review of this exact scoped submission and its evidence.",
                 "rationale": "The scoped contribution is suitable for inclusion; no general scientific verification is asserted.", "evidence": []}
        path = root / f"work/reviews/{RID}.json"; path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(value)); return path

    def submission(self, root, author="researcher", summary="First scoped result"):
        path = root / f"work/submissions/{SID}/submission.json"; path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"id": SID, "author": author, "summary": summary})); return path

    def check(self, author="maintainer"):
        return policy.check_policy(self.base, self.candidate, author)

    def test_unchanged_policy_and_no_review_changes_need_no_special_authority(self):
        result = self.check("researcher")
        self.assertTrue(result["ok"]); self.assertFalse(result["authorizedReviewer"])

    def test_authorized_reviewer_may_add_a_review_under_own_identity(self):
        self.review(self.candidate)
        result = self.check("Maintainer")
        self.assertTrue(result["ok"], result["errors"]); self.assertEqual(result["policySource"], "trusted-base")

    def test_head_policy_cannot_authorize_its_own_author(self):
        self.write_policy(self.candidate, ["maintainer", "attacker"])
        self.review(self.candidate, reviewer="attacker")
        result = self.check("attacker")
        self.assertFalse(result["ok"])
        self.assertTrue(any("trusted base policy" in error for error in result["errors"]))
        self.assertFalse(result["authorizedReviewer"])

    def test_unauthorized_review_change_and_impersonation_rejected(self):
        self.review(self.candidate, reviewer="maintainer")
        result = self.check("attacker")
        self.assertFalse(result["ok"])
        self.assertTrue(any("PR author" in error for error in result["errors"]))
        self.write_policy(self.base, ["maintainer", "second"]); self.write_policy(self.candidate, ["maintainer", "second"])
        result = self.check("second")
        self.assertFalse(result["ok"])
        self.assertTrue(any("declared reviewer" in error for error in result["errors"]))

    def test_authorized_policy_change_uses_existing_base_membership(self):
        self.write_policy(self.candidate, ["new-reviewer"])
        result = self.check()
        self.assertTrue(result["ok"], result["errors"])

    def test_reviews_cannot_be_rewritten_or_deleted_even_by_maintainer(self):
        base = self.review(self.base); candidate = self.review(self.candidate)
        value = json.loads(candidate.read_text()); value["rationale"] += " Changed later."; candidate.write_text(json.dumps(value))
        self.assertTrue(any("append-only" in error for error in self.check()["errors"]))
        candidate.unlink(); self.assertTrue(any("append-only" in error for error in self.check()["errors"]))
        self.assertTrue(base.exists())

    def test_missing_base_policy_is_not_bootstrapped_from_candidate(self):
        (self.base / "work/reviewers.json").unlink()
        with self.assertRaisesRegex(policy.ValidationError, "Trusted base has no"):
            self.check()

    def test_policy_delete_or_empty_reviewers_rejected(self):
        (self.candidate / "work/reviewers.json").unlink()
        self.assertFalse(self.check()["ok"])
        self.write_policy(self.candidate, [])
        self.assertFalse(self.check()["ok"])

    def test_new_submission_author_is_bound_to_pr_author(self):
        self.submission(self.candidate)
        self.assertTrue(self.check("researcher")["ok"])
        result = self.check("different-author")
        self.assertFalse(result["ok"])
        self.assertTrue(any("new submission author" in error for error in result["errors"]))

    def test_other_people_cannot_rewrite_a_submission_or_replace_attribution(self):
        self.submission(self.base); self.submission(self.candidate, summary="Edited scoped result")
        self.assertFalse(self.check("different-author")["ok"])
        self.assertTrue(self.check("researcher")["ok"])
        self.assertTrue(self.check("maintainer")["ok"])
        self.submission(self.candidate, author="maintainer")
        self.assertTrue(any("cannot be replaced" in error for error in self.check()["errors"]))

    def test_reviewed_submission_is_immutable_and_requires_new_uuid(self):
        self.submission(self.base); self.submission(self.candidate, summary="Revised work under old ID")
        self.review(self.base); self.review(self.candidate)
        result = self.check()
        self.assertFalse(result["ok"])
        self.assertTrue(any("new submission UUID" in error for error in result["errors"]))

    def test_candidate_symlink_policy_cannot_redirect_to_other_authorization(self):
        target = Path(self.temp.name) / "attacker-policy.json"
        target.write_text(json.dumps({"schemaVersion": "1.0.0", "repository": "owner/repository", "reviewers": ["attacker"]}))
        path = self.candidate / "work/reviewers.json"; path.unlink(); path.symlink_to(target)
        with self.assertRaisesRegex(policy.ValidationError, "Symlink"):
            self.check("attacker")

    def test_cli_machine_readable_rejection(self):
        self.review(self.candidate, reviewer="attacker")
        command = [sys.executable, "-I", str(ROOT / "scripts/work/review_policy.py"), "--base", str(self.base), "--candidate", str(self.candidate), "--author", "attacker", "--json"]
        run = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(run.returncode, 1, run.stderr)
        value = json.loads(run.stdout); self.assertFalse(value["ok"]); self.assertEqual(value["policySource"], "trusted-base")


if __name__ == "__main__":
    unittest.main()
