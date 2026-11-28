# Research catalogue: scope, provenance and reproduction

This extension brings the identified research collections into the existing
`lefttosolve2/open-math-agents` catalogue. The original mathematics records keep
their identifiers, statements, source attribution and existing proof workflow.
New records appear in the same search, with independent filters for subject,
entry type and source-reported research status.

The current counts and source-specific coverage are generated from the actual
imported files. Read [`public/catalogue-coverage.json`](../public/catalogue-coverage.json)
or the site's `/sources` page rather than treating a count in this document as a
permanent total. `/fields` and `/fields/<discipline>` browse across collections.
`/programs/<source display name>` keeps each source's collection together.

## What a record means

Each source record is retained separately. Two collections may describe the
same underlying question, a variant, an intermediate result or a different
formulation. This import does not use fuzzy title matching to merge them.
Cross-listed records can belong to multiple subjects, so subject totals can
exceed the number of records.

The `recordType` axis distinguishes:

| Value | Interpretation |
| --- | --- |
| `research-question` | A question or conjecture represented by a source catalogue. |
| `research-proposal` | A proposed question or candidate research direction, including explicitly marked AI proposals. |
| `formalization-task` | An unfinished formal statement, proof or library task; its existence does not imply an unknown scientific result. |
| `benchmark` | A computational task or benchmark collection with its own evaluation procedure. |
| `research-agenda` | A broad research priority or numbered agenda question. |
| `research-result` | A published result or manuscript, with source claims, publication history and verification evidence recorded separately. |

`researchStatus` is a normalized source assertion, not a verification result.
The raw `sourceStatus` is retained alongside it. Normalized values include
`open`, `partially-solved`, `claimed-solved`, `solved`, `proved`, `disproved`,
`unknown`, `candidate`, `archived`, `ongoing` and `independent`.
An unclear or historical assertion is not silently upgraded to a current open
problem. Archived questions and withdrawn proposals remain distinguishable.

All imported records have `verification.state: "unverified"`.
`verification.method` describes the relevant kind of review or evaluation;
it does not assert that the import performed that review. No linked paper,
claimed proof, Lean dependency, benchmark score or empirical scientific result
is independently checked by importing these data.

Imported records receive `kind: "external"` when loaded into the application.
They do not acquire Lean declarations, proof points, leases, proof submission
targets or verified-solution badges from their source's status label. The
existing mathematics proof workflow continues to use registered Lean targets.

## Included sources and extraction boundaries

The source manifests list exact revisions, source URLs, imported counts, rights
and limitations. The following table identifies the adapter responsible for
each collection; its counts may change on a deliberate refresh.

| Adapter | Source keys | Extraction boundary |
| --- | --- | --- |
| `import_physics.py` | `oqp`, `qiqcop`, `physics-open-problems`, `physlib` | Literal quantum problem records, structured JSON, numbered physics entries and explicit unfinished Physlib markers. |
| `import_cs.py` | `we-solve`, `ai-research`, `dbms-research`, `dl-open-problems`, `topp` | Committed catalogue records and entries in identified source documents, read directly from Git objects. |
| `import_science.py` | `openproblems-bio`, `matbench-discovery`, `miplib2017`, `dream`, `iahs23`, `plant100`, `nsucrypto`, `colt2025`, `openfrontiers`, `shoal`, `iqoqi`, `aim`, `lpbench`, `nla` | Repository task definitions, published catalogues and cached public index/API responses. |
| `import_openai_math.py` | `openai-math` | All documented result families and their constituent manuscripts; exact source formalization statements and scope, with the full library pinned as a Git submodule. |
| `import_lean.py` | `open-conjecture-formalizations`, `open-problems-lab`, `equational-theories` | Source-indexed questions and exact unfinished Lean targets, with native declarations and their source context. |
| `import_physics_supplement.py` | `kerrproblems`, `physlib-api-maps`, `princeton-mathphys`, `clay-physics`, `formal-conjectures-physics-assets` | Structured physics metadata, historical topic pages, planning paragraphs and source-file assets; exact identities already in other imports are reused. |
| `import_openai_math_manuscripts.py` | `openai-math-manuscripts` | Individual active and historical manuscripts, linked explicitly to the existing result families. |

