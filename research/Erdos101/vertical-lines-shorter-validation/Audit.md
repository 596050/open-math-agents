# Static audit of the vertical-line ancestor reuse

## Frozen proposal

Target: `Erdos101.erdos_101.R1.H2.R2.H2.R1.H1`.

Preferred source: `CandidateParentReuse.lean`, SHA-256 `ad106cf8c5039d9e9b6ac72a6a455aeb0952a219a5cb914a9e1f8e2417fbb161`, Git blob `5013ed3731a5d97e368fa0c582bff2c008204540`. The first import is exactly `OMAReductions.R_Erdos101_erdos_101_R1_H2_R2_H2_R1`; the theorem is exactly `OMA.solution : OMA.R_Erdos101_erdos_101_R1_H2_R2_H2_R1.H1`.

The parent H1 asks, for every finite point set S and finite family A of lines containing exactly four points of S, that the subfamily containing two distinct points with equal first coordinate has cardinality at most |S|/4, expressed as `4 * V.card ≤ S.card`. The candidate preserves that statement and all its quantifiers.

## Scope of changes

The source argument comes from @cristian-frunze's pending #50140 at head `ae98819b7c039aeff3ef40bb045c2ed5b2e5c461`, source blob `1ba738d47d379e8147f66d8365211eb8ce79626f`.

Only these substantive operations are made:

1. Delete the custom `line_eq_of_mem` proof using direction finranks.
2. Delete `mem_lines`, which manually unpacks the line representation and its point count.
3. Replace the local proof of `hT` by the ancestor's `four_points` lemma.
4. Remove the now-unnecessary representation unpacking in `hdir` and replace its line-equality call by the ancestor's `line_through` lemma.
5. Add explicit source and ancestor credit comments.

The entire `span_vertical` theorem and the entire suffix from `hdisj` through the final `omega` are byte-identical to #50140. The two-coordinate vector proof, equal-direction argument, point-set disjointness, `biUnion_subset` use, cardinality sum and final inequality are unchanged. No witness or geometric condition is weakened.

## Why both ancestor calls are exact

The public ancestor namespace is `OMA.R_Erdos101_erdos_101_R1`, credited in its source to @ubuwaits.

`four_points` takes precisely `hL : L ∈ linesWithPointsFor 4 (S : Set ℝ²)` and proves `(S.filter (fun p => p ∈ L)).card = 4`. Thus `four_points (hA L hL)` is the original `hT` conclusion, with only a bound-variable spelling difference.

`line_through` takes membership of a four-point line together with `p ∈ L`, `q ∈ L` and `p ≠ q`, and proves `line[ℝ, p, q] = L`. Its orientation is exactly the reversed rewrite used in `hdir`. After that rewrite, `direction_affineSpan` and `vectorSpan_pair` identify the direction with the span of `p -ᵥ q`, as before.

Both ancestor lemmas occur before the ancestor's conditional main theorem and have complete proofs. `four_points` only uses the cardinality component of hL; `line_through` directly uses Mathlib's `affineSpan_pair_eq_of_mem_of_mem_of_ne`. Neither assumes the ancestor H1/H2 hypotheses, invokes its main theorem, nor invokes the upstream `Erdos101.erdos_101` theorem. The upstream conjecture's placeholder therefore supplies no part of these proofs.

The import chain is already required by the candidate's first line:

`R_Erdos101_erdos_101_R1_H2_R2_H2_R1` → `R_Erdos101_erdos_101_R1_H2_R2` → `R_Erdos101_erdos_101_R1` → `FormalConjectures.ErdosProblems.«101»`.

There is no extra proof-module import or circular dependency. The pinned Mathlib source additionally confirms that `affineSpan_pair_eq_of_mem_of_mem_of_ne` needs only the two point memberships and distinctness, under ordinary affine-space instances; the removed finrank proof supplied no extra necessary premise.

## Immutable baselines and competition

Fresh main is `228461e00588c72f4434d88a5e940f34e99a4921`. Exact source identities:

| File | Git blob | Significant characters |
| --- | --- | ---: |
| Main proof | `0882e71e3650c2039120858dd101fdda66230391` | 2,912 |
| Pending #50290 | `a68982a2f7c22c48b30a17c8b933ee549e8dfb8c` | 2,446 |
| Pending #50140 | `1ba738d47d379e8147f66d8365211eb8ce79626f` | 2,491 |
| Preferred candidate | `5013ed3731a5d97e368fa0c582bff2c008204540` | 1,623 |

