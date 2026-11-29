# Five-leaf bound: exact classification shortening audit

## Scope and unchanged mathematics

The exact target is `Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H2.R1.H1.R1.H3.R2.H1`, the H1 of the defining reduction associated with #39683. It bounds a finite product of weights attached to prime leaves whose successor has no odd prime divisor other than 5, subject to the same combined 5-adic and 19/79 restrictions as the merged proof.

Only the small-prime classification machinery changes. The classifier retains this exact type:

```lean
private lemma classify_lt_499 {q : ℕ} (hqlt : q < 499) (hp : q.Prime) (h5 : 5 ∣ q + 1)
    (honly : ∀ c : ℕ, c.Prime → c ≠ 2 → c ∣ q + 1 → c = 5) :
    q = 19 ∨ q = 79 ∨ q = 199
```

Both original imports and the original module comment crediting @DPS0340 are preserved. Every byte from `private noncomputable def term` onward is unchanged, including all rational estimates, the complete `five_leaf_prod_bound` proof and `OMA.solution`. The certificate does not impose a new bound on the finite family: primes at least 499 remain handled by the unchanged downstream argument.

## Single structural simplification

The baseline defines a custom Boolean primality test `sp`, proves its correctness below 501, defines `goodBelow499`, checks a Boolean enumeration, and translates the original hypotheses into that Boolean predicate.

The replacement instead uses the standard decidable `Nat.Prime` predicate in a closed finite statement:

```lean
  have hcases : ∀ q : Fin 499, 5 ∣ q.val + 1 → q.val.Prime →
      (∀ c : Fin 42, c.val.Prime → c.val ≠ 2 → c.val ∣ q.val + 1 → c.val = 5) →
      q.val = 19 ∨ q.val = 79 ∨ q.val = 199 := by
    decide +kernel
  exact hcases ⟨q, hqlt⟩ h5 hp (fun c hc hc2 hd => honly c hc hc2 hd)
```

The unrestricted `honly` premise implies the finite divisor tests by specialization. No unrestricted hypothesis is removed or replaced in the classifier statement. The divisibility premise is checked before primality in the closed certificate, avoiding unnecessary primality computations for integers outside the required residue class. The proof uses kernel decision, not a native decision procedure or a new axiom.

There are 22 primes q below 499 with 5 dividing q+1. Exactly 19, 79 and 199 survive the finite divisor tests. The remaining cases have the following sufficient obstructions:

| Forbidden odd prime divisor | Excluded q values |
|---:|---|
| 3 | 29, 59, 89, 149, 179, 239, 269, 359, 389, 419, 449, 479 |
| 7 | 139, 349 |
| 11 | 109, 439 |
| 19 | 379 |
| 23 | 229 |
| 41 | 409 |

The auxiliary bound is therefore 42, which includes divisor 41. The strict upper bound on q is essential: 499 itself is prime and its successor 500 has only the permitted odd prime divisor 5. These boundary cases were checked independently. The arithmetic enumeration is review evidence; the candidate's proof is its explicit Lean kernel certificate.

## Immutable sources and pending audit

Upstream main was pinned at `5e2a5aefe875d0a2f3318d3c82d93fbb900ca5b4`. The exact proof blob is `03037ba4baeee4d17a1315ff55a0baffa9405a8e`, and the exact parent blob is `6ce8e33ec601834e3b2911a2787d5bbb3c433f98`. Local source bytes were verified against both Git blob hashes before candidate changes.

The complete quoted open-PR search returned 44 results with no incomplete-results flag. Since GitHub punctuation search returns path permutations, each of the 44 PRs was checked by its actual changed filenames. Every result changed a single different canonical path; there were no exact-title or exact-file matches. Consequently there was no exact pending head requiring proof comparison. `PendingAudit.json` preserves the full 44-result inventory and file checks, not merely a string-search conclusion. This is the recorded inspection snapshot; root owns the final fresh submission guard.

## Length, static guards and independent review

The unchanged official proof-length script reports `shorter 3032 4312`: **1,280 characters saved (29.684601%)**. The candidate clears both the 5% and 20-character requirements through removal of duplicated decision machinery. No variable renaming or whitespace saving is counted.

Static lint passes at the exact canonical path in isolated staging with the immutable defining parent. Source guards verify the identical classifier header, imports, original attribution, and complete downstream suffix. `IndependentAudit.md` records a separate review of these invariants and the mathematical certificate; `IndependentFiniteCases.json` records its exact arithmetic check.

## Isolated execution evidence and wrapper failure