Important differences in counting and interpretation:

- **Open Quantum Problems:** literature entries, archived entries, active AI
  proposals and withdrawn proposals are retained with different type/status
  combinations. A linked or claimed Lean proof is not an independently checked
  proof in this catalogue.
- **QIQCOP:** the catalogue's source identifiers, classifications, reported
  statuses and links are indexed. Older contributed statements have different
  reuse conditions, so the consolidated import does not reproduce them.
- **jgmcm/problems:** numbered entries are indexed with links and provisional
  source statuses. No blanket content licence was identified for the prose.
- **Physlib:** only explicit unfinished markers are extracted from current
  Lean sources. Nested comments and strings do not create spurious tasks.
  Missing formalization is not treated as evidence of a new unsolved physics
  question, and the scanner does not infer missing transitive dependencies.
- **We-Solve and research study guides:** editorial assertions, qualifiers and
  model-generated material retain their source attribution. Catalogue import
  does not establish the quality or current open status of those assertions.
- **The Open Problems Project:** problem prose has different licensing scope
  from the repository's code; metadata and links are retained. Ambiguous status
  discussions remain `unknown` when a simple label would overstate them.
- **OpenProblems in Single-Cell Analysis:** release snapshots are grouped into
  task families, with their source release paths retained. Task definitions,
  datasets, models and numerical benchmark results are separate objects; the
  import does not bundle the latter three.
- **Matbench Discovery:** individual configured tasks are indexed. A composite
  aggregate metric is not counted as another independent research problem.
- **DREAM and other web catalogues:** coverage is the accessible index at the
  recorded snapshot. A `complete: false` manifest must be read together with its
  coverage limitations; it is not a claim that every historical entry was fetched.
- **Plant science and hydrology agendas:** numbered questions remain agenda
  records. Publication in an earlier agenda does not establish a question's
  current solution status.
- **OpenAI mathematics results:** source-presented solved results are grouped
  into 375 family records containing all 730 manuscripts at the pinned revision.
  The source's unchecked review status and partial formalization scope remain
  explicit. A comparator template containing `sorry` is a statement artifact;
  source solution modules are a separate role. The 225 declared main targets
  remain available, including one historical target no longer linked by the
  current scope documents. See the [solved corpus notes](../corpus/solved/openai-math/README.md).
- **OpenAI manuscripts:** a separate publication index retains all 730 active
  manuscripts and 31 historical artifacts. Its manuscript records and the
  family records are different units. Source claims are labelled
  `claimed-solved`, with supersession and withdrawal preserved. See the
  [publication guide](catalogue/OPENAI_MATH_RESULTS.md).
- **Physics supplement:** 543 observations reuse exact existing source
  identities; 272 additional observations retain their distinct granularity.
  Source-file assets and Physlib planning paragraphs are not atomic proof
  targets. Historical Princeton openness is not assumed to remain current.
  See the [physics supplement](catalogue/PHYSICS_SUPPLEMENT.md).

The source's `rawCount` and `importedCount` can therefore differ legitimately.
Where they do, the manifest's `rawCountUnit`, `countUnit` and `limitations`
explain the transformation. No global claim of exhaustive coverage across an
entire academic field is made.

## Files and record schema

The normalized, committed inputs are:

```text
data/catalogue-taxonomy.json
data/imported/<sourceKey>.part-<number>.jsonl.gz
data/imported/<sourceKey>.manifest.json
data/imported/licenses/
```

Each compressed file is UTF-8 JSON Lines with one complete normalized record
per line. Gzip timestamps are fixed at zero, records are emitted in stable
identifier order, and JSON keys are sorted. Identical source snapshots and
adapter versions reproduce the same data payload. The per-source manifests
carry revision or snapshot hashes and, where supplied by the adapter, payload
checksums. The generated aggregate coverage report has a digest of all import
files and manifests.

Core record fields are:

