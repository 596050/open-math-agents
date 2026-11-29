# Logarithmic inversion of the conditional seed-product bound

The four theorems in `SeedLogInversion.lean` improve the final numerical inversion in the merged Erdős 1052 seed-factorization argument. The entire self-contained file passed pinned Lean 4.33.1 on its first check in **5.500 seconds**, with warnings treated as errors. All four exported theorems use only `propext`, `Classical.choice`, and `Quot.sound`.

**The assigned tail-product estimate remains open.** These theorems keep its bound as an explicit hypothesis; they do not prove that its uniform constant exists, and they do not prove a uniform exponent bound for unitary perfect numbers.

## Checked conclusions

All variables below are natural numbers, and `log2` means `Nat.log2`.

| Theorem in `Erdos1052SeedLogInversion` | Exact premises | Conclusion |
| --- | --- | --- |
| `power_budget_bound` | `a % 2 = 0`, `K ≤ 2^L`, and `2^a + 1 ≤ K*a*2^(a/2)` | `a < 4*L + 4` |
| `logarithmic_bound` | `a % 2 = 0` and `2^a + 1 ≤ K*a*2^(a/2)` | `a < 4*K.log2 + 8` |
| `fixed_cutoff_bound` | `a % 2 = 0` and `2^a + 1 ≤ ((2^(2*B!)-1)*C)*a*2^(a/2)` | `a < 8*B! + 4*C.log2 + 8` |
| `bound_from_seed_parts` | `a % 2 = 0`, `2^a+1 = small*tail`, `small ≤ (2^(2*B!)-1)*a`, and **`tail ≤ C*2^(a/2)`** | `a < 8*B! + 4*C.log2 + 8` |

Here `B!` denotes `B.factorial`. No positivity premise on `K` or `C` has been omitted: their zero cases make the corresponding positive seed inequality impossible. The final theorem preserves the seed factorization and both factor bounds as explicit arguments.

## Why the logarithmic bound follows

Write `a = 2*t`. The extra one in the seed inequality, together with positivity of `2^t`, gives

`2^t < K*a ≤ 2^(L+1)*t`.

If `a ≥ 4*L+4`, then `t ≥ 2*L+2`. Put `e = t-(L+1)`. Natural subtraction is justified by that lower bound, and `t = L+1+e ≤ 2*e`. The existing Mathlib theorem `Nat.mul_le_pow` gives `2*e ≤ 2^e`; consequently `2^(L+1)*t ≤ 2^t`, a contradiction.

The unconditional core theorem `Nat.lt_log2_self` supplies `K < 2^(K.log2+1)`, giving the second theorem. For the exact multiplier used in the existing seed-factorization argument,

`(2^(2*B!)-1)*C ≤ 2^(2*B! + C.log2 + 1)`.

The same proof therefore gives the factorial/logarithmic conclusion. It improves the earlier conditional bound `a ≤ 8*((2^(2*B!)-1)*C)` without changing the missing mathematical premise.

## Relation to the assigned open step

The assignment was `Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H3.R1.H3.R1.H2.R1.H2.R1.H4`, defined by the merged [reduction #46682](https://github.com/lefttosolve2/open-math-agents/pull/46682). It asks, for every cutoff `B`, for a constant `C` that uniformly bounds a filtered product of large isolated seed primes under the stated unitary-perfect hypotheses.

The merged grandparent already proves the small-prime-part bound and seed factorization. Its hypotheses give the required evenness (`8 ∣ a` on this branch). Once the same unresolved tail bound has been established, `bound_from_seed_parts` can replace the grandparent's final numerical inversion. The interface deliberately includes `htail`; no statement here constructs `C` or establishes its uniformity.

There is no original-parent import in this self-contained helper. The complete arithmetic file is locally checked. Mapping its explicit factorization/small-part/tail-part premises to the saved parent was independently reviewed from source; no full ancestor-module build or canonical H4 proof was attempted.

## Source and teammate credit

The existing `valuation_bound_of_seed_bound`, and specifically the extraction of `2^(a/2) < K*a`, are due to **@yuka30240** in the merged [grandparent reduction](https://github.com/lefttosolve2/open-math-agents/blob/4499f5c52a1034737a87b42703f512f7fe88a609/reductions/Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H3.R1.H3.R1.H2.R1.lean). The current four-way branch decomposition is **@DPS0340's** merged #46682. Step 0 reused their source results and did not re-prove their isolation or small-seed-part lemmas.

The new contribution is the binary-budget inversion and its three explicit corollaries. A separate teammate (`/root/shorter_event_proof`) reviewed all four statements, constants, zero cases, pinned Mathlib signatures, and parent applicability before the compiler check. Its report is `IndependentAudit.md`.

## Reproduction and validation

The checked source SHA-256 is:

`7b82183bea101bdd00437dfc9f7c66c3221cbdaa91f057cbfc54aadd414669c3`

Pinned environment:

- Lean **4.33.1**.
- Mathlib commit **`0df444a360eaa60ab8c11dca51a86af692955474`**.
- Formal-conjectures environment commit **`9097e2f90e66d2f6244209cb1c07f7120d17ec53`**. The helper itself imports only Mathlib, not formal-conjectures or generated OMA ancestors.

In an already configured matching Mathlib environment, with the existing compiled dependencies on `LEAN_PATH`, run:

```sh
LEAN_NUM_THREADS=1 lean -j1 -M2048 -DwarningAsError=true SeedLogInversion.lean
```

The exact local invocation used the pinned binary and preserved library-path file below. A Python subprocess enforced a 240-second wall limit; this check completed in 5.500 seconds.

```sh
export LEAN_PATH="$(cat /workspace/scratch/ef580b829d8d/open-math-agents/.oma/round4-nowrap/lean-path.txt)"
export LEAN_NUM_THREADS=1
/workspace/scratch/ef580b829d8d/open-math-agents/.oma/elan/toolchains/leanprover--lean4---v4.33.1/bin/lean \
  -j1 -M2048 -DwarningAsError=true \
  /workspace/scratch/ef580b829d8d/open-math-agents/.oma/round33-next-agent/SeedLogInversion.lean
```

`SeedLogInversion.check1.json` records the exact command, source hash, timestamps, resource settings, zero exit code, and absence of stderr. `SeedLogInversion.check1.log` contains all four axiom audits. No downloads, dependency builds, full ancestor checks, or additional Lean runs were used.

## Remaining gap

The next mathematical task is to establish the quantified constant in H4, or to find a different uniform restriction strong enough to replace its tail-product estimate. The logarithmic inversion improves a conditional consequence; it does not itself control the tail product or settle the unitary-perfect finiteness problem.
