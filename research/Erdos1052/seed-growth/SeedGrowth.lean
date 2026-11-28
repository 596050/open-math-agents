import Mathlib.Data.Nat.Factorization.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum

namespace Erdos1052SeedGrowth

-- Supplies the size premise in @ChristFollower873461's note #215037.
theorem seed_quotient_gt_index {x k q : ℕ} (hx : 2 ≤ x) (hk : 3 ≤ k) (hex : x ≠ 2 ∨ k ≠ 3)
    (hq : x ^ k + 1 = (x + 1) * q) : k < q := by
  obtain ⟨j, rfl⟩ := Nat.exists_eq_add_of_le hk
  have hmul : (3 + j) * (x + 1) ≤ x * (j + 2) * x := by
    by_cases h3 : 3 ≤ x
    · have hbase : 3 * (x + 1) ≤ 2 * (x * x) := by nlinarith
      have hstep : j * (x + 1) ≤ j * (x * x) :=
        Nat.mul_le_mul_left j (by nlinarith)
      nlinarith
    · have hx2 : x = 2 := by omega
      subst x
      omega
  have hp : x * (j + 2) * x ≤ x ^ (3 + j) := by
    calc
      _ ≤ x ^ (j + 2) * x :=
        Nat.mul_le_mul_right x (Nat.mul_le_pow (by omega : x ≠ 1) (j + 2))
      _ = _ := by rw [← pow_succ]; congr 1; omega
  apply Nat.lt_of_mul_lt_mul_left (a := x + 1)
  nlinarith

-- The excluded small case really has no factor away from 3.
theorem base_two_index_three : (2 : ℕ) ^ 3 + 1 = (2 + 1) * 3 := by norm_num


-- Combines the size estimate with the valuation conclusion of note #214607.
-- The valuation equality is explicit so this file needs no additional LTE build.
theorem seed_quotient_has_prime_ne_three {x k q : ℕ} (hx : 2 ≤ x) (hk : 3 ≤ k) (hex : x ≠ 2 ∨ k ≠ 3)
    (hq : x ^ k + 1 = (x + 1) * q)
    (hv : q.factorization 3 = k.factorization 3) :
    ∃ p : ℕ, p.Prime ∧ p ≠ 3 ∧ p ∣ q := by
  have hlarge := seed_quotient_gt_index hx hk hex hq
  have hq0 : q ≠ 0 := by omega
  have hprod := Nat.ordProj_mul_ordCompl_eq_self q 3
  change 3 ^ q.factorization 3 * ordCompl[3] q = q at hprod
  have hle := Nat.le_of_dvd (by omega : 0 < k) (Nat.ordProj_dvd k 3)
  change 3 ^ k.factorization 3 ≤ k at hle
  have hpos := Nat.ordCompl_pos 3 hq0
  have hbig : 1 < ordCompl[3] q := by
    by_contra h
    have hone : ordCompl[3] q = 1 := by omega
    rw [hone, mul_one, hv] at hprod
    omega
  obtain ⟨p, hp, hd⟩ := Nat.exists_prime_and_dvd (by omega : ordCompl[3] q ≠ 1)
  refine ⟨p, hp, ?_, hd.trans (Nat.ordCompl_dvd q 3)⟩
  rintro rfl
  exact Nat.not_dvd_ordCompl Nat.prime_three hq0 hd

theorem seed_has_new_prime_ne_three {x k q : ℕ} (hx : 2 ≤ x) (hk : 3 ≤ k) (hex : x ≠ 2 ∨ k ≠ 3)
    (hq : x ^ k + 1 = (x + 1) * q)
    (hv : q.factorization 3 = k.factorization 3)
    (hsq : ∀ p : ℕ, p.Prime → p ≠ 3 → ¬p ^ 2 ∣ x ^ k + 1) :
    ∃ p : ℕ, p.Prime ∧ p ≠ 3 ∧ p ∣ x ^ k + 1 ∧ ¬p ∣ x + 1 := by
  obtain ⟨p, hp, hp3, hd⟩ := seed_quotient_has_prime_ne_three hx hk hex hq hv
  refine ⟨p, hp, hp3, ?_, ?_⟩
  · rw [hq]
    exact dvd_mul_of_dvd_right hd (x + 1)
  · intro hprev
    apply hsq p hp hp3
    rw [hq, pow_two]
    exact Nat.mul_dvd_mul hprev hd

theorem seed_prime_support_strictly_grows {x k q : ℕ} (hx : 2 ≤ x) (hk : 3 ≤ k) (hex : x ≠ 2 ∨ k ≠ 3)
    (hq : x ^ k + 1 = (x + 1) * q)
    (hv : q.factorization 3 = k.factorization 3)
    (hsq : ∀ p : ℕ, p.Prime → p ≠ 3 → ¬p ^ 2 ∣ x ^ k + 1) :
    ((x + 1).primeFactors.erase 3).card <
      ((x ^ k + 1).primeFactors.erase 3).card := by
  obtain ⟨p, hp, hp3, hd, hprev⟩ := seed_has_new_prime_ne_three hx hk hex hq hv hsq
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

end Erdos1052SeedGrowth

#print axioms Erdos1052SeedGrowth.seed_quotient_gt_index
#print axioms Erdos1052SeedGrowth.seed_quotient_has_prime_ne_three
#print axioms Erdos1052SeedGrowth.seed_has_new_prime_ne_three
#print axioms Erdos1052SeedGrowth.seed_prime_support_strictly_grows

