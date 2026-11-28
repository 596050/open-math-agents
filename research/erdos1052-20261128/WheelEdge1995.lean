import WheelFiber1995
import Mathlib.Tactic.FieldSimp

/-!
# Edge contractions for the modulus-1995 envelope

The contraction argument follows the mod-105 construction in @mattdorman's
PR41762, pinned at commit46095a20f3136e3252467bbbab04e2032c863f8b.
The finite transition inequalities come from `WheelLeaf1995`.

The global envelope below uses the crude denominator `q-1` on invalid
residues. This differs from `WheelFiber1995.weight1995`, which assigns1 to
invalid residues when padding a finite leaf fiber.

All multiplier and validity hypotheses are explicit. No number-theoretic
source selection or unitary-perfect-number endpoint is asserted here.
-/

namespace OMA.WheelEdge1995

open WheelLeaf1995 WheelFiber1995

private theorem rational_edge {c p m ac ap : ℚ}
    (hc : 0 < c) (hdc : 0 < c - ac) (hdp : 0 < p - ap)
    (hrel : p + 1 = m * c) (hcert : 1 + ap ≤ m * ac) :
    (1 + 1 / c) * ((p + 1) / (p - ap)) ≤ (c + 1) / (c - ac) := by
  have he : (1 + 1 / c) * ((p + 1) / (p - ap)) =
      m * (c + 1) / (p - ap) := by
    rw [hrel]
    field_simp [hc.ne', hdp.ne']
  rw [he, div_le_div_iff₀ hdp hdc]
  have hden : m * (c - ac) ≤ p - ap := by nlinarith
  have hmul := mul_le_mul_of_nonneg_left hden (by linarith : 0 ≤ c + 1)
  simpa only [mul_assoc, mul_left_comm, mul_comm] using hmul

