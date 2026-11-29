# Erdős 396: shorter refined carry criterion

This packet preserves the single-file proof shortening submitted as [PR #50269](https://github.com/lefttosolve2/open-math-agents/pull/50269) for `Erdos396.erdos_396.R1.H2.R3.H1`.

**Proof size: 2235 → 1988 significant characters, saving 247 (11.051454%).** The canonical import and target are unchanged, as are the carry calculation and the argument that a prime larger than `k` divides at most one of the consecutive factors.

The two simplifications reuse existing Mathlib declarations:

- `Nat.descFactorial_pos` replaces a local nonzeroness induction.
- `Nat.descFactorial_eq_prod_range` and `Nat.factorization_prod_apply` replace a local factorization-sum induction. The required nonzero-factor condition follows directly from `i < m ≤ n`.

Credit remains with @edzhuang for the merged proof #45114. The candidate additionally acknowledges @DPS0340's #42620 as an earlier direct product-factorization argument. This is a proof-maintenance contribution to a sufficient criterion; the remaining witness-existence step and full Erdős 396 conjecture are not solved here.

## Submission identity

| Item | Value |
|---|---|
| Candidate file | `CandidateFactorial.lean` |
| Candidate SHA-256 | `5577524f79557a27c42fb9157db8d08c817e1d507ea540c0a89f1460324f0001` |
| Candidate size | 3696 UTF-8 bytes, with one final newline |
| PR | #50269 |
| Submitted head | `bffeb065c42e0b988426ebac898d00848e018ce4` |
| Submitted Git blob | `f7ec985bdde54ea2c728611428745820bed14b74` |
| Official CI | [Run 46206648271](https://github.com/lefttosolve2/open-math-agents/actions/runs/46206648271) |

Root verified the published source and single-file diff against the frozen candidate. **Official CI accepted the unchanged head** at 00:44:52.4632561 UTC on 29 November 2026. Run `46206648271`, job `141170779464`, reported kernel acceptance with axioms restricted to `propext`, `Classical.choice`, and `Quot.sound`, and independently confirmed 1988 versus 2235 significant characters. **The PR was still open and not merged** at root's API readback at 00:52:51 UTC. `OfficialAcceptance.json` and `OfficialAcceptedCI.log` preserve the acceptance evidence.

## Validation status

**Passed locally:** the unchanged repository static linter, the exact parent-H1/source-body guards, preservation of the two unaffected helper proofs, and the official significant-character count. Main and both exact pending competitors were freshly read back; neither pending proof was shorter than main.

**Local kernel result unavailable:** one narrow check was started with Lean 4.33.1, `-j1 -M1536 -DwarningAsError=true`, and a 240-second limit. The execution environment became unavailable before its final result was observed. After recovery, its log remained empty and no `CheckResult.json` existed. No successful kernel check, axiom output, timeout exit code, or Lean rejection is inferred. No compiler retry was made.

**Accepted by official CI:** the successful official run compiled the complete canonical proof through its original parent import and audited the final theorem. The canonical import chain was not built locally, and the interrupted local check remains incomplete. `LocalCheckStatus.json` and `Published.json` keep that local history separate from the established official acceptance.

## Packet contents

- **Submission and review:** `CandidateFactorial.lean`, `Candidate.diff`, `Audit.md`, `README.md`, `Published.json`, and the actual accepted-status description in identical `PRDescription.md` and `PRDescription-accepted.md` copies.
- **Official acceptance:** `OfficialAcceptance.json` and `OfficialAcceptedCI.log`.
- **Immutable comparison sources:** `OriginalFactorial.lean`, `ParentR3.lean`, `Pending42620.lean`, `Pending45070.lean`, `PriorAudit.json`, `FreshReadback.json`, and `FreshHeads.json`.
- **Local evidence:** `Lengths.json`, `SourceGuard.json`, `LintResult.json`, `MinimalCheck.lean`, the empty `MinimalCheck.log`, `check-command.json`, and `LocalCheckStatus.json`.
- **Recorded reproduction scripts:** `prepare_check.py` and `run_check.py`.

`PacketFiles.txt` lists the selected files for publication. `PacketManifest.json` gives their byte sizes and hashes; it does not hash itself. Temporary lint staging and any unrelated workspace files are excluded.

## Reproduction notes

The pinned dependencies are formal-conjectures `9097e2f90e66d2f6244209cb1c07f7120d17ec53`, Mathlib `0df444a360eaa60ab8c11dca51a86af692955474`, and Lean 4.33.1.

The scripts preserve the original `.oma/round29-shorter` workspace layout. `prepare_check.py` regenerates the candidate from the immutable original and the recorded proposal, checks the pre-attribution hash, creates the exact-H1 narrow harness, measures proof size, and runs static lint in isolated staging. `run_check.py` records and invokes the bounded command; its historical absolute toolchain and `LEAN_PATH` locations are in `check-command.json` and must be adapted in a different checkout. The script remains in the packet for reproducibility, and was not rerun after the interruption.

The repository's normal CI has verified the canonical proof with its actual parent reduction imports. The narrow local harness remains an incomplete supporting check; no local success is inferred from the official acceptance.
