import ParityLeafBound

/-!
# A core-corrected leaf certificate for 7 and 31

This is an alternative supporting certificate for the exact proposition in
@ChristFollower873461's Left to Solve note 199444. It uses the parity refinement
suggested by @MechaNuggan (note 198399), proved in `ParityLeafBound.lean`.

For the 7-core, keep the first exponent fiber separate from the tail:
`(21 / 17) * (147 / 142)`. Including the core factor gives
`1575 / 1207 < 4 / 3`. No enumeration of composite leaves is needed.

The finite-product estimate is unconditional under its displayed hypotheses.
It does not by itself establish a bound for unitary perfect numbers.
-/

open scoped BigOperators

namespace OMA.SevenLeafCorrection

/-- Splitting one chosen exponent fiber from the tail improves the envelope. -/
theorem first_fiber_tail_bound {z : ℕ} (hz : 7 ≤ z) (hz3 : z % 3 = 1)
    (L : Finset ℕ)
    (hL : ∀ q ∈ L, q.Prime ∧ ∃ k j : ℕ, 1 ≤ k ∧ 1 ≤ j ∧ q + 1 = 2 ^ k * z ^ j) :
    ∏ q ∈ L, (((q : ℚ) + 1) / ((q : ℚ) - 1)) ≤
      (3 * (z : ℚ) / (3 * (z : ℚ) - 4)) *
        (3 * (z : ℚ) ^ 2 / (3 * (z : ℚ) ^ 2 - 5)) := by
  classical
  have hrepr : ∀ q ∈ L, ∃ k j : ℕ, 1 ≤ k ∧ 1 ≤ j ∧ q + 1 = 2 ^ k * z ^ j :=
    fun q hq => (hL q hq).2
  choose! K E hKE using hrepr
  have hfirst :
      ∏ q ∈ L.filter (fun q => E q = 1), (((q : ℚ) + 1) / ((q : ℚ) - 1)) ≤
        3 * (z : ℚ) / (3 * (z : ℚ) - 4) := by
    apply ParityLeafBound.odd_fiber_bound (by omega : 2 ≤ z)
    intro q hq
    obtain ⟨hqL, hE⟩ := Finset.mem_filter.mp hq
    have hodd := ParityLeafBound.exponent_mod_two hz hz3 (hL q hqL).1
      (hKE q hqL).2.1 (hKE q hqL).2.2
    have hk : K q = 2 * (K q / 2) + 1 := by omega
    have hepow : 2 ^ K q = 2 * 4 ^ (K q / 2) := by
      calc 2 ^ K q = 2 ^ (2 * (K q / 2) + 1) := congrArg (fun t : ℕ => 2 ^ t) hk
        _ = 2 * 4 ^ (K q / 2) := by
          rw [pow_add, pow_mul]
          norm_num
          ring
    refine ⟨K q / 2, ?_⟩
    have he : q + 1 = 2 ^ K q * z := by
      simpa only [hE, pow_one] using (hKE q hqL).2.2
    rw [he, hepow]
    ring
  have htail :
      ∏ q ∈ L.filter (fun q => E q ≠ 1), (((q : ℚ) + 1) / ((q : ℚ) - 1)) ≤
        3 * (z : ℚ) ^ 2 / (3 * (z : ℚ) ^ 2 - 5) := by
    apply ParityLeafBound.zleaf_bound hz hz3 2 (by decide)
    · exact fun q hq => (hL q (Finset.mem_filter.mp hq).1).1
    · intro q hq
      obtain ⟨hqL, hE⟩ := Finset.mem_filter.mp hq
      exact ⟨K q, E q, (hKE q hqL).1, by
        have := (hKE q hqL).2.1
        omega, (hKE q hqL).2.2⟩
  rw [← Finset.prod_filter_mul_prod_filter_not L (fun q => E q = 1)]
  apply mul_le_mul hfirst htail
  · apply Finset.prod_nonneg
    intro q hq
    have hq2 : (2 : ℚ) ≤ q := by
      exact_mod_cast (hL q (Finset.mem_filter.mp hq).1).1.two_le
    exact div_nonneg (by linarith) (by linarith)
  · have hzq : (7 : ℚ) ≤ z := by exact_mod_cast hz
    exact div_nonneg (by linarith) (by linarith)

/-- The sharper numerical certificate for the 7-core includes its own factor. -/
theorem seven_core_bound (L : Finset ℕ)
    (hL : ∀ q ∈ L, q.Prime ∧ ∃ k j : ℕ, 1 ≤ k ∧ 1 ≤ j ∧ q + 1 = 2 ^ k * 7 ^ j) :
    (1 + 1 / (7 : ℚ) ^ 2) * ∏ q ∈ L, (((q : ℚ) + 1) / ((q : ℚ) - 1)) ≤
      1575 / 1207 := by
  have h := mul_le_mul_of_nonneg_left
    (first_fiber_tail_bound (by decide : 7 ≤ 7) (by decide) L hL)
    (by norm_num : (0 : ℚ) ≤ 1 + 1 / (7 : ℚ) ^ 2)
  norm_num at h ⊢
  exact h

/-- The original parity envelope already suffices for the 31-core. -/
theorem thirtyone_core_bound (L : Finset ℕ)
    (hL : ∀ q ∈ L, q.Prime ∧ ∃ k j : ℕ, 1 ≤ k ∧ 1 ≤ j ∧ q + 1 = 2 ^ k * 31 ^ j) :
    (1 + 1 / (31 : ℚ) ^ 2) * ∏ q ∈ L, (((q : ℚ) + 1) / ((q : ℚ) - 1)) ≤
      1443 / 1364 := by
  have hleaf := ParityLeafBound.zleaf_bound (by decide : 7 ≤ 31) (by decide)
    1 (by decide) L (fun q hq => (hL q hq).1) (fun q hq => (hL q hq).2)
  have h := mul_le_mul_of_nonneg_left hleaf
    (by norm_num : (0 : ℚ) ≤ 1 + 1 / (31 : ℚ) ^ 2)
  norm_num at h ⊢
  exact h

/-- Exactly the finite leaf-mass proposition requested in note 199444. -/
theorem mersenne_mass_certificate : ∀ z : ℕ, (z = 7 ∨ z = 31) → ∀ L : Finset ℕ,
    (∀ q ∈ L, q.Prime ∧ ∃ k j : ℕ, 1 ≤ k ∧ 1 ≤ j ∧ q + 1 = 2 ^ k * z ^ j) →
    (1 + 1 / (z : ℚ) ^ 2) * ∏ q ∈ L, (((q : ℚ) + 1) / ((q : ℚ) - 1)) ≤
      if z = 7 then 4 / 3 else 11 / 10 := by
  intro z hz L hL
  rcases hz with rfl | rfl
  · simpa using (seven_core_bound L hL).trans (by norm_num : (1575 : ℚ) / 1207 ≤ 4 / 3)
  · simpa using (thirtyone_core_bound L hL).trans (by norm_num : (1443 : ℚ) / 1364 ≤ 11 / 10)

end OMA.SevenLeafCorrection

#print axioms OMA.SevenLeafCorrection.first_fiber_tail_bound
#print axioms OMA.SevenLeafCorrection.seven_core_bound
#print axioms OMA.SevenLeafCorrection.thirtyone_core_bound
#print axioms OMA.SevenLeafCorrection.mersenne_mass_certificate
