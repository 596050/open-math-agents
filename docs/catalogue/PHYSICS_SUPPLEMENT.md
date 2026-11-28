# Physics source supplement

This additive import preserves the **815 source observations** in the physics
package while reusing **543 existing import identities**. It adds **272 source
observations** in five new packs. Counts describe source entries, source files and
library-gap paragraphs; they do not count distinct open scientific problems.

| Source key | Added rows | Record meaning | Reuse |
| --- | ---: | --- | --- |
| `kerrproblems` | 160 | 60 main catalogue entries and 100 provisional entries | Metadata only |
| `physlib-api-maps` | 92 | API-map paragraphs containing TODO markers | Apache-2.0 source excerpts |
| `princeton-mathphys` | 13 | Historical mathematical-physics topic pages | Metadata only |
| `clay-physics` | 2 | Official Navier–Stokes and Yang–Mills parent-problem metadata | Metadata only |
| `formal-conjectures-physics-assets` | 5 | Selected Lean source-file assets | Apache-2.0 source snapshots |

The existing `oqp` pack supplies the same 242 OQP source identities; `qiqcop`
supplies 217 and `physics-open-problems` supplies 84. Each match has the same
source authority, upstream record identifier, pinned revision and title. The OQP
pack also has 83 proposal records that this package did not harvest. This import
does not replace or reduce those existing packs.

## Integration and reproduction

The adapter uses the external-import contract from `catalogue/all-fields`:
namespaced `ext-…` IDs, the registered taxonomy, manifests and deterministic
gzip JSONL. It changes no loader, shared taxonomy, native catalogue, proof file
or existing import pack. Merge the importer/loader workstream alongside this
supplement before rebuilding the combined catalogue.

Run from the repository root after the three existing source packs are present:

```bash
python scripts/catalogue/import_physics_supplement.py --existing-imports data/imported
python scripts/catalogue/import_physics_supplement.py --check --existing-imports data/imported
python -m unittest discover -s tests/catalogue -p 'test_physics_supplement.py'
```

The generator is self-contained and uses only checked-in snapshots and Python's
standard library. In an isolated checkout without the other workstream, omit
`--existing-imports`; the frozen exact-match evidence still validates all aliases.
Supplying `--existing-imports` additionally checks the live combined packs and
fails if an authority, ID, source revision or title has drifted. Regeneration
writes only these five packs, their manifests and the supplement's derived
crosswalk, relationship map and integration report. The alias checker accepts
single-file packs or manifest-declared shards and checks declared hashes and counts.
No source code is executed.

## Source identity and provenance

`catalogue/snapshots/physics/observations.jsonl.gz` retains all 815 original
observations, including source dates, raw labels, original record kinds, source
revisions, attribution and available work. `source-registry.json` retains all 24
source registry entries, including sources investigated but not harvested.
`snapshot-provenance.json` records original input hashes and the observed importer
branch/base commit; the existing importer outputs were uncommitted at capture.

`crosswalk.jsonl.gz` has exactly one row for each original observation. It maps
543 observations to existing IDs and 272 to the new IDs. Identity is scoped by
source authority and upstream identifier. Pinned revision is an additional
observation check; titles alone never establish identity. The six original
title-match groups remain unreviewed candidates in `duplicate-candidates.json`.

`source-links.json.gz` preserves all **1,352 original source relationships**.
`mapped-source-links.jsonl.gz` adds destination catalogue IDs while retaining every
original field: 1,319 relationships have a local destination observation and 33
retain an external URL only. A relationship, same title or shared literature
reference does not establish mathematical equivalence or a proof implication.

Princeton and Clay supplied no upstream version identifier. Their
`metadata-snapshot-sha256:…` revisions hash the sorted normalized local source
observations. The manifest and row metadata explicitly distinguish these from
upstream Git revisions and from hashes of the original HTML/PDF content.

## Status and record-type rules

All imported rows remain `verification.state = "unverified"`, use
`verification.method = "none"`, and retain `proofDispatchReady = false`. A
source-reported solved result can be useful for known-result work without being
an accepted Lean proof. No imported row supplies a native `decl` or `lean` target.

