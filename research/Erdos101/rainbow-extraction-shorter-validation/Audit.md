# Rainbow-extraction source and validation audit

## Candidate and scope

The submitted one-file replacement targets `proofs/Erdos101.erdos_101.R3.H2.R1.H1.lean`. Its theorem remains exactly:

```lean
theorem OMA.solution : OMA.R_Erdos101_erdos_101_R3_H2_R1.H1 := by
```

The first canonical import remains `OMAReductions.R_Erdos101_erdos_101_R3_H2_R1`, followed by the existing `Mathlib` import. The candidate does not import another proof of its target, alter the target, add hypotheses, or use an unproved ancestor result.

The target is the four-color rainbow-extraction step: sufficiently many four-point lines through each point give four disjoint color classes, many lines containing one point from each class, and a lower degree bound for the retained first color class. This packet shortens an existing proof of that step; it does not change the mathematical result.

Frozen candidate SHA-256: `6c94ec8ce3593c7beacc92eac59b9213a1707e75266cc137d9b433d652569a55`.
Git blob: `0d72fc5a041f52abd6d57a41e03a44b76cacd4b5`.

## Immutable source and prior work

The first fresh source audit used upstream revision `7f584561b4f02579afac9049aa58f6180cf9b332`. The later root audit used `98a2a33d40344e8a28b215b6b5d17f42611ffd62`; the proof and parent blobs were unchanged:

| Source | Git blob | Significant characters |
| --- | --- | ---: |
| Main proof, preserved in `Baseline.lean` | `004d55fec9fd974e5b68f87c168e981e3e8d2c23` | 9,799 |
| Direct parent, `ParentR1.lean` | `714f6d127d24745d2ac69c95486622a75d33d682` | — |
| Pending #43025, @Salofe | `b24e9fb26e4568ef7f722bda63a74098477f6f9d` | 7,765 |
| Pending #44466, @mijuny | `09ea8a115eb534908c8a5f11a7cc273ad2e443be` | 10,106 |
| Pending #44471, @SlipstreamAI | `4dc04dfbfc8edf1ce9135a7fa5c3539b157f4b1e` | 10,136 |
| Candidate | `0d72fc5a041f52abd6d57a41e03a44b76cacd4b5` | 7,333 |

Exact URLs and heads are in `PriorMetadata.json`. The main proof retains @DPS0340's credit in its snapshot. The candidate explicitly credits its reused source, [@Salofe's #43025 at head 9cdecfa0ce65e124abef6ecb57a2051350b4c393](https://github.com/Salofe/open-math-agents/blob/9cdecfa0ce65e124abef6ecb57a2051350b4c393/proofs/Erdos101.erdos_101.R3.H2.R1.H1.lean).

The initial coherent quoted-title search covered 203 unique open PR hits and identified three exact titles. Root subsequently inspected the changed-file lists of all 208 hits in its fresh complete query. Only #43025, #44466, and #44471 touched the exact proof path; their heads remained unchanged. See `PendingAudit.json` for the earlier title inventory and `RootFreshPendingAudit.json` for the stronger later file-path audit. The final refresh in `RootFinalPendingRefresh.json` covers 210 complete unique hits, with no incomplete-result flag. Root rechecked all 13 new or updated changed-file lists and found no additional exact target; the same three exact pending heads remained. These are recorded snapshots, not a claim about future submissions.

