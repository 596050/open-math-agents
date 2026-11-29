# Vertical-coordinate line bound: shorter-proof candidate

Status: submitted as [PR #63651](https://github.com/lefttosolve2/open-math-agents/pull/63651) at `2026-11-29T05:05:31Z`. The recorded creation snapshot is open and unmerged, with official workflow [46227628419](https://github.com/lefttosolve2/open-math-agents/actions/runs/46227628419) queued. No acceptance is claimed. Independent source review and static lint pass. No local Lean compilation has been attempted because the required affine-space and Euclidean-space modules are absent from the existing cache.

Target: `Erdos101.erdos_101.R3.H2.R2.H2.R3.H2.R1.H1`.

The theorem bounds the number of four-point lines that contain two distinct points with the same first coordinate. Such lines are vertical, so distinct lines are disjoint and four times their number is at most the size of the point set.

`Candidate.lean` starts from [@rossallandahl's pending #62280](https://github.com/lefttosolve2/open-math-agents/pull/62280), at immutable head `cdf1705a4fd39d7c3d8a6498c5d9e55ff960c574`. Its main simplification parameterizes a line through the two already supplied equal-coordinate witnesses. This removes the separate calculation proving that an unrelated original parameterization has constant first coordinate. The source also reuses the ancestor's complete `four_card` theorem and `Finset.biUnion_subset`.

| Source | Significant characters |
| --- | ---: |
| Current main at 4cb995dadfe5e5b942a9770105160fe2f654f31b | 3,059 |
| Shortest pending #62280 | 2,083 |
| Other exact pending #51194 | 59,562 |
| Candidate | 1,837 |

Savings against the shortest pending proof are 246 characters / 11.8099%. The canonical first import and exact theorem target are preserved. @rossallandahl's credit remains, and the direct line-determination approach is also attributed to @DPS0340's current main proof (#49659).

The prior #62280 workflow is `action_required` with no jobs; its author claims a local check, but no official kernel acceptance was observed. Neither that claim nor static lint is treated as acceptance of this candidate. `PriorCIStatus.json` records the distinction.

`SourceGuard.json`, `IndependentReview.md`, `IndependentGuards.json`, `MathlibSignatures.txt`, `Candidate.diff`, and the exact parent snapshots document the changes. The final root refresh in `RootFinalRefresh.json` covers 27 complete search hits: the original 24 changed-file lists remained unchanged, and the three additional inventory hits were checked with no extra exact target. The same two pending heads and four compared source blobs remain unchanged at current main `4cb995dadfe5e5b942a9770105160fe2f654f31b`. `CacheProbe.json` records missing cached modules; no build, download, or compiler retry was performed. `Audit.md` provides the reasoning and limits. `PRDescription.md` matches the verified submitted body preserved in `PRDescription-published.md`. `Published.json`, `PublishedPRMetadata.json`, `PublicationVerification.json`, and `BranchSnapshot.json` record the exact source/body readbacks, head `72854ee14f0ab76a92c6cbd99bcb87ca0788f4f9`, one-file +80/-69 diff, disabled maintainer edits, and queued workflow.

Candidate SHA-256: `80a65698a54dc432d77c1feddb1b159a48d882a0a6abb2ebcabb3be4e58381c2`.
