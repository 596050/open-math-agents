import Mathlib.Data.Rat.Defs
import Mathlib.Algebra.Order.BigOperators.GroupWithZero.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FieldSimp

/-!
# Cardinality-sensitive smooth-mass budget

The product-scaling argument is adapted from @adammcarter's ancestor
`Erdos1052C7.prod_one_add_mul_le`. The result controls the entire Euler-product
excess, including all powers and products in a smooth-number expansion.
No assertion about the existence of a unitary perfect number is made here.
-/

open scoped BigOperators

namespace OMA.SmoothKernelBudget

theorem one_le_prod_one_add {ι : Type*} [DecidableEq ι]
    (s : Finset ι) (a : ι → ℚ) (ha : ∀ i ∈ s, 0 ≤ a i) :
    1 ≤ ∏ i ∈ s, (1 + a i) := by
  induction s using Finset.induction_on with
  | empty => simp
  | insert b s hb ih =>
    rw [Finset.prod_insert hb]
    have hab := ha b (Finset.mem_insert_self b s)
    have ih' := ih (fun i hi => ha i (Finset.mem_insert_of_mem hi))
    nlinarith

theorem prod_one_add_mul_le {ι : Type*} [DecidableEq ι]
    (s : Finset ι) (a : ι → ℚ) (c : ℚ) (hc0 : 0 ≤ c) (hc1 : c ≤ 1)
    (ha : ∀ i ∈ s, 0 ≤ a i) :
    ∏ i ∈ s, (1 + c * a i) ≤ 1 + c * (∏ i ∈ s, (1 + a i) - 1) := by
  induction s using Finset.induction_on with
  | empty => simp
  | insert b s hb ih =>
    rw [Finset.prod_insert hb, Finset.prod_insert hb]
    have hab := ha b (Finset.mem_insert_self b s)
    have ih' := ih (fun i hi => ha i (Finset.mem_insert_of_mem hi))
    have hQ := one_le_prod_one_add s a (fun i hi => ha i (Finset.mem_insert_of_mem hi))
    have h0 : 0 ≤ 1 + c * a b := by nlinarith
    calc
      (1 + c * a b) * ∏ i ∈ s, (1 + c * a i) ≤
          (1 + c * a b) * (1 + c * (∏ i ∈ s, (1 + a i) - 1)) :=
        mul_le_mul_of_nonneg_left ih' h0
      _ ≤ 1 + c * ((1 + a b) * ∏ i ∈ s, (1 + a i) - 1) := by
        nlinarith [mul_nonneg
          (mul_nonneg (mul_nonneg hc0 hab)
            (by linarith : (0 : ℚ) ≤ ∏ i ∈ s, (1 + a i) - 1))
          (by linarith : (0 : ℚ) ≤ 1 - c)]

def smoothMass (S : Finset ℕ) : ℚ :=
  (∏ z ∈ S, (z : ℚ) / ((z : ℚ) - 1)) - 1

