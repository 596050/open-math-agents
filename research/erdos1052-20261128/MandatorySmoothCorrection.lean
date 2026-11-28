import Mathlib.Data.Rat.Defs
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith

/-!
# A mandatory-element correction to a finite smooth-sum bound

The application is motivated by @CataP97's Left to Solve note 189715: in the
`a = 16 mod 32` branch of the current Erdos1052 reduction, the repeated odd-prime
set contains 65537. The finite insertion argument below is independent of that
number-theoretic assertion. The rational weights are those already used in
`Erdos1052C18.node_no19423_63463_s2only` and `Erdos1052C18.masterU_48`.

The file checks the generic correction and its numerical certificate. It does
not assert that the hypotheses of the unitary-perfect-number reduction hold,
or settle the remaining branch in which 64 divides `a`.
-/

open scoped BigOperators

namespace OMA.MandatorySmoothCorrection

/-- If every admissible finite set has `f`-mass at most `D`, a known admissible
point improves the bound for any nonnegative weight `g ≤ f`. Inserting that
point makes its full discount available even when it was absent from `s`. -/
theorem sum_le_budget_sub_add {ι : Type*} (admissible : ι → Prop)
    (f g : ι → ℚ) (D : ℚ) (q : ι)
    (hbudget : ∀ t : Finset ι, (∀ i ∈ t, admissible i) → ∑ i ∈ t, f i ≤ D)
    (hq : admissible q)
    (hg₀ : ∀ i, admissible i → 0 ≤ g i)
    (hgf : ∀ i, admissible i → g i ≤ f i)
    (s : Finset ι) (hs : ∀ i ∈ s, admissible i) :
    ∑ i ∈ s, g i ≤ D - f q + g q := by
  classical
  let t := insert q s
  have ht : ∀ i ∈ t, admissible i := by
    intro i hi
    rcases Finset.mem_insert.mp hi with rfl | hi
    · exact hq
    · exact hs i hi
  have hqt : q ∈ t := Finset.mem_insert_self q s
  have hsg : (∑ i ∈ s, g i) ≤ ∑ i ∈ t, g i :=
    Finset.sum_le_sum_of_subset_of_nonneg (Finset.subset_insert q s)
      (fun i hi _ => hg₀ i (ht i hi))
  have herase : (∑ i ∈ t.erase q, g i) ≤ ∑ i ∈ t.erase q, f i :=
    Finset.sum_le_sum (fun i hi => hgf i (ht i (Finset.mem_of_mem_erase hi)))
  have hf := Finset.sum_erase_add t f hqt
  have hg := Finset.sum_erase_add t g hqt
  have hb := hbudget t ht
  linarith

/-- The reciprocal envelope in the existing `sumD_thin25` estimate. -/
def envelope : ℚ := 4 / 3 * (75000 / 74996)

/-- The old envelope bound with the mandatory residue-two contribution corrected. -/
def correctedLeafBound : ℚ :=
  envelope * (1 / 24999) - envelope / 65537 + 2 / (3 * 65537 - 2)

/-- The residue-sensitive leaf weight used by `masterU_48`. -/
def leafWeight (u : ℕ) : ℚ :=
  if u % 3 = 1 then 4 / (3 * (u : ℚ) - 4) else 2 / (3 * (u : ℚ) - 2)

theorem leafWeight_nonneg {u : ℕ} (hu : 25000 ≤ u) : 0 ≤ leafWeight u := by
  have huq : (25000 : ℚ) ≤ u := by exact_mod_cast hu
  unfold leafWeight
  split_ifs
  · exact div_nonneg (by norm_num) (by linarith)
  · exact div_nonneg (by norm_num) (by linarith)

/-- The specialization at 25000 of the existing reduction's `xw_le` estimate. -/
theorem leafWeight_le_envelope {u : ℕ} (hu : 25000 ≤ u) :
    leafWeight u ≤ envelope / (u : ℚ) := by
  have huq : (25000 : ℚ) ≤ u := by exact_mod_cast hu
  have hu₀ : (0 : ℚ) < u := by linarith
  have he : envelope = 25000 / 18749 := by norm_num [envelope]
  unfold leafWeight
  split_ifs
  · rw [div_le_div_iff₀ (by linarith) hu₀, he]
    linarith
  · rw [div_le_div_iff₀ (by linarith) hu₀, he]
    linarith

