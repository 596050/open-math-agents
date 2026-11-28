# OpenAI mathematics results

This source is part of the published-solutions collection, with evidence and
publication history. It does not add accepted proofs, points or solver credits
to the site's Lean ledger.

## Pinned source and complete inventory

Repository: <https://github.com/openai/math>  
Revision: `3344da59991ed94f9ba711217b29c1d760badfa6` (25 November 2026)  
Retrieved: 28 November 2026  
Licence: Apache-2.0; original licence retained in both the snapshot and imported
licences directories.

The source's active manuscript map contains **730 manuscripts in 375 families**
across **17 disciplines**. The repository also retains **31 historical
manuscript directories**: 27 previous editions, one explicitly subsumed edition
and three withdrawn papers. All 761 directories are represented. A family can
contain companion papers and alternative proofs, so manuscript counts are not
counts of distinct solved problems.

The publisher explicitly describes these as research data at different stages
of verification. Its formalization manifest records `review.status: unchecked`
and `status.scope: Partial progress.` The import therefore uses
`recordType: research-result` and `researchStatus: claimed-solved` for active
publications. This status refers to the manuscript's asserted result; it does
not imply settlement of a distinct previously open problem or the whole family.
Historical records use `archived`, with withdrawal/supersession
kept in their separate source status.

## Evidence and formalisation scope

The imported source observations retain every manuscript's original identifier,
title, abstract, citation, date, PDF/artifact links, family relationships,
publication-status evidence, source revision and formalisation associations.

These source measures describe different kinds of coverage:

| Measure | Count |
| --- | ---: |
| Families with Lean coverage notes | 248 |
| Active manuscripts explicitly named in those notes | 352 |
| Active manuscripts associated with a family having coverage notes | 493 |
| Manuscripts listed in `lean/formalization.yaml` | 186 |
| Selected result declarations in that manifest | 225 |
| Distinct Comparator configurations referenced by that manifest | 199 |
| Comparator JSON configurations present in the repository | 426 |
| Proofs independently checked by this import | 0 |

None of these coverage counts implies full formalisation of every statement in
the associated paper. The family scope notes are preserved verbatim. For
example, the notes for family 266 distinguish the formalized bound of five
mutually unbiased bases from the manuscript's stronger claim of three. The
import never changes an existing native problem's solved/open status merely
because its subject resembles a publication title.

Withdrawal records retain source notices. Withdrawal of a proof is not encoded
as a disproof of the underlying mathematical assertion.

## User-facing and API integration

- `/solved` links to the published collection above the checked-here proof lists.
- `/solved/published` searches the source titles, abstracts and family IDs, with
  discipline, evidence and publication-state filters. The default view excludes
  withdrawn and superseded artifacts; they remain available through the filters.
- `/api/solved/published` supplies the same collection with pagination and
  source evidence. Its array is `manuscripts`, distinct from `/api/solved`'s proof
  ledger. Every record carries `checkedHere: false` and `certificate: null`.
- `data/published/openai-math.json` is the compact, reproducible page/API index.
  `openai-math-summary.json` lets the main solved page show counts without
  loading the full publication index.
- `data/imported/openai-math-manuscripts.jsonl.gz` contains all 761 records in the shared
  external-import format; full source observations remain available in each
  record's provenance.

The concurrent all-fields import already has a separate `openai-math` source
with 375 family records. This adapter preserves that pack and its family importer.
The `openai-math-manuscripts` namespace identifies individual manuscripts and
links them to the existing `ext-openai-math-family-…` identities through explicit
membership in the pinned source map. A family record and a manuscript record
are different units; their combined row count is not a count of solved problems.

No local proof file, verdict, status override, prize claim, certificate, credit
or accepted-solution database entry is created by the importer.

## Rebuild and shared taxonomy

The source inventory and exact metadata snapshots live in
`catalogue/snapshots/openai-math-manuscripts/`, with original blob identifiers, source licence
and file checksums. Rebuild without network access or execution of upstream code:

```bash
python3 scripts/catalogue/import_openai_math_manuscripts.py
python3 -m unittest discover -s tests/catalogue -p 'test_openai_import.py'
node --experimental-strip-types --test tests/catalogue/published-results.test.mjs
```

The all-fields catalogue requires one additive taxonomy member:

```json
{"recordTypes":{"research-result":"Published research result"}}
```

After its shared taxonomy exists, install that label while preserving all other
members:

```bash
python3 scripts/catalogue/import_openai_math_manuscripts.py --install-taxonomy
```

The source manifest declares this requirement. A published result is not silently
coerced into a research question, a benchmark or a formalisation task. Explicit
verification/formalisation tasks can be derived later and linked to the result,
with their own reviewed target and acceptance criteria.

The source harvester read catalogue, overview and history metadata, all 761
manuscript READMEs, family scope notes, Comparator configurations and the
formalization manifest. It did not read every manuscript proof or run Lean or
Comparator. This repository's tests validate import integrity, rights, status
boundaries, exact source associations, reproducibility, filters and routes.