theorem smoothMass_le_of_admissible {S : Finset ℕ} {δ : ℚ}
    (hz : ∀ z ∈ S, S.card + 3 ≤ z)
    (hprod : ∏ z ∈ S,
      (((z : ℚ) + 1) / ((z : ℚ) - 2 - (S.card : ℚ))) ≤ 1 + δ) :
    smoothMass S ≤ δ / ((S.card : ℚ) + 3) := by
  let r : ℚ := S.card
  have hr : 0 ≤ r := by dsimp [r]; positivity
  have hrc : 0 < r + 3 := by linarith
  have hden : ∀ z ∈ S, 0 < (z : ℚ) - 1 := by
    intro z hzS
    have hh : r + 3 ≤ (z : ℚ) := by dsimp [r]; exact_mod_cast hz z hzS
    linarith
  have hcompare : ∏ z ∈ S, (1 + (r + 3) / ((z : ℚ) - 1)) ≤ 1 + δ := by
    refine (Finset.prod_le_prod (fun z hzS => by
      have hd := hden z hzS
      positivity) ?_).trans hprod
    intro z hzS
    have hh : r + 3 ≤ (z : ℚ) := by dsimp [r]; exact_mod_cast hz z hzS
    have hd : 0 < (z : ℚ) - 2 - r := by linarith
    calc
      1 + (r + 3) / ((z : ℚ) - 1) ≤
          1 + (r + 3) / ((z : ℚ) - 2 - r) := by
        apply add_le_add le_rfl
        apply (div_le_div_iff₀ (hden z hzS) hd).mpr
        nlinarith
      _ = ((z : ℚ) + 1) / ((z : ℚ) - 2 - r) := by
        rw [one_add_div hd.ne']
        congr 1
        ring
  have hscale := prod_one_add_mul_le S
    (fun z => (r + 3) / ((z : ℚ) - 1)) (1 / (r + 3))
    (by positivity) (by rw [div_le_one hrc]; linarith)
    (fun z hzS => div_nonneg hrc.le (hden z hzS).le)
  have hEq : ∏ z ∈ S, (1 + (1 / (r + 3)) * ((r + 3) / ((z : ℚ) - 1))) =
      ∏ z ∈ S, (z : ℚ) / ((z : ℚ) - 1) := by
    apply Finset.prod_congr rfl
    intro z hzS
    field_simp [hrc.ne', (hden z hzS).ne']
    ring
  rw [hEq] at hscale
  have hmul := mul_le_mul_of_nonneg_left (sub_le_sub_right hcompare 1)
    (show 0 ≤ 1 / (r + 3) by positivity)
  rw [show (1 : ℚ) / (r + 3) * (1 + δ - 1) = δ / (r + 3) by ring] at hmul
  have hbound := hscale.trans (add_le_add le_rfl hmul)
  dsimp [smoothMass]
  change (∏ z ∈ S, (z : ℚ) / ((z : ℚ) - 1)) - 1 ≤ δ / (r + 3)
  linarith

theorem smoothMass_budget {S : Finset ℕ}
    (hz : ∀ z ∈ S, S.card + 3 ≤ z)
    (hprod : ∏ z ∈ S,
      (((z : ℚ) + 1) / ((z : ℚ) - 2 - (S.card : ℚ))) ≤ 2101 / 2097) :
    smoothMass S ≤ 4 / (2097 * ((S.card : ℚ) + 3)) := by
  have h := smoothMass_le_of_admissible hz
    (δ := 4 / 2097) (by convert hprod using 1; norm_num)
  rw [div_div] at h
  exact h

theorem core_product_le {S : Finset ℕ} {H : ℚ} (hH : 1 ≤ H)
    (hz : ∀ z ∈ S, 2 ≤ z ∧ H ≤ (z : ℚ)) :
    (∏ z ∈ S, (1 + 1 / (z : ℚ) ^ 2)) ≤ 1 + smoothMass S / H := by
  have hH0 : 0 < H := by linarith
  have hden : ∀ z ∈ S, 0 < (z : ℚ) - 1 := by
    intro z hzS
    have hh : (2 : ℚ) ≤ z := by exact_mod_cast (hz z hzS).1
    linarith
  have hp : (∏ z ∈ S, (1 + 1 / (z : ℚ) ^ 2)) ≤
      ∏ z ∈ S, (1 + (1 / H) * (1 / ((z : ℚ) - 1))) := by
    apply Finset.prod_le_prod (fun z hzS => by positivity)
    intro z hzS
    apply add_le_add le_rfl
    rw [one_div_mul_one_div]
    have hz0 : (0 : ℚ) < z := by linarith [hden z hzS]
    apply (div_le_div_iff₀ (by positivity) (mul_pos hH0 (hden z hzS))).mpr
    have hm := mul_le_mul_of_nonneg_right (hz z hzS).2 (hden z hzS).le
    nlinarith
  have hs := prod_one_add_mul_le S (fun z => 1 / ((z : ℚ) - 1)) (1 / H)
    (by positivity) (by rw [div_le_one hH0]; exact hH)
    (fun z hzS => by
      have hd := hden z hzS
      positivity)
  have he : (∏ z ∈ S, (1 + 1 / ((z : ℚ) - 1))) - 1 = smoothMass S := by
    unfold smoothMass
    congr 1
    apply Finset.prod_congr rfl
    intro z hzS
    rw [one_add_div (hden z hzS).ne']
    congr 1
    ring
  rw [he] at hs
  rw [show (1 : ℚ) / H * smoothMass S = smoothMass S / H by ring] at hs
  exact hp.trans hs

end OMA.SmoothKernelBudget
