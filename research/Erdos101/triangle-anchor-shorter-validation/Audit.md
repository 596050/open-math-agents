# Triangle double-anchor shortening: source and static audit

## Result and validation boundary

The candidate preserves the exact target `OMA.R_Erdos101_erdos_101_R2_H2_R1.H1` and both original imports. Its significant length is **3,109**, versus **3,331** in the immutable merged baseline: **222 characters saved (6.664665%)**. The unchanged repository `tools/prooflen.py` reports `shorter 3109 3331`.

The unchanged repository static linter passed at the canonical proof filename, with exit code 0, `ok: true`, and no errors. **No local Lean compilation, kernel check, axiom audit, dependency build, or download was performed.** The later official CI run accepted the full canonical proof and its allowed-axiom audit. Static validation and the missing-cache limitation remain separate historical records; no local Lean success is inferred.

## Official acceptance and public status

[PR #51113](https://github.com/lefttosolve2/open-math-agents/pull/51113) retains head `91efc743e401ecacb8c4848fb6723e3f634e529d`. [Run 46208608629](https://github.com/lefttosolve2/open-math-agents/actions/runs/46208608629), job `141176964046`, reported **accepted** at **2026-11-29T01:09:21.9121775Z**: kernel acceptance with axioms within `propext`, `Classical.choice`, and `Quot.sound`. It confirmed 3109 versus 3331 significant characters.

Root updated the public description at **2026-11-29T01:16:42Z** and verified the exact API readback; the unchanged head remained **open and not merged**. `Published.json`, `OfficialAcceptance.json`, and `OfficialAcceptedCI.log` preserve that state and evidence. `PRDescription.md` and `PRDescription-accepted.md` contain the confirmed public body. The original submission description remains in `PRDescription-submitted.md`, and all local validation records remain unchanged.

## Immutable source provenance

- Repository: `lefttosolve2/open-math-agents`.
- Exact target: `Erdos101.erdos_101.R2.H2.R1.H1`.
- Original merged proof: [PR #46198](https://github.com/lefttosolve2/open-math-agents/pull/46198), by @johnlong-dev.
- Inspected main revision: `7cceb0b69bd9224cfb26f8c0c751d59dcb25ba60`.
- [Baseline source](https://github.com/lefttosolve2/open-math-agents/blob/7cceb0b69bd9224cfb26f8c0c751d59dcb25ba60/proofs/Erdos101.erdos_101.R2.H2.R1.H1.lean), Git blob `897e56ac39e9b45a00e5d4dac6666fc7d30b09d4`.
- [Direct parent](https://github.com/lefttosolve2/open-math-agents/blob/7cceb0b69bd9224cfb26f8c0c751d59dcb25ba60/reductions/Erdos101.erdos_101.R2.H2.R1.lean), Git blob `1f85174584e2516fd956777d7764cec2f6a35238`.
- Root separately confirmed both blobs are unchanged at proposed submission base `460b6c7f87fa16078a6b43db10c5643c6e823a5d` (tree `4fb6ee87501d89fb4d82acfbf2a831c40e28cce5`).

The downloaded-in-memory source snapshots were materialized byte-for-byte, and their Git blob hashes recomputed and matched before any candidate was written. Existing comments crediting @ubuwaits's PR #23304 and @JarethWayneHill's adaptation (desk note #126988) remain intact. The candidate adds a precise comment crediting @johnlong-dev's merged #46198 and describing this shortening.

## Three substantive replacements

1. In `many_shadows`, apply `Finset.card_le_card_of_surjOn toTriangle` directly, retaining the existing `graph_triple` witness construction. This replaces the intermediate mapped-finset inclusion and separate cardinality proof.
2. In `anchor`, apply `Finset.card_le_card_of_surjOn (replace v)` directly to the existing projection witnesses, instead of reconstructing an image inclusion and then invoking `card_image_le`.
3. For the final arithmetic in `many_shadows`, use nonnegativity of the shadow cardinality. If `A` is the target triangle-removal expression, the preceding facts say `27*A <= C <= S` and `0 <= S`; these imply `A <= S`. The previous proof's separate nonnegativity argument for `A` is unnecessary.

The two cardinality replacements alone save 152 significant characters. The justified arithmetic replacement saves another 71. A one-character binder precaution changes only `many_shadows`'s parameter name from `hδ` to `_hδ`, retaining its hypothesis and every caller; the net saving is therefore 222. `ThreeReplacements.diff` contains these three mathematical replacements and the binder precaution. `Full.diff` additionally contains the comment-only attribution addition. `ReplacementPlan.json` records the three mathematical old/new replacements; `BinderPrecaution.json` and `BinderPrecaution.diff` record the sole binder change. Reconstruction checks verify the complete candidate.

No `NoAccidental` assumption is introduced. In particular, Mathlib's `card_triangles` theorem requires that additional assumption and is not used. The complete `OMA.solution` proof body is byte-for-byte unchanged. Definitions, theorem types, hypotheses and callers remain unchanged. Only the name of the `many_shadows` positivity binder changes from `hδ` to `_hδ`; the hypothesis is retained.

## Mathlib evidence

Pinned Mathlib revision: `0df444a360eaa60ab8c11dca51a86af692955474`; pinned Lean: `leanprover/lean4:v4.33.1`.

The imported helper is in [Mathlib/Data/Finset/Card.lean](https://github.com/leanprover-community/mathlib4/blob/0df444a360eaa60ab8c11dca51a86af692955474/Mathlib/Data/Finset/Card.lean):

```lean
lemma card_le_card_of_surjOn (f : α → β) (hf : Set.SurjOn f s t) : #t ≤ #s := by
  classical unfold Set.SurjOn at hf; exact (card_le_card (mod_cast hf)).trans card_image_le
```

The exact local excerpt, declaration line, path, and whole-source SHA-256 are recorded in `MathlibSignature.txt`. The existing `import Mathlib` makes the helper available. Read-only inspection of Lean's `mod_cast` elaborator also confirmed that it elaborates the supplied term against the normalized expected type; the subsequent successful official compilation resolved the remaining elaboration check.

## Warning precaution and cached-import limitation

Pinned Lean checks declaration parameters for unused references even in tactic proofs. After replacing the old positivity argument, `many_shadows` no longer explicitly references `hδ`. No compiler warning was observed, but root authorized the single-name `_hδ` precaution after reviewing the linter source. This changes no mathematical assumption or caller.

The configured LEAN_PATH lacks compiled modules for `Mathlib.Combinatorics.SimpleGraph.Triangle.Tripartite`, `Mathlib.Combinatorics.SimpleGraph.Triangle.Removal`, and `Mathlib.Combinatorics.Pigeonhole`. Exact Euclidean-plane support is also absent. A complete cached-only exact-body harness is not runnable; no dependency build/download or substitute assumption was used. `HarnessReadiness.json` and `HarnessReadiness.md` record the source-based assessment.

## Pending submissions

The open-PR title query was checked around 2026-11-29 00:39 UTC. Because GitHub's lexical search also returned non-exact IDs, all three pages were retrieved and all 234 distinct result titles were filtered for the literal exact target. No open exact-target or descendant title matched. `PriorAudit.json` records the query, pagination, unique count, complete returned title list, immutable source metadata, and merged-PR provenance. Search freshness must be reassessed before any later submission.

## Static validation and preservation

`LintInvocation.json` contains the exact command, working directory, time, duration, exit status, stdout and stderr. The linter was invoked without changes at its existing repository path. Its bytes were verified equal to `git show HEAD:tools/lint.py`; its SHA-256 is `c4cd5863af9ce1fb9f013e97fb3b21f751a33173fd1828dca526acc84700cd53`.

The isolated staging directory contains the candidate at its canonical filename and the immutable direct parent. It links the unmodified full `data/catalog.json`; unrelated optional extra catalogs are omitted. The linter resolves the exact parent H1 and required import and rejects forbidden constructs. This setup intentionally performs no ancestor compilation.

Only files within `.oma/round30-graph` were created or modified. The repository's existing tracked modifications in the two Erdős142 proof paths remained unchanged in the status listing; no canonical proof, reduction, tool, or user work was edited. No public resource or lease was changed.

## Hashes

- Baseline.lean: `6deff6909278f090b0c3240412d2ce6a755422a6f54b19adcd6cb2424d87bf37`
- Candidate.lean (final, with binder precaution and attribution): `c29385bf7803c24b9b4fc9d6db9de0ab428930a74c719fe776207bb5d2be75a6`
- Candidate before attribution, with binder precaution: `6bc21415fdf82ca95ba6880e802e6d315c2cb1ff4c5a3610e9ced0e34431103b`
- CandidateBeforeBinderPrecaution.lean (superseded): `db54cf7f23407c7c2a21e5a49228f407c0095e45b608b195cc7cef3e7f0ef56b`
- ParentR1.lean: `87275d6a33f388470a242ccda11775749d9f69753d57a9b1e0dfbd595df2aa81`
