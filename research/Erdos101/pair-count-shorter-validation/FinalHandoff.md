# Pair-counting shortening: official acceptance

**[PR #52611](https://github.com/lefttosolve2/open-math-agents/pull/52611) passed its full official proof check.** [Run 46211648163](https://github.com/lefttosolve2/open-math-agents/actions/runs/46211648163), job **141186486977**, accepted the unchanged submitted head `6bff965a41b49a7d51acee5ce4a0912e00986c16` at **2026-11-29 01:41:59.0218417 UTC**. The kernel acceptance permits only **propext, Classical.choice and Quot.sound**.

The exact target is `Erdos101.erdos_101.R3.H1.R1.H2`, at `proofs/Erdos101.erdos_101.R3.H1.R1.H2.lean`. The branch is `oma/shorter-pair-count-20261129`; tree `5911591b97352bc1d55459b832157ea8c694a85f`; source blob `c09509c39ad3e6832285bfa70f29ed897cf6ef61`. The PR was created at **01:32:19 UTC**, and the coordinator verified its exact body, head, source blob and single-file change of **29 additions and 79 deletions** by API.

## Accepted contribution

The proof has **1,053 significant characters**, compared with **2,531** on main and **1,135** in the shortest exact pending proof. It saves **82 characters (7.22%)** beyond the pending proof by replacing its manual inclusion argument with `biUnion_subset.mpr (fun _ _ => offDiag_mono (filter_subset _ _))`.

The ordered-pair proof is credited to @ChristFollower873461's #43786; the original merged-source @SulkBash/@ubuwaits credits and @PetrouilFan parent credit remain explicit. All other code from #43786, the target and the sole parent import are unchanged.

The earlier local check covered only the exact changed generic inclusion. This official result validates the **complete canonical proof with its original imports**, independently of both that local check and #43786's prior acceptance. `OfficialAccepted.log` and `OfficialAccepted.json` preserve the full-check evidence. No candidate source change or new local Lean invocation was needed.

## Body update and preserved history

**The accepted description is published.** The coordinator confirmed an exact API match at **2026-11-29 01:48:43 UTC**, with the same source head and the PR open and unmerged. `PRDescription.md` now mirrors the verified `PRDescription-accepted.md`; the original body remains preserved in `PRDescription-submitted.md`. Only the final validation bullet changed.

`Published.json` is current; `Published-submitted.json` retains the queued snapshot. `README.md`, `Audit.md`, `PacketFiles.txt` and `PacketManifest.json` are refreshed. The PR was open and unmerged at the recorded API snapshot.

Source SHA-256: `663dcc064ea6bedce294d7a41e89fa28c388e6f1043e8bb8f309887cb908f73f`.
