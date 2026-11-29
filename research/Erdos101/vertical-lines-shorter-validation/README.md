# Vertical-line proof: ancestor reuse

## Status and preferred source

**The complete canonical proof passed official CI.** [PR #53736](https://github.com/lefttosolve2/open-math-agents/pull/53736), at unchanged head `12aa16c941f10dc122c436c446ac05cdb6e80cc0`, was accepted at `2026-11-29T02:11:55.2338831Z` in [run 46214112736, job 141194158453](https://github.com/lefttosolve2/open-math-agents/actions/runs/46214112736/job/141194158453). The actual log reports kernel acceptance with axioms limited to `propext`, `Classical.choice`, and `Quot.sound`. The PR was still open and unmerged when the updated public description was API-verified at `2026-11-29T02:13:44Z`.

`CandidateParentReuse.lean` is the frozen accepted source for `Erdos101.erdos_101.R1.H2.R2.H2.R1.H1`. The change reuses two already imported ancestor lemmas, `four_points` and `line_through`, instead of repeating their development. The direction, disjointness, and counting argument is credited to @cristian-frunze's exact pending PR #50140; the ancestor lemmas are credited to @ubuwaits. No hypothesis or conclusion changes.

| Immutable comparison source | Significant characters |
| --- | ---: |
| Main at submission | 2,912 |
| Exact pending #50290, @Cameron-Lyons | 2,446 |
| Exact pending #50140, @cristian-frunze | 2,491 |
| Accepted candidate | 1,623 |

Savings are 1,289 characters (44.2651%) against the compared main proof and 823 (33.6468%) against the shortest pending proof. All counts use the unchanged repository `tools/prooflen.py`, which ignores comments and whitespace.

## Validation

The full official canonical check accepted this exact source and its original import chain. `OfficialAccepted.log` identifies the submission head in the checkout line, records the canonical proof path and significant-character comparison, and contains the accepted verdict. `OfficialAccepted.json` records the run, job, head, source hash, timestamp, and permitted axioms.

Static canonical lint previously passed with exit 0. `SourceGuard.json` records unchanged first import, exact solution type, and byte-identical retained vertical-vector and disjointness/counting arguments. The public ancestor lemmas have complete unconditional proofs and are available through the unchanged import chain. Independent source review passed.

No local Lean process, dependency build, or cache download was run: the local geometry/import-chain cache was incomplete. The subsequent official check supplied the full-file verification. This local limitation and the original queued submission record remain preserved; they are not confused with the final official result.

The reused prior proof has its own separately verified official verdict: PR #50140, exact head `ae98819b7c039aeff3ef40bb045c2ed5b2e5c461`, run 46206298241, job 141169654122, accepted at `2026-11-29T00:40:45.5298689Z`. `PriorAcceptedCI.log` preserves its head association and standard-axiom verdict. That earlier result is provenance for the reused argument; the new candidate's acceptance is independently recorded above.

## Source and provenance

Initial source snapshot: main revision `228461e00588c72f4434d88a5e940f34e99a4921`, proof blob `0882e71e3650c2039120858dd101fdda66230391`.

Accepted candidate SHA-256: `ad106cf8c5039d9e9b6ac72a6a455aeb0952a219a5cb914a9e1f8e2417fbb161`.

Accepted candidate Git blob: `5013ed3731a5d97e368fa0c582bff2c008204540`.

The complete 98-result quoted-title search had `incomplete_results: false`. Exactly two returned titles matched the target: #50140 and #50290. Both heads were refreshed and remained open/unmerged at that inspection. Root additionally inspected all 98 returned PR changed-file lists and confirmed that only #50140 and #50290 touched the exact target. The final submission base `a186f9c4b0e1bf3cbdb236ede9746d2670ca2d1d` retained the same main, parent, and ancestor blobs; `RootFreshPendingAudit.json` records that publication check.

`CandidateParentReuse.diff` compares the accepted candidate with its credited #50140 source. `Baseline.lean` is the immutable main snapshot. `ParentR1.lean`, `AncestorR2.lean`, and `AncestorRootR1.lean` preserve the required import chain. Their exact hashes appear in `SourceGuard.json`.

`CandidateVertical.lean` and `CandidateDraft.lean`, when present locally, are exploratory alternatives and are not selected for submission. The selected packet is listed in `PacketFiles.txt`; `PacketManifest.json` records hashes and deliberately omits its own hash.

## Publication history

Root submitted the frozen candidate at `2026-11-29T02:04:56Z` on `oma/shorter-vertical-lines-20261129`, head `12aa16c941f10dc122c436c446ac05cdb6e80cc0`, tree `7b66d089ed3a7543e95e21b31b2e7916f89b14b9`. Exact API body readback and the one-file diff (58 additions / 80 deletions) were verified. The official run was initially queued and subsequently accepted without a source change.

Current `PRDescription.md` is byte-identical to the API-verified `PRDescription-accepted.md`. The exact initial public body remains in `PRDescription-published.md`; the earlier prepared body remains in `PRDescription-draft.md`. These existing snapshots preserve the submission history without needing another duplicate body file. `Published-submitted.json` preserves the initial queued metadata; `Published.json` records acceptance and the verified description update at `2026-11-29T02:13:44Z`.