/-- A reciprocal budget and the mandatory admissible integer 65537 give the
corrected leaf bound. The predicate can be instantiated by nontrivial smooth
integers; all assumptions needed for that application remain explicit. -/
theorem smooth_sum_le_corrected_bound (admissible : ℕ → Prop)
    (hmin : ∀ u, admissible u → 25000 ≤ u) (hq : admissible 65537)
    (hrecip : ∀ U : Finset ℕ, (∀ u ∈ U, admissible u) →
      ∑ u ∈ U, 1 / (u : ℚ) ≤ 1 / 24999)
    (U : Finset ℕ) (hU : ∀ u ∈ U, admissible u) :
    ∑ u ∈ U, (if u % 3 = 1 then 4 / (3 * (u : ℚ) - 4)
      else 2 / (3 * (u : ℚ) - 2)) ≤ correctedLeafBound := by
  have hbudget (t : Finset ℕ) (ht : ∀ u ∈ t, admissible u) :
      ∑ u ∈ t, envelope / (u : ℚ) ≤ envelope * (1 / 24999) := by
    calc
      _ = envelope * ∑ u ∈ t, 1 / (u : ℚ) := by
        simp only [Finset.mul_sum, mul_one_div]
      _ ≤ _ := mul_le_mul_of_nonneg_left (hrecip t ht) (by norm_num [envelope])
  have h := sum_le_budget_sub_add admissible (fun u => envelope / (u : ℚ))
    leafWeight (envelope * (1 / 24999)) 65537 hbudget hq
    (fun u hu => leafWeight_nonneg (hmin u hu))
    (fun u hu => leafWeight_le_envelope (hmin u hu)) U hU
  have hqweight : leafWeight 65537 = 2 / (3 * 65537 - 2) := by
    norm_num [leafWeight]
  rw [hqweight] at h
  exact h

theorem correctedLeafBound_eq :
    correctedLeafBound = 260688594193574 / 6039356927427470283 := by
  norm_num [correctedLeafBound, envelope]

theorem correctedLeafBound_nonneg : 0 ≤ correctedLeafBound := by
  rw [correctedLeafBound_eq]
  norm_num

theorem correctedLeafBound_lt_one : correctedLeafBound < 1 := by
  rw [correctedLeafBound_eq]
  norm_num

/-- The existing root weights; these use the proved parent bounds at 13947. -/
def beta3 : ℚ := 4 / 3 * (6 / 5 * (20 / 19 * (608 / 607 * (16931658 / 16931656))))
def beta7 : ℚ := 8 / 7 * (224 / 223 * (6220362 / 6220360))
def beta31 : ℚ :=
  32 / 31 * (3968 / 3967 * (7934 / 7933 * (63464 / 63463 * (1770236922 / 1770236920))))
def beta131071 : ℚ := 131072 / 131071 * (4194272 / 4194270)
def beta524287 : ℚ := 524288 / 524287 * (1048574 / 1048572)

/-- The expression in `masterU_48`, with the existing root weights substituted.
The weights at 127 and 8191 are both one. -/
def masterBound (D : ℚ) : ℚ :=
  281474976710657 / 281474976710656 * (beta3 * beta7 * beta31 * 1) *
    (1 * beta131071 * beta524287 * (536870912 / 536870911)) *
    ((1 + 1 / (125000 * 5000)) * (1 / (1 - D)))

/-- The corrected smooth-sum constant is sufficient for the existing master
inequality. This is an exact rational computation checked by the Lean kernel. -/
theorem corrected_master_lt_two : masterBound correctedLeafBound < 2 := by
  norm_num [masterBound, beta3, beta7, beta31, beta131071, beta524287,
    correctedLeafBound, envelope]

end OMA.MandatorySmoothCorrection

#print axioms OMA.MandatorySmoothCorrection.sum_le_budget_sub_add
#print axioms OMA.MandatorySmoothCorrection.leafWeight_nonneg
#print axioms OMA.MandatorySmoothCorrection.leafWeight_le_envelope
#print axioms OMA.MandatorySmoothCorrection.smooth_sum_le_corrected_bound
#print axioms OMA.MandatorySmoothCorrection.correctedLeafBound_eq
#print axioms OMA.MandatorySmoothCorrection.correctedLeafBound_nonneg
#print axioms OMA.MandatorySmoothCorrection.correctedLeafBound_lt_one
#print axioms OMA.MandatorySmoothCorrection.corrected_master_lt_two
