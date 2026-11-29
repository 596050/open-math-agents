# Five-leaf shortening: officially accepted handoff

**[PR #53099](https://github.com/lefttosolve2/open-math-agents/pull/53099) passed full official CI at its unchanged submission head.** Run **46212840041**, job **141190170054**, reports kernel acceptance at **2026-11-29T02:01:18.7844294Z**, with axioms limited to **propext, Classical.choice and Quot.sound**. The supplied PR snapshot remains open/unmerged. The original submission time was **2026-11-29 01:48:04 UTC**; its initial queued state is preserved separately.

The exact target is `Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H2.R1.H1.R1.H3.R2.H1`, at `proofs/Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H2.R1.H1.R1.H3.R2.H1.lean`. The branch is `oma/shorter-five-leaf-20261129`, head `abe2ae9aa14826af59059be291ad3854779bd472`, tree `ec67cac268d89bf1bc451d82c31e515f9573e568`, and source blob `ad9996fb0f1cc74f81f4fe06e0a6a3398e09c6b7`. Submission used main base `2a65bf543e58c5f645653ae039d1e4443ea41f8c`.

The coordinator verified the exact source before submission and the exact public body, head and single-file change afterward. The diff has **7 additions and 50 deletions**. `PRDescription-published.md` preserves the originally submitted public body, incorporating the later 46-result prior-work guard. `PRDescription-draft.md` preserves the original prepared draft. The accepted body was published and API-readback verified at `2026-11-29T02:05:27Z`; current `PRDescription.md` matches `PRDescription-accepted.md`, with the same head and open/unmerged status.

## Contribution

The proof shrinks from **4,312 to 3,032 significant characters**, saving **1,280 (29.68%)**. It replaces custom Boolean primality reflection and its classification bridge with a direct finite certificate using `decide +kernel`. The exact `classify_lt_499` statement, both imports, @DPS0340's original credit, and every downstream byte from `term` through `OMA.solution` are retained. The unchanged product proof still handles primes at least 499.

Independent review confirms the finite cases and boundary conditions. The initial complete 44-PR changed-path audit and the coordinator's later complete 46-result freshness guard found no exact competing target; they are preserved separately.

## Validation boundary

Static lint passes. One isolated Lean invocation produced the compiled classifier and an axiom report containing only **propext, Classical.choice and Quot.sound**, with no Lean diagnostic in the saved log. Its post-run Python wrapper then failed while parsing the multiline axiom report. **The Lean return code and exact runtime were not retained.** The original record, exception, output, artifact metadata and unchanged source are preserved; no Lean retry occurred.

The full canonical file and original ancestor imports were not compiled locally. **The subsequent official CI run accepted the full canonical candidate and audited its axioms.** `OfficialAccepted.log` ties that exact verdict to the original head through its checkout merge line. The local wrapper failure and unretained Lean return code/runtime remain historical facts, with no retry or source changes. No new compiler invocation or public action was performed to assemble this packet.

## Files

`Published.json` contains the structured publication and acceptance record. `PRDescription-published.md` is the original verified public body; `PRDescription-draft.md` is the preserved original draft; `PRDescription-accepted.md` is the exact verified accepted public body. `Audit.md`, `IndependentAudit.md`, `SourceGuard.json`, `CheckResult.json`, `Check.log` and `CheckWrapperError.log` preserve the proof and execution evidence. `OfficialAccepted.json` and `OfficialAccepted.log` record full official acceptance. `PacketFiles.txt` and `PacketManifest.json` describe the current accepted packet. `ReviewPacket.zip` remains an unchanged archive of the original submission packet.

Candidate SHA-256: `e998b46ea7d497a77321e68bc2c50eaff7378e49fe54906dfb1ec821034d0b2d`.
