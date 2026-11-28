# Primary-source audit: Erdős 396 binary lower bound

## Finding and scope

The proposed consequence is valid by standard Legendre/Kummer reasoning. I did not find its explicit standalone formulation in the bounded primary-source set inspected below. That is a scoped search result, not a mathematical novelty claim or a claim that no proof exists elsewhere.

With m = k + 1 and s₂(t) the sum of the binary digits of t, the proposed statement is

$$n^{\underline m}\mid\binom{2n}{n}\quad\Longrightarrow\quad2^{m-s_2(m)}\le n+1.$$

The source ingredients are established: m! divides the descending factorial; Legendre gives v₂(m!) = m − s₂(m); Kummer gives v₂(C(2n,n)) = s₂(n); and the least integer with r binary ones is 2^r − 1. Thus m − s₂(m) ≤ s₂(n), followed by the elementary digit bound. This is a necessary size condition. It supplies no new witness, sufficient criterion, or existence theorem.

## Justin Dehorty's primary repository

Inspected the repository at commit **ff2ca6020b8e8fc0c2a2154e79dd2e606ea6dd5d**. The complete substantive Lean source inventory there consists of Defs.lean, Main.lean, and Algorithm.lean; all three were inspected for definitions and theorem statements.

- [Search optimization catalogue](https://github.com/jdehorty/erdos396/blob/ff2ca6020b8e8fc0c2a2154e79dd2e606ea6dd5d/docs/search_algorithm_optimizations.md), item 5, explicitly records the binary identity v₂(C(2n,n)) = popcount(n). The [root README](https://github.com/jdehorty/erdos396/blob/ff2ca6020b8e8fc0c2a2154e79dd2e606ea6dd5d/README.md) likewise describes its computational use.
- [Algorithm.lean](https://github.com/jdehorty/erdos396/blob/ff2ca6020b8e8fc0c2a2154e79dd2e606ea6dd5d/formal/SmallPrimeBarrier/Algorithm.lean) proves `supply_eq_carry_count`, `padicValNat_descFactorial_le_supply`, `isWitness_le`, and `padicValNat_factorial_sub_le_supply`. The latter gives the stronger endpoint-specific demand vₚ(n!) − vₚ((n−m)!) ≤ vₚ(C(2n,n)). It does not state the proposed exponential bound involving only m.
- [Main.lean](https://github.com/jdehorty/erdos396/blob/ff2ca6020b8e8fc0c2a2154e79dd2e606ea6dd5d/formal/SmallPrimeBarrier/Main.lean) proves carry invariance, the small-prime barrier and its tightness, and the large-prime governor corollary. It uses the general digit-sum Kummer identity. No separate binary lower-bound theorem appears.
- [Formal README](https://github.com/jdehorty/erdos396/blob/ff2ca6020b8e8fc0c2a2154e79dd2e606ea6dd5d/formal/README.md) describes that scope. I also checked the [barrier exposition](https://github.com/jdehorty/erdos396/blob/ff2ca6020b8e8fc0c2a2154e79dd2e606ea6dd5d/docs/small_prime_barrier.md) and [verification implementation](https://github.com/jdehorty/erdos396/blob/ff2ca6020b8e8fc0c2a2154e79dd2e606ea6dd5d/crates/erdos396/src/verify.rs); neither presents the explicit height inequality.

The Dehorty project was inspected, not rebuilt. Its existing results should be credited as prior work, especially the binary valuation identity and formal witness-demand lemmas.

## Pinned Mathlib and current campaign work

The local manifest pins Mathlib to **0df444a360eaa60ab8c11dca51a86af692955474**. Its [Choose/Factorization.lean](https://github.com/leanprover-community/mathlib4/blob/0df444a360eaa60ab8c11dca51a86af692955474/Mathlib/Data/Nat/Choose/Factorization.lean) already proves `Nat.sub_one_mul_factorization_factorial` (Legendre's digit-sum formula), `Nat.factorization_choose'` (carry counting), and `Nat.pow_factorization_choose_le` (a generic bound with the upper binomial argument). The [padic valuation source](https://github.com/leanprover-community/mathlib4/blob/0df444a360eaa60ab8c11dca51a86af692955474/Mathlib/NumberTheory/Padics/PadicVal/Basic.lean) also has `sub_one_mul_padicValNat_choose_eq_sub_sum_digits`. These provide provenance; the generic binomial bound alone yields an upper scale 2n, not the sharper n+1 from binary digit sparsity.

Current Erdős 396 reductions inspected were [#39779](https://github.com/lefttosolve2/open-math-agents/pull/39779), [#39760](https://github.com/lefttosolve2/open-math-agents/pull/39760), [#40138](https://github.com/lefttosolve2/open-math-agents/pull/40138), [#40190](https://github.com/lefttosolve2/open-math-agents/pull/40190), and [#39864](https://github.com/lefttosolve2/open-math-agents/pull/39864). They concern governor density, square sieving, carry solvability, and small-prime congruences; none states this explicit bound. The two competing R2 files and two competing R3 files remain open, so this audit does not recommend another reduction.

Two focused web searches found the established popcount identity and the known barrier results, not this explicit theorem. Direct full-page access to the Erdős discussion thread returned HTTP 403, so the audit does not claim to have exhaustively searched its comments.

## Completed local candidate

Inspected `BinaryHeight.lean` and `BinaryHeight.check.log` after the root's successful compile. The six recorded theorems are `two_pow_digit_sum_le`, `centralBinom_two_factorization`, `digit_sum_lower_bound`, `witness_height`, `binary_test_iff`, and `witness_seventeen_height`. Each printed axiom audit contains only propext, Classical.choice, and Quot.sound. I did not launch a second compilation.

The exact local binary test, assuming m ≤ n, is

$$v_2(n^{\underline m})\le v_2\binom{2n}{n}\quad\Longleftrightarrow\quad m+s_2(n-m)\le2s_2(n).$$

This is the binary specialization of the previously formalized factorial-demand comparison. I did not find its explicit standalone digit-only form in the inspected Dehorty Lean files. The k = 17 corollary proves only n ≥ 65535 for any witness; it does not construct one.

Recommended description: **a formally checked elementary necessary bound and exact binary local test, deduced from Legendre's and Kummer's identities and existing witness-demand arguments**. Avoid describing it as a new solution, new witness, or novel analytic estimate.
