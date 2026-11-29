# Round37 vertical-coordinate candidate handoff

Submitted as [PR #63651](https://github.com/lefttosolve2/open-math-agents/pull/63651), created `2026-11-29T05:05:31Z`, at head `72854ee14f0ab76a92c6cbd99bcb87ca0788f4f9`. The verified creation snapshot is open and unmerged, with official workflow [46227628419](https://github.com/lefttosolve2/open-math-agents/actions/runs/46227628419) queued. No official acceptance is claimed.

- Target: `Erdos101.erdos_101.R3.H2.R2.H2.R3.H2.R1.H1`.
- Candidate: `Candidate.lean`, SHA-256 `80a65698a54dc432d77c1feddb1b159a48d882a0a6abb2ebcabb3be4e58381c2`.
- Computed blob: `f5c328e175d55ea730c33d4a215d5c8640785bcb`.
- Final main: 3,059 significant characters at `4cb995dadfe5e5b942a9770105160fe2f654f31b`, with unchanged baseline and three compared parent blobs.
- Shortest pending: #62280, head `cdf1705a4fd39d7c3d8a6498c5d9e55ff960c574`, 2,083 characters.
- Candidate: 1,837 characters; 246 / 11.8099% improvement against shortest pending.
- Initial 24-hit changed-file audit and final complete 27-hit refresh found only #62280 and #51194 at the exact path; three additional inventory hits were checked and both exact heads remain unchanged.
- Static lint and exact source/target guards pass.
- Local Lean: not attempted; needed affine-space/PiL2 modules are not cached. No builds or downloads.
- Independent source review passes; the remaining gate is full canonical official CI.
- #62280 has no observed official acceptance; `action_required`/no-jobs status is preserved.
- Attributions: @rossallandahl for the reused complete proof, @DPS0340 for the current-main direct line-determination approach.

Root published branch `oma/shorter-vertical-coordinate-20261129` with one canonical file changed (+80/-69), exact source/body readbacks, and maintainer edits disabled. This child agent changed no canonical file, user-modified Erdős142 source, public branch, PR, or lease. `Published.json` and the supplied API records preserve publication. The frozen candidate should not be presented as kernel-accepted until its own official check succeeds.
