import WheelLeaf1995
import WheelFiberBridge
import Mathlib.Data.Nat.GCD.Basic

/-!
# Rational fibers for the modulus-1995 integer certificates

This instantiates `WheelFiberBridge` with the separately checked integer data
in `WheelLeaf1995`. Exponents start at one; the factor-four tail also requires
the explicit successor residue `(q + 1) % 3 = 2`.

The conclusions concern finite weighted products. Applying the weights to a
unitary-perfect-number factor graph requires the separate edge inequalities.
-/

open scoped BigOperators

namespace OMA.WheelFiber1995

open WheelLeaf1995

def alpha1995 (q : ℕ) : ℚ := (alphaNum q : ℚ) / 1048576

def weight1995 (q : ℕ) : ℚ :=
  if validResidue q then ((q : ℚ) + 1) / ((q : ℚ) - alpha1995 q) else 1

theorem alphaNum_bounds_all (q : ℕ) : 32768 ≤ alphaNum q ∧ alphaNum q ≤ 1048576 := by
  have h := WheelLeaf1995.alpha_bounds ⟨q % 1995, Nat.mod_lt q (by decide)⟩
  simpa only [alphaNum, Nat.mod_mod] using h

theorem alpha1995_bounds (q : ℕ) : (1 : ℚ) / 32 ≤ alpha1995 q ∧ alpha1995 q ≤ 1 := by
  have h := alphaNum_bounds_all q
  have hlo : (32768 : ℚ) ≤ alphaNum q := by exact_mod_cast h.1
  have hhi : (alphaNum q : ℚ) ≤ 1048576 := by exact_mod_cast h.2
  unfold alpha1995
  constructor <;> linarith

theorem weight1995_of_invalid {q : ℕ} (hq : validResidue q = false) : weight1995 q = 1 := by
  simp [weight1995, hq]

theorem one_le_weight1995 {q : ℕ} (hq : 2 ≤ q) : 1 ≤ weight1995 q := by
  unfold weight1995
  split_ifs with hv
  · have hqq : (2 : ℚ) ≤ q := by exact_mod_cast hq
    have ha := alpha1995_bounds q
    rw [le_div_iff₀ (by linarith)]
    linarith
  · exact le_rfl

theorem residue_shift {K u : ℕ} (hKu : 1 ≤ K * u) :
    (K * u - 1) % 1995 = (K * (u % 1995) + 1994) % 1995 := by
  have h1 : (K * u - 1) + 1995 = K * u + 1994 := by omega
  calc (K * u - 1) % 1995
      = ((K * u - 1) + 1995) % 1995 := (Nat.add_mod_right _ 1995).symm
    _ = (K * u + 1994) % 1995 := by rw [h1]
    _ = (K * (u % 1995) + 1994) % 1995 := by
      conv_lhs => rw [Nat.add_mod, Nat.mul_mod K u]
      conv_rhs => rw [Nat.add_mod, Nat.mul_mod K (u % 1995), Nat.mod_mod]

