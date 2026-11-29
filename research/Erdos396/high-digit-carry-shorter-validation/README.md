# High-digit carry proof shortening

**Submitted as [PR #63341](https://github.com/lefttosolve2/open-math-agents/pull/63341); official canonical CI is not yet observed in this packet.**

Target: `Erdos396.erdos_396.R1.H2.R2.H2.R1.H2.R1.H1`.

Canonical destination: `proofs/Erdos396.erdos_396.R1.H2.R2.H2.R1.H2.R1.H1.lean`.

The candidate derives the needed remainder lower bound directly from two proved natural-number division identities. For `A = p^(j−1)` and `d = (n/A)%p`, those identities give `d*A ≤ n%(A*p)`. Multiplying the high-digit assumption `p ≤ 2*d` by `A` proves the carry inequality. The same interval membership then gives the required filter inclusion and cardinality bound.

## Sources and counts

The source credits @DPS0340's original [PR #49570](https://github.com/lefttosolve2/open-math-agents/pull/49570) and @dogaozden's pending [PR #57765](https://github.com/lefttosolve2/open-math-agents/pull/57765). The complete saved search contains 23 hits; the changed-file lists identify #57765 as the sole exact-path competitor.

| Source | Significant characters |
|---|---:|
| Main | 1,465 |
| Shortest exact pending proof | 564 |
| Candidate | 466 |

This saves 98 characters (17.3759%) against the shortest pending proof and 999 against main. The exact target and main imports are preserved. Full source hashes and prior-work coverage are in `Guards.json`; the source argument is reviewed in `IndependentReview.md`.

## Validation and reproduction

`ExactTargetCheck.lean` contains the exact parent H1 and the complete, unchanged candidate theorem, using narrow cached Mathlib imports. The coordinator ran it once with pinned Lean **4.33.1** and Mathlib commit **`0df444a360eaa60ab8c11dca51a86af692955474`**. It exited **0 in 18.933844 seconds**, without stderr or timeout. Its only axioms are `propext`, `Classical.choice`, and `Quot.sound`.

The exact invocation and timestamps are saved in `Check1Command.json` and `Check1Result.json`; output is in `Check1.log`. With the same pinned Mathlib environment available, the isolated reproduction command is:

```sh
lean -j1 -M2048 -DwarningAsError=true ExactTargetCheck.lean
```

The recorded run used the absolute pinned Lean executable listed in `Check1Command.json` and a 240-second hard limit. This validates the **complete theorem against the exact copied H1**. It does not validate the original ancestor import chain, which was not built locally. The full canonical file still requires official CI.

This packet is scoped to the existing carry-count implication. It supplies no new asymptotic witness for Erdős396. No source file outside this preparation folder was edited by the packet preparer, and no public action or additional compiler run was performed during review and packaging.

`PacketFiles.txt` selects the source and validation records. `Manifest.json` records their hashes, sizes, and scope. `PRDescription.md` and `PRDescription-published.md` are the exact public body; the initial draft is preserved in `PRDescription-draft.md`. The coordinator owns official CI tracking.

## Publication snapshot

The coordinator created PR #63341 at **2026-11-29T05:01:44Z**, head `e6a37b7a47cb30dccbe0f13dd4d5e1754eb4e3fb`, with one canonical file changed (+14/−40). Exact public source and body readbacks match this packet. The final main revision is `719f6b59d74b2c275ac18ba802b79bd0472a93b0`; main and parent blobs, the pending competitor head, and the complete 23-hit prior-work audit were unchanged at the final refresh. See `FinalSourceGuard.json` and `PublicationVerification.json`.

The initial API workflow list was empty. This is recorded as **awaiting official CI**, with no queued, successful, or accepted workflow claim. `Published.json` separates the successful local exact-H1 check from the not-yet-observed full canonical check. The source and original check evidence are unchanged.
