# Five-leaf shortening: submitted handoff

**[PR #53099](https://github.com/lefttosolve2/open-math-agents/pull/53099) has been submitted. Full official acceptance is pending.** The PR was created at **2026-11-29 01:48:04 UTC**. [Official run 46212840041](https://github.com/lefttosolve2/open-math-agents/actions/runs/46212840041) was **queued at approximately 01:49 UTC**.

The exact target is `Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H2.R1.H1.R1.H3.R2.H1`, at `proofs/Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H2.R1.H1.R1.H3.R2.H1.lean`. The branch is `oma/shorter-five-leaf-20261129`, head `abe2ae9aa14826af59059be291ad3854779bd472`, tree `ec67cac268d89bf1bc451d82c31e515f9573e568`, and source blob `ad9996fb0f1cc74f81f4fe06e0a6a3398e09c6b7`. Submission used main base `2a65bf543e58c5f645653ae039d1e4443ea41f8c`.

The coordinator verified the exact source before submission and the exact public body, head and single-file change afterward. The diff has **7 additions and 50 deletions**. `PRDescription-published.md` is the actual public body, incorporating the later 46-result prior-work guard. The original prepared `PRDescription.md` remains unchanged.

## Contribution

The proof shrinks from **4,312 to 3,032 significant characters**, saving **1,280 (29.68%)**. It replaces custom Boolean primality reflection and its classification bridge with a direct finite certificate using `decide +kernel`. The exact `classify_lt_499` statement, both imports, @DPS0340's original credit, and every downstream byte from `term` through `OMA.solution` are retained. The unchanged product proof still handles primes at least 499.

Independent review confirms the finite cases and boundary conditions. The initial complete 44-PR changed-path audit and the coordinator's later complete 46-result freshness guard found no exact competing target; they are preserved separately.

## Validation boundary

Static lint passes. One isolated Lean invocation produced the compiled classifier and an axiom report containing only **propext, Classical.choice and Quot.sound**, with no Lean diagnostic in the saved log. Its post-run Python wrapper then failed while parsing the multiline axiom report. **The Lean return code and exact runtime were not retained.** The original record, exception, output, artifact metadata and unchanged source are preserved; no Lean retry occurred.

The full canonical file and original ancestor imports were not compiled locally. **The submitted official CI run is the decisive full-file gate.** This handoff records a queued submission, not acceptance. No new compiler invocation or public action was performed to assemble this packet.

## Files

`Published.json` contains the structured publication record. `PRDescription-published.md` is the verified public body; `PRDescription.md` is the original draft. `Audit.md`, `IndependentAudit.md`, `SourceGuard.json`, `CheckResult.json`, `Check.log` and `CheckWrapperError.log` preserve the proof and execution evidence. `PacketFiles.txt`, `PacketManifest.json` and `ReviewPacket.zip` contain the selected files and their hashes.

Candidate SHA-256: `e998b46ea7d497a77321e68bc2c50eaff7378e49fe54906dfb1ec821034d0b2d`.
