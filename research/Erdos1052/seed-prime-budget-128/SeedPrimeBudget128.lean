import Mathlib.Data.Nat.Totient
import Mathlib.Data.Nat.Factorization.Basic
import Mathlib.GroupTheory.OrderOfElement
import Mathlib.Algebra.Order.BigOperators.GroupWithZero.Finset
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.IntervalCases
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.NormNum.Prime
import Mathlib.Tactic.Positivity

/-!
# The seed-prime count when 128 divides the binary exponent

The finite-unit order proof adapts our checked SmallKernelSeparation2048,
which credits @stubbi's seed_prime_dvd_sub_one in PR #42322. The odd-period
argument is the merged parent's Erdos1052C17.no_div. The product comparison
adapts our checked SeedPrimeBudget, whose application credits @rodolfoquint
PR #43763, @krezojh's desk note #206895, and @adammcarter's product identity.

These are prime-divisor/count bounds. The final contribution estimate has
an explicit exact valuation-balance premise and does not bound the binary
exponent uniformly. It does not use a no-three-specific formula for T.
-/

namespace Erdos1052SeedPrimeBudget128

open scoped BigOperators

private theorem neg_one_of_seed {z a : ℕ} (hd : z ∣ 2 ^ a + 1) :
    (2 : ZMod z) ^ a = -1 := by
  have h0 : ((2 ^ a + 1 : ℕ) : ZMod z) = 0 :=
    (ZMod.natCast_eq_zero_iff _ _).mpr hd
  push_cast at h0
  exact eq_neg_of_add_eq_zero_left h0

private theorem neg_one_ne_one {z : ℕ} (hz : 2 < z) : (-1 : ZMod z) ≠ 1 := by
  intro h
  have htwo : (2 : ZMod z) = 0 := by linear_combination -h
  have hdiv : z ∣ 2 := (ZMod.natCast_eq_zero_iff 2 z).mp htwo
  have := Nat.le_of_dvd (by decide : 0 < 2) hdiv
  omega

theorem seed_mod_256 {p a : ℕ} (hp : p.Prime) (hp2 : p ≠ 2)
    (ha : 128 ∣ a) (hd : p ∣ 2 ^ a + 1) : p % 256 = 1 := by
  let : NeZero p := ⟨hp.ne_zero⟩
  let : Fact (Nat.Prime 2) := ⟨Nat.prime_two⟩
  have hcop : Nat.Coprime 2 p := (hp.coprime_iff_not_dvd.mpr
    (fun h => hp2 ((Nat.prime_dvd_prime_iff_eq hp Nat.prime_two).mp h))).symm
  obtain ⟨u, rfl⟩ := ha
  let v : (ZMod p)ˣ := (ZMod.unitOfCoprime 2 hcop) ^ u
  have hnegative : (v : ZMod p) ^ (2 ^ 7) = -1 := by
    change ((2 : ZMod p) ^ u) ^ (2 ^ 7) = -1
    rw [← pow_mul, Nat.mul_comm u]
    exact neg_one_of_seed hd
  have hnot : v ^ (2 ^ 7) ≠ 1 := by
    intro h
    apply neg_one_ne_one (show 2 < p by have := hp.two_le; omega)
    calc
      (-1 : ZMod p) = (v : ZMod p) ^ (2 ^ 7) := hnegative.symm
      _ = 1 := by simpa using congrArg (fun w : (ZMod p)ˣ => (w : ZMod p)) h
  have hfin : v ^ (2 ^ (7 + 1)) = 1 := by
    apply Units.ext
    change (v : ZMod p) ^ (2 ^ (7 + 1)) = 1
    rw [pow_succ 2 7, pow_mul, hnegative]
    norm_num
  have hord := orderOf_eq_prime_pow hnot hfin
  have hcard := orderOf_dvd_card (x := v)
  rw [hord, ZMod.card_units_eq_totient p, Nat.totient_prime hp] at hcard
  have hdiv : 256 ∣ p - 1 := by simpa using hcard
  have := hp.one_lt
  omega

