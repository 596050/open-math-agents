# Ordered-pair counting shortening: source and validation audit

## Exact target and result

Target: `Erdos101.erdos_101.R3.H1.R1.H2`.  
Canonical path: `proofs/Erdos101.erdos_101.R3.H1.R1.H2.lean`.

The parent H2 states that for any finite planar point set S and finite family A of lines each carrying exactly four points of S,

```lean
∀ (S : Finset ℝ²) (A : Finset (AffineSubspace ℝ ℝ²)),
  (∀ L ∈ A, L ∈ linesWithPointsFor 4 (S : Set ℝ²)) →
  12 * A.card ≤ S.card * (S.card - 1)
```

The candidate retains exactly `OMA.R_Erdos101_erdos_101_R3_H1_R1.H2` and the sole original parent import. It adds no assumption, helper axiom, option, dependency or alternative conclusion.

The official unchanged length tool reports **2,531 → 1,053** against merged main, saving **1,478 characters (58.396%)**. Against the shortest exact pending proof, **1,135 → 1,053**, it saves **82 characters (7.2247%)**. Both comparisons satisfy the 5% and 20-character rules. `ProofLength.log` records all four comparisons.

## Existing work and attribution

The direct source is @ChristFollower873461's [PR #43786](https://github.com/lefttosolve2/open-math-agents/pull/43786), immutable head `844799e1a052b3ca2e223ec43f36e6d83ee7f18d`, source blob `e18adf7dbd78b571bd526b7c9014c04bf3b39c7a`. Its proof directly counts ordered pairs on lines, avoiding merged main's repeated pencil argument. That conceptual simplification is prior work and is explicitly credited, not claimed here.

The merged source credits @SulkBash and @ubuwaits; the direct parent is credited to @PetrouilFan. Those credits are retained in the candidate's module comment. Every code byte of #43786 outside the single inclusion block is unchanged; the added comment changes no significant code.

All supplied source blobs were independently reconstructed from their local bytes and matched `PriorMetadata.json`. Main was pinned at `d81dd3f1c7bca51de97b88b9db9ba9b1b57c9b3f`, baseline blob `bd23756a15e1606a9b42e60e9b42a4c76a71979c`, parent blob `2e37799906d1991aa74d589a426dd5049ddb6944`.

The coordinator supplied all 218 quoted fuzzy search results in pages of 100/100/18, with `incomplete_results: false`. Exact full-title matching yields only the three saved pending sources:

| PR | Author | Significant characters |
|---|---|---:|
| #43786 | ChristFollower873461 | 1135 |
| #42727 | mijuny | 2431 |
| #42272 | DPS0340 | 2556 |

`SearchAudit.json` records the precise inspected scope and hash of the original search pages. This is a snapshot, not a claim about later submissions.

## Single new proof simplification

For each line L, `points L := S.filter (· ∈ L)` and `pairs L := (points L).offDiag`. The pending proof manually unpacks an element of `A.biUnion pairs`, then each pair's two filtered memberships, before reassembling membership in `S.offDiag`.

The replacement is:

```lean
  have sub : A.biUnion pairs ⊆ S.offDiag :=
    biUnion_subset.mpr (fun _ _ => offDiag_mono (filter_subset _ _))
```

`filter_subset` places each line's points in S. `offDiag_mono` carries that inclusion to ordered distinct pairs. `biUnion_subset.mpr` assembles the inclusions over all lines. The same local `sub` type is proved, so every subsequent counting step is unchanged.

The pinned Mathlib source declares `offDiag_mono : Monotone (offDiag : Finset α → Finset (α × α))` in Data/Finset/Prod.lean:310 and `biUnion_subset : s.biUnion t ⊆ s' ↔ ∀ x ∈ s, t x ⊆ s'` in Data/Finset/Union.lean:221. `MathlibSignatures.txt` preserves exact source excerpts, hashes and immutable URLs. These declarations are available through the unchanged parent import, whose source imports Mathlib.

## Validation and limits

The exact source-head official run for #43786 is [46192276377](https://github.com/lefttosolve2/open-math-agents/actions/runs/46192276377). Its artifact explicitly says **accepted; kernel accepted; axioms within propext, Classical.choice, Quot.sound**. The artifact ZIP's SHA-256 matches GitHub's reported digest and its `pr.txt` identifies 43786. The PR remains open; the merger bot says another proof was merged first. This confirms the reused proof, not the modified full candidate.

