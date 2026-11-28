import Mathlib.Data.Nat.Factorization.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum

namespace Erdos1052SeedGrowthAddendum

-- Reuses the finite-support argument checked in SeedGrowth.lean (DONE #219453).
-- A quotient prime to 3 needs no comparison of 3-adic valuations.
theorem seed_support_grows_of_three_not_dvd_quotient
    {x k q : ℕ} (hx : 1 < x) (hk : 1 < k)
    (hq : x ^ k + 1 = (x + 1) * q)
    (hthree : ¬3 ∣ q)
    (hsq : ∀ p : ℕ, p.Prime → p ≠ 3 → ¬p ^ 2 ∣ x ^ k + 1) :
    ((x + 1).primeFactors.erase 3).card <
      ((x ^ k + 1).primeFactors.erase 3).card := by
  have hpow : x < x ^ k := by
    simpa only [pow_one] using Nat.pow_lt_pow_right hx hk
  have hq1 : q ≠ 1 := by
    intro hone
    rw [hone, mul_one] at hq
    omega
  obtain ⟨p, hp, hpq⟩ := Nat.exists_prime_and_dvd hq1
  have hp3 : p ≠ 3 := by
    rintro rfl
    exact hthree hpq
  have hd : p ∣ x ^ k + 1 := by
    rw [hq]
    exact dvd_mul_of_dvd_right hpq (x + 1)
  have hprev : ¬p ∣ x + 1 := by
    intro h
    apply hsq p hp hp3
    rw [hq, pow_two]
    exact Nat.mul_dvd_mul h hpq
  have hsub : (x + 1).primeFactors.erase 3 ⊆ (x ^ k + 1).primeFactors.erase 3 :=
    Finset.erase_subset_erase 3 (Nat.primeFactors_mono ⟨q, hq⟩ (by omega))
  have hmem : p ∈ (x ^ k + 1).primeFactors.erase 3 :=
    Finset.mem_erase.mpr ⟨hp3, hp.mem_primeFactors hd (by omega)⟩
  have hnmem : p ∉ (x + 1).primeFactors.erase 3 :=
    fun h => hprev (Nat.dvd_of_mem_primeFactors (Finset.mem_of_mem_erase h))
  apply Finset.card_lt_card
  exact Finset.ssubset_iff_subset_ne.mpr ⟨hsub, by
    intro heq
    rw [heq] at hnmem
    exact hnmem hmem⟩

-- This residue condition holds for the binary base 2^(2^t) whenever t is positive.
theorem seed_support_grows_of_mod_three_one
    {x k q : ℕ} (hx : 1 < x) (hk : 1 < k)
    (hq : x ^ k + 1 = (x + 1) * q)
    (hmod : x % 3 = 1)
    (hsq : ∀ p : ℕ, p.Prime → p ≠ 3 → ¬p ^ 2 ∣ x ^ k + 1) :
    ((x + 1).primeFactors.erase 3).card <
      ((x ^ k + 1).primeFactors.erase 3).card := by
  apply seed_support_grows_of_three_not_dvd_quotient hx hk hq ?_ hsq
  intro hd
  have hseed : 3 ∣ x ^ k + 1 := by
    rw [hq]
    exact dvd_mul_of_dvd_right hd (x + 1)
  have hzero := Nat.mod_eq_zero_of_dvd hseed
  have htwo : (x ^ k + 1) % 3 = 2 := by
    rw [Nat.add_mod, Nat.pow_mod, hmod]
    norm_num
  omega

end Erdos1052SeedGrowthAddendum

#print axioms Erdos1052SeedGrowthAddendum.seed_support_grows_of_three_not_dvd_quotient
#print axioms Erdos1052SeedGrowthAddendum.seed_support_grows_of_mod_three_one

