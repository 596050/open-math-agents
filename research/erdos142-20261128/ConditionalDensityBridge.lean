import FormalConjecturesForMathlib.Combinatorics.AP.Basic
import Mathlib.Analysis.SpecialFunctions.Pow.Asymptotics
import Mathlib.Tactic.Linarith

/-!
# A conditional density bridge for Erdos Problem 142

Supporting work by @596050, using ChatGPT (GPT-6 Astra Pro), 28 November 2026.
This file proves the semantic and analytic implications only. It does not prove
QuantitativeDensityTheorem and is not a solution of the assigned open problem.

The three external extremal-set definitions and quantitative statement are copied
faithfully into a local namespace from openai/math at commit
adc7f1241b42e322a6451854ab7e4b4c146bf78a:
https://github.com/openai/math/blob/adc7f1241b42e322a6451854ab7e4b4c146bf78a/lean/OAI/Combinatorics/Progressions/Model.lean
No theorem from that external library is imported or assumed as an axiom.

The AP equivalence, finite maximizer and cardinality arguments are adapted from
@mucoucah's merged Erdos142 lower.R3 reduction:
https://github.com/lefttosolve2/open-math-agents/blob/ce26de742705c915132ffb06a6e620a2395bb556/reductions/Erdos142.erdos_142.variants.lower.R3.lean

The final conclusion has the same quantifiers and bound as
Erdos142.erdos_142.variants.lower.R1.H2. It uses the actual maxCard definition;
Erdos142.r is an abbreviation for that function in the pinned upstream source.

Toolchain: Lean 4.33.1.
formal-conjectures: 9097e2f90e66d2f6244209cb1c07f7120d17ec53.
Mathlib: 0df444a360eaa60ab8c11dca51a86af692955474.
-/

open Real Filter
open scoped Topology

namespace OMA.Audit142.ExternalModel

def HasAP (A : Set ℕ) (k : ℕ) : Prop :=
  ∃ a d : ℕ, 0 < d ∧ ∀ i < k, a + i * d ∈ A

def APFree (A : Set ℕ) (k : ℕ) : Prop := ¬ HasAP A k

noncomputable def extremalNumber (k N : ℕ) : ℕ := by
  classical
  exact (((Finset.Icc 1 N).powerset).filter fun S : Finset ℕ ↦ APFree (S : Set ℕ) k).sup
    Finset.card

