import Mathlib.Data.Rat.Cast.Order
import Mathlib.Data.Fintype.BigOperators
import Mathlib.Algebra.Order.BigOperators.GroupWithZero.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

namespace OMA.R_Erdos1052_erdos_1052_R1_H2_R1_H2_R1_H1_R1_H1_R1.Erdos1052C7

theorem one_le_prod_one_add {ι : Type*} [DecidableEq ι] (s : Finset ι) (a : ι → ℚ)
    (ha : ∀ i ∈ s, 0 ≤ a i) : 1 ≤ ∏ i ∈ s, (1 + a i) := by
  induction s using Finset.induction_on with
  | empty => simp
  | insert b s hb ih =>
    rw [Finset.prod_insert hb]
    have hab := ha b (Finset.mem_insert_self b s)
    have ih' := ih (fun i hi => ha i (Finset.mem_insert_of_mem hi))
    nlinarith

-- prod (1 + c * a) is at most 1 + c * (prod (1 + a) - 1) for 0 ≤ c ≤ 1 and nonnegative a.
theorem prod_one_add_mul_le {ι : Type*} [DecidableEq ι] (s : Finset ι) (a : ι → ℚ) (c : ℚ)
    (hc0 : 0 ≤ c) (hc1 : c ≤ 1) (ha : ∀ i ∈ s, 0 ≤ a i) :
    ∏ i ∈ s, (1 + c * a i) ≤ 1 + c * (∏ i ∈ s, (1 + a i) - 1) := by
  induction s using Finset.induction_on with
  | empty => simp
  | insert b s hb ih =>
    rw [Finset.prod_insert hb, Finset.prod_insert hb]
    have hab := ha b (Finset.mem_insert_self b s)
    have ih' := ih (fun i hi => ha i (Finset.mem_insert_of_mem hi))
    have hQ := one_le_prod_one_add s a (fun i hi => ha i (Finset.mem_insert_of_mem hi))
    have h0 : 0 ≤ 1 + c * a b := by nlinarith
    calc (1 + c * a b) * ∏ i ∈ s, (1 + c * a i) ≤ (1 + c * a b) * (1 + c * (∏ i ∈ s, (1 + a i) - 1)) :=
          mul_le_mul_of_nonneg_left ih' h0
      _ ≤ 1 + c * ((1 + a b) * ∏ i ∈ s, (1 + a i) - 1) := by
          nlinarith [mul_nonneg (mul_nonneg (mul_nonneg hc0 hab) (by linarith : (0 : ℚ) ≤ ∏ i ∈ s, (1 + a i) - 1))
            (by linarith : (0 : ℚ) ≤ 1 - c)]

end OMA.R_Erdos1052_erdos_1052_R1_H2_R1_H2_R1_H1_R1_H1_R1.Erdos1052C7

namespace OMA.R_Erdos1052_erdos_1052_R1_H2_R1_H2_R1_H1_R1_H1_R1_H3_R1_H2_R3

def H3 : Prop := ∀ S : Finset ℕ,
    (∀ z ∈ S, S.card + 3 ≤ z) →
    ∏ z ∈ S, (((z : ℚ) + 1) / ((z : ℚ) - 2 - (S.card : ℚ))) ≤ 2101 / 2097 →
    2501 / 2500 < ∏ z ∈ S, (1 + 5 / (z : ℚ)) → S.card ≤ 20

end OMA.R_Erdos1052_erdos_1052_R1_H2_R1_H2_R1_H1_R1_H1_R1_H3_R1_H2_R3

/-!
Step Erdos1052.erdos_1052.R1.H2.R1.H2.R1.H1.R1.H1.R1.H3.R1.H2.R3.H3.
Original proof: @futurum-dev, PR #43865.
Reuse the already imported ancestor's `Erdos1052C7.prod_one_add_mul_le`:
when |S| >= 21, the product of (1 + 24/z) is at most 2101/2097,
so the product of (1 + 5/z) is at most 1 + (5/24)(4/2097) < 2501/2500.
-/

open OMA.R_Erdos1052_erdos_1052_R1_H2_R1_H2_R1_H1_R1_H1_R1.Erdos1052C7

theorem OMA.solution : OMA.R_Erdos1052_erdos_1052_R1_H2_R1_H2_R1_H1_R1_H1_R1_H3_R1_H2_R3.H3 := by
  intro S hz hprod hbig
  by_contra hcon
  have hk : (21 : ℚ) ≤ (S.card : ℚ) := by exact_mod_cast (by omega : 21 ≤ S.card)
  have hle : ∏ z ∈ S, (1 + 24 / (z : ℚ)) ≤
      ∏ z ∈ S, (((z : ℚ) + 1) / ((z : ℚ) - 2 - (S.card : ℚ))) := by
    apply Finset.prod_le_prod (fun z _ => by positivity)
    intro z h
    have h1 : (S.card : ℚ) + 3 ≤ (z : ℚ) := by exact_mod_cast hz z h
    have hzpos : (0 : ℚ) < z := by linarith
    have hd : (0 : ℚ) < (z : ℚ) - 2 - (S.card : ℚ) := by linarith
    rw [le_div_iff₀ hd]
    have h2 : 24 / (z : ℚ) * ((z : ℚ) - 2 - (S.card : ℚ)) ≤ 24 := by
      rw [div_mul_eq_mul_div, div_le_iff₀ hzpos]
      nlinarith
    linarith
  have hscaled := prod_one_add_mul_le S (fun z => 24 / (z : ℚ)) (5 / 24)
    (by norm_num) (by norm_num) (fun z _ => by positivity)
  norm_num [← mul_div_assoc] at hscaled
  linarith

#print axioms OMA.R_Erdos1052_erdos_1052_R1_H2_R1_H2_R1_H1_R1_H1_R1.Erdos1052C7.one_le_prod_one_add
#print axioms OMA.R_Erdos1052_erdos_1052_R1_H2_R1_H2_R1_H1_R1_H1_R1.Erdos1052C7.prod_one_add_mul_le
#print axioms OMA.solution
