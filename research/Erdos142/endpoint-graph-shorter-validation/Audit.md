# Endpoint-graph proof shortening: independent-review packet

## Exact target and path

Target: `Erdos142.erdos_142.variants.lower.R1.H2.R3.H1.R1.H1.R3.H2`.

Canonical path: `proofs/Erdos142.erdos_142.variants.lower.R1.H2.R3.H1.R1.H1.R3.H2.lean`.

The theorem type remains exactly `OMA.R_Erdos142_erdos_142_variants_lower_R1_H2_R3_H1_R1_H1_R3.H2`. It extracts a progression-free subset with the same full ordered progression-count inequality. The entire `OMA.solution` endpoint/reversal proof is byte-for-byte unchanged.

This path does **not** overlap either existing locally edited proof:

- `proofs/Erdos142.erdos_142.variants.lower.R1.H2.R2.H2.lean`
- `proofs/Erdos142.erdos_142.variants.lower.R2.H2.lean`

Both existing edited files were hashed before and after materialization and remained byte-for-byte unchanged. Their sizes and hashes are recorded in `SourceGuard.json`. No canonical proof or reduction was written.

## Result and validation boundary

The unchanged official proof-length tool reports **`shorter 2634 2784`**: **150 significant characters saved (5.387931%)**. The unchanged repository static linter passed at the exact canonical filename, exit 0, `ok: true`, no errors.

**No local Lean compilation, kernel check, axiom audit, dependency build, or cache download was performed.** Independent source review was completed before publication. The later official run accepted the full canonical proof and its allowed-axiom audit; this does not change the historical local limitation. No local compiler process was started or occupied.

## Single substantive change

The original helper theorem `c` constructs an explicit equivalence between ordered adjacent pairs and graph darts, converts their cardinalities, and then uses the dart-to-edge count. The candidate instead uses the existing Mathlib theorem directly:

```lean
lemma two_mul_card_edgeFinset :
    2 * #G.edgeFinset = #(univ.filter fun (x, y) ↦ G.Adj x y)
```

It replaces the local equivalence and associated rewrite block with:

```lean
  have tt := card_filter_add_card_filter_not (s := univ) (fun u : V × V => G.Adj u.1 u.2)
  rw [← G.two_mul_card_edgeFinset, card_univ, Fintype.card_prod, ← sq] at tt
```

This establishes exactly the same counting identity: the number of ordered adjacent pairs is twice the number of undirected edges; together with ordered nonedges it equals the square of the number of vertices. The subsequent Turán estimate, clique-number zero case, modular reversal argument, and progression-free extraction are unchanged.