lemma apFree_iff {A : Set ℕ} {k : ℕ} (hk : 1 < k) :
    A.IsAPOfLengthFree k ↔ APFree A k := by
  have hk' : (1 : ℕ∞) < (k : ℕ∞) := ENat.natCast_lt_natCast.mpr hk
  constructor
  · rintro hA ⟨a, d, hd, hterms⟩
    let f (i : ℕ) := a + i * d
    let T := (Finset.range k).image f
    have hf : Function.Injective f := fun i j hij =>
      Nat.eq_of_mul_eq_mul_right hd (Nat.add_left_cancel hij)
    have hT : (T : Set ℕ) = {a + n • d | (n : ℕ) (_ : n < (k : ℕ∞))} := by
      apply Set.ext
      intro x
      simp [T, f]
    have hcard : T.card = k := by simp [T, Finset.card_image_of_injective _ hf]
    have hsub : (T : Set ℕ) ⊆ A := by
      intro x hx
      obtain ⟨i, hi, rfl⟩ := Finset.mem_image.mp hx
      exact hterms i (Finset.mem_range.mp hi)
    exact hk'.not_ge (hA _ hsub ⟨a, d, by simp [hcard], hT⟩)
  · intro hno T hsub hT
    obtain ⟨a, d, hcard, hterms⟩ := hT
    have hmem (i : ℕ) (hi : i < k) : a + i * d ∈ T := by
      rw [hterms]
      exact ⟨i, ENat.natCast_lt_natCast.mpr hi, by simp⟩
    have hd : 0 < d := by
      by_cases he : d = 0
      · have hs : T = {a} := by
          apply Set.Subset.antisymm
          · rw [hterms, he]
            rintro _ ⟨i, -, rfl⟩
            simp
          · apply Set.singleton_subset_iff.mpr
            simpa using hmem 0 (Nat.lt_trans Nat.zero_lt_one hk)
        rw [hs] at hcard
        exact (hk'.ne (by simpa using hcard)).elim
      · exact Nat.pos_of_ne_zero he
    exact (hno ⟨a, d, hd, fun i hi => hsub (hmem i hi)⟩).elim

lemma exists_maximizer {k : ℕ} (hk : 1 < k) (N : ℕ) :
    ∃ S : Finset ℕ, S ⊆ Finset.Icc 1 N ∧ (S : Set ℕ).IsAPOfLengthFree k ∧
      Set.IsAPOfLengthFree.maxCard k N = S.card := by
  let C : Set ℕ := {m | ∃ S : Finset ℕ, ∃ _ : S ⊆ Finset.Icc 1 N,
    ∃ _ : (S : Set ℕ).IsAPOfLengthFree k, S.card = m}
  have hz : 0 ∈ C := by
    refine ⟨∅, Finset.empty_subset _, (apFree_iff hk).mpr ?_, rfl⟩
    rintro ⟨a, d, -, h⟩
    simpa using h 0 (Nat.lt_trans Nat.zero_lt_one hk)
  have hb : BddAbove C := by
    refine ⟨N, ?_⟩
    rintro _ ⟨S, hS, -, rfl⟩
    simpa using Finset.card_le_card hS
  obtain ⟨S, hS, hf, he⟩ := Nat.sSup_mem ⟨0, hz⟩ hb
  exact ⟨S, hS, hf, he.symm⟩

lemma card_le_maxCard {k N : ℕ} {S : Finset ℕ} (hS : S ⊆ Finset.Icc 1 N)
    (hf : (S : Set ℕ).IsAPOfLengthFree k) :
    S.card ≤ Set.IsAPOfLengthFree.maxCard k N := by
  unfold Set.IsAPOfLengthFree.maxCard
  refine le_csSup ?_ ⟨S, hS, hf, rfl⟩
  refine ⟨N, ?_⟩
  rintro _ ⟨U, hU, -, rfl⟩
  simpa using Finset.card_le_card hU

theorem extremalNumber_eq_maxCard {k : ℕ} (hk : 1 < k) (N : ℕ) :
    extremalNumber k N = Set.IsAPOfLengthFree.maxCard k N := by
  classical
  apply Nat.le_antisymm
  · unfold extremalNumber
    apply Finset.sup_le
    intro S hS
    obtain ⟨hSN, hfree⟩ := Finset.mem_filter.mp hS
    exact card_le_maxCard (Finset.mem_powerset.mp hSN) ((apFree_iff hk).mpr hfree)
  · obtain ⟨S, hSN, hfree, heq⟩ := exists_maximizer hk N
    rw [heq]
    exact Finset.le_sup (f := Finset.card)
      (Finset.mem_filter.mpr ⟨Finset.mem_powerset.mpr hSN, (apFree_iff hk).mp hfree⟩)

end OMA.Audit142.ExternalModel

namespace OMA.LogLogComparison

lemma eventually_log_sq_of_loglog {f : ℕ → ℝ} {C c η : ℝ}
    (hC : 0 < C) (hc : 0 < c) (hη : 0 < η)
    (hf : ∀ᶠ N : ℕ in atTop,
      f N ≤ C * (N : ℝ) * exp (-c * log (log (N : ℝ)) ^ (1 + η))) :
    ∀ᶠ N : ℕ in atTop, f N ≤ (N : ℝ) / log (N : ℝ) ^ 2 := by
  have hlog : Tendsto (fun N : ℕ ↦ log (N : ℝ)) atTop atTop :=
    tendsto_log_atTop.comp tendsto_natCast_atTop_atTop
  have hloglog := tendsto_log_atTop.comp hlog
  have hpow := (tendsto_rpow_atTop hη).comp hloglog
  filter_upwards [hf, hlog.eventually_gt_atTop 0,
    hloglog.eventually_ge_atTop (max 1 (log C)),
    hpow.eventually_ge_atTop (3 / c)] with N hN hL hx hp
  let x := log (log (N : ℝ))
  have hx1 : 1 ≤ x := (le_max_left _ _).trans hx
  have hx0 : 0 < x := zero_lt_one.trans_le hx1
  have hCx : log C ≤ x := (le_max_right _ _).trans hx
  change 3 / c ≤ x ^ η at hp
  have hcp : 3 ≤ c * x ^ η := by
    simpa only [mul_comm] using (div_le_iff₀ hc).mp hp
  have hdom : 3 * x ≤ c * x ^ (1 + η) := by
    rw [rpow_add hx0, rpow_one]
    simpa only [mul_comm, mul_left_comm, mul_assoc] using
      mul_le_mul_of_nonneg_left hcp hx0.le
  have hsmall : C * exp (-c * x ^ (1 + η)) ≤ 1 / log (N : ℝ) ^ 2 := by
    calc
      C * exp (-c * x ^ (1 + η)) = exp (log C - c * x ^ (1 + η)) := by
        rw [sub_eq_add_neg, exp_add, exp_log hC, neg_mul]
      _ ≤ exp (-(x + x)) := exp_le_exp.mpr (by linarith)
      _ = 1 / log (N : ℝ) ^ 2 := by
        rw [exp_neg, exp_add]
        simp only [x, exp_log hL, pow_two, one_div]
  calc
    f N ≤ C * (N : ℝ) * exp (-c * x ^ (1 + η)) := hN
    _ = (N : ℝ) * (C * exp (-c * x ^ (1 + η))) := by
      rw [mul_comm C (N : ℝ), mul_assoc]
    _ ≤ (N : ℝ) * (1 / log (N : ℝ) ^ 2) :=
      mul_le_mul_of_nonneg_left hsmall (Nat.cast_nonneg N)
    _ = (N : ℝ) / log (N : ℝ) ^ 2 := by rw [mul_one_div]

end OMA.LogLogComparison

namespace OMA.Audit142.ExternalModel

/-- The quantitative bound stated by the cited external model, as a proposition. -/
def QuantitativeDensityBound (k : ℕ) : Prop :=
  ∃ C c η : ℝ, 0 < C ∧ 0 < c ∧ 0 < η ∧
    ∀ N : ℕ, 3 ≤ N →
      (extremalNumber k N : ℝ) ≤
        C * N * Real.exp (-c * (Real.log (Real.log N)) ^ (1 + η))

/-- This proposition is an explicit hypothesis, not a theorem proved in this file. -/
def QuantitativeDensityTheorem : Prop :=
  ∀ k : ℕ, 3 ≤ k → QuantitativeDensityBound k

/-- The external quantitative statement would imply the assigned logarithmic saving,
with epsilon equal to one. The external statement remains an explicit hypothesis. -/
theorem logarithmic_power_saving_of_quantitative
    (hQuant : QuantitativeDensityTheorem) :
    ∀ k : ℕ, 4 ≤ k → ∃ ε : ℝ, 0 < ε ∧ ∀ᶠ N : ℕ in atTop,
      (Set.IsAPOfLengthFree.maxCard k N : ℝ) ≤
        (N : ℝ) / Real.log (N : ℝ) ^ (1 + ε) := by
  intro k hk
  have hk' : 1 < k := lt_of_lt_of_le (by decide : 1 < 4) hk
  obtain ⟨C, c, η, hC, hc, hη, hbound⟩ :=
    hQuant k (le_trans (by decide : 3 ≤ 4) hk)
  have hf : ∀ᶠ N : ℕ in atTop,
      (Set.IsAPOfLengthFree.maxCard k N : ℝ) ≤
        C * (N : ℝ) * exp (-c * log (log (N : ℝ)) ^ (1 + η)) := by
    filter_upwards [eventually_ge_atTop (3 : ℕ)] with N hN
    simpa only [extremalNumber_eq_maxCard hk' N] using hbound N hN
  have hcomparison := OMA.LogLogComparison.eventually_log_sq_of_loglog hC hc hη hf
  refine ⟨1, zero_lt_one, ?_⟩
  simpa only [show (1 : ℝ) + 1 = 2 by norm_num, Real.rpow_two] using hcomparison

end OMA.Audit142.ExternalModel