| Fields | Purpose |
| --- | --- |
| `id`, `sourceKey`, `sourceId` | Namespaced application ID (`ext-<sourceKey>-<sourceId>`) and the retained source identity. Some adapters derive a stable ID from source paths or markers. |
| `source`, `sourceUrl`, `sourceRepository`, `sourceRevision` | Attribution, canonical source link, repository when one exists, and pinned Git revision or fetched-snapshot hash. |
| `title`, `statement`, `statementFormat` | A source or editorial metadata title and any licensed statement text; format is `markdown`, `latex`, `text` or `lean`. |
| `disciplines`, `fields`, `tags` | Broad subject slugs, source or normalized subtopics, and source tags. |
| `recordType`, `researchStatus`, `sourceStatus` | The independent task-type and source-status axes. |
| `authors`, `references`, `rights` | Available authors, source references, licence, attribution and full-text/metadata-only policy. |
| `verification`, `sourceMetadata` | Explicit unverified status and additional structured source context. |

`scripts/catalogue/load_imports.mjs` validates source identifiers, uniqueness,
taxonomies, HTTP(S) links, statement formats, rights and unverified status before
the catalogue build accepts a file. A metadata-only entry must have an empty
`statement`.

`scripts/build_data.mjs` integrates the imports with the original data and emits
the in-memory cards, database SQL, map data and coverage report. The generated
`byRecordType` and `byResearchStatus` coverage counts describe imported records;
`byDiscipline` includes the original mathematics records as well. The dataset
`total` describes searchable records after applying the existing mathematics
status updates; `builtRecords` also includes original rows hidden as settled.
Those exclusions are reported as `settledOriginalRecordsHidden`.

## Rebuild from the committed dataset

The normal application build uses the committed normalized imports. It does
not need to clone any of the source repositories or download their websites.
From the repository root, with the project's Node dependencies installed:

```sh
node scripts/build_statements.mjs
node scripts/build_data.mjs
node node_modules/typescript/bin/tsc --noEmit
```