Root authorized one invocation of pinned Lean 4.33.1 on `ClassificationCheck.lean`, with `-j1 -M2048 -DwarningAsError=true` and a 240-second hard limit. The harness copies the entire replacement classifier verbatim, and uses only cached `Mathlib.Data.Nat.Prime.Defs` and `Mathlib.Data.Fintype.Basic` imports. The standard small-value primality decision instance and finite universal decision machinery are recorded in `MathlibEvidence.json`.

The invocation produced a 21,144-byte compiled `.olean` and a `#print axioms` report containing only **propext, Classical.choice and Quot.sound**. The saved log contains no Lean error or warning. The output artifact timestamp is approximately 12.71 seconds after the recorded start; this filesystem-time difference is not the subprocess runtime.

The subsequent Python wrapper failed while parsing the private theorem's axiom report, which had wrapped across three lines. A single-line regular expression returned no match, causing `AttributeError` before the wrapper wrote final metadata. **The Lean return code and exact elapsed runtime were not retained.** The wrapper process exited 1; this is not reported as a Lean exit code. The original running record is preserved in `CheckResult-before-recovery.json`, the observed exception in `CheckWrapperError.log`, and the recovery from existing source/log/artifact files in `CheckResult.json`.

No compiler retry, dependency build or download was performed. The source hash stayed unchanged. The full canonical product proof and original ancestor imports were not compiled locally. The later official run accepted the complete candidate; that separate evidence is recorded below. The isolated evidence is not presented as the basis for full-file acceptance.

## Frozen source

Candidate SHA-256: `e998b46ea7d497a77321e68bc2c50eaff7378e49fe54906dfb1ec821034d0b2d`.  
Candidate Git blob: `ad9996fb0f1cc74f81f4fe06e0a6a3398e09c6b7`.

Harness SHA-256: `2a2f64a408efdfb41b98e5993c47c6a1d0af581f5ebd5e8bf20f27d4e7c1d7e8`.

## Separate coordinator prepublication freshness guard

At approximately **2026-11-29 01:45 UTC**, the coordinator refreshed main at `2a65bf543e58c5f645653ae039d1e4443ea41f8c` (tree `5f5fba1f4ba2218c66f01f100497b89e779090e9`). The proof and parent blobs remained unchanged. The refreshed search had **46** results with `incomplete_results: false` and no exact title. Changed filenames for new PRs #52833, #52860, #52863 and #52746 and the updated old PR #52505 were checked; all were different paths. The other 41 PRs were unchanged since the initial audit. `FreshnessGuard.json` records this coordinator-supplied follow-up separately from the preparer's complete initial 44-PR path audit.

## Submitted revision

The coordinator submitted [PR #53099](https://github.com/lefttosolve2/open-math-agents/pull/53099) at **2026-11-29 01:48:04 UTC**, head `abe2ae9aa14826af59059be291ad3854779bd472`, tree `ec67cac268d89bf1bc451d82c31e515f9573e568`, and unchanged candidate blob `ad9996fb0f1cc74f81f4fe06e0a6a3398e09c6b7`. It changes one file with 7 additions and 50 deletions. The source was verified before submission; the exact public body, head and file change were verified afterward. `PRDescription-published.md` preserves the originally submitted public body; the original prepared description is preserved as `PRDescription-draft.md`.

[Official run 46212840041](https://github.com/lefttosolve2/open-math-agents/actions/runs/46212840041) was initially **queued at approximately 01:49 UTC**. This initial state is preserved in `Published.json`; it was superseded by the exact acceptance evidence below. No compiler run or public mutation was performed by the packet preparer for this handoff.

## Official full-file acceptance

At `2026-11-29T02:01:18.7844294Z`, run **46212840041**, job **141190170054**, reported `accepted - kernel accepted; axioms within propext, Classical.choice, Quot.sound`. `OfficialAccepted.log` preserves the complete decoded log and `OfficialAccepted.json` preserves the structured coordinator evidence. The same log explicitly checks out `Merge abe2ae9aa14826af59059be291ad3854779bd472 into 28a6782616b90855ce6915033e65ca3179f1bfd8`, binding that verdict to the unchanged submitted head. The local candidate hash still matches the accepted source hash.

This is full canonical acceptance with the original imports and axiom audit. The supplied PR snapshot is open/unmerged; acceptance is not a merge claim. It does not change the historical local-check facts: the isolated artifact and permitted-axiom report were produced, the post-run wrapper failed, and neither the Lean subprocess return code nor its exact runtime was retained. Those original records remain byte-for-byte unchanged, and there was no retry.

The accepted-status description in `PRDescription-accepted.md` was published at `2026-11-29T02:05:27Z`. The coordinator verified exact API body readback, the unchanged submission head, and open/unmerged state. Current `PRDescription.md` matches the accepted body. The originally submitted and original draft descriptions remain preserved separately.
