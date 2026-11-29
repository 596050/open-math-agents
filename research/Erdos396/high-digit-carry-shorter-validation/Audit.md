# Carry shortening validation audit

## Frozen result

- Candidate SHA-256: `b97890c80d285d4e6e2205f6f7b6dd3ca656c6778b9a0ac26d90bd72744090ff`.
- Candidate Git blob: `99bcaad1445eee38db6d4d0168dfcfb027034b37`.
- Exact-target harness SHA-256: `79b6f405e6278c4bad71842856b6ea34057a43ece88715b8e4bf244f68fc124c`.
- State: source review passed; complete exact-H1 local check passed; submitted as PR #63341 and awaiting official canonical CI.

## Source and prior-work checks

The candidate preserves the main proof's two imports and exact `OMA.solution` type. The copied H1 in the harness matches `Parent.lean`, and the full theorem in the harness matches `CandidateCarry.lean`. There is no replacement definition or additional hypothesis in the canonical candidate.

The main source is pinned at commit `a4e49c2aa46cb090d7bd0b5ac583c7f327113386`, blob `b0bb848814078bb1be49224c8350f8a8e90623c7`. The parent blob is `4003e74545682daf804d1a3d59ca09ddc3ecdacc`. The shortest pending proof is #57765 at head `5484d27000dae8ce41e98e6c4c7ba3a465b22574`, source blob `21afb92c764e23b7738104da64fba4b29e027442`. The saved complete 23-result search and all 23 changed-file lists were checked for exact-path coverage. Original and pending author credit is retained explicitly.

The unchanged repository counter gives main 1,465, pending 564, and candidate 466 significant characters. Both shortening thresholds are met. The key identities were inspected in pinned Lean core: `Nat.mod_mul_right_div_self` in `Init/Data/Nat/Mod.lean` and `Nat.div_mul_le_self` in `Init/Data/Nat/Div/Basic.lean`. Both handle zero divisors and require no positivity premise.

## Actual local check

The coordinator's sole authorized check started at **2026-11-29T04:56:15.191281Z** and finished at **2026-11-29T04:56:34.125265Z**. It used Lean 4.33.1, `-j1 -M2048 -DwarningAsError=true`, and a 240-second hard timeout. `Check1Result.json` records exit code **0**, **18.933844 seconds**, no timeout, and empty stderr. `Check1.log` reports exactly:

```text
'OMA.solution' depends on axioms: [propext, Classical.choice, Quot.sound]
```

This is a successful check of the complete unchanged candidate theorem against the exact copied H1, with narrow cached imports. The independent reviewer inspected those source correspondences and the recorded result without running Lean again.

## Limits

The complete original ancestor import chain was not built locally, and this packet contains no official canonical acceptance claim. Official CI remains necessary after submission. Static source guards are recorded; this audit does not invent a separate linter result. The mathematical scope is the existing digit-to-carry counting lemma, not the later witness construction or the full Erdős396 problem.

## Publication and final freshness

The coordinator submitted [PR #63341](https://github.com/lefttosolve2/open-math-agents/pull/63341) at 2026-11-29T05:01:44Z. Head `e6a37b7a47cb30dccbe0f13dd4d5e1754eb4e3fb` and Git blob `99bcaad1445eee38db6d4d0168dfcfb027034b37` match the frozen candidate. The saved API records verify the exact body, one changed file, +14/−40, and disabled maintainer edits.

`FinalSourceGuard.json` records the later submission base `719f6b59d74b2c275ac18ba802b79bd0472a93b0` with the same main and parent blobs and pending #57765 head. All 23 search hits retained their earlier update timestamps and previously inspected changed-file lists. `Brief.txt` preserves the already-solved target context appropriate to a shortening submission.

The saved initial workflow list is empty; no queued or accepted official status is inferred. No new compiler invocation or public mutation was made during this publication-packet update.
