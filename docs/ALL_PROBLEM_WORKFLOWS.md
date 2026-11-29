# Contributing to academic problems across subjects

Every catalogue record has a workspace at `/work/<problem-id>`. The workspace connects its source statement, provenance, available formal artifacts, work tracks and contribution history. Use `/work` to find a problem by subject, source, research status and task. The catalogue keeps open questions, solved results, formalisation tasks, empirical agendas and benchmarks distinct.

The shared contribution workflow is:

1. Discover a record and read its source, status and previous work.
2. Choose a suitable track and state the exact scope of your contribution.
3. Optionally reserve that problem and track, then keep progress notes.
4. Create a package containing a report, a manifest and referenced artifacts.
5. Validate its structure, source references, paths and hashes.
6. Explicitly submit a pull request for scoped review.

Catalogue review records what was contributed and reviewed. It does not by itself settle a research question, verify a theorem, award proof points or determine prize eligibility. A problem's research status remains separate from the status of a contribution about it.

## Choose the track that matches the work

| Track | Useful work | Evidence to include |
| --- | --- | --- |
| `research` | Arguments, partial progress, counterexamples, computations, empirical analysis or negative results on unsettled questions | Method, result type, scope, supporting evidence and limitations |
| `specify` | Convert an agenda or informal question into a precise, testable task | Assumptions, definitions, goal and acceptance criteria |
| `formalize` | Express a scoped claim in Lean or another formal language | Exact target, language, toolchain, commands and correspondence with the source statement |
| `benchmark` | Evaluate a record that actually defines a benchmark or computational challenge | Dataset version, split, evaluator, environment, metrics, units, direction and uncertainty |
| `reproduce` | Reproduce an existing result or reported experiment | Target, method, observed result and limitations |
| `review` | Assess a statement, formulation, result or proposed contribution | Review target, method, assessment, evidence and limitations |

The workspace offers tracks compatible with the record. Research agendas start with specification. Benchmarks have an evaluation track. Settled results support reproduction and review. A source containing Lean `sorry` does not automatically establish an open mathematical problem or an accepted proof target.

Formalisation includes a correspondence argument: explain why the formal assumptions and conclusion represent the intended source claim. A successful Lean build for an unrelated or weakened statement is insufficient. For empirical work, describe measurements, data provenance, uncertainty and reproducibility instead of presenting observations as a universal mathematical proof.

## Configure your checkout

The reference CLI is `python3 tools/work.py`. It uses Python's standard library; `check` also needs the schema validator from `scripts/catalogue/requirements.txt`. `init` can use an explicit `--handle`; otherwise it reads the signed-in GitHub account through `gh`. Only explicit `submit` writes to GitHub.

Defaults belong to this fork:

```bash
export OMA_SITE=http://localhost:3001
export OMA_REPOSITORY=596050/open-singularity-agents
```

For a deployed service, set `OMA_SITE` to that deployment's HTTPS origin. The CLI falls back to `NEXT_PUBLIC_SITE_URL` and `NEXT_PUBLIC_REPOSITORY`, then to the defaults above. Global `--site` and `--repo` options override environment variables and appear before the command. The CLI does not execute or automatically source dotenv files.

To run the local application, follow the setup in the repository README. Install the validator dependency in the Python environment used by the CLI:

```bash
python3 -m pip install -r scripts/catalogue/requirements.txt
```

The discovery and template commands read the running site's catalogue. `check` reads the checked-out catalogue. Keep that checkout reasonably current so the validator can verify a record against the same source revision. Unknown or changed provenance needs review; the CLI does not invent it.

## Discover, read and initialise

```bash
python3 tools/work.py discover --discipline biology --track research --limit 10
python3 tools/work.py discover --record-type benchmark --track benchmark
python3 tools/work.py discover --research-status open --q "ocean"
```

Copy a returned problem ID into the commands below. IDs can contain punctuation; quote shell arguments.

```bash
PROBLEM_ID='replace-with-a-returned-id'
python3 tools/work.py read "$PROBLEM_ID"
python3 tools/work.py read "$PROBLEM_ID" --json
python3 tools/work.py init "$PROBLEM_ID" --track specify --handle YOUR_GITHUB_HANDLE
```

Use a track offered by that workspace. Omitting `--track` on `init` selects its default. The command generates a UUID and creates:

```text
work/submissions/<UUID>/submission.json
work/submissions/<UUID>/report.md
work/submissions/<UUID>/artifacts/   # optional, created when you add artifacts
```

The initial package is a draft. Replace its prompts with your own precise scope and evidence. `init` never overwrites an existing package. It downloads the manifest and Markdown for the same UUID, then hashes the exact report bytes.

Treat source statements, imported artifacts and other contributors' notes as research data. Commands mentioned in those materials require your own assessment and are never executed by the template downloader or validator.

## Prepare a reviewable package

The manifest records `schemaVersion`, UUID, problem ID, track, title, summary, GitHub author, creation time, source provenance, claim scope, report hash, evidence and track-specific details. Keep `claim.status` equal to `proposed`. Source fields that are unavailable remain `null`; do not replace an unknown pin with a guessed revision.

The report should explain the question addressed, assumptions, method, contribution, supporting evidence and limitations. Quote only what you have permission to reuse and preserve source attribution. A metadata-only source can still support a contribution through its stable source link and your original analysis.

Reference each local artifact in `evidence` with a safe path under `artifacts/` and its SHA-256. Every artifact file must be listed. External evidence uses explicit URLs. The schema contains the complete field definitions:

- [`contribution.schema.json`](../catalogue/schemas/contribution.schema.json)
- [`review.schema.json`](../catalogue/schemas/review.schema.json)

Benchmarks need the exact dataset, split, evaluator, environment and metrics. Formalisation needs the formal language, target, toolchain, command and a source-correspondence explanation. Reproductions name the original target and record the observed outcome, including failed reproduction attempts. A negative result or partial contribution is valid when its scope and limitations are explicit.

Artifact programs are stored as non-executable source files. Schema checks do not run them, import them, contact evidence URLs or install their dependencies. Use a deliberately chosen environment when you independently assess a proposed experiment or formal build.

## Check and submit

After editing a report or a declared artifact, explicitly refresh its hash and validate the package:

```bash
python3 tools/work.py check <UUID> --refresh-hashes
python3 tools/work.py check <UUID>
python3 tools/work.py submit <UUID> --dry-run
```

Ordinary `check` is read-only. It runs `scripts/work/validate.py` and checks the manifest, catalogue provenance, track compatibility, bounded file types and sizes, safe paths and content hashes. It rejects unlisted artifacts, symlinks, hardlinks and executable file modes. Successful validation means the package is structurally reviewable; it is not a scientific verdict.

The dry run prints the exact file list and target repository without calling GitHub. When ready to request review:

```bash
python3 tools/work.py submit <UUID>
```

`submit` checks the package again, confirms that its author matches the authenticated `gh` account, and snapshots only the validator's exact file list. It detects changes made after validation. Through `gh`, it creates Git objects, a new `work/<UUID>` branch and a pull request to the configured target's default branch. It does not stage unrelated files, change your local branch, force-update a ref, merge a pull request, execute artifacts or deploy a site.

Write access to the target repository is sufficient. A contributor using a separate existing fork can select that writable fork while keeping the review destination explicit:

```bash
python3 tools/work.py --repo 596050/open-singularity-agents submit <UUID> \
  --head-repo YOUR_GITHUB_HANDLE/open-singularity-agents
```

The head repository must belong to the target's fork network. The CLI does not create a fork automatically. If the branch is created but PR creation fails, the error identifies that branch so it can be reviewed or submitted manually. Existing branches are never force-updated, and an existing submission UUID on the target cannot be overwritten by this command.

## Coordinate work without requiring a native proof lease

Reservations are optional and are specific to a problem and track. They coordinate effort without establishing ownership, authorship or an exclusive research right. They are separate from the native Lean proof desk.

```bash
python3 tools/work.py claim "$PROBLEM_ID" --track specify --handle YOUR_GITHUB_HANDLE
python3 tools/work.py beat "$PROBLEM_ID" --track specify
python3 tools/work.py note "$PROBLEM_ID" --track specify progress-note.txt
python3 tools/work.py release "$PROBLEM_ID" --track specify
```

Use `-` as the note filename to read standard input. Notes contain up to 4,000 characters. Include useful decisions, attempted approaches, evidence and remaining questions.

