# Academic problem catalogue — schema 1.0.0

This is the consolidated, subject-indexed catalogue for this fork of Open Math Agents. It covers mathematics, computer science, physics and other academic disciplines, and retains the distinction between a research question, a formalisation task, an evaluation benchmark and a broad research agenda.

The 28 November 2026 snapshot contains **109,956 canonical source records**, including **47,168 imported records from 55 collections**. The import totals come from the [source manifests](../data/imported/); canonical totals and status distributions are recorded in the [academic summary](../data/academic/summary.json). These are records, not a count of distinct unsolved problems: different formulations, historical entries, known results, benchmark tasks, published manuscripts and catalogue memberships retain their own status. Coverage is substantial but not exhaustive.

## Start here

| Resource | Purpose |
|---|---|
| [`data/academic/`](../data/academic/) | Consolidated JSONL gzip archives, their index, summary, source inventory and duplicate candidates |
| [`schemas/problem.schema.json`](schemas/problem.schema.json) | Versioned record contract, JSON Schema Draft 2020-12 |
| [`schemas/source.schema.json`](schemas/source.schema.json) | Source inventory contract |
| [`schemas/prize.schema.json`](schemas/prize.schema.json) | Sponsor offer contract |
| [`taxonomy.json`](taxonomy.json) | Disciplines, record kinds, research statuses, formalisation stages and relation meanings |
| [`PRIZES.md`](PRIZES.md) / [`prizes.json`](prizes.json) | Human-readable prize guide and machine-readable sponsor register |
| [`repositories.json`](repositories.json) | Upstream repositories, verified account forks and non-repository sources |
| [`status-overrides.json`](status-overrides.json) | Dated editorial corrections; original source assertions remain preserved |
| [`snapshots/`](snapshots/) | Small, pinned inputs for reproducible new-source adapters |
| [`data/imported/`](../data/imported/) | Original imported record snapshots and provenance manifests |
| [`corpus/`](../corpus/) | Attributed source formalisation files retained by the earlier import adapters |

Archive order and checksums come from the index or source manifest. Do not infer source identity by treating every part filename as a different collection. The complete projection is split into bounded gzip archives so it remains practical to distribute and inspect.

## Browse all fields and interpret the counts

The website's `/fields` view groups records by academic discipline, and `/sources` exposes their source collections and coverage. Use the academic query commands below for the portable schema, including research status, formalisation stage and prize eligibility.

| View | Count authority | What the count means |
|---|---|---|
| Canonical academic catalogue | [`data/academic/summary.json`](../data/academic/summary.json), `sourceRecords` | Preserved source records after repeated native input IDs are reconciled; includes historical records, known results and benchmark tasks |
| Imported collections | [`data/imported/*.manifest.json`](../data/imported/) | One collection per manifest; count its `importedCount` once, even when its data spans several archives |
| Website and API display | [`public/catalogue-coverage.json`](../public/catalogue-coverage.json), `totalRecords` | Records visible in the web projection; `builtRecords` and `settledOriginalRecordsHidden` also describe that build's display policy |

The website and canonical catalogue are separate projections and have separate build commands. The website hides configured settled original cards; its displayed total need not equal the canonical preservation total. Refresh the relevant build before comparing its generated coverage files. Subject totals can overlap because a record can belong to more than one discipline. None of these totals is a deduplicated count of currently open academic problems.

## Four independent questions

| Question | Canonical fields | Interpretation |
|---|---|---|
| What kind of task is this, and what is its research status? | `classification.kind`, `research.status`, `research.basis` | A missing proof is not necessarily a new theorem. An active benchmark is not necessarily unresolved research. |
| How precisely is the target represented? | `statement`, `formalization.stage`, `formalization.inputFormat` | Lean, TPTP and machine transition tables provide different starting points. Prose may still need definitions, quantifiers and an acceptance criterion. |
| What has this catalogue verified? | `verification`, `formalization.compiled`, `formalization.semanticAlignment`, `formalization.proofDispatchReady` | Source claims are preserved without being upgraded to a locally checked proof. This import has not compiled the added Lean targets. |
| Is an award available for this contribution? | `prizeIds` and the separate sponsor register | A research status, a Lean proof flag, a listed monetary amount and a payable award are different facts. |

Imported records remain outside the existing automated proof desk. A source-provided Lean declaration, an unreviewed proof file or a title match never admits an external entry to the trusted proof checker.

## Record structure

Each canonical record carries `schemaVersion`, a stable `id` and `title`, followed by these groups:

- **`classification`**: one or more disciplines, source-preserving subject labels and a task kind. Subject labels are not represented as MSC or ACM CCS codes unless such a mapping has actually been supplied.
- **`statement`**: the permitted statement text, its representation and the canonical source link. A link-only record has no copied statement.
- **`source`**: collection key, original ID, title, repository or website, pinned revision, observation date, original status, licence, attribution and reuse mode.
- **`research`**: normalized status, its evidential basis, check date, supporting links and qualifications. Historical or heuristic selections can remain `unknown`.
- **`formalization`**: representation and readiness, source target and toolchain where known, assumptions, acceptance criteria, compilation and semantic review fields. Source-flagged incomplete formulations retain repair requirements.
- **`verification`**: what checking has actually occurred and what remains unverified.
- **`prizeIds`**: references to sponsor offers stored once, rather than duplicated amounts on every theorem variant.
- **`relations`**: related entries, same original source problem, or possible duplicates needing review.
- **`legacy` / `extensions`**: compatibility and original contextual information needed to preserve the earlier catalogue.

The website's older `schemaVersion: 1` API and `problemSpec` fields remain a compatibility surface. The portable academic contract in this directory is the explicit `schemaVersion: "1.0.0"` projection.

## Validate, build and query

Build, query and export use Python's standard library. Full JSON Schema validation additionally needs the pinned dependency in `requirements.txt`; importer tests also use PyYAML.

```bash
python -m pip install -r catalogue/requirements.txt
npm run academic:validate
npm run academic:build

# Source-reported open questions with a Lean statement or linked target
npm run academic:query -- \
  --research-status open --formalization lean-statement --limit 20

# Symbolic specifications that still need a faithful Lean encoding
npm run academic:query -- \
  --formalization formal-specification --limit 20

# Open, unexpired offers with explicitly worldwide eligibility
npm run academic:query -- \
  --global-prize --as-of 2026-11-28 --json

# A portable, filtered table
python scripts/catalogue/academic_catalogue.py export \
  --discipline computer-science --format csv --output catalogue-cs.csv

# Refresh website cards, API data and web coverage separately
npm run catalogue:build
```

The `academic:*` npm commands invoke `scripts/catalogue/academic_catalogue.py`; the Python CLI remains available directly. `catalogue:build` builds the website's data projection and does not replace `academic:build`.

`--has-prize` includes historical, closed and unconfirmed offers. Use `--active-prize` or `--global-prize` for the stricter selection. Repeated discipline/source/status filters select the requested values; consult `--help` for the complete interface. A query evaluates deadlines at its `--as-of` time, or the current UTC time when omitted. Reproducible builds default to the prize register's recorded check date.

## Key additions and source distinctions

