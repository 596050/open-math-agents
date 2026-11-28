import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith

/-!
# Finite self-energy and retained-spectrum bounds

Analytic motivation: @zeemy23's Left to Solve note 185894 and the manuscript
https://github.com/zeemy23/open-math-agents/blob/57a4b39e3fcfaf131dbe2d00aeae480da0889014/research/erdos142/upper-bound/UpperBound.md

These are finite real inequalities. All positivity, self-energy, and damped-mass
hypotheses are explicit. No Fourier identity, Bohr-set theorem, almost-periodicity
input, density increment, or upper bound for progression-free sets is asserted.
-/

open scoped BigOperators

namespace OMA.SpectralEnergyBridge

variable {ι : Type*}

/-- The average of two self-energies bounds their mixed mass. No signs are needed. -/
theorem mixed_mass_le_half_self_energies (s : Finset ι) (a b₁ b₂ : ι → ℝ) :
    ∑ i ∈ s, a i ^ 2 * b₁ i * b₂ i ≤
      ((∑ i ∈ s, a i ^ 2 * b₁ i ^ 2) + (∑ i ∈ s, a i ^ 2 * b₂ i ^ 2)) / 2 := by
  have pointwise (i : ι) :
      2 * (a i ^ 2 * b₁ i * b₂ i) ≤ a i ^ 2 * b₁ i ^ 2 + a i ^ 2 * b₂ i ^ 2 := by
    nlinarith only [sq_nonneg (a i * b₁ i - a i * b₂ i)]
  have hsum := Finset.sum_le_sum (fun i (_ : i ∈ s) => pointwise i)
  rw [← Finset.mul_sum, Finset.sum_add_distrib] at hsum
  linarith

/-- The damped mass is at most the retained mass plus `θ^n` times the total mass.
The estimate is valid for every nonnegative cutoff, including cutoffs above one. -/
theorem damped_mass_le_retained_add (s : Finset ι) (w q : ι → ℝ)
    (θ : ℝ) (n : ℕ) (hw : ∀ i ∈ s, 0 ≤ w i)
    (hq₀ : ∀ i ∈ s, 0 ≤ q i) (hq₁ : ∀ i ∈ s, q i ≤ 1) (hθ : 0 ≤ θ) :
    ∑ i ∈ s, q i ^ n * w i ≤
      (∑ i ∈ s.filter (fun i => θ ≤ q i), w i) + θ ^ n * ∑ i ∈ s, w i := by
  classical
  have pointwise (i : ι) (hi : i ∈ s) :
      q i ^ n * w i ≤ (if θ ≤ q i then w i else 0) + θ ^ n * w i := by
    by_cases hretained : θ ≤ q i
    · rw [if_pos hretained]
      have hpow := pow_le_one₀ (hq₀ i hi) (hq₁ i hi) (n := n)
      have hmul := mul_le_mul_of_nonneg_right hpow (hw i hi)
      have hloss := mul_nonneg (pow_nonneg hθ n) (hw i hi)
      linarith
    · rw [if_neg hretained, zero_add]
      exact mul_le_mul_of_nonneg_right
        (pow_le_pow_left₀ (hq₀ i hi) (le_of_lt (lt_of_not_ge hretained)) n) (hw i hi)
  have hsum := Finset.sum_le_sum pointwise
  simpa only [Finset.sum_add_distrib, Finset.sum_filter, Finset.mul_sum] using hsum

/-- Two self-energy bounds and the damped lower bound force the required mass
on the inclusive half-threshold spectrum. -/
theorem retained_spectral_mass (s : Finset ι) (a b₁ b₂ q : ι → ℝ) (H : ℝ)
    (hH : 0 ≤ H) (hb₁ : ∀ i ∈ s, 0 ≤ b₁ i) (hb₂ : ∀ i ∈ s, 0 ≤ b₂ i)
    (hq₀ : ∀ i ∈ s, 0 ≤ q i) (hq₁ : ∀ i ∈ s, q i ≤ 1)
    (henergy₁ : (∑ i ∈ s, a i ^ 2 * b₁ i ^ 2) ≤ 256 * H)
    (henergy₂ : (∑ i ∈ s, a i ^ 2 * b₂ i ^ 2) ≤ 256 * H)
    (hdamped : (511 / 512 : ℝ) * H ≤ ∑ i ∈ s, q i ^ 40 * a i ^ 2 * b₁ i * b₂ i) :
    (255 / 256 : ℝ) * H ≤
      ∑ i ∈ s.filter (fun i => (1 / 2 : ℝ) ≤ q i), a i ^ 2 * b₁ i * b₂ i := by
  have hw (i : ι) (hi : i ∈ s) : 0 ≤ a i ^ 2 * b₁ i * b₂ i :=
    mul_nonneg (mul_nonneg (sq_nonneg _) (hb₁ i hi)) (hb₂ i hi)
  have htotal : (∑ i ∈ s, a i ^ 2 * b₁ i * b₂ i) ≤ 256 * H := by
    have h := mixed_mass_le_half_self_energies s a b₁ b₂
    linarith
  have hcut := damped_mass_le_retained_add s (fun i => a i ^ 2 * b₁ i * b₂ i)
    q (1 / 2) 40 hw hq₀ hq₁ (by norm_num)
  have hloss : (1 / 2 : ℝ) ^ 40 * (∑ i ∈ s, a i ^ 2 * b₁ i * b₂ i) ≤
      (1 / 512 : ℝ) * H := by
    calc
      _ ≤ (1 / 2 : ℝ) ^ 40 * (256 * H) :=
        mul_le_mul_of_nonneg_left htotal (pow_nonneg (by norm_num) 40)
      _ = ((1 / 2 : ℝ) ^ 40 * 256) * H := by ring
      _ ≤ (1 / 512 : ℝ) * H := mul_le_mul_of_nonneg_right (by norm_num) hH
  have hdamped' : (511 / 512 : ℝ) * H ≤
      ∑ i ∈ s, q i ^ 40 * (a i ^ 2 * b₁ i * b₂ i) := by
    simpa only [mul_assoc] using hdamped
  linarith

end OMA.SpectralEnergyBridge

#print axioms OMA.SpectralEnergyBridge.mixed_mass_le_half_self_energies
#print axioms OMA.SpectralEnergyBridge.damped_mass_le_retained_add
#print axioms OMA.SpectralEnergyBridge.retained_spectral_mass
