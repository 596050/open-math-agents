# Polynomial tower evaluation: bounded shortening audit

## Result

Target: `Erdos101.erdos_101.R1.H2.R1.H2.R3.H1`, the finite intersection bound for two non-associated irreducible plane curves of bounded total degree.

`CandidateTowerEval.lean` replaces only the proof of the private `tower_eval` helper with existing Mathlib evaluation identities. The equivalence definition, helper statement, all subsequent declarations, exact target, and all three imports are unchanged. The coefficient-degree bounds, resultant argument, root-counting argument, and final geometric proof are preserved verbatim. A source guard also checks equality of all remaining significant code after substituting the one helper declaration.

Official proof-length measurements: **7088 → 6538**, saving **550 significant characters (7.759594%)**. The sole exact pending competitor has **13416**. Both shortening thresholds are satisfied without any renaming or whitespace-only changes.

The exact changed helper passed its only local Lean check. The full canonical proof and original imports have since passed official CI at the exact submitted head; details and the saved acceptance log are recorded below.

## Immutable sources and prior work

The source snapshot is upstream main `9d02ee9041028415724fb831eff52732f13dfba9`.

| Source | Provenance | Git blob |
|---|---|---|
| `Main3.lean` | Merged #46838, @mijuny | `b7a594e6bb01ee066833b8adc2126247ccbbde0d` |
| `Parent101.lean` | Exact defining reduction | `fc648c015d5c547eb661cfd62423b92522e4b6e1` |
| `Pending43775.lean` | @DPS0340; head `e2d1bf7c2bdc1b505caec05ab7507cb6c4be8fc3` | `14e0bd7ff5c4c8d00e0e8e8d04fe8f4fc580aa2b` |

The candidate retains the original description of the resultant approach and adds explicit credit to @mijuny and to @DPS0340's earlier resultant approach in #43775. No code from the pending proof is used.

Exact-target GitHub searches used `repo:lefttosolve2/open-math-agents is:pr is:open "Erdos101.erdos_101.R1.H2.R1.H2.R3.H1" in:title`, with `per_page=100`. The initial query returned 80 fuzzy matches; the final query returned 86, both with `incomplete_results: false`. Explicit target filtering found only #43775. Its head was separately read back unchanged. `PendingSearch3.json`, `FreshPending.json`, and `Metadata.json` preserve the search and immutable source information.

The unrelated submitted targets #50894, #51113, #50269, and #48694 were excluded. In particular, #51113 is the double-anchor Erdős 101 target, a different theorem from this intersection bound.

## Substitution and scope

The original helper proves evaluation compatibility by explicitly constructing a composite ring homomorphism and checking its action on constants and the two polynomial variables. This duplicates evaluation properties already proved in `Mathlib.Algebra.MvPolynomial.Equiv`.

The replacement first applies `MvPolynomial.eval₂_const_uniqueAlgEquiv` to identify evaluating the one-variable polynomial image with evaluating the corresponding one-variable multivariate polynomial. `Polynomial.map_map` combines the coefficient maps. `MvPolynomial.eval_eq_eval_mv_eval'` then evaluates the `finSuccEquiv` image. An explicit equality between `Fin.cons y (fun _ : Fin 1 => x)` and `![y,x]` finishes the unchanged statement.

The new proof uses no additional assumptions. It introduces no axiom, placeholder, unsafe declaration, or native decision procedure. Both MvPolynomial identities are public declarations in the same module that already supplies the original `finSuccEquiv`, so the canonical imports need no change. `MathlibSignatures.json` records the two identities, map composition, and the polynomial algebra equivalence at pinned Mathlib commit `0df444a360eaa60ab8c11dca51a86af692955474`, with source bytes checked against that Git revision.

## Validation

Frozen candidate SHA-256: `8b2e1b08df46b3b6dad49990902cf9459037cc4575e8564062eaf5b11cb16f8a`.
Candidate Git blob: `0a06ff936916fa05022d0174ffda8668107ed13a`. UTF-8 bytes: 8743.

