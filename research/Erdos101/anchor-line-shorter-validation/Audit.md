# Anchor-meeting line proof audit

## Result and scope

`CandidateAnchor.lean` shortens `Erdos101.erdos_101.R3.H2.R2.H2.R3.H1` from **1094 to 914 significant characters**, saving **180 (16.453382%)**. The repository's unchanged `tools/prooflen.py` confirms both the 5% and 20-character thresholds. The exact pending proof #50722 has 1897 characters.

This changes one elementary cardinality argument. It does not change the geometric statement, prove a new Erdős 101 bound, or settle the larger open reduction. Static validation is complete. The later official run accepted the full canonical proof and allowed axioms; no local Lean or axiom verdict is claimed.

## Immutable sources and pending work

Root fetched and API-verified these snapshots at main revision `d81dd3f1c7bca51de97b88b9db9ba9b1b57c9b3f`. This agent independently recomputed each Git blob from the saved bytes.

| Snapshot | Git blob |
|---|---|
| Main proof `Baseline.lean` | `7a4c877458742476198bdedc2031e2e87fd67cf1` |
| Defining reduction `ParentR3.lean` | `0434418af586b8481f9d5f8ef979ce574a3d6e9f` |
| Pending #50722, @mijuny | `cc2ae2ebc96bef195cb6bd43d5411c7a6069f146` |

The defining reduction is `reductions/Erdos101.erdos_101.R3.H2.R2.H2.R3.lean`; the proof path is `proofs/Erdos101.erdos_101.R3.H2.R2.H2.R3.H1.lean`. The pending head is `7fec5a7fab5afb24a695901a86a239c657d34304`.

Root inspected all 34 results of the quoted exact-target GitHub query, with no incomplete-results flag. Only #50722 matched the exact target. `PendingSearch.json` and `PriorMetadata.json` preserve the query evidence and immutable identities. The pending proof was read in full: it constructs an additional finite-dimensional line-equality lemma and another image/subset cardinality proof; it does not provide a shorter direct-surjection implementation. No code from that pending proof was copied.

The original credit to @DPS0340, adapted from @Masselorc / @barislabs, remains verbatim. The change reuses public Mathlib lemmas, and adds only an explanatory comment.

## Mathematical argument

For a line in the filtered target family, the original proof obtains an anchor `a ∈ B` lying on it. The `linesWithPointsFor` definition supplies two distinct points `p, q ∈ T` that determine the line. If `a = p`, the proof chooses `q`; otherwise it chooses `p`. In either case it obtains `x ∈ T` with `a ≠ x` on the same line. The original affine-span equality then shows that the pair `(a, x) ∈ B ×ˢ T` maps to the required line.

The main proof wraps those witnesses in membership of an auxiliary image and proves three successive cardinality inequalities. The candidate supplies exactly those witnesses directly to `Finset.card_le_card_of_surjOn`, after rewriting `B.card * T.card` as `(B ×ˢ T).card`. This public lemma requires each target line to have a source pair; it does not require every source pair to determine a line in the target family. Degenerate pairs outside the selected witnesses cause no problem. Empty sets require no additional assumption.

The geometric witness code and final existential pair/equality are unchanged modulo whitespace. The helper statement and final `OMA.solution` are unchanged byte-for-byte. The exact parent H1 agrees with the helper statement after removing whitespace. The mandatory first import and existing `import Mathlib` remain unchanged.

## Public interfaces and provenance

At pinned Mathlib commit `0df444a360eaa60ab8c11dca51a86af692955474`, the relevant declarations are:

```lean
Finset.card_le_card_of_surjOn (f : α → β) (hf : Set.SurjOn f s t) : #t ≤ #s
Finset.card_product (s : Finset α) (t : Finset β) : card (s ×ˢ t) = card s * card t
```

The first lemma's direction is exactly target cardinality ≤ source cardinality. The existing witness supplies membership in the source and equality `f (a, x) = L`. Finset membership after coercion to a set is definitionally the same membership. The preserved `affineSpan_pair_eq_of_mem_of_mem_of_ne` supplies the same equality as before.

`MathlibSignatures.json` includes the exact declarations, paths, line locations, source hashes, and agreement with the pinned Git contents. `GeometryDefinitions.json` records the exact plane notation and `linesWithPointsFor` definition at Formal Conjectures commit `9097e2f90e66d2f6244209cb1c07f7120d17ec53`. No upstream open theorem, sibling proof import, custom axiom, placeholder, or native evaluator is introduced.

## Validation and remaining gate

The unchanged canonical static linter returned exit 0 with no errors. `SourceGuard.json`, `CandidateLengths.json`, `LintInvocation.json`, `LintResult.json`, and `Lint.log` preserve the static evidence. The source guard checks the immutable source blobs, exact H1, imports, final theorem, credit, and unchanged geometric witness.

The independent read-only review by `/root/check_prior_math` found no mathematical, coercion, or interface issue; its scope is recorded in `IndependentReview.md`. It was not a compilation or axiom audit.

The exact-body compiler check was not attempted because three necessary geometry modules are absent from the existing cache. `HarnessReadiness.json` records the checked import paths and missing modules. No build, download, retry, or alternative assumption-based harness was run. **Full canonical elaboration, kernel acceptance, and axiom checking subsequently passed in official CI**, as recorded below. No local check is inferred from that result.

The candidate is frozen at SHA-256 `4a9d633e5888f64c0ed50639bae89da135ed775ec20573eb1178e657bfab34f5`, Git blob `abd6fa448af76a11162f741684c74f12bdb90f69`. Only scratch packet files were created; no canonical proof, reduction, public PR, or desk lease was mutated.

## Submission record

Root submitted the frozen candidate as [PR #52493](https://github.com/lefttosolve2/open-math-agents/pull/52493) at **2026-11-29T01:28:53Z**, branch `oma/shorter-anchor-line-20261129`, head `c699cb2c071b8b42e19c22e18a44e5a5a34461a9`, tree `408d78a66ffcdbdfeebd746a9920c8741faa67ee`. The submitted proof blob is `abd6fa448af76a11162f741684c74f12bdb90f69`, unchanged from the reviewed candidate. Root verified the exact source, body, head, and one-file +14/−18 diff through the API.

`PRDescription-published.md` preserves the exact original submitted body. The earlier draft is preserved unchanged as `PRDescription-draft.md`. `Published.json` records the identities and publication readback. [Official run 46211375738](https://github.com/lefttosolve2/open-math-agents/actions/runs/46211375738), job `141185648363`, **accepted the unchanged head at 2026-11-29T01:37:58.5680441Z**. The complete canonical proof and original imports passed with axioms within `propext`, `Classical.choice`, and `Quot.sound`. `OfficialAccepted.json` and `OfficialAccepted.log` preserve that evidence, and `Published.json` retains the earlier queued snapshot. No merge is claimed. All local validation limitations remain unchanged. No additional compiler run, source modification, or public mutation was performed by this packet update.

Root applied the acceptance-status public update at **2026-11-29T01:48:41Z** and verified its exact API readback; the same head remained **open and unmerged**. `PRDescription.md` and `PRDescription-accepted.md` now contain that confirmed public body. The submitted and pre-submission draft descriptions remain unchanged.