/-- A scaled integer transition certificate gives the rational edge contraction. -/
theorem integer_edge {B ac ap c p m : ℕ}
    (hB : 0 < B) (hc : 2 ≤ c) (hm : 2 ≤ m)
    (hac : ac ≤ B) (hap : ap ≤ B)
    (hrel : p + 1 = m * c) (hcert : B + ap ≤ m * ac) :
    (1 + 1 / (c : ℚ)) *
        (((p : ℚ) + 1) / ((p : ℚ) - (ap : ℚ) / B)) ≤
      ((c : ℚ) + 1) / ((c : ℚ) - (ac : ℚ) / B) := by
  have hBq : (0 : ℚ) < B := by exact_mod_cast hB
  have hcq : (2 : ℚ) ≤ c := by exact_mod_cast hc
  have hmc : 4 ≤ m * c := by simpa using Nat.mul_le_mul hm hc
  have hp : 3 ≤ p := by omega
  have hpq : (3 : ℚ) ≤ p := by exact_mod_cast hp
  have hacq : (ac : ℚ) / B ≤ 1 :=
    (div_le_one hBq).mpr (by exact_mod_cast hac)
  have hapq : (ap : ℚ) / B ≤ 1 :=
    (div_le_one hBq).mpr (by exact_mod_cast hap)
  have hrelq : (p : ℚ) + 1 = (m : ℚ) * c := by exact_mod_cast hrel
  have hcertq : (B : ℚ) + ap ≤ (m : ℚ) * ac := by exact_mod_cast hcert
  have hscaled : 1 + (ap : ℚ) / B ≤ (m : ℚ) * ((ac : ℚ) / B) := by
    have hd := div_le_div_of_nonneg_right hcertq hBq.le
    simpa only [add_div, div_self hBq.ne', mul_div_assoc] using hd
  exact rational_edge (by linarith) (by linarith) (by linarith) hrelq hscaled

/-- On invalid residues the global alpha is explicitly1. -/
def edgeAlpha1995 (q : ℕ) : ℚ :=
  if validResidue q then alpha1995 q else 1

/-- The global envelope, including the crude fallback on invalid residues. -/
def envelope1995 (q : ℕ) : ℚ :=
  ((q : ℚ) + 1) / ((q : ℚ) - edgeAlpha1995 q)

theorem edgeAlpha1995_bounds (q : ℕ) :
    (1 : ℚ) / 32 ≤ edgeAlpha1995 q ∧ edgeAlpha1995 q ≤ 1 := by
  unfold edgeAlpha1995
  split_ifs
  · exact alpha1995_bounds q
  · norm_num

theorem alpha1995_le_edgeAlpha1995 (q : ℕ) : alpha1995 q ≤ edgeAlpha1995 q := by
  unfold edgeAlpha1995
  split_ifs
  · exact le_rfl
  · exact (alpha1995_bounds q).2

theorem envelope1995_of_invalid {q : ℕ} (hq : validResidue q = false) :
    envelope1995 q = ((q : ℚ) + 1) / ((q : ℚ) - 1) := by
  simp [envelope1995, edgeAlpha1995, hq]

theorem envelope1995_of_valid {q : ℕ} (hq : validResidue q = true) :
    envelope1995 q = weight1995 q := by
  simp [envelope1995, edgeAlpha1995, weight1995, hq]

/-- The raw envelope has the lower and upper bounds required for a path weight. -/
theorem envelope1995_bounds {q : ℕ} (hq : 2 ≤ q) :
    1 + 1 / (q : ℚ) ≤ envelope1995 q ∧
      envelope1995 q ≤ ((q : ℚ) + 1) / ((q : ℚ) - 1) := by
  have hqq : (2 : ℚ) ≤ q := by exact_mod_cast hq
  have ha := edgeAlpha1995_bounds q
  have hq0 : (0 : ℚ) < q := by linarith
  have hd : (0 : ℚ) < (q : ℚ) - edgeAlpha1995 q := by linarith
  have he : 1 + 1 / (q : ℚ) = ((q : ℚ) + 1) / (q : ℚ) := by
    rw [add_div, div_self hq0.ne']
  constructor
  · rw [he, envelope1995]
    exact div_le_div_of_nonneg_left (by linarith) hd (by linarith)
  · unfold envelope1995
    exact div_le_div_of_nonneg_left (by linarith) (by linarith) (by linarith)

private theorem edge_of_alpha_certificate {c p m : ℕ}
    (hc : 2 ≤ c) (hm : 2 ≤ m) (hrel : p + 1 = m * c)
    (hcert : 1 + edgeAlpha1995 p ≤ (m : ℚ) * edgeAlpha1995 c) :
    (1 + 1 / (c : ℚ)) * envelope1995 p ≤ envelope1995 c := by
  have hcq : (2 : ℚ) ≤ c := by exact_mod_cast hc
  have hmc : 4 ≤ m * c := by simpa using Nat.mul_le_mul hm hc
  have hp : 3 ≤ p := by omega
  have hpq : (3 : ℚ) ≤ p := by exact_mod_cast hp
  have hca := edgeAlpha1995_bounds c
  have hpa := edgeAlpha1995_bounds p
  have hrelq : (p : ℚ) + 1 = (m : ℚ) * c := by exact_mod_cast hrel
  exact rational_edge (by linarith) (by linarith) (by linarith) hrelq hcert

/-- The alpha floor handles every multiplier at least64, with no residue premise. -/
theorem envelope1995_large_multiplier {c p m : ℕ}
    (hc : 2 ≤ c) (hm : 64 ≤ m) (hrel : p + 1 = m * c) :
    (1 + 1 / (c : ℚ)) * envelope1995 p ≤ envelope1995 c := by
  apply edge_of_alpha_certificate hc (by omega) hrel
  have hmQ : (64 : ℚ) ≤ m := by exact_mod_cast hm
  have hcA := edgeAlpha1995_bounds c
  have hpA := edgeAlpha1995_bounds p
  have hmul := mul_le_mul_of_nonneg_left hcA.1 (Nat.cast_nonneg m : (0 : ℚ) ≤ m)
  nlinarith

/-- The checked table handles the five smaller powers of two. -/
theorem envelope1995_small_power {c p e : ℕ}
    (hc : 2 ≤ c) (he : e < 5) (hrel : p + 1 = 2 * 2 ^ e * c)
    (hvp : validResidue p = true) :
    (1 + 1 / (c : ℚ)) * envelope1995 p ≤ envelope1995 c := by
  have hp_eq : p = (2 * 2 ^ e) * c - 1 := by omega
  have hpmod : p % 1995 = ((2 * 2 ^ e) * (c % 1995) + 1994) % 1995 := by
    rw [hp_eq]
    exact residue_shift (by omega : 1 ≤ (2 * 2 ^ e) * c)
  have hv : validResidue (((2 * 2 ^ e) * (c % 1995) + 1994) % 1995) = true := by
    simpa only [validResidue, hpmod, Nat.mod_mod] using hvp
  have htab := WheelLeaf1995.step_table
    ⟨c % 1995, Nat.mod_lt c (by decide)⟩ ⟨e, he⟩ hv
  have hpA : alphaNum p =
      alphaNum (((2 * 2 ^ e) * (c % 1995) + 1994) % 1995) := by
    simp only [alphaNum, hpmod, Nat.mod_mod]
  have hcA : alphaNum (c % 1995) = alphaNum c := by
    simp only [alphaNum, Nat.mod_mod]
  rw [← hpA, hcA] at htab
  have htabQ : (1048576 : ℚ) + alphaNum p ≤
      (2 * 2 ^ e : ℕ) * (alphaNum c : ℚ) := by exact_mod_cast htab
  have hscaled : 1 + alpha1995 p ≤ (2 * 2 ^ e : ℕ) * alpha1995 c := by
    unfold alpha1995
    linarith
  have hm : 2 ≤ 2 * 2 ^ e := by
    have : 1 ≤ 2 ^ e := Nat.one_le_two_pow
    omega
  apply edge_of_alpha_certificate hc hm hrel
  rw [edgeAlpha1995, if_pos hvp]
  exact hscaled.trans (mul_le_mul_of_nonneg_left (alpha1995_le_edgeAlpha1995 c)
    (Nat.cast_nonneg (2 * 2 ^ e)))

end OMA.WheelEdge1995