The pinned declaration is in [Mathlib/Combinatorics/SimpleGraph/DegreeSum.lean](https://github.com/leanprover-community/mathlib4/blob/0df444a360eaa60ab8c11dca51a86af692955474/Mathlib/Combinatorics/SimpleGraph/DegreeSum.lean). Its ambient assumptions are `[Fintype V]` and `[DecidableRel G.Adj]`, already present in theorem `c`. It adds no hypothesis. Its exact source and proof excerpt, line, path and source hash are in `MathlibSignature.txt`. The existing parent imports Mathlib, so the candidate requires no new import.

The candidate preserves the complete original attribution comment referencing #40778 and #43296, and adds a separate comment crediting @Louis454545's merged #46256 and identifying the reused theorem. `ProofChange.diff` isolates the single mathematical replacement. `Candidate.diff` also includes the attribution comment.

## Immutable source provenance

- Merged original: [PR #46256](https://github.com/lefttosolve2/open-math-agents/pull/46256), @Louis454545.
- Main snapshot: `46ababa5aa05db25f69060a7656db2d61d392016`.
- [Baseline proof](https://github.com/lefttosolve2/open-math-agents/blob/46ababa5aa05db25f69060a7656db2d61d392016/proofs/Erdos142.erdos_142.variants.lower.R1.H2.R3.H1.R1.H1.R3.H2.lean), Git blob `2586aca159d606b8fa3764e8901b3abbb4581cab`.
- [Direct parent](https://github.com/lefttosolve2/open-math-agents/blob/46ababa5aa05db25f69060a7656db2d61d392016/reductions/Erdos142.erdos_142.variants.lower.R1.H2.R3.H1.R1.H1.R3.lean), Git blob `7433c79f98c24e162ad79a7e245dd2b845477189`.
- Pinned Mathlib: `0df444a360eaa60ab8c11dca51a86af692955474`; Lean 4.33.1.

Materialized baseline, parent, and all pending sources were verified against their reported Git blob hashes. `ReplacementPlan.json` records the exact replaced text; reconstruction from the baseline was checked. `SourceGuard.json` verifies unchanged imports, theorem target, complete final theorem body, original attribution, and that the added attribution changes no significant code.

## Exact pending comparison

The bounded open-PR query returned 12 results with no incomplete-results flag. Literal-title matching yielded five exact-target submissions. All five current-head source snapshots were fetched and measured using the unchanged proof-length function:

| PR | Author | Current head at inspection | Significant characters |
|---|---|---|---:|
| [#44011](https://github.com/lefttosolve2/open-math-agents/pull/44011) | ChristFollower873461 | `512cd3b61437e158068ba2fc18b8b2ef58e3f0c4` | 2941 |
| [#43296](https://github.com/lefttosolve2/open-math-agents/pull/43296) | midnitefox | `e02b574ae00107a15a42d5b09bffddabcf836185` | 3253 |
| [#40778](https://github.com/lefttosolve2/open-math-agents/pull/40778) | Salofe | `de817d64b42b6ca0cee2590c350a5e2c51f7a14f` | 6393 |
| [#41749](https://github.com/lefttosolve2/open-math-agents/pull/41749) | DPS0340 | `c73afd8d21c04031215451d72bd3901c20234070` | 7731 |
| [#39585](https://github.com/lefttosolve2/open-math-agents/pull/39585) | sntntHb | `0cef4b43ba7cd0ce9dd34e1b34a1c0457fea9237` | 8725 |

All were longer than merged main (2,784). `PriorAudit.json` records the full query results, exact heads, blobs, counts and hashes. The matching `Pending<number>.lean` snapshots are included. This is the inspection-time result, not a claim about future submissions.

## Static-lint procedure

The linter ran from isolated `lint-work/` staging containing the candidate under its canonical filename, the immutable direct parent, and a symlink to the unmodified full catalog. Unrelated optional extra catalogs were omitted. No ancestor compilation was attempted.

The exact invocation, timestamps, duration, stdout, stderr and exit status are in `LintInvocation.json`; the parsed result is in `LintResult.json`. The executed linter's bytes were verified equal to `git show HEAD:tools/lint.py` and were not modified. Its SHA-256 is `c4cd5863af9ce1fb9f013e97fb3b21f751a33173fd1828dca526acc84700cd53`.

## Final source hashes

- Candidate.lean: `02c54b62a72c52fe344f2864066fb909d189896ab4bc07aeadf290ff6140f618`
- Baseline.lean: `70025b96425d5d7c5360721b6ad045014df9281fa40ad226e5d38ec5cd1cca20`
- Candidate before attribution comment: `44340d621cb416fdd376462fad35bc549fcd3f1f7de4c06f7e1349a08ce175b7`
- ParentR3.lean: `b1859aa28feb809570d18135dab9e174338217559c1320154e1e88c9522de26e`

Final candidate Git blob: `51df4afd77c683f182ca73184812c2c8c2daff89`.

## Authorized local-check preparation and cache result

After independent source review, root authorized one exact counting-block check (or the entire graph helper if available), with pinned Lean, `-j1 -M2048 -DwarningAsError=true`, a 240-second hard limit, and an axiom audit. The prerequisite inspection found neither `Mathlib.Combinatorics.SimpleGraph.DegreeSum.olean` nor `Mathlib.Combinatorics.SimpleGraph.Extremal.Turan.olean` in any configured LEAN_PATH directory. Therefore no compiler was launched. This is a cache blocker, not a Lean rejection, timeout, or successful kernel check.

`CountingCheck.lean` preserves the two changed lines verbatim and would conclude the exact ordered-edge/nonedge identity with `exact tt`; it contains the intended axiom-audit command. It is included as unexecuted reproduction material, not as evidence of acceptance. `CacheCheck.json` records the file-existence checks. `LocalCheckStatus.json` records the planned command, limits and precise not-started status. No successful local axiom output is asserted, and no `.olean` or local compiler log was fabricated. The subsequent official log is separate acceptance evidence.

The submitted `PRDescription.md` explicitly disclosed this limitation and required official CI for acceptance. The compiler lane remained free throughout that preparation; the later official acceptance is recorded below.
## Published revision and official acceptance

The coordinator submitted [PR #52045](https://github.com/lefttosolve2/open-math-agents/pull/52045) at **2026-11-29 01:15:51 UTC**, head `89ee5b2f9f104c5999583bc33274aa0df3e49aa4`, with the unchanged candidate Git blob `51df4afd77c683f182ca73184812c2c8c2daff89`. The source and body were verified by exact API readback; the PR changes one file with four additions and four deletions. These publication facts were supplied by the coordinator; the packet preparer rechecked the local source hash and Git blob.

[Official run 46210359152](https://github.com/lefttosolve2/open-math-agents/actions/runs/46210359152), job `141182463460`, **accepted the unchanged head at 2026-11-29T01:27:40.2621468Z**. The complete canonical proof and original imports passed Lean kernel checking, with axioms within `propext`, `Classical.choice`, and `Quot.sound`. `OfficialAccepted.json` and `OfficialAccepted.log` preserve the evidence. The earlier queued snapshot remains in `Published.json`. Local-check status is unchanged: the prerequisite compiled modules were absent, so no local compiler or axiom audit was started. The fork is `596050/open-singularity-agents` (repository ID 1475827545); its external rename does not change the source revision. Acceptance is not a merge claim.

The original submitted body remains unchanged in `PRDescription-submitted.md`. Root applied the acceptance-status public update at **2026-11-29T01:37:37Z** and verified its exact API readback against `PRDescription-accepted.md`; `PRDescription.md` now contains that same confirmed body. The unchanged head was **open and unmerged** at that update. No proof source, local check record, or existing archive changed in this metadata refresh.