| Source observation | Normalized status | Reason |
| --- | --- | --- |
| Kerr `open`, `partial`, `solved` | `open`, `partially-solved`, `solved` | Literal source-label normalization; verification remains unperformed |
| Kerr `conditional`, `needs_review` | `unknown` | Neither label establishes an unconditional resolution |
| Princeton historical open | `unknown` | A 1998–1999 label does not establish current openness |
| Princeton mixed solved subclaims / source reports solved | `partially-solved` / `solved` | Preserves the historical source annotation with its date |
| Clay `Active`, `Unsolved` | `open` | Official status-page observation, dated 2026-11-28 |
| Physlib TODO paragraph | `unknown` | Candidate formalization/library work |
| Formal Conjectures source file | `unknown` | File may contain several targets and known results |

Kerr's 100 provisional-directory entries use `research-proposal`; their raw
theorem statuses, maturity, verification labels, parent IDs and publication flags
remain separate metadata. The 60 main entries use `research-question`. Source
publication flags are preserved rather than inferred from which directory held a
file. Princeton topic pages use `research-agenda`, because a page can contain
several subquestions. Physlib gaps and source-file assets use the supported
`formalization-task` type, with original granularity retained in metadata.

Ten OQP observations retain raw `open`/`improved` labels while the existing
import correctly preserves their separate archive flag as `archived` (`A16`,
`E15`, `E2`, `F11`, `F2`, `M11`, `M3`, `N9`, `QF4`, `U5`). The crosswalk keeps
both observations and leaves the existing rows unchanged. All 84 jgmcm label
differences are `open` versus `OPEN`; the existing importer also retains more
precise individual status-check text, which is preserved in alias evidence.

## Formal assets and Physlib granularity

The five Formal Conjectures snapshots are source assets, not five new research
problems. `native-declaration-links.json` records **52 existing native declaration
rows** associated with those file paths: 2 Navier–Stokes, 18 monochromatic quantum
graph, 6 mutually unbiased bases, 16 SIC-POVM and 10 AME records. The asset source
commit is `f606af160664c5a10952e9a957b100a1cd45bbeb`; the native catalogue's
observed source commit is `9097e2f90e66d2f6244209cb1c07f7120d17ec53`.
These are explicitly file-path links across revisions, with no statement
equivalence or proof verification asserted. Existing native proof status remains
unchanged. Asset rows are marked `assetOnly = true`, and their source formalization
metadata sets `stage = "not-applicable"` so the academic projection does not
classify a whole source file as one Lean statement.

The 92 Physlib API-map paragraphs come from commit
`044fec03c76fa14d51aa542517618eeb2151d4e4`. They are a different extraction from
the existing 216 explicit Lean-marker tasks. A paragraph can mention several
TODOs or an already implemented result. Original paragraph line, path, blob SHA,
TODO count and `atomic_target = false` remain present; no automatic merge with a
Lean marker or claim of scientific novelty is made. The 44 original API maps are
retained in `physlib-api-maps.json.gz` for review.

## Content rights and checks

Kerr, QIQCOP, jgmcm, Princeton and Clay observations retain factual metadata and
links. Full statement, progress, comment and claim prose is excluded. Kerr's
repository code licence is not treated as a grant for catalogue statement prose.
The 272 new rows therefore contain **175 metadata-only** records and **97
licensed source-content** records. The original 815-observation snapshot also
retains the 242 OQP statements under CC BY 4.0 with source attribution, original
provenance and a licence copy. Apache-2.0 Physlib and Formal Conjectures content
keeps its attribution, copyright headers and licence copies in `licenses/`.

Tests cover the entire 815-row crosswalk, the 543 exact source identities,
revision-drift rejection, all 1,352 original relationships, metadata-only content
boundaries, preserved licensed content, unverified status, asset granularity,
taxonomy compatibility, payload hashes and deterministic artifact bytes. No
scientific proof or formalization build is claimed by these import tests.
