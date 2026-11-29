# Academic contributions and scoped review

The academic workspace accepts research progress, precise specifications, formalizations, benchmark reports, reproductions and evidence reviews. Native Lean proofs and statement submissions continue to use their existing desk and `tools/oma.sh` protocol.

## Prepare a contribution

Choose an available track on `/work/<problem-id>`, inspect its source and read the task brief. The reference client creates a package with a stable UUID:

```sh
python3 tools/work.py init <problem-id> --track <track>
python3 tools/work.py check <UUID> --refresh-hashes
python3 tools/work.py submit <UUID>
```

Fill in the generated draft before checking it. A package contains `work/submissions/<UUID>/submission.json`, `report.md` and, optionally, files under `artifacts/`. The manifest records the exact source, proposed scope, method, evidence and limitations. Fields that are unknown must remain explicit; do not invent a source revision, evaluator or completed check. A reservation is optional and does not establish authorship or exclusive rights.

Every local artifact must be listed with its SHA-256. The report's hash is also recorded in the manifest. After an intentional edit, `check --refresh-hashes` updates these declared hashes and validates the package. An ordinary `check` is read-only. The validator checks structure, source identity, permitted work type, safe paths, file sizes and hashes. It does not execute submitted code, run a declared command or fetch an artifact URL. Large datasets and unsupported binary formats should be linked through stable external references.

Submission opens a pull request containing the package. New contribution authorship is checked against the pull request author's GitHub identity. Original reports and artifacts must respect the source's reuse terms. For metadata-only sources, link to protected material rather than reproducing it.

## What acceptance means

Every contribution's claim remains `proposed`. Committed work initially appears as `recorded`. A separate review can mark it `accepted-contribution`, `needs-revision`, `rejected` or `withdrawn`, with an explicit scope, rationale and evidence.

These states describe catalogue review. They do not automatically establish scientific truth, settle the source problem, reproduce a benchmark score, verify a Lean proof, award proof points or determine prize eligibility. A result that has been independently checked needs evidence describing exactly what was checked and under which assumptions.

## Review and revision

Reviews live at `work/reviews/<UUID>.json`. Each binds to the exact submission manifest SHA-256; that manifest in turn binds the report and local artifacts. Reviews are append-only. A later review uses a new review UUID and retains the earlier assessment.

**Once a package has a committed review, it is immutable.** Revised work uses a **new submission UUID**, cites the earlier contribution and receives its own review. This also applies after `needs-revision`, rejection or withdrawal. A contributor can freely edit an unsubmitted local draft and refresh its hashes. The reference client's submit command creates new packages rather than overwriting an existing UUID.

Only reviewers listed in the trusted base branch's [reviewer policy](reviewers.json) may add reviews or change that policy. The declared reviewer must match the pull request author. A proposed change to the policy cannot authorize its own author. Accepting one's own contribution is rejected. Review authorization and contribution integrity are checked separately; reviewer status is repository permission, not a claim of expertise in every discipline.

## Maintainer validation

```sh
python3 scripts/work/validate.py --all --json
python3 scripts/work/build.py
```

The builder writes `data/gen/work-contributions.json` only after structural validation succeeds. Stale review hashes are rejected. Empty repositories produce an empty index without fabricated examples.

For an untrusted pull request, run the policy helper and validator from the **trusted base checkout**, with catalogue data and schemas from that checkout. The candidate checkout supplies only the files being assessed:

```sh
python3 trusted/scripts/work/review_policy.py --base trusted --candidate candidate --author "$PR_AUTHOR" --json
python3 trusted/scripts/work/validate.py --root candidate --catalogue-root trusted --all --json
```

`PR_AUTHOR` must come from the GitHub event. Do not use candidate code, a declared manifest author or the candidate reviewer policy as the authority for those checks.
