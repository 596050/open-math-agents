import Mathlib.Algebra.Order.BigOperators.GroupWithZero.Finset
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Data.Nat.Prime.Basic
import Mathlib.Tactic.IntervalCases
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.NormNum.Prime
import Mathlib.Tactic.Positivity

/-!
# A finite-prime budget for the dyadic seed

The quantitative application strengthens the seed-count argument of
@rodolfoquint, merged PR #43763, which credits @krezojh's desk note #206895
and @adammcarter's unitary product identity. The new ingredient is the exact
cost of the fourteen primes congruent to one modulo four below 128.

The last theorem retains explicit product and valuation-balance premises.
It gives a lower bound on the complement's contribution, not a uniform
upper bound on the exponent of two or on the excess valuation E.
-/

namespace Erdos1052SeedPrimeBudget

open scoped BigOperators

private def smallPrimes : Finset ℕ :=
  {5, 13, 17, 29, 37, 41, 53, 61, 73, 89, 97, 101, 109, 113}

private lemma small_prime_mem {p : ℕ} (hp : p.Prime) (hm : p % 4 = 1)
    (hlt : p < 128) : p ∈ smallPrimes := by
  interval_cases p <;> norm_num [smallPrimes] at *

private lemma small_prime_le {p : ℕ} (hp : p ∈ smallPrimes) : p ≤ 128 := by
  simp only [smallPrimes, Finset.mem_insert, Finset.mem_singleton] at hp
  omega

/-- Distinct primes congruent to one modulo four have at most 22 bits of
total deficit relative to a factor of 128 for each prime. -/
theorem seed_product_budget (P : Finset ℕ)
    (hp : ∀ p ∈ P, p.Prime ∧ p % 4 = 1) :
    128 ^ P.card ≤ 2 ^ 22 * ∏ p ∈ P, p := by
  have hsmall : (1 : ℚ) / 2 ^ 22 ≤ ∏ p ∈ smallPrimes, (p : ℚ) / 128 := by
    norm_num [smallPrimes]
  have hleft : (∏ p ∈ smallPrimes, (p : ℚ) / 128) ≤
      ∏ p ∈ P ∪ smallPrimes, (p : ℚ) / 128 := by
    apply Finset.prod_le_prod_of_subset_of_one_le Finset.subset_union_right
    · intro p _
      positivity
    · intro p hmem hnot
      have hP : p ∈ P := (Finset.mem_union.mp hmem).resolve_right hnot
      have hlarge : 128 ≤ p := by
        by_contra h
        exact hnot (small_prime_mem (hp p hP).1 (hp p hP).2 (by omega))
      have hcast : (128 : ℚ) ≤ p := by exact_mod_cast hlarge
      exact (le_div_iff₀ (by norm_num)).mpr (by simpa using hcast)
  have hright : (∏ p ∈ P ∪ smallPrimes, (p : ℚ) / 128) ≤
      ∏ p ∈ P, (p : ℚ) / 128 := by
    apply Finset.prod_le_prod_of_subset_of_le_one Finset.subset_union_left
    · intro p _
      positivity
    · intro p hmem hnot
      have hC : p ∈ smallPrimes := (Finset.mem_union.mp hmem).resolve_left hnot
      have hcast : (p : ℚ) ≤ 128 := by exact_mod_cast small_prime_le hC
      exact (div_le_one (by norm_num)).mpr hcast
  have h := hsmall.trans (hleft.trans hright)
  rw [Finset.prod_div_distrib, Finset.prod_const] at h
  have hpos : 0 < (128 : ℚ) ^ P.card := by positivity
  have hcross := (div_le_div_iff₀ (by norm_num : (0 : ℚ) < 2 ^ 22) hpos).mp h
  have hrat : (128 : ℚ) ^ P.card ≤ 2 ^ 22 * ∏ p ∈ P, (p : ℚ) := by
    simpa only [one_mul, mul_comm] using hcross
  rw [← Nat.cast_prod] at hrat
  exact_mod_cast hrat

/-- The seed-product inequality bounds its number of distinct odd primes. -/
theorem seed_count_budget {a c : ℕ} (ha : 0 < a)
    (h : 128 ^ c ≤ 2 ^ 22 * (2 ^ a + 1)) : 7 * c ≤ a + 22 := by
  have ha2 : 1 < 2 ^ a := one_lt_pow₀ (by norm_num) (by omega)
  have hpow : 2 ^ (7 * c) < 2 ^ (a + 23) := calc
    2 ^ (7 * c) = 128 ^ c := by rw [pow_mul]; norm_num
    _ ≤ 2 ^ 22 * (2 ^ a + 1) := h
    _ < 2 ^ 22 * (2 ^ a * 2) := by omega
    _ = 2 ^ (a + 23) := by
      rw [← pow_succ, ← pow_add]
      congr 1
      omega
  have hlt := (Nat.pow_lt_pow_iff_right (by norm_num : 1 < 2)).mp hpow
  omega

/-- A seed/complement balance with this count bound has over five sixths
of its total valuation supplied by the complement once a is at least 126. -/
theorem complement_five_sixths {a c T : ℕ} (ha : 126 ≤ a)
    (hc : 7 * c ≤ a + 22) (hbalance : a + 1 = c + T) :
    5 * (a + 1) < 6 * T := by omega

/-- An interface matching the exact no-three branch of merged PR #43763.
All arithmetic and factorization information used here remains explicit. -/
theorem excess_lower_bound {a q E : ℕ} (P : Finset ℕ)
    (hp : ∀ p ∈ P, p.Prime ∧ p % 4 = 1)
    (hprod : ∏ p ∈ P, p ≤ 2 ^ a + 1)
    (ha : 125 ≤ a) (ha4 : a % 4 = 2)
    (hbalance : a + 1 = P.card + (q + E)) (hq : q < E) :
    5 * (a + 1) < 12 * E := by
  have hbudget : 128 ^ P.card ≤ 2 ^ 22 * (2 ^ a + 1) :=
    (seed_product_budget P hp).trans (Nat.mul_le_mul_left _ hprod)
  have hc := seed_count_budget (by omega : 0 < a) hbudget
  have hlarge := complement_five_sixths (by omega : 126 ≤ a) hc hbalance
  omega

end Erdos1052SeedPrimeBudget

#print axioms Erdos1052SeedPrimeBudget.seed_product_budget
#print axioms Erdos1052SeedPrimeBudget.seed_count_budget
#print axioms Erdos1052SeedPrimeBudget.complement_five_sixths
#print axioms Erdos1052SeedPrimeBudget.excess_lower_bound
