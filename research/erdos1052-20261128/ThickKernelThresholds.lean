import Mathlib.Data.Rat.Defs
import Mathlib.Algebra.Order.Field.Basic
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Linarith

/-!
# Conditional numerical thresholds for the thick 607 branch

The two rational prefixes below are the exact products of the special root
weights, the exponent-48 seed factor, and the Mersenne tail in @DPS0340's
PR 43001, head 33f86ee134d9c80b37c0e02787228d0581ba61e5.

The candidate fiber coefficient is supplied by the separate modulus-1995
certificate. This module checks its numerical consequences. In particular,
the cardinality conclusions take the corresponding master inequality as an
explicit hypothesis. No unitary-perfect-number or path/fiber adapter is
assumed to have been proved by this module.
-/

namespace OMA.ThickKernelThresholds

def fiberCoefficient : ℚ := 1251259 / 1000000

def prefixWithout8191 : ℚ :=
  4271382771584219975 / 2136331422299832576

def prefixWith8191 : ℚ :=
  17495583832408965017600 / 8748802912128770998143

def smoothBudget (r : ℕ) : ℚ := 4 / (2097 * ((r : ℚ) + 3))

def masterValue (W D : ℚ) : ℚ :=
  W * (1 + D / 2100) / (1 - fiberCoefficient * D)

theorem masterValue_mono {W x y : ℚ} (hW : 0 ≤ W)
    (hxy : x ≤ y) (hy : fiberCoefficient * y < 1) :
    masterValue W x ≤ masterValue W y := by
  have hC : 0 ≤ fiberCoefficient := by norm_num [fiberCoefficient]
  have hxden : 0 < 1 - fiberCoefficient * x := by
    have := mul_le_mul_of_nonneg_left hxy hC
    linarith
  have hyden : 0 < 1 - fiberCoefficient * y := by linarith
  unfold masterValue
  apply (div_le_div_iff₀ hxden hyden).mpr
  have h := mul_nonneg hW
    (mul_nonneg (sub_nonneg.mpr hxy)
      (show 0 ≤ fiberCoefficient + 1 / 2100 by positivity))
  nlinarith

theorem smoothBudget_antitone : Antitone smoothBudget := by
  intro r s hrs
  have hcast : (r : ℚ) ≤ s := Nat.cast_le.mpr hrs
  unfold smoothBudget
  apply (div_le_div_iff₀ (by positivity) (by positivity)).mpr
  nlinarith

theorem without8191_at_five :
    masterValue prefixWithout8191 (smoothBudget 5) < 2 := by
  norm_num [masterValue, prefixWithout8191, fiberCoefficient, smoothBudget]

theorem with8191_at_eighteen :
    masterValue prefixWith8191 (smoothBudget 18) < 2 := by
  norm_num [masterValue, prefixWith8191, fiberCoefficient, smoothBudget]

theorem without8191_obstruction {r : ℕ} (hr : 5 ≤ r) :
    masterValue prefixWithout8191 (smoothBudget r) < 2 := by
  refine (masterValue_mono (by norm_num [prefixWithout8191])
    (smoothBudget_antitone hr) ?_).trans_lt without8191_at_five
  norm_num [fiberCoefficient, smoothBudget]

theorem with8191_obstruction {r : ℕ} (hr : 18 ≤ r) :
    masterValue prefixWith8191 (smoothBudget r) < 2 := by
  refine (masterValue_mono (by norm_num [prefixWith8191])
    (smoothBudget_antitone hr) ?_).trans_lt with8191_at_eighteen
  norm_num [fiberCoefficient, smoothBudget]

theorem card_le_four {r : ℕ}
    (hmaster : 2 ≤ masterValue prefixWithout8191 (smoothBudget r)) : r ≤ 4 := by
  by_contra h
  have hr : 5 ≤ r := by omega
  exact (not_lt_of_ge hmaster) (without8191_obstruction hr)

theorem card_le_seventeen {r : ℕ}
    (hmaster : 2 ≤ masterValue prefixWith8191 (smoothBudget r)) : r ≤ 17 := by
  by_contra h
  have hr : 18 ≤ r := by omega
  exact (not_lt_of_ge hmaster) (with8191_obstruction hr)

def y4Master (W T : ℚ) : ℚ :=
  W * (1 + (T - 1) / 8400) /
    (1 - fiberCoefficient * (525 / 2099) * (T - 1))

theorem without8191_y4_threshold :
    y4Master prefixWithout8191 (1047 / 1046) < 2 := by
  norm_num [y4Master, prefixWithout8191, fiberCoefficient]

theorem with8191_y4_threshold :
    y4Master prefixWith8191 (2711 / 2710) < 2 := by
  norm_num [y4Master, prefixWith8191, fiberCoefficient]

end OMA.ThickKernelThresholds
