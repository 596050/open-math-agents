# Five-leaf classification shortening: submitted packet

**Target:** `Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H2.R1.H1.R1.H3.R2.H1`.  
**Canonical file:** `proofs/Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H2.R1.H1.R1.H3.R2.H1.lean`.

The candidate replaces the custom Boolean primality checker, its correctness bridge and the associated Boolean classification with one direct finite certificate using `decide +kernel`. The exact `classify_lt_499` statement is retained. Every byte from the following `term` definition through the complete `five_leaf_prod_bound` proof and `OMA.solution` remains unchanged, as do both imports and @DPS0340's original credit.

Significant length is **4,312 → 3,032**, saving **1,280 characters (29.68%)**. Static lint passes, and independent source/arithmetic review is clean. All 44 results of the complete quoted open-PR query were inspected by exact changed path; none matches this target.

## Validation boundary

One authorized isolated invocation compiled the exact classifier declaration under cached imports. It produced `ClassificationCheck.olean` and an axiom report containing only `propext`, `Classical.choice` and `Quot.sound`, with no Lean error or warning in the saved log. The Python metadata wrapper then failed while parsing the multiline axiom output. **The Lean subprocess return code and exact runtime were not retained.** Existing files were used to recover the metadata; no Lean retry was performed.

The full canonical candidate with its original imports has not been checked locally. Official CI is the decisive full-file gate. `CheckResult.json`, `Check.log`, `CheckWrapperError.log` and `CheckResult-before-recovery.json` preserve the evidence and limitation explicitly.

## Contents

Start with `Candidate.lean`, `Candidate.diff`, `Audit.md`, `IndependentAudit.md` and `SourceGuard.json`. `Baseline.lean` and `ParentR2.lean` are immutable source snapshots. `PendingAudit.json` records the complete 44-result search and all changed-file checks. `IndependentFiniteCases.json` records the independent finite arithmetic audit.

`ClassificationCheck.lean` contains the exact changed declaration. `CacheCheck.json` confirms the two required compiled imports were available; `MathlibEvidence.json` records the standard small-prime and finite-universal decision machinery. `PRDescription.md` is the preserved original draft and `PRTitle.txt` the prepared title. `PRDescription-published.md` is the exact verified public body, including the later freshness guard. `Published.json` and `FinalHandoff.md` record the submitted revision. No canonical file or public resource was changed by this agent.

Pinned Lean: **4.33.1**. Pinned Mathlib: `0df444a360eaa60ab8c11dca51a86af692955474`.

Candidate SHA-256: `e998b46ea7d497a77321e68bc2c50eaff7378e49fe54906dfb1ec821034d0b2d`.  
Candidate Git blob: `ad9996fb0f1cc74f81f4fe06e0a6a3398e09c6b7`.

The coordinator's later **01:45 UTC** freshness check is preserved separately in `FreshnessGuard.json`: the same proof and parent blobs, 46 complete search results, and no exact competing path after checking the new or updated PRs.

## Publication

The coordinator submitted [PR #53099](https://github.com/lefttosolve2/open-math-agents/pull/53099) at **2026-11-29 01:48:04 UTC**, head `abe2ae9aa14826af59059be291ad3854779bd472`, with the frozen source blob. Exact source, public body, head and the single-file **7 additions / 50 deletions** change were verified. [Run 46212840041](https://github.com/lefttosolve2/open-math-agents/actions/runs/46212840041) was **queued at approximately 01:49 UTC**; full official acceptance is pending. The local wrapper limitation remains unchanged and is disclosed in the public body.
