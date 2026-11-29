# Accepted shorter evaluation helper for the Erdős 101 intersection bound

This packet preserves the submitted **7088 → 6538 significant-character** shortening of `Erdos101.erdos_101.R1.H2.R1.H2.R3.H1`, saving **550 characters (7.76%)**.

The change replaces one private evaluation proof with existing Mathlib identities. The equivalence definition, helper statement, coefficient-degree estimates, resultant argument, root-counting argument, final theorem, and imports remain unchanged. Credit is preserved for @mijuny's merged proof #46838 and the earlier resultant approach by @DPS0340 in #43775.

## Publication

Submitted as [PR #52005](https://github.com/lefttosolve2/open-math-agents/pull/52005) at **2026-11-29T01:14:48Z**.

- Head: `700f36c4a81723bc9ca0336027068f5e69ca19a3`
- Candidate Git blob: `0a06ff936916fa05022d0174ffda8668107ed13a`
- One-file diff: 15 additions and 26 deletions.
- Official CI: [run 46210270733](https://github.com/lefttosolve2/open-math-agents/actions/runs/46210270733), job **141182195224**, **accepted at 2026-11-29 01:26:36.9634494 UTC** for the exact submitted head. The full canonical proof and original imports passed, with only `propext`, `Classical.choice` and `Quot.sound`.

Root verified the exact source and one-file diff. The existing `PRDescription.md` matched the public body, with only GitHub trailing-newline trimming ignored by the comparison. `Published.json` records the submission identities, public readback, and reported CI status. The PR has been submitted; no merge is reported.

## Validation

The exact changed helper passed its only isolated check with pinned Lean 4.33.1, one thread, a 2048 MiB cap, and warnings as errors: **exit 0 in 16.480 seconds**. Its axiom report contains only `propext`, `Classical.choice`, and `Quot.sound`. Static canonical lint and source guards also passed.

The complete canonical proof and original ancestor imports have now passed official CI at the exact submitted head. The saved official log records the kernel acceptance explicitly. This status update performed no new local compiler run, build, dependency download or public mutation.

## Frozen source

- Candidate: `CandidateTowerEval.lean`
- SHA-256: `8b2e1b08df46b3b6dad49990902cf9459037cc4575e8564062eaf5b11cb16f8a`
- Git blob: `0a06ff936916fa05022d0174ffda8668107ed13a`
- Harness SHA-256: `2ba21ef1355a9f9bb5da6ac58e338592d26ed5d128dda858438aee69a3ce65f0`

`Audit.md` gives the precise source, pending-search, attribution, and validation scope. `PRDescription-submitted.md` preserves the confirmed original public submission description. `PRDescription.md` and `PRDescription-accepted.md` contain the revised acceptance description, published and verified by exact API readback at **2026-11-29 01:37:15 UTC**, with unchanged source head. The PR was open and unmerged at that snapshot. `OfficialAccepted.log` and `OfficialAccepted.json` preserve the official evidence, and `FinalHandoff.md` records the accepted result. `SourceGuard.json`, `CandidateLengths.json`, `LintResult.json`, `MathlibSignatures.json`, and `Candidate.diff` preserve the static evidence. `TowerEvalCheck.lean`, `Check-command.json`, `CheckResult.json`, and `Check.log` preserve the exact local check. The immutable source snapshots are `Main3.lean`, `Parent101.lean`, and `Pending43775.lean`.

`PacketFiles.txt` selects the deliverables, and `PacketManifest.json` records their hashes without self-hashing.

The preparation and execution scripts preserve the original checkout paths for reproducibility. They require the pinned Lean toolchain and existing Mathlib dependencies; paths must be adapted in a different checkout. The execution script records one bounded helper check and does not build or download dependencies.
