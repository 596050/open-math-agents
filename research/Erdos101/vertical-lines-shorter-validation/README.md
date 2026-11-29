# Vertical-line proof: ancestor reuse

## Status and preferred source

`CandidateParentReuse.lean` is the preferred, frozen candidate for `Erdos101.erdos_101.R1.H2.R2.H2.R1.H1`. Independent source review and static lint passed. [PR #53736](https://github.com/lefttosolve2/open-math-agents/pull/53736) was submitted at `2026-11-29T02:04:56Z`, head `12aa16c941f10dc122c436c446ac05cdb6e80cc0`. It still requires its own official checker verdict. This packet does not claim that the new candidate has passed Lean.

The change reuses two already imported ancestor lemmas, `four_points` and `line_through`, instead of repeating their development. The direction, disjointness, and counting argument is credited to @cristian-frunze's exact pending PR #50140; the ancestor lemmas are credited to @ubuwaits. No hypothesis or conclusion changes.

| Source | Significant characters |
| --- | ---: |
| Current main | 2,912 |
| Exact pending #50290, @Cameron-Lyons | 2,446 |
| Exact pending #50140, @cristian-frunze | 2,491 |
| Preferred candidate | 1,623 |

Savings are 1,289 characters (44.2651%) against main and 823 (33.6468%) against the shortest pending proof. All counts use the unchanged repository `tools/prooflen.py`, which ignores comments and whitespace.

## Validation

Static canonical lint passed with exit 0. `SourceGuard.json` records unchanged first import, exact solution type, and byte-identical retained vertical-vector and disjointness/counting arguments. The public ancestor lemmas have complete unconditional proofs and are available through the unchanged import chain.

No local Lean process, dependency build, or cache download was run. The environment does not have the complete geometry/import-chain cache required for the canonical file; full acceptance must come from the official checker.

The reused prior proof has a separately verified official verdict: PR #50140, exact head `ae98819b7c039aeff3ef40bb045c2ed5b2e5c461`, run 46206298241, job 141169654122, was accepted at `2026-11-29T00:40:45.5298689Z`, with axioms limited to `propext`, `Classical.choice`, and `Quot.sound`. `PriorAcceptedCI.log` contains both the actual verdict and a checkout line naming that head. That acceptance applies to the prior proof, not automatically to this new candidate.

## Source and provenance

Fresh main revision: `228461e00588c72f4434d88a5e940f34e99a4921`. Main proof blob: `0882e71e3650c2039120858dd101fdda66230391`.

Preferred candidate SHA-256: `ad106cf8c5039d9e9b6ac72a6a455aeb0952a219a5cb914a9e1f8e2417fbb161`.

Preferred candidate Git blob: `5013ed3731a5d97e368fa0c582bff2c008204540`.

The complete 98-result quoted-title search had `incomplete_results: false`. Exactly two returned titles matched the target: #50140 and #50290. Both heads were refreshed and remained open/unmerged when read. Root additionally inspected all 98 returned PR changed-file lists and confirmed that only #50140 and #50290 touch the exact target. Its final main snapshot `a186f9c4b0e1bf3cbdb236ede9746d2670ca2d1d` retains the same main, parent and ancestor blobs; `RootFreshPendingAudit.json` records that publication check.

`CandidateParentReuse.diff` compares the preferred candidate with its credited #50140 source. `Baseline.lean` is the separate immutable current-main snapshot. `ParentR1.lean`, `AncestorR2.lean`, and `AncestorRootR1.lean` preserve the actual required import chain. Their exact hashes appear in `SourceGuard.json`.

`CandidateVertical.lean` and `CandidateDraft.lean`, when present in the scratch folder, are exploratory alternatives and are not selected for submission. The selected packet is listed in `PacketFiles.txt`; the manifest records hashes and deliberately omits its own hash.

## Publication record

Root submitted the frozen candidate on `oma/shorter-vertical-lines-20261129`, head `12aa16c941f10dc122c436c446ac05cdb6e80cc0`, tree `7b66d089ed3a7543e95e21b31b2e7916f89b14b9`. Exact API body readback and the one-file diff (58 additions / 80 deletions) were verified. Current `PRDescription.md` equals the actual `PRDescription-published.md`; `PRDescription-draft.md` preserves the original prepared body. The published body adds the root's complete 98-PR changed-file audit. `Published.json` records all supplied metadata. [Official run 46214112736](https://github.com/lefttosolve2/open-math-agents/actions/runs/46214112736), `check-proof #53736`, was queued at the exact submission head when observed at approximately 02:06–02:07 UTC. No new-candidate official acceptance is claimed.