The unchanged repository static linter accepted the candidate at its exact canonical path in isolated staging. `LintInvocation.json`, `LintResult.json`, `Lint.log` and `Lint.stderr` preserve that check. No canonical source was edited.

One root-authorized narrow compiler invocation checked `PairSubsetCheck.lean`. It abstracts the point and line types to α and β, replaces incidence by `R : β → α → Prop`, retains the same `points` and `pairs` local definitions, and uses the new `sub` proof term verbatim. Both required compiled modules were already cached. Pinned Lean 4.33.1 ran with `-j1 -M2048 -DwarningAsError=true`, a 240-second hard limit, and an axiom audit. It passed on the first invocation, exit 0 in **8.7369 seconds**, with only **propext, Classical.choice, Quot.sound**. No source changed during the run; no dependency build or cache download occurred.

**The full geometric candidate with its original OMAReductions import was not compiled locally.** The isolated check verifies only the changed generic inclusion. The complete submitted file has now separately passed official CI and its full axiom audit, as recorded below. No public submission was made by this agent.

## Frozen source

Candidate SHA-256: `663dcc064ea6bedce294d7a41e89fa28c388e6f1043e8bb8f309887cb908f73f`.  
Candidate Git blob: `c09509c39ad3e6832285bfa70f29ed897cf6ef61`.

`SourceGuard.json` records all hashes, exact replaced text, invariant checks and local-check scope. `ProofChange.diff` isolates the mathematical replacement; `Candidate.diff` adds its attribution comment; `Main.diff` compares the complete candidate with immutable merged main. No variable was renamed to obtain the saving.

## Final independent review and coordinator guard

`IndependentAudit.md` records the second agent's clean read-only review and the coordinator's independent review of the full candidate, diff and passed isolated check. The source hash was unchanged throughout.

The coordinator's final guard at **2026-11-29 01:27:57 UTC** inspected all **219** refreshed fuzzy hits across three pages. The same three exact submissions and heads remained, and both main and parent source blobs were unchanged at submission base `6ec7b8b6b68691c9b645c94a7c2393a663868441`. This later coordinator-reported snapshot supplements, rather than replaces, the saved initial 218-hit search. `Prepublication.json` records the prepared branch/head/tree and the precise evidence basis; it does not claim a PR or official verdict before those are reported.

## Submission record

The coordinator has submitted [PR #52611](https://github.com/lefttosolve2/open-math-agents/pull/52611), head `6bff965a41b49a7d51acee5ce4a0912e00986c16`, with the frozen source blob `c09509c39ad3e6832285bfa70f29ed897cf6ef61`. The exact saved PR description was used. Browser verification confirmed one changed file, 29 additions, 79 deletions, the description and head. Subsequent coordinator API verification confirmed the exact description, head, canonical source blob and file statistics. The PR was created at **2026-11-29 01:32:19 UTC**; official run **46211648163** was initially **queued at approximately 01:33 UTC**, then accepted the exact submitted head at **01:41:59.0218417 UTC**. `Published.json` and `FinalHandoff.md` are the current publication records; earlier branch-preparation statements are historical. The initial publication snapshot is preserved in `Published-submitted.json`; the current record additionally establishes full official acceptance.

## Full official acceptance and prepared body update

[Run 46211648163](https://github.com/lefttosolve2/open-math-agents/actions/runs/46211648163), job **141186486977**, accepted head `6bff965a41b49a7d51acee5ce4a0912e00986c16` at **2026-11-29T01:41:59.0218417Z**. `OfficialAccepted.log` ties the submitted head to the checked-out merge, identifies the canonical file, reports the official **1053 against 2531** shortening, and records:

```text
2026-11-29T01:41:59.0218417Z accepted - kernel accepted; axioms within propext, Classical.choice, Quot.sound
```

This is the full modified proof's own acceptance, beyond the narrower local inclusion check and the reused #43786 proof's prior acceptance. The candidate source is unchanged. No local compiler run, dependency build or download was performed to update this record.

`PRDescription-submitted.md` preserves the original public body. The revised `PRDescription-accepted.md` changes only the final validation bullet. The coordinator published it and verified an exact API match at **2026-11-29 01:48:43 UTC**, with unchanged source head and the PR open and unmerged. Current `PRDescription.md` mirrors that verified public body.
