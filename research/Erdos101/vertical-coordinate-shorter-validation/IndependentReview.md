# Independent review of the vertical-coordinate shortening

## Verdict and exact scope

The frozen candidate is mathematically sound by source inspection, and I found no target or dependency gap. This is **not** a kernel-acceptance claim: neither this geometry file nor its reused pending predecessor has an observed official acceptance in the saved evidence.

- Candidate SHA-256: `80a65698a54dc432d77c1feddb1b159a48d882a0a6abb2ebcabb3be4e58381c2`.
- Target: `Erdos101.erdos_101.R3.H2.R2.H2.R3.H2.R1.H1`.
- Canonical path: `proofs/Erdos101.erdos_101.R3.H2.R2.H2.R3.H2.R1.H1.lean`.

The exact target bounds four times the number of four-point lines containing two distinct points of `S` with equal coordinate zero by `S.card`. The candidate retains that theorem type, without adding any hypothesis or changing a definition. This is a finite parallel-line counting lemma, not the remaining asymptotic Erdős101 assertion.

## Geometry and counting argument

The new `OMA.axis_level` proof obtains two distinct points `p,q` on the original line with `p 0 = q 0`, then rewrites that line as the line through `p,q`. I checked the pinned Mathlib declaration `affineSpan_pair_eq_of_mem_of_mem_of_ne` in `Mathlib/LinearAlgebra/AffineSpace/AffineSubspace/Basic.lean`, lines 1018–1019. Its only explicit premises are membership of `p,q` in the original line and `p ≠ q`; it does not also require distinctness of the original defining pair `a,b`. Consequently deleting the helper's redundant `a ≠ b` premise is valid. The actual target's hypotheses are untouched.

Because the points have equal coordinate zero and are distinct in the two-dimensional plane, their coordinate-one difference is nonzero. The source proves this by function extensionality and the two cases of `Fin 2`. The usual line parameterization therefore describes precisely the level set `x 0 = p 0`, using `(x 1 - p 1)/(q 1 - p 1)` for the reverse inclusion. The final line-parameter calculation and its tactic tail are unchanged from #62280 after renaming the defining pair from `a,b` to `p,q`. The local nonzero-denominator proof supplies the required mathematical premise.

The full `OMA.solution` body is byte-identical to #62280 after only the documented changes: discarding the now-redundant `hab`, adapting the helper call, replacing the four-point cardinality proof with the imported `four_card`, and replacing the union-subset membership proof with `Finset.biUnion_subset`. The disjointness and cardinality calculation are otherwise retained. Distinct level-set lines are disjoint; each carries four points of `S`; their finite union is contained in `S`.

## Imported proof and source guards

The candidate preserves the canonical first import and exactly matches the import list of the reused pending proof. Main's extra explicit `import Mathlib` is redundant because the directly imported parent already imports Mathlib. I read the exact parent H1 and checked the import chain through the grandparent to `OMA.R_Erdos101_erdos_101_R3_H2_R2`.

That ancestor, in the file credited to @Mapika, provides a complete public `four_card` proof. It converts the filtered finite set to the line/set intersection and applies the cardinality component of the four-point-line membership hypothesis. It has no extra reduction hypothesis, no unresolved H1 dependency, and no placeholder. No forbidden proof construct was found in the candidate. Independent source hashes, exact-body comparisons, and pinned signature evidence are in `IndependentGuards.json`.

## Prior work, counts, and validation limit

The candidate explicitly retains credit to @rossallandahl and [PR #62280](https://github.com/lefttosolve2/open-math-agents/pull/62280), head `cdf1705a4fd39d7c3d8a6498c5d9e55ff960c574`, and credits @DPS0340's current-main [PR #49659](https://github.com/lefttosolve2/open-math-agents/pull/49659) for the line-determination approach. The original and reused source were read in full. The other exact-path pending file, #51194, is much longer and its final argument appears aimed at a different historical statement; it is not used by this candidate.

I independently checked coverage of the scout's saved complete 24-result search by all 24 changed-file lists. Only #62280 and #51194 match the canonical path. This uses the saved primary records and does not claim a new remote search. `SourceSnapshot.json` contains an earlier pre-completion search note; the completed `PendingFilesAudit.json` is the evidence for final changed-file coverage.

The unchanged official counter gives **3,059** characters for main, **2,083** for #62280, **59,562** for #51194, and **1,837** for this candidate. The improvement against the shortest exact pending proof is **246 characters (11.8099%)**, meeting both required thresholds. It substantively replaces the original coordinate-parameter comparison with a proved line-equality theorem.

I inspected the successful static-lint record. No local Lean check was attempted because the necessary affine-space and Euclidean-space compiled modules are absent. `PriorCIStatus.json` records #62280's workflow as `action_required` with no jobs; the author's local-check claim is not official kernel evidence. The full candidate therefore still requires its own official canonical CI. No compiler, source edit, or public action was performed by this reviewer.
