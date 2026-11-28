import Mathlib.Data.Rat.Cast.Order
import Mathlib.Data.Fintype.BigOperators
import Mathlib.Algebra.Order.BigOperators.GroupWithZero.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Ring

/-!
# A product budget for thin kernels

For a finite set S of positive naturals with product of (1 + 5/z) at most
5001/5000, any two distinct elements obey a symmetric integer inequality.
If 65537 belongs to S, this forces every element of S to be at least 40422.
The additional admissibility product bound forces S to have at most 121 elements.
No primality or unitary-perfect-number hypothesis is needed.
-/

namespace Erdos1052ThinKernel

/-- The contribution of two distinct elements cannot exceed the whole product. -/
theorem pair_budget (S : Finset ℕ) (hpos : ∀ z ∈ S, 0 < z)
    (hY : ∏ z ∈ S, (1 + 5 / (z : ℚ)) ≤ 5001 / 5000)
    {p z : ℕ} (hp : p ∈ S) (hz : z ∈ S) (hne : p ≠ z) :
    25000 * (p + z + 5) ≤ p * z := by
  have hpq : (0 : ℚ) < p := by exact_mod_cast hpos p hp
  have hzq : (0 : ℚ) < z := by exact_mod_cast hpos z hz
  have hpair : (1 + 5 / (p : ℚ)) * (1 + 5 / (z : ℚ)) ≤ 5001 / 5000 := by
    calc
      _ = ∏ x ∈ ({p, z} : Finset ℕ), (1 + 5 / (x : ℚ)) := by simp [hne]
      _ ≤ ∏ x ∈ S, (1 + 5 / (x : ℚ)) :=
        Finset.prod_le_prod_of_subset_of_one_le
          (Finset.insert_subset_iff.mpr ⟨hp, Finset.singleton_subset_iff.mpr hz⟩)
          (fun x _ => by positivity)
          (fun x _ _ => le_add_of_nonneg_right (by positivity))
      _ ≤ _ := hY
  have he : (1 + 5 / (p : ℚ)) * (1 + 5 / (z : ℚ)) =
      ((p : ℚ) + 5) * ((z : ℚ) + 5) / ((p : ℚ) * z) := by
    field_simp
  rw [he, div_le_iff₀ (mul_pos hpq hzq)] at hpair
  have hb : (25000 : ℚ) * ((p : ℚ) + z + 5) ≤ (p : ℚ) * z := by nlinarith
  exact_mod_cast hb

/-- An existing kernel element 65537 raises the universal floor to 40422. -/
theorem lower_bound_of_mem_65537 (S : Finset ℕ)
    (hpos : ∀ z ∈ S, 0 < z)
    (hY : ∏ z ∈ S, (1 + 5 / (z : ℚ)) ≤ 5001 / 5000)
    (h65537 : 65537 ∈ S) : ∀ z ∈ S, 40422 ≤ z := by
  intro z hz
  by_cases he : z = 65537
  · omega
  · have hb := pair_budget S hpos hY h65537 hz (Ne.symm he)
    omega

/-- The exact product budget left after removing the distinguished element. -/
theorem residual_budget (S : Finset ℕ)
    (hY : ∏ z ∈ S, (1 + 5 / (z : ℚ)) ≤ 5001 / 5000)
    (h65537 : 65537 ∈ S) :
    ∏ z ∈ S.erase 65537, (1 + 5 / (z : ℚ)) ≤ 327750537 / 327710000 := by
  rw [← Finset.mul_prod_erase S (fun z => 1 + 5 / (z : ℚ)) h65537] at hY
  norm_num at hY ⊢
  linarith

/-- Each element gives a cardinal budget under the admissibility product bound. -/
theorem admissible_element_budget (S : Finset ℕ)
    (hden : ∀ z ∈ S, S.card + 3 ≤ z)
    (hX : ∏ z ∈ S, (((z : ℚ) + 1) / ((z : ℚ) - 2 - (S.card : ℚ))) ≤ 2101 / 2097)
    {p : ℕ} (hp : p ∈ S) : 2101 * S.card + 6299 ≤ 4 * p := by
  have hf : ∀ z ∈ S, (1 : ℚ) ≤ ((z : ℚ) + 1) / ((z : ℚ) - 2 - S.card) := by
    intro z hz
    have hd : (S.card : ℚ) + 3 ≤ z := by exact_mod_cast hden z hz
    rw [le_div_iff₀ (by linarith)]
    linarith
  have hsub : ({p} : Finset ℕ) ⊆ S := Finset.singleton_subset_iff.mpr hp
  have hsingle := Finset.prod_le_prod_of_subset_of_one_le
    (f := fun z : ℕ => ((z : ℚ) + 1) / ((z : ℚ) - 2 - S.card)) hsub
    (fun z hz => zero_le_one.trans (hf z (hsub hz))) (fun z hz _ => hf z hz)
  rw [Finset.prod_singleton] at hsingle
  have hb := hsingle.trans hX
  have hd : (S.card : ℚ) + 3 ≤ p := by exact_mod_cast hden p hp
  rw [div_le_iff₀ (by linarith)] at hb
  have hb' : (2101 : ℚ) * S.card + 6299 ≤ 4 * p := by linarith
  exact_mod_cast hb'

/-- An admissible kernel containing 65537 has at most 121 elements. -/
theorem card_bound_of_mem_65537 (S : Finset ℕ)
    (hden : ∀ z ∈ S, S.card + 3 ≤ z)
    (hX : ∏ z ∈ S, (((z : ℚ) + 1) / ((z : ℚ) - 2 - (S.card : ℚ))) ≤ 2101 / 2097)
    (h65537 : 65537 ∈ S) : S.card ≤ 121 := by
  have hb := admissible_element_budget S hden hX h65537
  omega

/-- The two bounds together, deriving element positivity from admissibility. -/
theorem bounds_of_mem_65537 (S : Finset ℕ)
    (hden : ∀ z ∈ S, S.card + 3 ≤ z)
    (hX : ∏ z ∈ S, (((z : ℚ) + 1) / ((z : ℚ) - 2 - (S.card : ℚ))) ≤ 2101 / 2097)
    (hY : ∏ z ∈ S, (1 + 5 / (z : ℚ)) ≤ 5001 / 5000)
    (h65537 : 65537 ∈ S) : S.card ≤ 121 ∧ ∀ z ∈ S, 40422 ≤ z := by
  refine ⟨card_bound_of_mem_65537 S hden hX h65537,
    lower_bound_of_mem_65537 S ?_ hY h65537⟩
  intro z hz
  have := hden z hz
  omega

#print axioms pair_budget
#print axioms lower_bound_of_mem_65537
#print axioms residual_budget
#print axioms admissible_element_budget
#print axioms card_bound_of_mem_65537
#print axioms bounds_of_mem_65537

end Erdos1052ThinKernel
