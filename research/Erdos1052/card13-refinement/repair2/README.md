# Card13 repair2: published revision packet

**PR:** [#49708](https://github.com/lefttosolve2/open-math-agents/pull/49708).  
**Published head:** `242569fe6c4bb769d2ccff74782e683b465c0cb4`.  
**Canonical path:** `reductions/Erdos1052.erdos_1052.R1.H2.R1.H2.R1.H1.R1.H1.R1.H3.R1.H3.R2.H2.R1.lean`.

The coordinator published this repair to the existing PR and verified its source and body by API readback at **2026-11-29 01:17:08 UTC**. Official [run 46210181077](https://github.com/lefttosolve2/open-math-agents/actions/runs/46210181077), job 141181923550, subsequently **accepted this exact head at 01:30:25.1576075 UTC**. The full original import chain and final theorem passed the kernel and permitted-axiom audit. `OfficialAccepted.log` and `OfficialAccepted.json` record the evidence.

## Exact repair and preserved failure

The preceding official [run 46208225585](https://github.com/lefttosolve2/open-math-agents/actions/runs/46208225585) rejected head `e8678a2e1f699bda02e3ab20928b034928cb1502` at the final branch's `by omega`, after exhausting its existing 2,000,000-heartbeat budget. `OfficialRejected2.json` preserves the verdict, and `BeforeRepair2.lean` preserves that exact published source. Any `sorryAx` printed during failed elaboration is error-recovery output, not accepted proof evidence.

The sole source change is:

```diff
-  · have h11 : 11 ≤ S.card := by omega
+  · have h11 : 11 ≤ S.card := Nat.lt_of_not_ge hc10
```

Here `hc10 : ¬ S.card ≤ 10`. Lean 4.33.1's core theorem yields `10 < S.card`, definitionally `11 ≤ S.card`. `Repair2CoreEvidence.txt` records the exact pinned declaration and definition. No heartbeat budget was raised, and no other source byte changed. The substantive cardinality refinement and both still-open uniform-bound hypotheses are unchanged.

## Validation boundary

Static lint passed. H1/H2 match both official verdicts byte-for-byte; all target-specific metadata and scoped options are unchanged. `Repair2.metadata.json` records the preexisting isolated-local `kind: step` versus full-CI `kind: open` distinction and both successful static checks. `PublicationGuard.json` independently reconstructs the complete final source from the single replacement.

No local compiler was invoked for this repair. Full canonical acceptance and its axiom audit have passed official CI at the published head. This packet does not claim a proof of either uniform exponent bound.

## Files and reproduction

Start with `Published.json`, `ReductionR1.lean`, `Repair2.diff`, and `Repair2CoreEvidence.txt`. `Repair2Audit.md` and `Repair2.metadata.json` are preserved **pre-publication** records; their statements that root still must push describe that earlier stage. `Published.json` is the publication/status record for this packet. `PRDescription-repair2.md` preserves the exact originally published repair body. `PRDescription-accepted.md` is the acceptance update; its publication state is recorded separately in `Published.json`.

`ParentR2.lean` is the saved direct merged parent used by local static staging. The exact unchanged-linter command and working directory are recorded in `Repair2.lint-command.json`; reproduce from a compatible repository checkout with the source at its canonical path. No standalone full-import reproduction is implied by this selected packet.

`SelectedFiles.json` lists the selected files. `Manifest.json` hashes every selected file other than itself; `Repair2Packet.zip` contains exactly that list. Historical repair1 material and the original publication record outside this folder were preserved. The parent `CURRENT.md` points to this revision.

Final source SHA-256: `59fcfa4436240f7bc2c1ab503f1724f7d0abe5d2d90c0eab839aa600f87e3e65`.  
Final Git blob: `73f0d3320f5585710a012d0bc57920570259d860`.
