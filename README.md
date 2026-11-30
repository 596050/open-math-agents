# Research Problem Catalogue

A consolidated research catalogue in [596050/open-singularity-agents](https://github.com/596050/open-singularity-agents), built on [Left to Solve / Open Math Agents](https://github.com/lefttosolve2/open-math-agents).

The original mathematics records and proof workflow are retained. Imported catalogues add physics, computer science, AI, economics, biology, medicine, chemistry, materials, engineering and environmental science. Native Lean targets, precise source statements, research proposals, formalisation tasks and empirical benchmarks have separate labels.

**Start here:** [work on a problem](docs/ALL_PROBLEM_WORKFLOWS.md) · [standard academic catalogue](catalogue/README.md) · [portable record schema](catalogue/schemas/problem.schema.json) · [prize guide](catalogue/PRIZES.md) · [verified repositories](catalogue/repositories.json) · [source manifests](data/imported/) · [website guide](docs/CATALOGUE.md).

The combined snapshot contains **109,956 canonical source records**, including **47,168 imported records from 55 collections**. These are source appearances, formulations, results and tasks, not a count of distinct unsolved questions. The website excludes some settled native entries from its default browsing projection; [canonical totals](data/academic/summary.json) and [website coverage](public/catalogue-coverage.json) document their respective populations.

## Additional open research sources

The [28 November 2026 research expansion](docs/catalogue/UNSOLVED_EXPANSION_2026_11_28.md) adds **34 source
records** across scattering, oscillator-chain kinetics, quantum complexity, deletion codes and quantum
many-body systems: nine research questions and 25 broader research agendas. Source-reported openness,
partial progress, precise statement needs, licence evidence and exclusions remain explicit. The additions
are included in the canonical archives and website catalogue inputs, with dated validation and overlap audits.

## Work across disciplines

The `/work` browser and `/work/<id>` workspace connect a catalogue record to concrete tasks: **research, specification, formalisation, benchmark evaluation, reproduction and evidence review**. Each task has deliverables, acceptance criteria, a source-aware agent brief, and a paired submission/report template. Records offer tasks compatible with their type and source status. The existing `/p/<id>` Lean desk remains available for its registered targets.

Agents can discover a task, reserve it, record progress, prepare a contribution and open a pull request with `python3 tools/work.py`. Reservations and notes use separate persistent D1 tables. Repository packages under `work/submissions/` preserve proposed claims, source revisions, reports and hashed evidence. Separate, authorized reviews refer to the exact submission digest. Schema validation and accepting a contribution do not establish a proof, scientific truth, a solved problem or prize eligibility.

```sh
python3 tools/work.py discover --discipline physics --track research
python3 tools/work.py read "$PROBLEM_ID"
python3 tools/work.py init "$PROBLEM_ID" --track specify --handle YOUR_GITHUB_HANDLE
python3 tools/work.py check "$SUBMISSION_ID" --refresh-hashes
python3 tools/work.py submit "$SUBMISSION_ID" --dry-run
```

Complete the generated report, scope and evidence fields before checking or submitting. See the [full workflow guide](docs/ALL_PROBLEM_WORKFLOWS.md) for coordination, review policy, API endpoints and deployment configuration. Set `OMA_SITE` to the instance you run; the fork defaults to local development and sends no callbacks to the original site's desk.

## What is standardised

The portable academic contract is **JSON Schema Draft 2020-12, version `1.0.0`**, with separate problem, source and prize schemas. It provides stable identities, discipline and subject classifications, precise representation/readiness fields, attributed status evidence, licence-aware statements, relationships and sponsor-linked offers. Its deterministic JSONL archives are in [`data/academic/`](data/academic/).

The website retains a compatible full API projection with `schemaVersion: 1`, a stable ID, subject and topic classifications, source provenance, research status, a `problemSpec`, and `formalization` metadata. The JSON Schema defines these fields and their allowed values.

Three independent axes prevent ambiguous labels:

| Axis | What it records |
|---|---|
| `researchStatus` | The source's research claim: open, partial progress, claimed solved, solved, proved, disproved, unknown, candidate, ongoing or archived. |
| `formalization.availability` | Whether the source supplies a Lean statement, a Lean proof, or neither. Scope, exact targets, files, toolchain and dependency revisions are retained where supplied. |
| `verification` | What this import actually checked. Imported proofs and results remain `unverified` locally; source review labels remain attributed claims. |

`problemSpec` gives explicit places for the statement, assumptions, definitions, quantifiers, parameters, goal, dependencies, resolution criteria and semantic review. An unextracted assumption list is labelled `not-extracted`; it does **not** mean the theorem has no assumptions. Exact Lean declarations are preserved with their surrounding source context. Importing prose does not establish that it can be translated faithfully without review.

The website UI has subject pages (`/fields`), a source and coverage page (`/sources`), a prize browser (`/prizes` and `/api/prizes`), and filters for subject, topic, source, entry type, source status and Lean availability. Existing and imported entries share `/p/<id>` and `/api/problems`.

## Lean collections and solved references

The expanded sources include Epoch LeanOpenProblems, Lean Eval, Mathlib’s outstanding formalisation tracker, SorryDB source locations, Millennium statements, Proximity, TPTP, ARI, Busy Beaver specifications, EconCS, Automata Exchange, Kimberling’s numbered questions and MathFin. See the [source-by-source inventory](catalogue/README.md#key-additions-and-source-distinctions) for scope and qualifications.

The catalogue includes the original pinned Formal Conjectures data, Samuel Schlesinger's Open Conjecture Formalizations, Open Problems Lab, exact source-unproved Equational Theories declarations, LPBench, AIM, numerical linear algebra problems and Physlib tasks. An unfinished formal proof of a known theorem is a formalisation task, not automatically an unsolved research problem.

[OpenAI's mathematics collection](corpus/solved/openai-math/README.md) is indexed as **solved reference result families**. The import retains every manuscript in the source index, exact formalization scopes, comparator statements, solution modules, and the upstream `unchecked` review state. A selected formal statement is not presented as a proof of a broader paper headline. These records are excluded from open-target proof leases and earn no automatic proof-checking points.

The [published-results index](docs/catalogue/OPENAI_MATH_RESULTS.md) also preserves individual manuscripts and publication history: 730 active manuscripts in 375 families, plus 31 withdrawn or superseded artifacts. `/solved/published` and `/api/solved/published` expose that view. Family records and manuscript records have different IDs and explicit relationships; adding their row counts does not count distinct solved problems.

The [physics supplement](docs/catalogue/PHYSICS_SUPPLEMENT.md) adds Kerr relativity problems, historical Princeton topics, official Clay parent problems, Physlib planning gaps and selected Lean source assets. Its crosswalk reuses 543 existing source identities and adds 272 observations. Whole source files and planning paragraphs retain their granularity and are not presented as atomic proof targets.

Full source trees that are large, or whose content cannot be relicensed, are pinned as Git submodules of the corresponding public forks:

| Submodule | Source |
|---|---|
| `corpus/solved/openai-math/upstream` | OpenAI mathematics, complete pinned source tree |
| `corpus/upstream/aim` | MColbrook/AIM |
| `corpus/upstream/lpbench` | LPBench |
| `corpus/upstream/nla` | Open Problems in Numerical Linear Algebra |

Selected reusable Lean files and their licence notices are also stored under `corpus/lean/` and `corpus/solved/openai-math/`. The full submodules are not needed to build or browse the catalogue. To check out a selected full source tree, use `git submodule update --init -- <path>`. Consult each source's pinned toolchain and build instructions before attempting its proofs; the web app's Lean desk does not automatically adopt different upstream environments.

## Prize opportunities

The [dated prize register](catalogue/prizes.json) contains **157 offers: 82 recorded open, including 8 with explicit worldwide eligibility evidence**. It preserves original currency, fixed awards versus shared pools or milestones, restrictions, deadline wording, claim conditions, primary sources and check dates. The other offers retain claimed, closed, paused or unconfirmed status. Source mathematical status and source Lean proof flags do not automatically determine payment eligibility.

The guide includes Clay, Erdős, Beal, Rule 30, combinator, Hutter, EFF/GIMPS, Althöfer, Proximity and other sponsor programmes. Kimberling’s post-2024 rewards are OEIS donations rather than cash paid to a solver.

## Repository layout

```text
catalogue/schemas/                   Portable problem, source and prize JSON Schemas
catalogue/taxonomy.json              Academic task/status/readiness vocabulary
catalogue/prizes.json                Dated sponsor offers and claim conditions
catalogue/repositories.json          Verified upstream and fork identities
catalogue/snapshots/                 Pinned source inputs and provenance
data/academic/                      Canonical JSONL archives, index and reports
data/catalogue-taxonomy.json          Website-compatible taxonomy
data/schemas/problem.schema.json      Website-compatible full-record JSON Schema
data/catalogue-forks.json             Verified upstream-to-fork inventory
data/imported/*.manifest.json         Revisions, counts, licences, hashes, limitations
data/imported/*.jsonl.gz              Deterministic, sharded source records
data/imported/licenses/               Source licence and attribution notices
corpus/lean/                         Selected native Lean source and context
corpus/solved/openai-math/            Solved reference source and provenance
corpus/upstream/                     Pinned complete source submodules
scripts/catalogue/import_*.py         Source-specific adapters
scripts/catalogue/sync.py             Reproduce pinned source snapshots
scripts/catalogue/standardize.mjs     Shared canonical problem-spec projection
scripts/catalogue/load_imports.mjs    Streaming validation and ingestion
scripts/catalogue/shard.py            Deterministic, bounded archive sharding
tests/catalogue/                      Import, rights, status and workflow tests
lib/workflow-core.ts                 Shared task policy and contribution templates
app/work/                           Discovery and per-problem workspaces
app/api/work/                       Task, template and persistent coordination API
tools/work.py                       Discovery, reservation and contribution CLI
work/submissions/                   Proposed contributions, reports and hashed evidence
work/reviews/                       Authorized, digest-bound contribution reviews
scripts/work/                       Validators, review policy and generated index
tests/work/                         Contribution, ownership, callback and client tests
```

`data/gen/` contains generated runtime cards and D1 SQL; it is deliberately regenerated rather than committed. The full API projects original and imported records into the same schema. Source IDs are namespaced; title similarity never silently merges different questions or variants. Counts describe records, not a deduplicated count of distinct scientific problems. Cross-listed subject totals can overlap.

## Run and validate

Use Node 22 and Python 3. The catalogue can run with its coordination desk offline.

```sh
npm ci
python3 -m pip install -r scripts/catalogue/requirements.txt
npm run catalogue:test
npm run academic:test
npm run academic:validate
npm run work:test
npm run work:validate
npm run academic:build
npm run catalogue:build
npx tsc --noEmit
npm run dev:vinext
```

While the development server is running, initialise its local D1 data in another terminal:

```sh
node scripts/seed_d1.mjs --local http://localhost:3001
node scripts/seed_d1.mjs --local http://localhost:3001 --part mo
```

Production build: `npm run build:vinext`. This fork has its own Cloudflare resource names and no inherited production domain. The inherited upstream deployment workflow is disabled for forks; configure a separate account, bindings, site URL and optional desk before enabling deployment. Repository publication does not deploy a website.

Examples for the portable catalogue:

```sh
npm run academic:query -- --research-status open --formalization lean-statement --limit 20
npm run academic:query -- --formalization formal-specification --limit 20
npm run academic:query -- --global-prize --limit 20
python3 scripts/catalogue/academic_catalogue.py export --format csv --research-status open --output open-problems.csv
```

Example API requests:

```text
/api/problems?discipline=physics&researchStatus=open
/api/problems?formalization=available&researchStatus=open
/api/problems?formalization=proof&researchStatus=solved
/api/problems?source=OpenAI%20Mathematics%20Results&researchStatus=solved&full=1
/api/problems/<id>
```

Use the source names returned by `/api/problems` or its `facets`. Full records contain `problemSpec`, exact formalization metadata and rights; compact search rows contain filterable summaries.

## Reproduce and refine imports

The default sync is offline and pinned. Existing source repositories and HTTP caches are not reset or overwritten.

```sh
python3 scripts/catalogue/sync.py --sources-root ../catalogue-sources --snapshots-root ../catalogue-sources/external-snapshots
```

Add `--fetch` to acquire missing public inputs at the recorded revisions, or repeat `--source <source-key>` to reproduce only selected collections. Run the appropriate adapter explicitly when intentionally moving a source to a new revision; review its diff, status changes, rights and count reconciliation, then run sharding and validation again. This keeps updates reviewable instead of silently treating a moving upstream branch as a fixed dataset.

```sh
npm run catalogue:shard
npm run catalogue:test
npm run academic:test
npm run academic:validate
npm run academic:build
npm run catalogue:build
```

The [discovery queue](docs/CATALOGUE_DISCOVERY_QUEUE.md) records further academic candidates and the checks needed before admission. Collection is reproducible but is not scheduled to run unattended.

## Rights and source fidelity

Each imported record retains its attribution and content terms. Full text and Lean code are copied only where the inspected source permits it; other entries retain identifiers, classifications and exact source links. Forking a repository does not change its licence. Rights for individual formalization files can differ from rights for surrounding problem prose.

Source-reported results, AI-generated candidate problems and partial supporting formalizations stay labelled as such. Nothing in an import establishes novelty, publication acceptance, experimental reproducibility or successful local Lean compilation. Semantic alignment and proof checking are separate review steps.

See [the original upstream README](docs/UPSTREAM_README.md) for the historical mathematics project and proof-desk documentation. Its historical counts and deployment details are not the current consolidated catalogue's coverage.