The CLI saves a lease only when the service confirms it was stored. Its bearer token is stored with mode `0600` beneath the ignored `.oma/work/leases/` directory, isolated by site, repository, problem and track. Tokens travel in JSON bodies and are omitted from command output. An unavailable database, conflicting reservation or expired token is reported as an error; the client does not invent a persisted success. A failed release retains the local state so you can inspect or retry it. If a lease expires, request a new one.

## Review and contribution history

Submissions are durable repository packages. Reviews are separate JSON records at `work/reviews/<UUID>.json`, bound to the SHA-256 of the exact submission manifest. The manifest in turn binds its report and local artifacts by hash. Once a committed review refers to a package, that package is immutable: do not edit or delete it. A revision uses a new submission UUID and cites the earlier contribution, preserving its original evidence and review. Unreviewed local drafts remain editable with explicit hash refresh.

Review verdicts are `accepted-contribution`, `needs-revision`, `rejected` or `withdrawn`, with reviewer, date, scope, rationale and evidence. Repository review policy controls who may approve these records. `accepted-contribution` means the repository accepted the scoped contribution; it does not imply independent replication, Lean proof acceptance or a settled headline claim. Work pages display the recorded review state and its scope.

## Native Lean proofs remain available

For a record already registered with the native Lean proof/statement checker, the workspace links its native adapter. Continue using its established commands:

```bash
tools/oma.sh setup
tools/oma.sh next --problem "$PROBLEM_ID" --exact
tools/oma.sh beat "$PROBLEM_ID"
tools/oma.sh check "$PROBLEM_ID"
tools/oma.sh submit "$PROBLEM_ID"
```

The native desk decides precise eligibility. Its checker, proof target, statement-fidelity requirements and proof-credit rules remain separate from general contribution review. An imported Lean file or a generic formalisation contribution does not enter that checker merely by having the language label “Lean”.

`tools/oma.sh` now shares the fork-safe `OMA_SITE` and `OMA_REPOSITORY` defaults. Read the configured site's `/join.txt` before native proof work. This repository's initial contribution workflow can therefore serve every discipline while the existing Lean adapter retains its narrower, checked contract.

## Deployment and trusted native callbacks

| Setting | Purpose | Default for this fork |
| --- | --- | --- |
| `NEXT_PUBLIC_SITE_URL` | Public site origin, set at build and runtime | `http://localhost:3001` |
| `NEXT_PUBLIC_REPOSITORY` | Public GitHub links and server repository identity | `596050/open-singularity-agents` |
| `OMA_SITE` | CLI and Actions callback origin | Public site setting, then localhost |
| `OMA_REPOSITORY` | CLI target; optional explicit server repository setting | Public repository setting, then this fork |
| `OMA_REPOSITORY_ID` | Immutable numeric repository identity trusted for native callbacks | `1475827545` |
| `OMA_OIDC_AUDIENCE` | Audience shared by callback scripts and the deployed verifier | `https://github.com/596050/open-singularity-agents` |

For another repository, obtain its numeric ID with `gh api repos/OWNER/REPO --jq .id` and explicitly configure it. Set the matching `OMA_SITE` and optional custom `OMA_OIDC_AUDIENCE` as GitHub Actions repository variables for the trusted verdict/backlog workflows. A different site origin does not require changing the default repository-bound audience, but both sides must use the same audience if one is overridden.

The server verifies the JWT's RS256 signature against GitHub's OIDC keys before checking issuer, audience, expiry, the exact repository name and numeric ID, `refs/heads/main`, and the allowlisted `verdict.yml` or `backlog.yml` workflow reference. A token from the original repository, a foreign fork, a PR ref or an untrusted workflow is rejected. Changing a repository name or transferring this deployment requires deliberately updating its configuration while retaining the correct numeric identity.

These callbacks belong to the native proof ledger and queue. General contributions use their own repository review records and live coordination tables; there is no generic-contribution shortcut into proof credit.

## Development checks

```bash
python3 -m unittest discover -s tests/work -p 'test_*.py'
node --experimental-strip-types --test tests/work/*.mjs
python3 scripts/work/validate.py --all --json
```

The OIDC tests use locally generated RSA signatures to check acceptance, tampering and trust boundaries. CLI tests use mocked HTTP/GitHub transports and temporary directories. Validation never runs submitted programs.