-- Adapted from the merged parent Erdos1052C17.no_div.
private theorem no_div_odd_period {z a c t : ℕ} (hz : 2 < z) (ht : Odd t)
    (hperiod : (2 ^ c) ^ t % z = 1) (hc : c ∣ a)
    (hd : z ∣ 2 ^ a + 1) : False := by
  obtain ⟨k, rfl⟩ := hc
  have hnegative := neg_one_of_seed hd
  have hunit : ((2 : ZMod z) ^ c) ^ t = 1 := by
    have h0 : (((2 ^ c) ^ t : ℕ) : ZMod z) = ((1 : ℕ) : ZMod z) := by
      rw [ZMod.natCast_eq_natCast_iff', hperiod, Nat.mod_eq_of_lt (by omega)]
    push_cast at h0
    exact h0
  have hminus : ((2 : ZMod z) ^ (c * k)) ^ t = -1 := by
    rw [hnegative, ht.neg_one_pow]
  have hone : ((2 : ZMod z) ^ (c * k)) ^ t = 1 := by
    rw [← pow_mul, mul_right_comm, pow_mul, pow_mul, hunit, one_pow]
  exact neg_one_ne_one hz (hminus.symm.trans hone)

private def smallPrimes : Finset ℕ :=
  {7681, 7937, 9473, 10753, 11777, 12289, 13313, 14081, 14593, 15361}

private theorem period_from_stages {z r16 r128 t : ℕ}
    (h16 : 2 ^ 16 % z = r16) (h128 : r16 ^ 8 % z = r128)
    (ht : r128 ^ t % z = 1) : (2 ^ 128) ^ t % z = 1 := by
  have h128' : 2 ^ 128 % z = r128 := by
    rw [show 128 = 16 * 8 from rfl, pow_mul, Nat.pow_mod, h16]
    exact h128
  rw [Nat.pow_mod, h128']
  exact ht

private theorem small_seed_class {p a : ℕ} (hp : p.Prime) (hp2 : p ≠ 2)
    (ha : 128 ∣ a) (hd : p ∣ 2 ^ a + 1) (hlt : p < 16384) :
    p ∈ smallPrimes := by
  have hmod := seed_mod_256 hp hp2 ha hd
  have h257 : p ≠ 257 := by
    intro h
    subst p
    exact no_div_odd_period (z := 257) (c := 128) (t := 1)
      (by decide) (by decide)
      (period_from_stages (r16 := 1) (r128 := 1)
        (by decide) (by decide) (by decide)) ha hd
  have h769 : p ≠ 769 := by
    intro h
    subst p
    exact no_div_odd_period (z := 769) (c := 128) (t := 3)
      (by decide) (by decide)
      (period_from_stages (r16 := 171) (r128 := 360)
        (by decide) (by decide) (by decide)) ha hd
  have h3329 : p ≠ 3329 := by
    intro h
    subst p
    exact no_div_odd_period (z := 3329) (c := 128) (t := 13)
      (by decide) (by decide)
      (period_from_stages (r16 := 2285) (r128 := 3095)
        (by decide) (by decide) (by decide)) ha hd
  have hk : p / 256 < 64 := by omega
  have heq : p = 256 * (p / 256) + 1 := by omega
  generalize hkdef : p / 256 = k at *
  interval_cases k <;> norm_num at heq <;> subst p <;> norm_num [smallPrimes] at *

/-- Every odd prime divisor of the seed is at least 7681. -/
theorem seed_prime_minimum128 {p a : ℕ} (hp : p.Prime) (hp2 : p ≠ 2)
    (ha : 128 ∣ a) (hd : p ∣ 2 ^ a + 1) : 7681 ≤ p := by
  by_cases hlt : p < 16384
  · have hmem := small_seed_class hp hp2 ha hd hlt
    simp only [smallPrimes, Finset.mem_insert, Finset.mem_singleton] at hmem
    omega
  · omega

/-- The ten possible small-prime factors cost at most six bits relative
 to a factor of 16384 per distinct seed prime. -/
theorem seed_product_budget128 {a : ℕ} (ha : 128 ∣ a) (P : Finset ℕ)
    (hp : ∀ p ∈ P, p.Prime ∧ p ≠ 2 ∧ p ∣ 2 ^ a + 1) :
    16384 ^ P.card ≤ 2 ^ 6 * ∏ p ∈ P, p := by
  have hsmall : (1 : ℚ) / 2 ^ 6 ≤ ∏ p ∈ smallPrimes, (p : ℚ) / 16384 := by
    norm_num [smallPrimes]
  have hleft : (∏ p ∈ smallPrimes, (p : ℚ) / 16384) ≤
      ∏ p ∈ P ∪ smallPrimes, (p : ℚ) / 16384 := by
    apply Finset.prod_le_prod_of_subset_of_one_le Finset.subset_union_right
    · intro p _
      positivity
    · intro p hmem hnot
      have hP : p ∈ P := (Finset.mem_union.mp hmem).resolve_right hnot
      have hlarge : 16384 ≤ p := by
        by_contra h
        exact hnot (small_seed_class (hp p hP).1 (hp p hP).2.1 ha
          (hp p hP).2.2 (by omega))
      have hcast : (16384 : ℚ) ≤ p := by exact_mod_cast hlarge
      exact (le_div_iff₀ (by norm_num)).mpr (by simpa using hcast)
  have hright : (∏ p ∈ P ∪ smallPrimes, (p : ℚ) / 16384) ≤
      ∏ p ∈ P, (p : ℚ) / 16384 := by
    apply Finset.prod_le_prod_of_subset_of_le_one Finset.subset_union_left
    · intro p _
      positivity
    · intro p hmem hnot
      have hC : p ∈ smallPrimes := (Finset.mem_union.mp hmem).resolve_left hnot
      have hbound : p ≤ 16384 := by
        simp only [smallPrimes, Finset.mem_insert, Finset.mem_singleton] at hC
        omega
      have hcast : (p : ℚ) ≤ 16384 := by exact_mod_cast hbound
      exact (div_le_one (by norm_num)).mpr hcast
  have h := hsmall.trans (hleft.trans hright)
  rw [Finset.prod_div_distrib, Finset.prod_const] at h
  have hpos : 0 < (16384 : ℚ) ^ P.card := by positivity
  have hcross := (div_le_div_iff₀ (by norm_num : (0 : ℚ) < 2 ^ 6) hpos).mp h
  have hrat : (16384 : ℚ) ^ P.card ≤ 2 ^ 6 * ∏ p ∈ P, (p : ℚ) := by
    simpa only [one_mul, mul_comm] using hcross
  rw [← Nat.cast_prod] at hrat
  exact_mod_cast hrat

/-- A bound on the number of distinct odd prime divisors in any chosen
 subset of the seed's prime support; no product-bound premise is needed. -/
theorem seed_count_budget128 {a : ℕ} (ha0 : 0 < a) (ha : 128 ∣ a)
    (P : Finset ℕ) (hp : ∀ p ∈ P, p.Prime ∧ p ≠ 2 ∧ p ∣ 2 ^ a + 1) :
    14 * P.card ≤ a + 6 := by
  have hP : P ⊆ (2 ^ a + 1).primeFactors := by
    intro p hmem
    exact Nat.mem_primeFactors.mpr ⟨(hp p hmem).1, (hp p hmem).2.2, by positivity⟩
  have hprod : ∏ p ∈ P, p ≤ 2 ^ a + 1 :=
    Nat.le_of_dvd (by positivity)
      ((Finset.prod_dvd_prod_of_subset _ _ _ hP).trans (Nat.prod_primeFactors_dvd _))
  have hbudget : 16384 ^ P.card ≤ 2 ^ 6 * (2 ^ a + 1) :=
    (seed_product_budget128 ha P hp).trans (Nat.mul_le_mul_left _ hprod)
  have ha2 : 1 < 2 ^ a := one_lt_pow₀ (by norm_num) (by omega)
  have hpow : 2 ^ (14 * P.card) < 2 ^ (a + 7) := calc
    2 ^ (14 * P.card) = 16384 ^ P.card := by rw [pow_mul]; norm_num
    _ ≤ 2 ^ 6 * (2 ^ a + 1) := hbudget
    _ < 2 ^ 6 * (2 ^ a * 2) := by omega
    _ = 2 ^ (a + 7) := by
      rw [← pow_succ, ← pow_add]
      congr 1
      omega
  have hlt := (Nat.pow_lt_pow_iff_right (by norm_num : 1 < 2)).mp hpow
  omega

/-- The complement's total valuation exceeds twelve thirteenths of a+1.
 The exact balance is an explicit premise, so P must match that balance. -/
theorem complement_twelve_thirteenths {a T : ℕ} (ha0 : 0 < a)
    (ha : 128 ∣ a) (P : Finset ℕ)
    (hp : ∀ p ∈ P, p.Prime ∧ p ≠ 2 ∧ p ∣ 2 ^ a + 1)
    (hbalance : a + 1 = P.card + T) : 12 * (a + 1) < 13 * T := by
  have hcount := seed_count_budget128 ha0 ha P hp
  have hlarge : 128 ≤ a := Nat.le_of_dvd ha0 ha
  omega

end Erdos1052SeedPrimeBudget128

#print axioms Erdos1052SeedPrimeBudget128.seed_mod_256
#print axioms Erdos1052SeedPrimeBudget128.seed_prime_minimum128
#print axioms Erdos1052SeedPrimeBudget128.seed_product_budget128
#print axioms Erdos1052SeedPrimeBudget128.seed_count_budget128
#print axioms Erdos1052SeedPrimeBudget128.complement_twelve_thirteenths
