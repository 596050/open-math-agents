import Mathlib.Data.Rat.Cast.Order
import Mathlib.Data.Fintype.BigOperators
import Mathlib.Algebra.Order.BigOperators.GroupWithZero.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.NormNum

/-!
# Cardinal lower bounds from explicit finite-product hypotheses

The coefficient records the ten forced simple-prime factors and the existing
upper bounds for the 2-part and repeated-prime contribution. These theorems
assume the resulting abundance inequality explicitly. They do not construct
the set of extra prime factors of a unitary perfect number or prove that
inequality for such a number.

The arithmetic extends the argument in @hkvst's note #192026, using the
conditional floor 80843 and at most one element below 126943 obtained by
combining @Pixelstorm44's classification with the reserved-65537 budget.
-/

namespace Erdos1052ThinKernel

def abundanceConstant : ℚ :=
  (281474976710656 / 140740892133313) *
    (1 + 1 / (2 : ℚ) ^ 48) * (1 + 1 / 625000000)

/-- The exact upper estimate for at most two factors with the two cutoffs. -/
theorem two_factor_numeric :
    abundanceConstant * (1 + 1 / 80843) * (1 + 1 / 126943) < 2 := by
  norm_num [abundanceConstant]

/-- The exact upper estimate for at most three factors above the high cutoff. -/
theorem three_high_factor_numeric :
    abundanceConstant * (1 + 1 / 126943) ^ 3 < 2 := by
  norm_num [abundanceConstant]

private theorem factor_le {q M : ℕ} (hM : 0 < M) (hq : M ≤ q) :
    (1 : ℚ) + 1 / (q : ℚ) ≤ 1 + 1 / (M : ℚ) := by
  have hM' : (0 : ℚ) < M := by exact_mod_cast hM
  have hq' : (M : ℚ) ≤ q := by exact_mod_cast hq
  simpa only [add_comm] using add_le_add_left
    (one_div_le_one_div_of_le hM' hq') 1

private theorem prod_bound (T : Finset ℕ) (M k : ℕ) (hM : 0 < M)
    (hfloor : ∀ q ∈ T, M ≤ q) (hcard : T.card ≤ k) :
    ∏ q ∈ T, (1 + 1 / (q : ℚ)) ≤ (1 + 1 / (M : ℚ)) ^ k := by
  have hprod : ∏ q ∈ T, (1 + 1 / (q : ℚ)) ≤
      (1 + 1 / (M : ℚ)) ^ T.card := by
    calc
      _ ≤ ∏ _q ∈ T, (1 + 1 / (M : ℚ)) :=
        Finset.prod_le_prod (fun _ _ => by positivity)
          (fun q hq => factor_le hM (hfloor q hq))
      _ = _ := by simp
  exact hprod.trans (pow_le_pow_right₀ (le_add_of_nonneg_right (by positivity)) hcard)

/-- An explicit abundance requirement needs at least three factors when all
indices are at least 80843 and at most one lies below 126943. -/
theorem three_le_card_of_abundance (T : Finset ℕ)
    (hfloor : ∀ q ∈ T, 80843 ≤ q)
    (hsmall : (T.filter (fun q => q < 126943)).card ≤ 1)
    (habundance : 2 ≤ abundanceConstant * ∏ q ∈ T, (1 + 1 / (q : ℚ))) :
    3 ≤ T.card := by
  by_contra hcard
  have hc : T.card ≤ 2 := by omega
  have hprod : ∏ q ∈ T, (1 + 1 / (q : ℚ)) ≤
      (1 + 1 / 80843) * (1 + 1 / 126943) := by
    by_cases hex : ∃ q ∈ T, q < 126943
    · obtain ⟨q, hq, hqlow⟩ := hex
      have hrest : ∀ r ∈ T.erase q, 126943 ≤ r := by
        intro r hr
        by_contra hrhigh
        have he : q = r := Finset.card_le_one.mp hsmall q
          (Finset.mem_filter.mpr ⟨hq, hqlow⟩) r
          (Finset.mem_filter.mpr ⟨Finset.mem_of_mem_erase hr, by omega⟩)
        exact (Finset.mem_erase.mp hr).1 he.symm
      have hcrest : (T.erase q).card ≤ 1 := by
        have := Finset.card_erase_add_one hq
        omega
      have hprodrest := prod_bound (T.erase q) 126943 1 (by decide) hrest hcrest
      simp only [pow_one] at hprodrest
      rw [← Finset.mul_prod_erase T (fun q => 1 + 1 / (q : ℚ)) hq]
      exact mul_le_mul (factor_le (by decide) (hfloor q hq)) hprodrest
        (Finset.prod_nonneg (fun _ _ => by positivity)) (by positivity)
    · have hhigh : ∀ q ∈ T, 126943 ≤ q := by
        intro q hq
        by_contra h
        exact hex ⟨q, hq, by omega⟩
      calc
        _ ≤ (1 + 1 / (126943 : ℚ)) ^ 2 :=
          prod_bound T 126943 2 (by decide) hhigh hc
        _ ≤ _ := by norm_num
  have hlt : abundanceConstant * ∏ q ∈ T, (1 + 1 / (q : ℚ)) < 2 := by
    calc
      _ ≤ abundanceConstant * ((1 + 1 / 80843) * (1 + 1 / 126943)) :=
        mul_le_mul_of_nonneg_left hprod (by norm_num [abundanceConstant])
      _ < 2 := by simpa only [mul_assoc] using two_factor_numeric
  exact (not_lt_of_ge habundance) hlt

/-- An explicit abundance requirement needs at least four factors if every
index is at least 126943. -/
theorem four_le_card_of_abundance (T : Finset ℕ)
    (hfloor : ∀ q ∈ T, 126943 ≤ q)
    (habundance : 2 ≤ abundanceConstant * ∏ q ∈ T, (1 + 1 / (q : ℚ))) :
    4 ≤ T.card := by
  by_contra hcard
  have hc : T.card ≤ 3 := by omega
  have hprod := prod_bound T 126943 3 (by decide) hfloor hc
  have hlt : abundanceConstant * ∏ q ∈ T, (1 + 1 / (q : ℚ)) < 2 :=
    lt_of_le_of_lt
      (mul_le_mul_of_nonneg_left hprod (by norm_num [abundanceConstant]))
      three_high_factor_numeric
  exact (not_lt_of_ge habundance) hlt

#print axioms two_factor_numeric
#print axioms three_high_factor_numeric
#print axioms three_le_card_of_abundance
#print axioms four_le_card_of_abundance

end Erdos1052ThinKernel
