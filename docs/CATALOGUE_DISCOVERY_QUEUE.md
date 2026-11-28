# Further source candidates

This queue distinguishes admitted sources from remaining discovery candidates.
Only the candidate table below is **not imported**; its rows add nothing to
published coverage counts. Admission requires a fixed snapshot, a bounded and
documented enumeration, a rights review, and explicit relationships with existing
catalogue entries where supported.

## Recently admitted sources

The consolidated catalogue already includes [AIM — Open Applied Problems](https://github.com/MColbrook/AIM),
[LPBench](https://github.com/lp-bench/lp-bench), and [Open Problems in Numerical Linear Algebra](https://github.com/ajt60gaibb/OpenProblemsInNLA),
alongside the sources below. These are included in the [source manifests](../data/imported/)
and [academic catalogue](../catalogue/README.md); they should not be counted again
as discovery-only additions.

| Admitted source | Imported scope | Qualification retained |
|---|---|---|
| [Automata Exchange](https://github.com/michaelcadilhac/automata-exchange) | All 102 numbered Org posts at the pinned revision; stable IDs, authors, dates and subject tags | Metadata and links only; 100 research questions and 2 agendas. Dated open-catalogue membership leaves current research status `unknown` until reviewed. |
| [Clark Kimberling's numbered problems](https://faculty.evansville.edu/ck6/integer/unsolved.html) | All 24 numbered sections: 10 source-reported open, 14 solved | Metadata and links only. Bundled subquestions retain their section identity; January 2025 reward terms provide OEIS donations, not solver cash. Two entries need statement clarification. |
| [MathFin](https://github.com/formal-applied-math/formal-mathfin) | All 18 maintained JSON records: 13 open, 3 reported resolutions and 2 solved | Source statuses and review dates remain attributed. Three entries have Lean formulations; only one of those is source-reported open. Partial results and reported resolutions do not become locally checked proofs. |

The catalogue's `/fields` and `/sources` web views expose disciplinary and source
navigation. For portable records, use `npm run academic:query -- <filters>`;
`npm run academic:validate` and `npm run academic:build` validate and regenerate
that projection. `npm run catalogue:build` separately refreshes the website's
display data. See the [catalogue guide](../catalogue/README.md) for count meanings:
source records, visible web rows and distinct open questions are different units.

## Remaining candidates

| Candidate | Available material | Review needed before import |
| --- | --- | --- |
| [Ten Challenges in Combinatorics](https://tenchallenges.github.io/ten-challenges/) | LPBench's authors describe a public, parameterized Lean challenge built from their first ten problem families. | Inspect its source repository and licence; link the explicit relationship with LPBench rather than counting the same universal question twice without provenance. Determine whether parameter instances are separate tasks. |
| [LemmaBench](https://github.com/ahayat16/LemmaBench) and its [research paper](https://arxiv.org/html/2602.24173v1) | A research-level benchmark pipeline that extracts self-contained lemmas from recent papers and evaluates generated proofs. | Obtain the authors' fixed public problem snapshot. Do not run paid model calls or relabel literature lemmas as open conjectures. Source-paper licences and automated proof-judge limitations need to accompany each record. |
| [UnsolvedMath](https://huggingface.co/datasets/ulamai/UnsolvedMath), linked by [UW Math AI Lab](https://ai.math.uw.edu/resources/) | Structured JSON with problem IDs, statuses, source citations, duplicate relationships, and statement fields; the dataset card declares CC BY 4.0. | Audit original-source reuse rights and provenance at row level, check the distinction between published and archived rows, and preserve explicit overlap with the original catalogue and OpenFrontiers. The dataset licence label alone should not erase third-party source terms. |
| [graph-theory-rocq](https://github.com/graph-theory-AI/graph-theory-rocq) | A structured graph-theory corpus with Rocq statement formalizations, partial/blocked states, and source references. | Check the exact release manifests and licences, distinguish statement formalization from theorem proofs, and assess the work required to translate definitions and propositions into Lean. Source-reported audits are not independent validation by this catalogue. |
| [OpenQED](https://openqed.org/) | A web catalogue advertising Lean 4 formalizations and problem/subproblem pages. | Find a complete public feed and provenance for each formalization; verify licences, precise hypotheses, and status dates. Broad conjecture names or a Lean-labelled page do not establish a faithful or complete formal statement. |
| [RTA List of Open Problems](https://www.cs.tau.ac.il/~nachum/rtaloop/) | 107 stable numbered rewriting questions, source-reported solved markers, bibliography and LaTeX source links | The [public change log](https://www.cs.tau.ac.il/~nachum/rtaloop/changes.html) ends in 2010. Preserve its historical labels and keep current status unknown until rechecked; inspect content rights before copying statements. Do not assume every question without a solved marker remains open. |

## Admission criteria

A source should expose stable identifiers and a reproducible way to enumerate
all its records, including historical solutions and withdrawn entries. Exact
statements must include their definitions, domains, quantifiers, assumptions,
and intended goal, or link directly to that context. A formalization must retain
its dependency pins and distinguish a statement, a proof of a supporting lemma,
and a proof of the full source question.

Only a licence that applies to the copied material permits full-text import.
Otherwise the catalogue may carry metadata, authorship, status attribution,
and pinned source links. No import process by itself certifies correctness,
human peer review, novelty, or current open status.

## Additional subject catalogues — discovery register (28 November 2026)

The [additional-subject discovery register](catalogue/ADDITIONAL_SUBJECT_CATALOGUES_20261128.md)
documents **15 further candidate sources** spanning chemistry, materials, engineering,
Earth and ocean sciences, astronomy, planetary science, linguistics, neuroscience
and social choice. Its [machine-readable register](../catalogue/discovery/additional-subjects-20261128.json)
preserves source counts, versions, rights, status qualifications and prepared
metadata. These are **not admitted to the canonical catalogue** and add no records
to its published coverage counts. A separate social-choice watchlist item has no
asserted count. Priorities include programmable matter, matching markets, fair
division and 25 partial CRNT formalization targets; most CRNT targets concern
known mathematics rather than open research.