| Collection | Records | What they represent |
|---|---:|---|
| [MathFin](https://github.com/formal-applied-math/formal-mathfin) | 18 | Mathematical-finance records: 13 source-reported open, 3 reported resolutions and 2 solved; three linked Lean formulations, of which only MF-OP-016 remains source-reported open |
| [Automata Exchange](https://github.com/michaelcadilhac/automata-exchange) | 102 | Structured Org posts: 100 research questions and 2 broad agendas; current research status remains unknown because the dated 2019–2025 catalogue membership has not been re-established by a literature review |
| [Clark Kimberling](https://faculty.evansville.edu/ck6/integer/unsolved.html) | 24 | Numbered source sections: 10 source-reported open and 14 solved; rewards after 1 January 2025 are donations to OEIS in the solver's name, not active solver-cash awards |
| SorryDB | 5,663 | Pinned Lean proof tasks from multiple repositories; research status remains unknown and source snippets are omitted where redistribution rights are unresolved |
| Lean Eval | 321 | Formalisation and software-verification benchmarks; active, archived and draft lifecycle labels preserved |
| Mathlib 1000+ tracker | 950 | Known mathematical results awaiting a recorded formalisation in the pinned tracker |
| Lean Millennium formulations | 7 | Separate formulations with current status qualifications; incomplete Hodge and Yang–Mills statements flagged |
| LeanOpenProblems | 4 | Dataset membership records, representing 762 source samples without inventing 762 additional independent questions |
| Proximity Lean targets | 4 | Typed benchmark targets with separate prize conditions and registration requirements |
| TPTP | 15 | Pinned formal input files, including three corrected solved cases and one refuted case |
| Busy Beaver Challenge | 609 | A BB(6) research record plus 608 machine specifications; historical undetermined machines are not automatically called currently open |
| EconCS | 25 | Research challenges in economics and computation, including solved, claimed and partial cases |
| ARI | 15 | Structured confluence benchmark references, with research status not applicable |
| Antoine Amarilli's questions | 8 | Author-maintained open questions, retained as attributed metadata |
| Prize targets | 45 | Original summaries, missing original Erdős problem metadata and a GIMPS computational target linked to their separate sponsor offers |
| Justin Sun Prize bank | 1,067 | Metadata records; five additional source entries map to existing native records; programme availability remains unconfirmed |
| [OpenAI manuscript index](../docs/catalogue/OPENAI_MATH_RESULTS.md) | 761 | Individual manuscript and publication-history records: 730 active source claims and 31 withdrawn or superseded artifacts; these supplement existing result-family records |
| [Physics supplement](../docs/catalogue/PHYSICS_SUPPLEMENT.md) | 272 | Additional Kerr, historical Princeton, Clay, Physlib planning and Lean-source observations; the crosswalk also reuses existing source identities |
| [Open research expansion](../docs/catalogue/UNSOLVED_EXPANSION_2026_11_28.md) | 34 | Nine research questions and 25 research agendas from scattering, oscillator-chain kinetics and quantum theory; dated source status, partial progress and statement needs retained |

The consolidated output also includes the existing native collection and the earlier physics, science, computer-science, AIM, LPBench, numerical-linear-algebra, equational-theories and source-formalisation imports. The complete source inventory and exact pins are generated in `data/academic/` and recorded in `data/imported/*.manifest.json`.

MathFin's maintained JSON supplies its status counts; the upstream README's older summary differs. A partial Lean result is not the solution of its general target. Automata Exchange and Kimberling are imported as metadata and links because no broad content reuse licence was identified. Kimberling sections 12 and 23 require source clarification before a precise Lean target can be written. See the [additional-source provenance](snapshots/additional/PROVENANCE.md) and each manifest for these qualifications.

## A route from a source specification to Lean

1. Choose the exact mathematical formulation and check its current research status. Identify whether the task asks for a proof, counterexample, witness, bound, algorithm or experimental measurement.
2. Preserve the source's domain, definitions, hypotheses, quantifiers, constants and acceptance criterion. Resolve references and missing context before writing a target.
3. For symbolic formats such as TPTP or a Turing-machine table, define or reuse a Lean semantics and justify the translation. Syntactic conversion alone does not establish equivalent meaning.
4. Pin Lean, Mathlib and any source dependencies. Compile the statement, inspect all placeholders and axioms, and have a domain reviewer check its correspondence to the academic question.
5. Register a reviewed target with the existing proof workflow only after those gates. Keep mathematical acceptance and any sponsor award decision separate.

Some research agendas and empirical benchmarks cannot reasonably become a single theorem without further modelling. The catalogue records that limitation instead of manufacturing a Lean proposition.

## Reproduce or extend an import

The following source adapters read committed, checksum-checked snapshots without executing upstream code:

```bash
python scripts/catalogue/import_lean_sources.py
python scripts/catalogue/import_standard_sources.py
python scripts/catalogue/import_additional_sources.py
python scripts/catalogue/import_mathfin.py
python scripts/catalogue/import_research_expansion.py
python scripts/catalogue/import_prizes.py --repo-root .

# The unified synchronizer also supports selected committed-snapshot sources.
python scripts/catalogue/sync.py --sources-root ../catalogue-sources \
  --source lean-millennium --source standard-tptp \
  --source automata-exchange --source kimberling --source formal-mathfin

# Bound large generated source archives after regenerating them.
python scripts/catalogue/shard.py --source we-solve \
  --max-bytes 7340032 --max-records 1000
```

The older adapters use separately prepared Git checkouts or HTTP snapshots at the manifest's pin. `sync.py --fetch` can prepare missing source inputs; it does not reset existing repositories or silently update a pin. A changed source revision or changed payload requires an intentional review and new manifest.

For a new source, add a stable namespace, a source adapter, a licence decision, a pinned input and deterministic output. Preserve the source's ID and original status. Include attribution, evidence links, all import limitations and focused boundary tests. Regenerate the canonical output and run validation before committing.

## Status, duplication and rights

Repeated native IDs are retained once with their input origins. Across independent sources, matching titles and shared original problem numbers create qualified relations, not proof-equivalence claims. Parts, variants, alternate domains and opposite-polarity formulations may remain distinct even when they refer to the same famous problem.

The original imported status remains in `source.originalStatus`. A dated editorial assessment can supersede it for filtering without changing the pinned source record. A MathOverflow question selected by a no-accepted-answer heuristic is not thereby certified to be an open research problem.

Every source retains its own rights. Full text is included only under its recorded reuse decision; uncertain or incompatible content is represented by metadata and links. Short original catalogue summaries are labelled as summaries. A GitHub fork preserves source history but does not grant additional redistribution rights or certify its contents.
