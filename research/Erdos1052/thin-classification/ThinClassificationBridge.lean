import ThinProductBudget

/-!
# A conditional uniqueness bridge for the thin kernel

This file extends the checked product lemmas in `ThinProductBudget.lean`.
Its classification interface is the three-shape conclusion in @Pixelstorm44's
PR #39854 (head 0f049f2c9f24fb5a9267c1a62f274fa286b7a7d1). The predicate `Extra`
is left abstract, so the argument requires no number-theoretic imports.

Membership of 65537 remains an explicit hypothesis. It is available in the
conditional exponent-residue branch of PR #38836, not in every thin-kernel case.
The conclusion excludes two classified values in the indicated window; it does
not establish a uniform bound for the exponent of 2.
-/

namespace Erdos1052ThinKernel

/-- Reserving the factor for 65537 leaves room for at most one element at most 63472. -/
theorem small_kernel_unique (S : Finset ℕ)
    (hpos : ∀ z ∈ S, 0 < z)
    (hY : ∏ z ∈ S, (1 + 5 / (z : ℚ)) ≤ 5001 / 5000)
    (h65537 : 65537 ∈ S)
    {x y : ℕ} (hx : x ∈ S) (hxB : x ≤ 63472)
    (hy : y ∈ S) (hyB : y ≤ 63472) : x = y := by
  by_contra hne
  have hxT : x ∈ S.erase 65537 := Finset.mem_erase.mpr ⟨by omega, hx⟩
  have hyT : y ∈ S.erase 65537 := Finset.mem_erase.mpr ⟨by omega, hy⟩
  have hpair : (1 + 5 / (x : ℚ)) * (1 + 5 / (y : ℚ)) ≤
      327750537 / 327710000 := by
    calc
      _ = ∏ z ∈ ({x, y} : Finset ℕ), (1 + 5 / (z : ℚ)) := by simp [hne]
      _ ≤ ∏ z ∈ S.erase 65537, (1 + 5 / (z : ℚ)) :=
        Finset.prod_le_prod_of_subset_of_one_le
          (Finset.insert_subset_iff.mpr ⟨hxT, Finset.singleton_subset_iff.mpr hyT⟩)
          (fun z _ => by positivity)
          (fun z _ _ => le_add_of_nonneg_right (by positivity))
      _ ≤ _ := residual_budget S hY h65537
  have hxq : (0 : ℚ) < x := by exact_mod_cast hpos x hx
  have hyq : (0 : ℚ) < y := by exact_mod_cast hpos y hy
  have hxBq : (x : ℚ) ≤ 63472 := by exact_mod_cast hxB
  have hyBq : (y : ℚ) ≤ 63472 := by exact_mod_cast hyB
  have hfx : (1 + 5 / 63472 : ℚ) ≤ 1 + 5 / (x : ℚ) := by
    have := div_le_div_of_nonneg_left (show (0 : ℚ) ≤ 5 by norm_num) hxq hxBq
    linarith only [this]
  have hfy : (1 + 5 / 63472 : ℚ) ≤ 1 + 5 / (y : ℚ) := by
    have := div_le_div_of_nonneg_left (show (0 : ℚ) ≤ 5 by norm_num) hyq hyBq
    linarith only [this]
  have hlow := mul_le_mul hfx hfy (by norm_num : (0 : ℚ) ≤ 1 + 5 / 63472)
    (by positivity : (0 : ℚ) ≤ 1 + 5 / (x : ℚ))
  have hcontra := hlow.trans hpair
  norm_num at hcontra

/-- Cardinal version of the reserved-factor uniqueness bound. -/
theorem small_kernel_card_le_one (S : Finset ℕ)
    (hpos : ∀ z ∈ S, 0 < z)
    (hY : ∏ z ∈ S, (1 + 5 / (z : ℚ)) ≤ 5001 / 5000)
    (h65537 : 65537 ∈ S) : (S.filter (fun z => z ≤ 63472)).card ≤ 1 := by
  apply Finset.card_le_one.mpr
  intro x hx y hy
  exact small_kernel_unique S hpos hY h65537
    (Finset.mem_filter.mp hx).1 (Finset.mem_filter.mp hx).2
    (Finset.mem_filter.mp hy).1 (Finset.mem_filter.mp hy).2

/-- The exact three-shape interface; `Extra` can be the source's extra-prime predicate. -/
def WindowShape (S : Finset ℕ) (Extra : ℕ → Prop) (q : ℕ) : Prop :=
  ∃ z ∈ S, z ≤ 63472 ∧
    ((q + 1 = 2 * z ∧ z % 3 = 1) ∨
     (q + 1 = 4 * z ∧ z % 3 = 2) ∨
     (q + 3 = 4 * z ∧ z % 3 = 1 ∧ Extra (2 * z - 1)))

/-- The improved kernel floor eliminates both shapes involving four times the witness. -/
theorem classified_window_normal_form (S : Finset ℕ)
    (hpos : ∀ z ∈ S, 0 < z)
    (hY : ∏ z ∈ S, (1 + 5 / (z : ℚ)) ≤ 5001 / 5000)
    (h65537 : 65537 ∈ S) {Extra : ℕ → Prop} {q : ℕ}
    (hq : q < 126943) (hshape : WindowShape S Extra q) :
    ∃ z ∈ S, z ≤ 63472 ∧ q + 1 = 2 * z ∧ z % 3 = 1 ∧ 80843 ≤ q := by
  obtain ⟨z, hz, hzB, hs⟩ := hshape
  have hzfloor := lower_bound_of_mem_65537 S hpos hY h65537 z hz
  refine ⟨z, hz, hzB, ?_, ?_, ?_⟩ <;> omega

/-- Any two values below 126943 satisfying the verified classifier must coincide. -/
theorem classified_window_unique (S : Finset ℕ)
    (hpos : ∀ z ∈ S, 0 < z)
    (hY : ∏ z ∈ S, (1 + 5 / (z : ℚ)) ≤ 5001 / 5000)
    (h65537 : 65537 ∈ S) {Extra : ℕ → Prop} {a b : ℕ}
    (ha : a < 126943) (hb : b < 126943)
    (hsa : WindowShape S Extra a) (hsb : WindowShape S Extra b) : a = b := by
  obtain ⟨x, hx, hxB, hax, _, _⟩ :=
    classified_window_normal_form S hpos hY h65537 ha hsa
  obtain ⟨y, hy, hyB, hby, _, _⟩ :=
    classified_window_normal_form S hpos hY h65537 hb hsb
  have := small_kernel_unique S hpos hY h65537 hx hxB hy hyB
  omega

/-- In particular, the two-window-value case is impossible under membership of 65537. -/
theorem two_window_case_impossible (S : Finset ℕ)
    (hpos : ∀ z ∈ S, 0 < z)
    (hY : ∏ z ∈ S, (1 + 5 / (z : ℚ)) ≤ 5001 / 5000)
    (h65537 : 65537 ∈ S) {Extra : ℕ → Prop} {a b : ℕ}
    (ha : a < 126943) (hb : b < 126943)
    (hsa : WindowShape S Extra a) (hsb : WindowShape S Extra b)
    (hab : a < b) : False := by
  have := classified_window_unique S hpos hY h65537 ha hb hsa hsb
  omega

#print axioms small_kernel_unique
#print axioms small_kernel_card_le_one
#print axioms classified_window_normal_form
#print axioms classified_window_unique
#print axioms two_window_case_impossible

end Erdos1052ThinKernel
