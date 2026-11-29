# Independent review of the vertical-line shortening

## Result and frozen source

The source review is clean. The candidate makes a substantive reuse of already imported, fully proved geometry helpers. I found no mathematical scope, target, dependency, attribution, or source-level elaboration issue.

Reviewed candidate: `CandidateParentReuse.lean`.

- SHA-256: `ad106cf8c5039d9e9b6ac72a6a455aeb0952a219a5cb914a9e1f8e2417fbb161`.
- Git blob: `5013ed3731a5d97e368fa0c582bff2c008204540`.
- Exact target: `OMA.R_Erdos101_erdos_101_R1_H2_R2_H2_R1.H1`.
- Canonical path: `proofs/Erdos101.erdos_101.R1.H2.R2.H2.R1.H1.lean`.

No compiler, dependency build, download, or public action was performed for this audit. The new candidate still requires its own official canonical check; this review is not a kernel-acceptance claim.

## Source comparison

I read the complete candidate, the credited source from [PR #50140](https://github.com/lefttosolve2/open-math-agents/pull/50140) at head `ae98819b7c039aeff3ef40bb045c2ed5b2e5c461`, the shortest other pending source [#50290](https://github.com/lefttosolve2/open-math-agents/pull/50290) at head `08c47b504d732baccf64b4231f694cc02217a03b`, the direct parent, and the relevant imported ancestor declarations.

Independent byte guards confirm that the candidate preserves #50140's sole import and exact `OMA.solution` type. The entire `span_vertical` declaration and the suffix beginning `have hdisj` are byte-identical. Thus the direction comparison, pairwise disjointness, union inclusion, four-points-per-line sum, and final arithmetic count are unchanged. The substantive edits remove `line_eq_of_mem` and `mem_lines`, replace the local cardinality conversion with `four_points`, and use `line_through` directly in `hdir`.

Original credit to @cristian-frunze is retained, the reused PR and immutable head are stated, and the imported ancestor's @ubuwaits credit is explicit. No forbidden placeholder, extra axiom, unsafe construct, `native_decide`, or elaborator execution occurs in the candidate. Machine-readable independent guards are in `IndependentGuards.json`.

## Reused declarations and dependency scope

The unchanged import chain is:

1. `OMAReductions.R_Erdos101_erdos_101_R1_H2_R2_H2_R1`;
2. `OMAReductions.R_Erdos101_erdos_101_R1_H2_R2`;
3. `OMAReductions.R_Erdos101_erdos_101_R1`.

The third module already provides these public lemmas, with no `H1` or `H2` assumption:

```lean
lemma four_points {S : Finset ℝ²} {L : AffineSubspace ℝ ℝ²}
    (hL : L ∈ linesWithPointsFor 4 (S : Set ℝ²)) :
    (S.filter (fun p => p ∈ L)).card = 4

lemma line_through {S : Finset ℝ²} {L : AffineSubspace ℝ ℝ²}
    (hL : L ∈ linesWithPointsFor 4 (S : Set ℝ²)) {p q : ℝ²}
    (hp : p ∈ L) (hq : q ∈ L) (hne : p ≠ q) : line[ℝ, p, q] = L
```

`four_points` is proved by identifying the filtered finset's underlying set with `L ∩ S` and applying the cardinality component of `hL`. It has exactly the required type for `hT`.

`line_through` unpacks the definition of a line in `linesWithPointsFor` and invokes the fully proved Mathlib theorem `affineSpan_pair_eq_of_mem_of_mem_of_ne`. Its orientation is exactly `line[p,q] = L`. Rewriting backwards, followed by `direction_affineSpan` and `vectorSpan_pair`, gives `L.direction = ℝ ∙ (p -ᵥ q)`, precisely the candidate's `hdir` goal. The supplied memberships and inequality are already in that local context.

I inspected the complete proofs of both public ancestor lemmas and the pinned Mathlib affine-span theorem. Although the imported FormalConjectures file contains the unresolved original `Erdos101.erdos_101` theorem, neither reused declaration refers to it or to a reduction's unresolved hypothesis. There is no target-`sorry` dependency in the inspected proof route. Exact axiom checking of the new full theorem remains the official check's responsibility.

## Significant length and validation evidence

The unchanged repository `tools/prooflen.py` independently reports:

| Source | Significant characters |
| --- | ---: |
| Merged baseline | 2,912 |
| Credited #50140 | 2,491 |
| Shortest pending #50290 | 2,446 |
| Candidate | 1,623 |

The candidate saves **823 characters (33.65%)** against the shortest pending proof and passes both the 5% and 20-character requirements. The script returned `shorter 1623 2446` against #50290 and `shorter 1623 2912` against main.

I also inspected the saved actual official log for the reused #50140 head: run `46206298241`, job `141169654122`, accepted at `2026-11-29T00:40:45.5298689Z`, with only `propext`, `Classical.choice`, and `Quot.sound`. The checkout log explicitly associates that run with head `ae98819b7c039aeff3ef40bb045c2ed5b2e5c461`. That establishes the status of the prior proof, not acceptance of this new candidate. The candidate's static lint record reports exit 0. No local Lean check was performed because the required geometry cache is absent.
