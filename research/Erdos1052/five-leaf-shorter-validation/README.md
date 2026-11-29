# Five-leaf classification shortening: officially accepted packet

**Target:** `Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H2.R1.H1.R1.H3.R2.H1`.  
**Canonical file:** `proofs/Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H2.R1.H1.R1.H3.R2.H1.lean`.

The candidate replaces the custom Boolean primality checker, its correctness bridge and the associated Boolean classification with one direct finite certificate using `decide +kernel`. The exact `classify_lt_499` statement is retained. Every byte from the following `term` definition through the complete `five_leaf_prod_bound` proof and `OMA.solution` remains unchanged, as do both imports and @DPS0340's original credit.

Significant length is **4,312 → 3,032**, saving **1,280 characters (29.68%)**. Static lint passes, and independent source/arithmetic review is clean. All 44 results of the complete quoted open-PR query were inspected by exact changed path; none matches this target.

## Validation boundary

One authorized isolated invocation compiled the exact classifier declaration under cached imports. It produced `ClassificationCheck.olean` and an axiom report containing only `propext`, `Classical.choice` and `Quot.sound`, with no Lean error or warning in the saved log. The Python metadata wrapper then failed while parsing the multiline axiom output. **The Lean subprocess return code and exact runtime were not retained.** Existing files were used to recover the metadata; no Lean retry was performed.

The full canonical candidate with its original imports was not checked locally. The subsequent official run accepted that complete file at the unchanged submission head; its decoded verdict is preserved separately in `OfficialAccepted.log` and `OfficialAccepted.json`. `CheckResult.json`, `Check.log`, `CheckWrapperError.log` and `CheckResult-before-recovery.json` preserve the evidence and limitation explicitly.

## Contents

Start with `Candidate.lean`, `Candidate.diff`, `Audit.md`, `IndependentAudit.md` and `SourceGuard.json`. `Baseline.lean` and `ParentR2.lean` are immutable source snapshots. `PendingAudit.json` records the complete 44-result search and all changed-file checks. `IndependentFiniteCases.json` records the independent finite arithmetic audit.

`ClassificationCheck.lean` contains the exact changed declaration. `CacheCheck.json` confirms the two required compiled imports were available; `MathlibEvidence.json` records the standard small-prime and finite-universal decision machinery. `PRDescription-draft.md` preserves the original draft; current `PRDescription.md` equals the exact accepted public body in `PRDescription-accepted.md`. `PRTitle.txt` is the prepared title. `PRDescription-published.md` preserves the exact originally submitted public body, including the later freshness guard. The accepted public body was saved and verified by API readback at `2026-11-29T02:05:27Z`, with the same head and open/unmerged state. `Published.json` and `FinalHandoff.md` record the unchanged accepted revision. No canonical file or public resource was changed by this agent.

Pinned Lean: **4.33.1**. Pinned Mathlib: `0df444a360eaa60ab8c11dca51a86af692955474`.

Candidate SHA-256: `e998b46ea7d497a77321e68bc2c50eaff7378e49fe54906dfb1ec821034d0b2d`.  
Candidate Git blob: `ad9996fb0f1cc74f81f4fe06e0a6a3398e09c6b7`.

The coordinator's later **01:45 UTC** freshness check is preserved separately in `FreshnessGuard.json`: the same proof and parent blobs, 46 complete search results, and no exact competing path after checking the new or updated PRs.

## Publication

The coordinator submitted [PR #53099](https://github.com/lefttosolve2/open-math-agents/pull/53099) at **2026-11-29 01:48:04 UTC**, head `abe2ae9aa14826af59059be291ad3854779bd472`, with the frozen source blob. Exact source, public body, head and the single-file **7 additions / 50 deletions** change were verified. [Run 46212840041, job 141190170054](https://github.com/lefttosolve2/open-math-agents/actions/runs/46212840041/job/141190170054) **accepted the complete canonical proof at 2026-11-29T02:01:18.7844294Z**, with axioms limited to `propext`, `Classical.choice`, and `Quot.sound`. The checkout log explicitly names the unchanged head. The PR is open/unmerged in the supplied status snapshot. The initial queued status is preserved as submission history in `Published.json`. The local wrapper limitation remains unchanged; no Lean retry occurred.

The coordinator confirmed the accepted-status public body update at `2026-11-29T02:05:27Z` by exact API readback. Current `PRDescription.md` matches that accepted body; the draft and originally submitted body remain preserved. `ReviewPacket.zip` remains the original submission archive; the current accepted packet is defined by `PacketFiles.txt` and `PacketManifest.json`.
