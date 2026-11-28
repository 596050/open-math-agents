# Additional structured source catalogues

Checked on 28 November 2026. These imports contain metadata and source links.
They contain no third-party statement bodies, formulas, solutions, images, or
personal email addresses. No broad content reuse grant was identified for
either collection.

## Automata Exchange

- Upstream: <https://github.com/michaelcadilhac/automata-exchange>
- Published catalogue: <https://automata.exchange/>
- Pinned revision: `ffb9a16b747a0ecd6d8bc9e4aa8ec180a004f83f`.
- Coverage: all 102 root-level numbered `.org` posts at this revision.
- Source structure: Org headers provide title, author, date, and subject tags;
  linked bodies state questions using automata, transition systems, games,
  algebra, and complexity definitions.
- Snapshot dates range from 2019 to 2025. Current research status is left
  `unknown`, while the original open-catalogue membership is retained. The
  import does not infer current openness from a dated problem post.
- Posts `20.06` and `22.13` are broad research agendas and require a concrete
  target. They are not automatically treated as theorem statements.
- Original filename IDs and source-displayed IDs are both retained. Hashes
  identify the complete upstream files without redistributing their bodies.

## Clark Kimberling

- Primary source:
  <https://faculty.evansville.edu/ck6/integer/unsolved.html>.
- Coverage: all 24 numbered sections; 10 are still listed as unresolved and
  14 have a reported solution. These are the author's status assertions.
- Some numbered sections bundle several subquestions. The import does not
  inflate section counts by treating every mentioned case as a new problem.
- The notice dated 15 January 2025 changes rewards for solutions after
  1 January 2025 into donations to OEIS in the solver's name. These records
  therefore receive no active solver-cash prize links. Historical dollar
  figures remain factual source metadata, with no payout total computed.
- Section 12 contains an apparent malformed recurrence term. Section 23
  needs a precise domain and subsequence convention. Both require source
  clarification before Lean formalisation.
- The source-page SHA-256 is retained in the metadata snapshot. Bodies and
  proof text are not included.

## Rebuild

```bash
python scripts/catalogue/import_additional_sources.py
python -m unittest discover -s tests/catalogue -p test_import_additional_sources.py
```

The adapter checks the exact metadata snapshot checksums and writes
deterministic gzip JSONL and provenance manifests. It performs no network
access and executes no upstream source code. A refresh requires a new
source observation, review of changed status and licensing evidence, and an
intentional update to the pinned checksums.
