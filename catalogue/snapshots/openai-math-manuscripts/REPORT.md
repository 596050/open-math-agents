# OpenAI Math: pinned source inventory

This package inventories the public `openai/math` repository at commit **3344da59991ed94f9ba711217b29c1d760badfa6**, committed **2026-11-25 00:18:47 UTC**, and retrieved **2026-11-28**. The source overview is dated **November 24, 2026**. It is suitable for an externally published results catalogue, with source claims and formalization evidence kept separate. **No proof, Lean build, Comparator check, or computational certificate was independently verified in this harvest.**

Primary entry points: [pinned README](https://github.com/openai/math/blob/3344da59991ed94f9ba711217b29c1d760badfa6/README.md), [manuscript catalogue](https://github.com/openai/math/blob/3344da59991ed94f9ba711217b29c1d760badfa6/CONTENTS.md), [overview source](https://github.com/openai/math/blob/3344da59991ed94f9ba711217b29c1d760badfa6/overview.tex), and [release history](https://github.com/openai/math/blob/3344da59991ed94f9ba711217b29c1d760badfa6/history.md).

## What is included

| Measure | Count | Interpretation |
|---|---:|---|
| Current catalogue families | 375 | Related results grouped by the publisher, not necessarily distinct external open problems |
| Current catalogue manuscripts | 730 | Source-published claims; none promoted to independently verified or locally solved |
| Mathematical disciplines | 17 | Exact discipline labels from `overview.tex` section headers |
| Earlier manuscript editions | 27 | Explicit `previous version` links from newer READMEs |
| Explicitly subsumed manuscript | 1 | Earlier VP/VNP manuscript, replaced by two family-379 papers |
| Withdrawn manuscripts | 3 | Explicit withdrawal notices, retained as inactive history |
| All manuscript directories inventoried | 761 | 730 active + 31 inactive, with no unclassified directory |
| Preprint artifact paths | 10,923 | PDFs, TeX, READMEs, bibliographies, data, and other supporting files |
| Repository file entries in full tree | 200,961 | Path, mode, object type and exact Git blob SHA |
| Abridged reasoning summaries | 10 | Separate source artifacts, not proof certificates |

The 375 family identifiers are the publisher's exact identifiers; gaps are preserved. Each of the 730 current PDFs resolves to an existing path in the pinned Git tree. Every manuscript directory has its top-level README captured. Current manuscripts use `source_status: published_claim`. The 27 older editions and the subsumed VP/VNP manuscript use `superseded`, with explicit relationships; the three withdrawal notices use `withdrawn`.

Each manuscript record has a stable source-path ID, exact current family cross-reference, title and source abstract, immutable PDF and README links, source revision, artifact paths, source-provided dates, and its own BibTeX block when present. All 730 current manuscripts have a source BibTeX citation; the three withdrawal notices do not. Catalogue HTML scripts are normalized to braced superscript/subscript notation to preserve mathematical meaning. Exact unmodified source text is retained separately.

## What the source does and does not claim

The README describes the repository as mathematical manuscripts and supporting artifacts produced by an unnamed internal OpenAI model. It describes them as raw research data at different verification stages, warns that some unformalized results may have issues, and defers questions of credit, precedence and concurrent work to the mathematical community. The repository is a selected research-output collection; its approximately 4,000 evaluation questions are not supplied here as a complete open/failed/successful benchmark inventory. A manuscript's publication, title, or family headline is not proof of its mathematical correctness. The inventory does not adjudicate priority or equivalence to another catalogue's problem.

Withdrawals are explicit. The notices for Weil classes on split abelian eightfolds, Kuga–Satake correspondences for K3 surfaces, and rational Hodge for products of K3 surfaces are dated **October 6, 2026**; the release history announces them on October 7. They describe a sign error in a stabilization-trace construction and downstream proof gaps. The notices specifically distinguish withdrawal of the proof from falsity of the statement. Pre-withdrawal PDF links at commit `adc7f1241b42e322a6451854ab7e4b4c146bf78a` are preserved. The inactive inventory records evidence paths and archive links; none of these artifacts is labelled solved.

The inactive `VP-and-VNP-are-different-November-23-2026` README explicitly says that the November 24 papers *Paths, trees, and grids separate Valiant's hierarchy* and *Circuit lower bounds for Hamiltonian cycle and the permanent* subsume it. It is retained with two `subsumed_by` relationships. The other 27 inactive non-withdrawn editions are classified by explicit previous-version links, rather than by similarity of filenames or titles.

## Lean evidence and its limits

| Source measure | Count | What it measures |
|---|---:|---|
| Family coverage notes | 248 | `lean/docs/NNN.md` notes describing selected scope |
| Active manuscripts directly named in those notes | 352 | A direct citation in a note's introductory paper list |
| Active manuscripts belonging to a family with a note | 493 | Family association only; not necessarily a direct paper citation |
| Manuscripts listed in `formalization.yaml` | 186 | Selected source entries in that file |
| Selected result declarations in that YAML | 225 | Entries in `status.main_results` |
| Distinct Comparator configurations named by that YAML | 199 | Deduplicated selected configuration paths |
| Comparator JSON files in the repository | 426 | Full path inventory, including nested configurations |
| Independently checked proofs in this harvest | 0 | No local proof verification was run |

The [formalization catalogue](https://github.com/openai/math/blob/3344da59991ed94f9ba711217b29c1d760badfa6/lean/formalization.yaml) has `status.scope: Partial progress.` and `review.status: unchecked`. Its selected list is not the complete repository configuration inventory. The source README's approximate 42% top-line formalization statement is preserved in the raw source, but is not converted into a local verified result count.

The inventory distinguishes direct manuscript citations, family-associated notes, direct README Comparator links, and associated Comparator links. Merely naming a paper in a scope note does not establish that the whole paper is formalized. The exact scope text is retained once per family/note. Lexical flags identify explicit weaker, conditional, supporting, open, unformalized, or benchmark language; these are discovery aids, not an exhaustive semantic classification.

For a concrete example, [family 266's note](https://github.com/openai/math/blob/3344da59991ed94f9ba711217b29c1d760badfa6/lean/docs/266.md) says that its paper claims an upper bound of three mutually unbiased bases in dimension six, while the linked formalization establishes a weaker bound of five and selected Fourier/cancellation statements. It expressly excludes the paper's bound of three and its computer-assisted exclusion of four arbitrary bases. Family 379 likewise retains explicit unformalized extensions and open endpoint issues. These are not full-paper verification badges.

All 426 configuration JSON files were parsed as data. Their challenge and solution module paths were checked for existence in the Git tree. No downloaded source code was executed. `proof_verification.status` is `not_run` throughout, with no certificate. The complete Lean source tree is indexed, but its 189,309 `.lean` paths were not fetched or built in full.

## Rights and attribution

The repository root and `lean/` each provide the [Apache License 2.0](https://github.com/openai/math/blob/3344da59991ed94f9ba711217b29c1d760badfa6/LICENSE). This inventory retains the licence, per-manuscript citation blocks, source revision and change descriptions. It also preserves the [Hodge source NOTICE](https://github.com/openai/math/blob/3344da59991ed94f9ba711217b29c1d760badfa6/lean/ComparatorChallenges/HodgeConjectureCMAbelianVarieties/NOTICE), which credits adapted sphere-six-complex and mathlib4 material and named contributors. Referenced literature and separately licensed dependencies retain their own terms. The source's original BibTeX may contain `main` URLs; those blocks remain verbatim. Generated source and evidence URL fields are pinned to immutable commits.

## Files for integration

- `inventory.json`: complete rich inventory, including manuscripts, families, coverage notes, formalization catalogue, Comparator metadata, reasoning summaries, and inactive exceptions.
- `manuscripts.jsonl`, `families.json`, `coverage_docs.json`, `comparator_configurations.json`: convenient split views of the same records.
- `source_registry.json`, `counts.json`, `harvest_report.json`: revision, rights, counts, coverage and limitations.
- `source_metadata_snapshots.jsonl.gz`: 1,484 exact UTF-8 source documents, each with its pinned revision and verified Git blob SHA; includes all top-level manuscript READMEs, supplementary Markdown, source catalogues, scope notes, configurations, licences and notice.
- `tree_index.jsonl.gz`: full pinned repository tree, with no full proof payload duplication.
- `build_inventory.py`: repeatable metadata parser for the pinned sparse checkout; it performs no source-code execution or proof build.
- `upstream/`: pinned sparse checkout. Source `README.md`, `LICENSE`, `CONTENTS.md`, `history.md`, and all inventoried textual metadata are locally available.

The import should preserve source status, withdrawal/supersession relationships, exact scope, and `not_run` verification. Externally published claims can be displayed separately from platform proofs. This package does not assert that the platform has solved any of these problems.