`TowerEvalCheck.lean` contains the exact unchanged `towerEquiv` definition and complete changed `tower_eval` declaration, copied verbatim from the candidate. Its only imports are the already cached `Mathlib.Algebra.MvPolynomial.Equiv`, `Mathlib.Data.Real.Basic`, and `Mathlib.Tactic.FinCases`.

Its sole run passed with pinned Lean 4.33.1, `-j1 -M2048 -DwarningAsError=true`, `LEAN_NUM_THREADS=1`, and a hard 240-second limit: **exit 0 in 16.480 seconds**, ending at **2026-11-29T01:00:51.454658Z**. The `tower_eval` axiom audit lists only `propext`, `Classical.choice`, and `Quot.sound`. Harness SHA-256: `2ba21ef1355a9f9bb5da6ac58e338592d26ed5d128dda858438aee69a3ce65f0`. Command, environment, result, and output are in `Check-command.json`, `CheckResult.json`, and `Check.log`.

Static canonical lint also passed in an isolated proof path with the exact defining parent. `SourceGuard.json` records the unchanged statement, imports, remaining proof code, and exact helper extraction. `Candidate.diff` contains the full change. No build, dependency download, compiler retry, or public mutation occurred.

The isolated check validates the replaced helper. It does **not** compile the full resultant proof or its canonical ancestor chain. That separate full-file validation has now been completed by official CI, as recorded below.

## Other bounded inspections

Merged #46188 (`Erdos396.erdos_396.R1.H2.R1.H3.R3.H2`) has 17428 significant characters. Its best exact pending proof, #48344, has 10010; #43417 has 17860. Small library substitutions in main would not compete with the stronger pending proof, so none was attempted.

Merged #46010 (`Erdos396.erdos_396.R4.H1`) has 226 significant characters and already directly composes the Catalan divisibility theorem with the prime-power factorization characterization. Its exact pending #50385 has 372. No substantive further simplification was identified, and no cosmetic edit was proposed.

These are three bounded source inspections, not an exhaustive claim about all event proofs. Root owns final fresh-main verification and any submission.

## Publication status

Root submitted the unchanged candidate as [PR #52005](https://github.com/lefttosolve2/open-math-agents/pull/52005) at **2026-11-29T01:14:48Z**, head `700f36c4a81723bc9ca0336027068f5e69ca19a3`, proof blob `0a06ff936916fa05022d0174ffda8668107ed13a`. The one-file diff has 15 additions and 26 deletions. Root verified the exact source, diff, and public body; the existing `PRDescription.md` is unchanged, with only GitHub trailing-newline trimming ignored by the body guard.

[Official run 46210270733](https://github.com/lefttosolve2/open-math-agents/actions/runs/46210270733) was initially queued at the 01:18 UTC snapshot, preserved in `Published-submitted.json`. Its check-proof job **141182195224** subsequently accepted the complete canonical file at **2026-11-29T01:26:36.9634494Z**, with only `propext`, `Classical.choice` and `Quot.sound`. No new merge confirmation was obtained. `Published.json` records the accepted current status and retains the earlier queued snapshot as history. The successful isolated local check and its narrower scope remain exactly as recorded above; no further local compiler run, build or download was performed.

## Official acceptance evidence and description update

`OfficialAccepted.log` contains the checked-out merge description with submitted head `700f36c4a81723bc9ca0336027068f5e69ca19a3`, the exact canonical proof path, the official shortening result **6538 against 7088**, and this final verdict line:

```text
2026-11-29T01:26:36.9634494Z accepted - kernel accepted; axioms within propext, Classical.choice, Quot.sound
```

`OfficialAccepted.json` identifies run 46210270733, job 141182195224 and the same submitted head. These saved records were supplied by the coordinator; this update inspected them locally and did not request another run. The candidate SHA-256 and Git blob still match the frozen submission.

`PRDescription-submitted.md` preserves the original body. The revised `PRDescription-accepted.md` changes only the final validation bullet to report the full official check. The coordinator published it and confirmed an exact API match at **2026-11-29 01:37:15 UTC**, with unchanged source head and the PR open and unmerged. `PRDescription.md` now mirrors that verified public body.