Root then prepared canonical commit `91a786b2d9c405456ae108891372c846547b531d` from final upstream base `c87f72b21ea0a2cecf679826eb7b822b1bcda7e0`, tree `b20d5ec916b702809b7d735a58ec3cc1782b5da5`. The candidate source is unchanged. The unchanged commit was subsequently submitted as [PR #54950](https://github.com/lefttosolve2/open-math-agents/pull/54950) at `2026-11-29T02:32:07Z`. Root API-verified the exact head, source, and published body, with one changed canonical file (+223/-278) and maintainer edits disabled. The recorded PR is open and unmerged; workflow [46216253573](https://github.com/lefttosolve2/open-math-agents/actions/runs/46216253573) is queued. `PublicationVerification.json`, `PublishedPRMetadata.json`, and `Published.json` preserve the publication evidence. This submission has no recorded official acceptance yet.

The repository's significant-character script gives 432 characters saved (5.5634256%) against the shortest pending proof and 2,466 (25.1658332%) against main. Both comparisons meet the required 5% and 20-character rule.

## Proof changes and dependency review

The candidate starts from #43025's complete proof. It makes two substantive simplifications.

First, it removes `e101rb_card4` and uses the direct parent's public `four_points`. That parent lemma takes exactly membership in `linesWithPointsFor 4 (S : Set ℝ²)` and proves `(S.filter (fun p => p ∈ L)).card = 4`. Its complete proof identifies the filtered finite set with the line/point-set intersection and applies the cardinality component of the membership hypothesis. It has no extra hypotheses and appears before the parent's conditional combination theorem. This eliminates a duplicate proof already available through the unchanged canonical import.

Second, it replaces the manual two-way subtype/filter membership construction in `e101rb_class_card` by a membership split and simplification after mapping out of the subtype. The final proof retains the existing `Finset.card_map` reduction and explicitly rewrites map/filter membership before the split. The correspondence is a bijection between points of V having a chosen color and lying on L, and members of the subtype V lying on L with that color.

All five remaining helper declarations are unchanged from #43025. The entire final `OMA.solution` is byte-identical after reversing exactly three replacements of `e101rb_card4 V L (...)` by `four_points (...)`. Import, target, solution, helper, and harness guards are recorded independently in `SourceGuard.json` and `IndependentGuards.json`. The separate `IndependentReview.md` records the read-only review; the reviewer did not run Lean or edit the source.

## Local validation and limits

Static lint passed against an isolated canonical path populated with the frozen candidate and exact parent chain. `LintStatus.json` preserves the command and exit status; `Lint.json` gives the exact import/target with no errors.

The generic harness changes only the plane to an arbitrary type, the affine line to a set, matching cast annotations, the narrow imports, and the external axiom diagnostic. Both helper definitions agree modulo these type substitutions; the changed proof body is byte-identical. `GenericCheckGuard.json` records this correspondence.

| Attempt | Outcome | Elapsed seconds | Interpretation |
| --- | --- | ---: | --- |
| 1 | Exit 1 | 7.391061 | Nested finite-set membership goals remained; two simp arguments were unused. |
| 2 | Exit 1 | 6.888465 | Removing the unused arguments and adding `Finset.mem_filter` did not resolve the same nested goals. |
| 3 | Exit 0 | 8.972222 | Restoring the original explicit map/filter membership rewrite prefix closed the exact changed helper. |

Attempt 3 used Lean 4.33.1, Mathlib pin `0df444a360eaa60ab8c11dca51a86af692955474`, `-j1 -M2048 -DwarningAsError=true`, cached imports only, and a 240-second hard timeout. Its raw return code and runtime were persisted before parsing the axiom output. The only audited axioms are `propext`, `Classical.choice`, and `Quot.sound`; no warning or Lean error remains. The failed snapshots, logs and results remain in the packet, including their unresolved-proof output. No linter or proof check was disabled.

The accepted generic helper does not constitute local acceptance of the full geometry proof. The full canonical file remains uncompiled locally because the geometry dependency closure is unavailable. The full source and its parent-call elaboration must pass official CI before being described as accepted.

There is actual prior official acceptance for the reused #43025 head: workflow 46194771769, job 141133373846, with the checkout log naming that exact head and the verdict at `2026-11-28T22:08:31.7190572Z`: `accepted - kernel accepted; axioms within propext, Classical.choice, Quot.sound`. `PriorAcceptedCI.log` and `PriorAcceptance.json` preserve this evidence. It is evidence for the prior proof only.

## Handoff

The frozen source, diff, significant counts, source guards, static lint, independent review, exact-body generic check, failure history, and source provenance are selected by `PacketFiles.txt`. No full build, dependency download, canonical-path mutation, or public submission was performed by this child agent. Root performed the verified PR publication and owns the remaining official-CI follow-up. Publication does not change the local validation limits or the distinction between prior #43025 acceptance and this new queued submission.
