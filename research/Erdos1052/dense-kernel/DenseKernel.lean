import Mathlib.Data.Rat.Cast.Order
import Mathlib.Data.Fintype.BigOperators
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Algebra.Order.BigOperators.GroupWithZero.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Push

/-!
# Bounds for the dense kernel in Erdős1052

From the rational-product hypotheses of the assigned dense-kernel H1, the kernel has
at most 44 elements and contains an element at most 1101000. Under H1's definition
of S, this element is an odd prime whose square divides n. These bounds do not
bound the 2-adic valuation and do not prove H1 itself.

The two auxiliary product inequalities below are copied from Erdos1052C7 in the
merged parent reduction (renamed private in this standalone file):
https://github.com/lefttosolve2/open-math-agents/blob/main/reductions/Erdos1052.erdos_1052.R1.H2.R1.H2.R1.H1.R1.H1.R1.lean
The cardinal bound and finite witness are the new checker contributions.
-/

namespace Erdos1052DenseKernel

private theorem one_le_prod_one_add {ι : Type*} [DecidableEq ι] (s : Finset ι) (a : ι → ℚ)
    (ha : ∀ i ∈ s, 0 ≤ a i) : 1 ≤ ∏ i ∈ s, (1 + a i) := by
  induction s using Finset.induction_on with
  | empty => simp
  | insert b s hb ih =>
    rw [Finset.prod_insert hb]
    have hab := ha b (Finset.mem_insert_self b s)
    have ih' := ih (fun i hi => ha i (Finset.mem_insert_of_mem hi))
    nlinarith

-- prod (1 + c * a) is at most 1 + c * (prod (1 + a) - 1) for 0 ≤ c ≤ 1 and nonnegative a.
private theorem prod_one_add_mul_le {ι : Type*} [DecidableEq ι] (s : Finset ι) (a : ι → ℚ) (c : ℚ)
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


/-- A dense admissible kernel contains at most 44 elements. -/
theorem dense_kernel_card_le44 {S : Finset ℕ}
    (hden : ∀ z ∈ S, S.card + 3 ≤ z)
    (hX : ∏ z ∈ S, (((z : ℚ) + 1) / ((z : ℚ) - 2 - (S.card : ℚ))) ≤ 2101 / 2097)
    (hY : 5001 / 5000 < ∏ z ∈ S, (1 + 5 / (z : ℚ))) :
    S.card ≤ 44 := by
  by_contra hn
  have hm : (45 : ℚ) ≤ S.card := by exact_mod_cast (show 45 ≤ S.card by omega)
  have hQ : ∏ z ∈ S, (1 + 48 / (z : ℚ)) ≤ 2101 / 2097 := by
    refine (Finset.prod_le_prod (fun z _ => by positivity) (fun z hz => ?_)).trans hX
    have hzq : (S.card : ℚ) + 3 ≤ z := by exact_mod_cast hden z hz
    have hz0 : (0 : ℚ) < z := by linarith
    rw [le_div_iff₀ (by linarith)]
    calc
      (1 + 48 / (z : ℚ)) * ((z : ℚ) - 2 - S.card) =
          (z : ℚ) + 46 - S.card - 48 * (2 + S.card) / z := by
        field_simp
        ring
      _ ≤ (z : ℚ) + 1 := by
        have : (0 : ℚ) ≤ 48 * (2 + S.card) / z := by positivity
        linarith
  have hscale := prod_one_add_mul_le S (fun z => 48 / (z : ℚ)) (5 / 48)
    (by norm_num) (by norm_num) (fun z _ => by positivity)
  norm_num [← mul_div_assoc] at hscale
  linarith

/-- Density plus the cardinal bound forces a uniformly bounded element. -/
theorem exists_small (S : Finset ℕ) (hc : S.card ≤ 44)
    (hpos : ∀ z ∈ S, 0 < z)
    (hY : (5001 / 5000 : ℚ) < ∏ z ∈ S, (1 + 5 / (z : ℚ))) :
    ∃ z ∈ S, z ≤ 1101000 := by
  by_contra hn
  push Not at hn
  have hf : ∀ z ∈ S, (1 + 5 / (z : ℚ)) ≤ 220201 / 220200 := by
    intro z hz
    have hzq : (1101000 : ℚ) ≤ z := by exact_mod_cast (hn z hz).le
    have hzpos : (0 : ℚ) < z := by exact_mod_cast hpos z hz
    have hd : 5 / (z : ℚ) ≤ 1 / 220200 :=
      (div_le_iff₀ hzpos).2 (by linarith)
    linarith
  have hp := Finset.prod_le_prod (fun z hz => by positivity : ∀ z ∈ S, (0 : ℚ) ≤ 1 + 5 / (z : ℚ)) hf
  rw [Finset.prod_const] at hp
  have he : (220201 / 220200 : ℚ) ^ S.card ≤ (220201 / 220200 : ℚ) ^ 44 :=
    pow_le_pow_right₀ (by norm_num) hc
  have hnumerical : (220201 / 220200 : ℚ) ^ 44 ≤ 5001 / 5000 := by norm_num
  exact (not_lt_of_ge (hp.trans (he.trans hnumerical))) hY

/-- Both consequences follow directly from H1's three kernel-product hypotheses. -/
theorem bounded_kernel (S : Finset ℕ)
    (hden : ∀ z ∈ S, S.card + 3 ≤ z)
    (hX : ∏ z ∈ S, (((z : ℚ) + 1) / ((z : ℚ) - 2 - (S.card : ℚ))) ≤ 2101 / 2097)
    (hY : 5001 / 5000 < ∏ z ∈ S, (1 + 5 / (z : ℚ))) :
    S.card ≤ 44 ∧ ∃ z ∈ S, z ≤ 1101000 := by
  have hc := dense_kernel_card_le44 hden hX hY
  refine ⟨hc, exists_small S hc ?_ hY⟩
  intro z hz
  have := hden z hz
  omega

#print axioms dense_kernel_card_le44
#print axioms exists_small
#print axioms bounded_kernel

end Erdos1052DenseKernel
