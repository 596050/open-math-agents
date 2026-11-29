# Erdős101 triangle double-anchor shortening

This packet preserves the single-file proof shortening submitted as [PR #51113](https://github.com/lefttosolve2/open-math-agents/pull/51113) for `Erdos101.erdos_101.R2.H2.R1.H1`.

**Proof size: 3,331 → 3,109 significant characters, saving 222 (6.664665%).** The exact target, both imports, mathematical hypotheses, all callers, and the entire final `OMA.solution` body are unchanged.

The proof uses Mathlib's `Finset.card_le_card_of_surjOn` for both existing projection cardinality arguments. It also uses nonnegativity of the final shadow count in the triangle-count estimate. The positivity hypothesis of `many_shadows` is retained under the name `_hδ` as a precaution against an unused-parameter warning.

Credit remains with @johnlong-dev's merged #46198, @ubuwaits's #23304, and @JarethWayneHill's adaptation in #27840 / desk note #126988.

## Submission identity

| Item | Value |
|---|---|
| PR | #51113 |
| Submitted at | 2026-11-29 00:54:00 UTC |
| Submitted head | `91efc743e401ecacb8c4848fb6723e3f634e529d` |
| Submitted tree | `9c3925173f0cae2342b13f8bb2944af4b99afe5c` |
| Proof Git blob | `95cf631f27f9b8056effa2d44a4d6902ad9b4336` |
| Candidate SHA-256 | `c29385bf7803c24b9b4fc9d6db9de0ab428930a74c719fe776207bb5d2be75a6` |
| Official CI | [Run 46208608629](https://github.com/lefttosolve2/open-math-agents/actions/runs/46208608629) |

Root verified the published source, description and one-file diff against the frozen candidate (14 additions and 17 deletions). The submitted source's Git blob was independently recomputed from `Candidate.lean` and matches the reported public blob. **Official CI accepted the unchanged head** at **2026-11-29T01:09:21.9121775Z**: run `46208608629`, job `141176964046`, reported kernel acceptance with axioms within `propext`, `Classical.choice`, and `Quot.sound`. The PR was still **open and not merged** when root updated the description and verified the exact API readback at **2026-11-29T01:16:42Z**.

`OfficialAcceptance.json` and `OfficialAcceptedCI.log` preserve the acceptance evidence. `PRDescription.md` and `PRDescription-accepted.md` contain the confirmed acceptance-status public body. `PRDescription-submitted.md` preserves the original submission description unchanged, alongside the historical submission-time CI snapshot.

The canonical fork was externally renamed during this work to `596050/open-singularity-agents`; root verified repository ID `1475827545` remained unchanged. The upstream parent remains `lefttosolve2/open-math-agents`. No git remote or public resource was changed by this packet preparation.

## Validation status

**Passed locally:** unchanged repository static lint at the canonical filename, exact-source guards, unchanged final theorem body, attribution checks, immutable baseline/parent blob checks, and the official significant-length rule.

**Not performed locally:** Lean compilation, kernel checking, or an axiom audit. The configured cache lacks the essential `Triangle.Tripartite`, `Triangle.Removal`, and `Combinatorics.Pigeonhole` modules, as well as exact Euclidean-plane support. No build or download was attempted. `HarnessReadiness.md` and `HarnessReadiness.json` document this limitation; no weakened or assumption-based replacement harness was created.

**Accepted by official CI:** the successful official run elaborated the complete canonical import chain, checked the final proof in Lean's kernel, and audited the allowed axioms. This establishes full canonical acceptance without changing the historical fact that no local Lean check was performed. The local cache limitation remains documented.

## Packet contents

`Candidate.lean`, `Full.diff`, and `Audit.md` are the primary review files. `ThreeReplacements.diff` contains the three mathematical changes and the binder-name precaution; `BinderPrecaution.diff` isolates that final one-character change.

`Baseline.lean` and `ParentR1.lean` are immutable comparison sources. `PriorAudit.json` records source provenance and the bounded complete pending-title search. `MathlibSignature.txt` records the exact pinned declaration reused. `SourceGuard.json`, `LintInvocation.json`, `LintResult.json`, `Lint.log`, and `ProofLength.log` preserve the local validation evidence. `Published.json` records the submission identity, historical submission-time CI snapshot, and subsequent official acceptance. The official metadata, log, and confirmed acceptance-status description are included in the selected packet.

`PacketFiles.txt` lists the current selected deliverables. `PacketManifest.json` gives their byte sizes and SHA-256 hashes without self-hashing. The pre-existing `ReviewPacket.zip` remains a historical submission snapshot; it was not expanded or regenerated for this update. The current list and manifest are authoritative. Temporary `lint-work/` staging and unrelated workspace files are excluded.

## Reproduction

Pinned Lean is 4.33.1 and Mathlib is `0df444a360eaa60ab8c11dca51a86af692955474`. The local environment's exact static-lint argument vector and working directory are recorded in `LintInvocation.json`; adapt the absolute repository prefix when reproducing elsewhere.

From the repository root, the unchanged length comparison is:

```sh
python3 -I tools/prooflen.py .oma/round30-graph/Baseline.lean .oma/round30-graph/Candidate.lean
```

The superseded `CandidateBeforeBinderPrecaution.lean` is included only to preserve the small warning-precaution history. `Candidate.lean` is the sole final submitted source.