The first two commands recreate `data/gen`, including `cards.json`,
`catalog.sql`, the packed MathOverflow SQL and `catalogue-coverage.json`.
They also write the public coverage JSON and map data. Generated SQL must be
loaded into the appropriate D1 database for full-text search and statement
details; see the existing setup and local seed instructions in
[`README.md`](../README.md#run-and-validate). Producing files does not deploy the site or
modify a remote database.

## Refresh from source snapshots

Refreshing is separate from building. Python 3 is required. The physics adapter
uses the standard library; the computer-science adapter also requires PyYAML,
and the science adapter requires PyYAML and lxml.

Prepare local source repositories under a directory of your choice, named
`<owner>__<repository>`; for example,
`catalogue-sources/jpbruneton__open_quantum_problems`. To reproduce an existing
snapshot, check out the exact revision recorded in the corresponding manifest.
The physics and science adapters read checked-out files; the computer-science
adapter reads committed Git objects and supports repositories cloned without
a working-tree checkout. The OpenAI mathematics adapter also reads committed
objects directly, avoiding a working-tree copy of the entire large Lean library.

The common sync command uses each committed per-source manifest as the revision
lockfile. It defaults to offline operation, checks the pinned revisions and
never resets an existing source checkout:

```sh
python3 scripts/catalogue/sync.py \
  --sources-root ../catalogue-sources \
  --snapshots-root ../catalogue-snapshots --output-dir data/imported
```

Add repeatable `--source <sourceKey>` arguments to select collections. `--fetch`
allows the orchestrator to create missing repositories at their pinned revisions
and permits the science adapter to download missing public HTTP snapshots.
Source checkouts and web snapshots are inputs; the compressed record files and
their manifests are the committed outputs.

Run individual adapters from this repository's root:

```sh
python3 scripts/catalogue/import_physics.py \
  --sources-root ../catalogue-sources --output-dir data/imported

python3 scripts/catalogue/import_cs.py \
  --sources-root ../catalogue-sources --output-dir data/imported

python3 scripts/catalogue/import_science.py \
  --sources-root ../catalogue-sources \
  --snapshots-root ../catalogue-snapshots --output-dir data/imported

python3 scripts/catalogue/import_openai_math.py \
  --sources-root ../catalogue-sources --output-dir data/imported
```

The common sync command accepts repeatable `--source <sourceKey>` arguments to
refresh selected collections. The two supplement adapters use their checked-in
snapshots; their source-specific options are documented in the guides above.
The science adapter defaults to offline cached inputs;
add `--fetch` to obtain missing public HTTP snapshots. Its cache is not silently
overwritten, and its pagination follows advertised public indexes. A deliberate
new snapshot should use a new cache directory. Web raw snapshots are source
inputs rather than redistributed licensed statement data; keep them privately
for exact re-extraction, or rebuild the application from the committed
normalized files.

Source repositories are parsed as data. The adapters do not run upstream
JavaScript modules, setup scripts, Lean builds, notebooks or benchmark code.
The physics JavaScript reader accepts only the supported literal subset and
rejects executable expressions. The adapters fail when a supported source
structure cannot be parsed rather than silently accepting a partial statement.

After refreshing, inspect changes to records and manifests, regenerate the
application data, and run the import/validation tests:

```sh
python3 -m unittest discover -s tests/catalogue -p 'test_*.py'
node scripts/build_data.mjs
node node_modules/typescript/bin/tsc --noEmit
```

These checks validate extraction and integration boundaries. They do not test
the truth of imported scientific claims or settle the underlying questions.

## Licences and attribution

The application is an aggregate of separately attributed sources, not a new
blanket licence for all problem text. Inspect each record's `rights` and its
source manifest before redistributing data.

`rights.mode: "full-text"` means a stated licence permits including the text
under its conditions; the source licence and attribution are retained. Preserved
licence notices live in `data/imported/licenses`, while some adapters retain
licence evidence or notices directly in a manifest. This does not remove any
source-specific attribution or share-alike obligations.

`rights.mode: "metadata-only"` means the catalogue includes identifiers,
descriptive metadata and source links with an empty statement. This is used
when permission for the source prose is absent, unclear or limited to different
contributors or revisions. A code licence in a repository is not automatically
treated as permission to reproduce all contributed articles or problem text.
The detail page explains this choice and links to the full original source.

Every entry can be downloaded as JSON at `/api/problems/<id>`, preserving its
available source metadata and attribution. The site's text rendering escapes
HTML and treats source-supplied links and mathematical text as content, not
executable application code.

## Common problem specification and formalization readiness

[`data/schemas/problem.schema.json`](../data/schemas/problem.schema.json) defines
the shared machine-readable record shape. Application detail responses include
`schemaVersion: 1`, a `problemSpec`, and a `formalization` object. These fields
standardize how a problem is represented; they do not automatically translate a
paper into a correct formal theorem.

The problem specification preserves the source statement, its format and URL.
Assumptions, definitions, quantifiers and parameters carry an explicit state:
`not-extracted` when no separate extraction has been reviewed, or
`embedded-in-formal-statement` when they are retained inside an available formal
statement. An empty `items` array means no separate items were extracted. It
never means that the theorem has no hypotheses, parameters or definitions.
Missing semantics are left explicit rather than invented.

The goal and resolution criteria remain source-defined. A metadata-only record
can therefore have a link-only statement with no local text. Each normalized
record still needs semantic review of the exact scope, current research status
and correspondence between an informal question and any formal target.

`formalization.availability` distinguishes `none`, a source `statement`, and a
source-supplied `proof`. The last category means proof artifacts are available;
it does not certify a successful local Lean build. `formalization.scope`
distinguishes `full-source-question`, `selected-statements` and `not-assessed`,
and `review` remains `unreviewed`. Each file has a role (`statement`, `solution`,
`definitions`, `context` or `metadata`), a pinned source URL and, where available,
a content hash. Toolchain and library revisions remain attached when the source
provides them.

These axes are independent. A source-presented solved result can have no Lean
formalization, a partially formalized result can supply source proof modules,
and an open research question can have an exact Lean statement with placeholders.
Only the original registered proof desk's separate verification process can
produce its own locally verified result; a normalized source status cannot.

## Repository forks

Repository forks are tracked separately from imported snapshot provenance.
The fork inventory records each upstream repository, the user's fork, the
default branch, whether the fork was created or already existed, and the source
keys that depend on it. A fork's current default branch is not a substitute for
the exact revision in an import manifest.

Website-only collections have no repository fork entry unless an actual source
repository has been identified. Source code, task definitions and published
results can reside in separate repositories; for example, the OpenProblems task
snapshot comes from `openproblems-bio/results`, and COLT 2025 proceedings metadata
comes from `mlresearch/v291`. Their provenance remains explicit.
