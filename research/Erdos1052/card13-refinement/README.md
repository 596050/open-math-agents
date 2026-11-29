# Cardinality at most 13: submitted reduction and audit

This packet preserves the candidate submitted as [PR #49708](https://github.com/lefttosolve2/open-math-agents/pull/49708), head `d78edb833d1e625ba431164554b6f9a7563e4790`. The exact canonical file is included as `ReductionR1.lean`. Its SHA-256 is `b20add9f7be147961dfb4f9dbf618cbe9830c2a4e03652e01988f8082f1a3a12`, and its published Git blob is `18e76f95fbbfd45197a4caddd5569182362a0810`. The published source and PR body were read back and verified.

## Mathematical scope

The parent #42046 restricts this unitary-perfect-number branch to 8–14 repeated odd primes and assumes 7927 is simple. The candidate sharpens the upper limit to 13. It combines the nine forced simple primes, a new lower bound 2497 for every additional simple prime, the cardinality-dependent lower bound on repeated primes, and a sharpened supplier-of-19 bound 94885. With d=17 the existing weighted product estimate becomes strictly less than 2, contradicting the unitary balance at cardinality at least 14.

The two residual hypotheses preserve all original assumptions and ask for uniform bounds on the binary exponent separately for cardinalities 8–10 and 11–13. These bounds remain open. The candidate is a cardinality refinement and reduction; it does not solve Erdős #1052.

The weighted argument, supplier uniqueness restrictions, and smooth budget come from @CBaquero's merged [#42046](https://github.com/lefttosolve2/open-math-agents/pull/42046), with its credited notes 196428, 196332, and 197542. Derivation.md and IndependentAudit.md explain the new steps and the exact original-target bridge.

## Validation status

Static lint passes under the exact canonical path. Independent mathematical and source review confirms the supplier case coverage, the actual-target hypotheses, the unchanged parent import, and the two-case final implication.

The completed narrow arithmetic attempt kernel-checked core_gap, member_floor, and final_weight with allowed axioms. It reported one unsolved numeral coprimality side-condition in nineteen_supplier. The repair `(by decide : Nat.Coprime 2 19)` was checked separately under the core import Init.Data.Nat.Coprime: exit 0 in 3.569 seconds, warnings as errors, and no axioms. The repaired full arithmetic attempt was externally killed without diagnostics. Therefore this packet does not claim that the complete repaired arithmetic file or the complete original ancestor import passed locally.

Official [run 46205620491](https://github.com/lefttosolve2/open-math-agents/actions/runs/46205620491) was queued at the snapshot in Published.json. Its full-file verdict is the remaining acceptance gate. Validation.md and the preserved check records distinguish completed, failed, timed-out, and interrupted checks.

## Handoff and reproduction

The desk accepted terminal note #239054, explicitly a submitted-candidate handoff with CI pending. The lease was released with reason reduced after submission. FinalHandoff.md and the response records preserve that closeout.

Use the repository's checker on the canonical path from CanonicalPath.txt in a checkout with pinned Lean 4.33.1, formal-conjectures `9097e2f90e66d2f6244209cb1c07f7120d17ec53`, and Mathlib `0df444a360eaa60ab8c11dca51a86af692955474`. The canonical source retains its required parent import. Card13Arithmetic.lean is the separate narrow harness; CoprimeCertificate.lean is only the independently accepted repair certificate.