theorem single_weight1995_le {H u : ℕ} (hH : 2 ≤ H) (hu : H ≤ u)
    (htab : ∀ r : Fin 1995, ∀ k : Fin 14,
      let q := (2 ^ (k.val + 1) * r.val + 1994) % 1995
      validResidue q = true →
      1000000 * H * (1048576 + alphaNum q) ≤
        gammaNum H r.val (k.val + 1) *
          (H * 1048576 * 2 ^ (k.val + 1) - (1048576 + alphaNum q)))
    (k : Fin 14) :
    weight1995 (2 ^ (k.val + 1) * u - 1) ≤
      1 + (gammaNum H (u % 1995) (k.val + 1) : ℚ) / 1000000 * (1 / (u : ℚ)) := by
  have hk2 : 2 ≤ 2 ^ (k.val + 1) := by
    rw [pow_succ']
    have : 1 ≤ 2 ^ k.val := Nat.one_le_two_pow
    omega
  have hKu : 4 ≤ 2 ^ (k.val + 1) * u := by
    simpa using Nat.mul_le_mul hk2 (hH.trans hu)
  have hmod := residue_shift (by omega : 1 ≤ 2 ^ (k.val + 1) * u)
  have hv_eq : validResidue (2 ^ (k.val + 1) * u - 1) =
      validResidue ((2 ^ (k.val + 1) * (u % 1995) + 1994) % 1995) := by
    simp only [validResidue, hmod, Nat.mod_mod]
  have ha_eq : alphaNum (2 ^ (k.val + 1) * u - 1) =
      alphaNum ((2 ^ (k.val + 1) * (u % 1995) + 1994) % 1995) := by
    simp only [alphaNum, hmod, Nat.mod_mod]
  unfold weight1995
  by_cases hv : validResidue ((2 ^ (k.val + 1) * (u % 1995) + 1994) % 1995) = true
  · have hv0 := hv_eq.trans hv
    rw [if_pos hv0, alpha1995, ha_eq]
    exact WheelFiberBridge.single_integer_factor_le hH hu hk2
      (alphaNum_bounds_all _).2 (htab ⟨u % 1995, Nat.mod_lt u (by decide)⟩ k hv)
  · have hv0 : ¬validResidue (2 ^ (k.val + 1) * u - 1) = true :=
      fun h => hv (hv_eq.symm.trans h)
    rw [if_neg hv0]
    have hnn : (0 : ℚ) ≤
        (gammaNum H (u % 1995) (k.val + 1) : ℚ) / 1000000 * (1 / (u : ℚ)) :=
      mul_nonneg (div_nonneg (Nat.cast_nonneg _) (by norm_num))
        (div_nonneg zero_le_one (Nat.cast_nonneg u))
    linarith

theorem partialNum_eq (H r k : ℕ) :
    WheelFiberBridge.partialNum H (gammaNum H r) k = partialGammaNum H r k := by
  induction k with
  | zero => rfl
  | succ k ih =>
    simp only [WheelFiberBridge.partialNum, partialGammaNum, ih,
      WheelFiberBridge.combineNum, WheelLeaf1995.combineNum]

theorem unitResidue_of_coprime {u : ℕ} (hu : u.Coprime 1995) : unitResidue u = true := by
  have h3 : u % 3 ≠ 0 := by
    intro h
    have := Nat.eq_one_of_dvd_coprimes hu (Nat.dvd_of_mod_eq_zero h) (by decide : 3 ∣ 1995)
    omega
  have h5 : u % 5 ≠ 0 := by
    intro h
    have := Nat.eq_one_of_dvd_coprimes hu (Nat.dvd_of_mod_eq_zero h) (by decide : 5 ∣ 1995)
    omega
  have h7 : u % 7 ≠ 0 := by
    intro h
    have := Nat.eq_one_of_dvd_coprimes hu (Nat.dvd_of_mod_eq_zero h) (by decide : 7 ∣ 1995)
    omega
  have h19 : u % 19 ≠ 0 := by
    intro h
    have := Nat.eq_one_of_dvd_coprimes hu (Nat.dvd_of_mod_eq_zero h) (by decide : 19 ∣ 1995)
    omega
  simp [unitResidue, h3, h5, h7, h19]

private theorem fiber_of_tables {H C u : ℕ} (hH : 2 ≤ H) (hu : H ≤ u)
    (hunit : unitResidue u = true)
    (htab : ∀ r : Fin 1995, ∀ k : Fin 14,
      let q := (2 ^ (k.val + 1) * r.val + 1994) % 1995
      validResidue q = true →
      1000000 * H * (1048576 + alphaNum q) ≤
        gammaNum H r.val (k.val + 1) *
          (H * 1048576 * 2 ^ (k.val + 1) - (1048576 + alphaNum q)))
    (htot : ∀ r : Fin 1995, unitResidue r.val = true → totalGammaNum H r.val ≤ C)
    (htail : 1000000 * 8 * H ≤ tailNum H * (3 * 32768 * H - 8))
    (β : ℕ → ℚ) (Q : Finset ℕ)
    (hQ : ∀ q ∈ Q, 0 ≤ β q ∧ β q ≤ ((q : ℚ) + 1) / ((q : ℚ) - 1) ∧
      β q ≤ weight1995 q ∧ (q + 1) % 3 = 2 ∧ ∃ k, 1 ≤ k ∧ q + 1 = 2 ^ k * u) :
    ∏ q ∈ Q, β q ≤ 1 + (C : ℚ) / 1000000 * (1 / (u : ℚ)) := by
  apply WheelFiberBridge.fiber_fourteen hH hu weight1995 β (gammaNum H (u % 1995)) Q
    ?_ ?_ htail ?_ hQ
  · intro k hk
    apply one_le_weight1995
    have hp : 2 ≤ 2 ^ (k + 1) := by
      rw [pow_succ']
      have : 1 ≤ 2 ^ k := Nat.one_le_two_pow
      omega
    have hm : 4 ≤ 2 ^ (k + 1) * u := by simpa using Nat.mul_le_mul hp (hH.trans hu)
    omega
  · intro k hk
    exact single_weight1995_le hH hu htab ⟨k, hk⟩
  · rw [partialNum_eq]
    change totalGammaNum H (u % 1995) ≤ C
    apply htot ⟨u % 1995, Nat.mod_lt u (by decide)⟩
    simpa only [unitResidue, Nat.mod_mod] using hunit

theorem fiber2100 {u : ℕ} (hu : 2100 ≤ u) (hcop : u.Coprime 1995)
    (β : ℕ → ℚ) (Q : Finset ℕ)
    (hQ : ∀ q ∈ Q, 0 ≤ β q ∧ β q ≤ ((q : ℚ) + 1) / ((q : ℚ) - 1) ∧
      β q ≤ weight1995 q ∧ (q + 1) % 3 = 2 ∧ ∃ k, 1 ≤ k ∧ q + 1 = 2 ^ k * u) :
    ∏ q ∈ Q, β q ≤ 1 + (1251259 : ℚ) / 1000000 * (1 / (u : ℚ)) := by
  apply fiber_of_tables (by decide : 2 ≤ 2100) hu (unitResidue_of_coprime hcop)
    gamma2100_table total2100_table ?_ β Q hQ
  rw [tail2100_value]
  norm_num

theorem fiber25000 {u : ℕ} (hu : 25000 ≤ u) (hcop : u.Coprime 1995)
    (β : ℕ → ℚ) (Q : Finset ℕ)
    (hQ : ∀ q ∈ Q, 0 ≤ β q ∧ β q ≤ ((q : ℚ) + 1) / ((q : ℚ) - 1) ∧
      β q ≤ weight1995 q ∧ (q + 1) % 3 = 2 ∧ ∃ k, 1 ≤ k ∧ q + 1 = 2 ^ k * u) :
    ∏ q ∈ Q, β q ≤ 1 + (1250691 : ℚ) / 1000000 * (1 / (u : ℚ)) := by
  apply fiber_of_tables (by decide : 2 ≤ 25000) hu (unitResidue_of_coprime hcop)
    gamma25000_table total25000_table ?_ β Q hQ
  rw [tail25000_value]
  norm_num


end OMA.WheelFiber1995
