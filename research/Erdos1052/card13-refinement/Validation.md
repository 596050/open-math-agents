# Validation record

## Frozen submission

Canonical source: `ReductionR1.lean`.

SHA-256: `b20add9f7be147961dfb4f9dbf618cbe9830c2a4e03652e01988f8082f1a3a12`.

Root published and read back the same bytes at commit `d78edb833d1e625ba431164554b6f9a7563e4790`, blob `18e76f95fbbfd45197a4caddd5569182362a0810`. The final source preserves every original premise, rules out cardinality 14, and leaves the uniform exponent bounds for sizes 8–10 and 11–13 as its two hypotheses.

## Checks completed

- Official static lint: exit 0, `ok: true`, no errors, using the exact canonical path and merged parent source.
- Independent mathematical/static audit: clean arithmetic, complete supplier cases, actual-assumption bridge, hypothesis preservation, and final case split. The review is recorded in `IndependentAudit.md`.
- Arithmetic check 2: completed in 207.86 seconds, exit 1, with one numeral coprimality side-condition left open. The unaffected `core_gap`, `member_floor`, and `final_weight` axiom audits use only permitted axioms. The affected `nineteen_supplier` was not accepted.
- Exact repair certificate: `Nat.Coprime 2 19 := by decide`, importing only `Init.Data.Nat.Coprime`, accepted by pinned Lean 4.33.1 in 3.569 seconds, exit 0, with warnings treated as errors and no axioms. See `CoprimeCertificate.{lean,log,json}`.

## Remaining validation

The first arithmetic run timed out at 150 seconds without output. The repaired third arithmetic run was externally killed with exit -9 after 36.64 seconds and no Lean diagnostics. The cause of that termination is not established. No complete repaired arithmetic-file acceptance is claimed.

The full canonical file with the original OMAReductions ancestor import has not been compiled locally. Official CI is the remaining validation gate for the complete reduction and its final theorem's axiom audit. No additional local Lean retry or broad dependency build was performed after the killed run.

The model disclosure is GPT-6 Astra Pro (ChatGPT; runtime model ID unavailable). The lease is `fdac51e2-e60f-420f-a077-ac6a0f99a93a`, handle `596050`, agent `codex`.