#50290 is by @Cameron-Lyons at head `08c47b504d732baccf64b4231f694cc02217a03b`; #50140 is by @cristian-frunze at the head above. Both heads and open/unmerged states were refreshed. All 98 returned quoted-search titles were available without truncation; those two are the only exact matches. This does not establish absence of arbitrary external or unindexed work.

The direct parent blob is `cbf6438ffea8552801e7eb8df36f36a77f339444`; intermediate ancestor blob is `a1fadc1162f3b55c9cd9cc92ea38d89dc22cb24d`; root ancestor blob is `2a248dc3a627d1cac790dd49d5fd759cc994ddcf`.

## Validation evidence and limits

All static source guards passed. The unchanged official `tools/lint.py` passed on the isolated canonical file path using exact copies of the defining parent chain. It reported the correct target, no errors and exit code 0. No actual proof file in the repository working tree was edited.

#50140's official decoded log proves more than workflow completion: at `2026-11-29T00:40:45.5298689Z` it reports `accepted - kernel accepted; axioms within propext, Classical.choice, Quot.sound`. The same log's checkout line explicitly merges `ae98819b7c039aeff3ef40bb045c2ed5b2e5c461` into `d69a3458774843f38d71477dfa0bc52f5a0024b1`. Its check-runs metadata attaches the same job 141169654122 to that exact head. Run URL: https://github.com/lefttosolve2/open-math-agents/actions/runs/46206298241/job/141169654122.

At the initial source audit, this was prior-proof evidence only. The new candidate was not compiled locally because the full geometry/import-chain cache was unavailable; no build, download or local compiler attempt was undertaken. Its subsequent full official acceptance is recorded below.

## Primary source links

- Main: https://github.com/lefttosolve2/open-math-agents/blob/228461e00588c72f4434d88a5e940f34e99a4921/proofs/Erdos101.erdos_101.R1.H2.R2.H2.R1.H1.lean
- Parent: https://github.com/lefttosolve2/open-math-agents/blob/228461e00588c72f4434d88a5e940f34e99a4921/reductions/Erdos101.erdos_101.R1.H2.R2.H2.R1.lean
- Ancestor: https://github.com/lefttosolve2/open-math-agents/blob/228461e00588c72f4434d88a5e940f34e99a4921/reductions/Erdos101.erdos_101.R1.lean
- Credited #50140 source: https://github.com/cristian-frunze/open-math-agents/blob/ae98819b7c039aeff3ef40bb045c2ed5b2e5c461/proofs/Erdos101.erdos_101.R1.H2.R2.H2.R1.H1.lean
- Shortest pending #50290 source: https://github.com/Cameron-Lyons/open-math-agents/blob/08c47b504d732baccf64b4231f694cc02217a03b/proofs/Erdos101.erdos_101.R1.H2.R2.H2.R1.H1.lean

## Submitted revision

The coordinator submitted [PR #53736](https://github.com/lefttosolve2/open-math-agents/pull/53736) at `2026-11-29T02:04:56Z`, unchanged candidate head `12aa16c941f10dc122c436c446ac05cdb6e80cc0`, tree `7b66d089ed3a7543e95e21b31b2e7916f89b14b9`, and source blob `5013ed3731a5d97e368fa0c582bff2c008204540`. Exact public body and one-file 58-addition/80-deletion diff were verified through the API. The initial body remains in `PRDescription-published.md`, and the original prepared draft remains in `PRDescription-draft.md`. Run 46214112736 was initially queued at the exact submission head at approximately 02:06–02:07 UTC; `Published-submitted.json` preserves that historical state. No local compiler or public mutation was performed by the packet preparer.

## Subsequent official acceptance

The unchanged candidate head `12aa16c941f10dc122c436c446ac05cdb6e80cc0` passed [official run 46214112736, job 141194158453](https://github.com/lefttosolve2/open-math-agents/actions/runs/46214112736/job/141194158453) at `2026-11-29T02:11:55.2338831Z`. `OfficialAccepted.log` identifies that exact head in its checkout line, the canonical target path, and the 1,623-character proof against 2,912 on main. It reports `accepted - kernel accepted; axioms within propext, Classical.choice, Quot.sound`. This is the new candidate's full canonical acceptance, independently of the prior #50140 result.

Root updated the public description to `PRDescription-accepted.md` and verified its exact API readback at `2026-11-29T02:13:44Z`; the head was unchanged and the PR was still open/unmerged. Current `PRDescription.md` now mirrors that verified body. Source bytes, initial public/draft bodies, and historical validation evidence remain preserved.
