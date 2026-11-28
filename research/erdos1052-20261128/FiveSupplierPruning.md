# Six remaining large suppliers in the sole-5 branch

This helper refines the finite supplier list in **H4 of @mattdorman's PR #44346**. It removes ten of the sixteen listed primes, leaving

$$
\{113,167,191,227,239,311\}.
$$

The result uses the reduction's existing successor-closure, residue, square-divisibility, and valuation-budget facts. It is a finite structural implication. It does not prove a uniform bound on the exponent of 2, discharge H4, or solve Erdős 1052.

Source of the existing framework: [PR #44346 at commit c1a5bc56](https://github.com/mattdorman/open-math-agents/blob/c1a5bc56d2e2891e3dc612068e6780fba3481fe2/reductions/Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H2.R1.H2.R1.H1.R1.H2.R2.lean). Its [official check](https://github.com/lefttosolve2/open-math-agents/actions/runs/46194330036/job/141132023092) records kernel acceptance with the three permitted axioms at 22:10:30 UTC on 28 November 2026. The reduction was still open and unmerged when inspected. The new helper does not import that pending reduction.

## Assumptions and conclusion

Let `Q` be a finite set of natural numbers and let `q₃ ∈ Q` belong to the original list

$$
\{101,113,131,137,149,167,173,191,227,239,257,263,281,293,311,317\}.
$$

The helper retains these premises explicitly:

- `19 ∈ Q`.
- If `p ∈ Q` and an odd prime `c ≠ 5` divides `p + 1`, then `c ∈ Q`.
- If `p ∈ Q`, `p ≠ 3`, and `p ≠ q₃`, then `p % 3 = 1`.
- For `p ∈ Q`, no odd prime square other than a power of 5 divides `p + 1`.
- The total 5-adic contribution satisfies `∑ p ∈ Q, (p + 1).factorization 5 ≤ 2`.

It concludes that `q₃` lies in the six-element set above. The exception for **3 itself** in the residue premise is essential: the intended residual prime set contains 3.

## Ten exclusions

| Candidate `q₃` | Forced arithmetic | Contradiction |
| --- | --- | --- |
| 101 | `17 ∣ 101 + 1` | 17 is 2 modulo 3 and differs from `q₃` |
| 131 | `11 ∣ 131 + 1` | 11 is 2 modulo 3 and differs from `q₃` |
| 137 | `23 ∣ 137 + 1` | 23 is 2 modulo 3 and differs from `q₃` |
| 173 | `29 ∣ 173 + 1` | 29 is 2 modulo 3 and differs from `q₃` |
| 263 | `11 ∣ 263 + 1` | 11 is 2 modulo 3 and differs from `q₃` |
| 281 | `47 ∣ 281 + 1` | 47 is 2 modulo 3 and differs from `q₃` |
| 317 | `53 ∣ 317 + 1` | 53 is 2 modulo 3 and differs from `q₃` |
| 257 | `43 ∣ 257 + 1`, then `11 ∣ 43 + 1` | Successor closure forces the forbidden prime 11 |
| 293 | `7² ∣ 293 + 1` | Violates the odd-square exclusion |
| 149 | `v₅(149 + 1) = 2`, while `v₅(19 + 1) = 1` | The two distinct terms already exceed the budget of 2 |

Every prime, divisibility, residue, and valuation calculation in the helper is checked through ordinary Lean proof terms. No numerical search bound on the exponent of 2 is used.

## Applying the helper to the existing reduction

In PR #44346, `P` is the set of simple odd primes and

$$
Q=P\setminus\{79,157,313\}.
$$

The forced chain comes from `5⁴ + 1 = 2 · 313`, followed by `313 + 1 = 2 · 157` and `157 + 1 = 2 · 79`. The existing `strip_f3` and `stripped_five_budget` supply the residual balance and budget. The original `facts` machinery supplies successor closure and the square exclusion; `forced_f3_and_saturation` prevents an erased chain prime from being supplied again by a member of `Q`.

The H4 residue condition is stated for prime divisors of the original unitary perfect number. Its application to `Q` must retain the exclusions for 3 and the designated supplier. Membership of 19 and the supplier in `Q` follows from their divisibility and their distinctness from the erased primes.

These are the interfaces needed to replace H4's sixteen-element list with the six-element list. A combined import-and-adapter proof for the actual unitary perfect number is a separate obligation; the standalone helper keeps that boundary visible.

## Remaining scope

This pruning leaves all six H3 candidates unchanged:

$$
\{23,29,41,47,59,83\}.
$$

The local hypotheses alone also admit finite residual sets for each of the six retained H4 candidates. For `q₃ = 113, 167, 191, 227, 239`, take `Q = {3, 7, 19, q₃}`; for `q₃ = 311`, take `Q = {3, 7, 13, 19, 311}`. The same four-element construction works for each H3 candidate. These are abstract models of the local premises, not unitary perfect numbers. They were checked independently from the Lean pruning proof. Further exclusions therefore need additional information from the global balance, the seed, or the Graham product estimates.

The current desk assignment ending `.H1.R3.H1` is the branch with `3 ∤ a`. It does not select just one of PR #44346's four hypotheses: all four belong to that same broader branch. The existing [merged PR #39927](https://github.com/lefttosolve2/open-math-agents/pull/39927) supplies `5 ∤ a`, and the [merged PR #36612](https://github.com/lefttosolve2/open-math-agents/pull/36612) supplies the extra sieve needed to reach the older reduction's interface. The guide's older branch labels and theorem name should not be used in place of these source statements.

## Validation

The public theorem is `OMA.FiveSupplierPruning.high_supplier_mem_six` in [FiveSupplierPruning.lean](FiveSupplierPruning.lean).

The source check and a separate imported-module axiom audit both exited **0** in Lean **4.33.1**, using Mathlib commit `0df444a360eaa60ab8c11dca51a86af692955474` and Formal Conjectures commit `9097e2f90e66d2f6244209cb1c07f7120d17ec53`. The compiler used `-j 1 -M 2048 -DElab.async=false -DwarningAsError=true`. No dependency downloads or full builds were needed.

The axiom report is exactly:

```text
propext, Classical.choice, Quot.sound
```

The source contains no diagnostic commands, proof placeholders, custom axioms, or native-decision proofs. Its SHA-256 is:

```text
b0c7b31d799ed92b2ac75561b40fd094444cc995c295c920cdb5a02adcd880a8
```

These are local Lean and axiom checks of the standalone helper. They do not constitute an official acceptance of the desk target or a completed unitary-perfect-number adapter.
