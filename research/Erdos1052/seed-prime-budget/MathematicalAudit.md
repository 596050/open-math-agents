# Finite-prime budget and exact scope

Let P be a finite set of primes, all congruent to one modulo four. Its elements below 128 lie in

`C = {5,13,17,29,37,41,53,61,73,89,97,101,109,113}`.

There are fourteen such primes and their product is `123214686833351935572985`. The exact certificate is

`2^22 * product(C) - 128^14 = 199887203786818006407337476096 > 0`.

For `f(p)=p/128`, all factors from C are at most one, while every factor from P outside C is at least one. The two standard finite-product subset inequalities therefore give

`product(C,f) ≤ product(P union C,f) ≤ product(P,f)`.

Together with `1/2^22 ≤ product(C,f)`, this proves

`128^|P| ≤ 2^22 * product(P)`.

The argument allows P to be empty and does not rely on P containing every small prime. Distinctness comes from its Finset type. No primality or seed restrictions beyond those in the theorem are silently assumed.

If `product(P) ≤ 2^a+1` and `a>0`, then `2^(7|P|) < 2^(a+23)`, hence `7|P| ≤ a+22`. Write `A=a+1` and suppose the exact valuation balance is `A=|P|+T`. Since `7|P|≤A+21`, the inequality `A>126` gives `6|P|<A`, equivalently `5A<6T`.

For the assigned branch, `a≥125` and `a%4=2` give `a≥126`. Its merged parent supplies the precise balance `a+1=|P|+|Q|+E`; the seed product divides `2^a+1`. Thus the application is

`5(a+1)<6(|Q|+E)`.

With the target's additional `|Q|<E`, one gets `5(a+1)<12E`. This is a lower bound on E in terms of a. It does not establish a uniform upper bound on E, bound a, or settle Erdős problem 1052.

## Validation record

The first bounded check of the generic helper finished in 19.478 seconds and reported two missing-import interfaces: primality normalization after the finite case split and `Nat.cast_prod`. Its two arithmetic-only exported theorems passed standard-axiom audits, but the product theorem and its downstream application were not accepted. No claim of full acceptance is based on that first run.

The source was then changed only by adding two already cached imports, `Mathlib.Tactic.NormNum.Prime` and `Mathlib.Algebra.BigOperators.Ring.Finset`. The original source and log remain identifiable as `SeedPrimeBudget.check1.lean`, `.check1.log`, and `.check1.json`.

The second check finished in 14.417 seconds. It accepted the finite prime classification but still required an explicit rewrite of `Nat.cast_prod` before the final cast. The second source and its log are preserved. The sole subsequent proof change was `rw [← Nat.cast_prod] at hrat`.

The final third check **passed with exit 0 in 11.605 seconds**, finishing at 2026-11-29 01:14:26.754 UTC. It used the pinned Lean 4.33.1 binary with `-j1 -M2048 -DwarningAsError=true`, a 240-second wall limit, and already cached imports. All four exported theorems were audited: only `propext`, `Classical.choice`, and `Quot.sound` occur; `complement_five_sixths` needs only `propext` and `Quot.sound`. No `sorryAx` or other axiom appears in the successful log.

The exact accepted source SHA-256 is `8530ff41198e82c20de661ee476a4dd1c0bb798760717201efa6b161219f3646`. No theorem statement changed during the diagnostic corrections. No compiler, dependency build, or optional test was run after this success.

`SeedPrimeBudgetBridge.lean` is a concrete original-parent application. Its source follows the parent's existing product-divisibility proof and calls its exact weighted balance. The original OMAReductions import has not been compiled locally. Its status is separate from the minimal generic helper, and no ancestor or full Mathlib build has been attempted.
