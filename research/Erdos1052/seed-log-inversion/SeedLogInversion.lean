import Mathlib.Data.Nat.Basic
import Mathlib.Data.Nat.Factorial.Basic
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-!
# Logarithmic inversion of the conditional seed-product estimate

This strengthens @yuka30240's merged `valuation_bound_of_seed_bound` in
Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H3.R1.H3.R1.H2.R1. The extraction of
`2^(a/2) < K*a` follows that proof; the new step uses `Nat.mul_le_pow` to
replace its linear bound `a ≤ 8*K` by a logarithmic one.

The tail-product bound remains an explicit hypothesis. No theorem here
asserts that its constant C exists, and none proves the assigned H4.
-/

namespace Erdos1052SeedLogInversion

/-- An explicit binary upper bound on K gives a linear bound in its bit count. -/
theorem power_budget_bound {a K L : ℕ} (ha : a % 2 = 0) (hK : K ≤ 2 ^ L)
    (h : 2 ^ a + 1 ≤ K * a * 2 ^ (a / 2)) : a < 4 * L + 4 := by
  let t := a / 2
  have ht : a = t + t := by dsimp [t]; omega
  change 2 ^ a + 1 ≤ K * a * 2 ^ t at h
  have hpow : 2 ^ t < K * a := by
    have step : 2 ^ t * 2 ^ t < K * a * 2 ^ t := by
      simpa [← pow_add, ← ht] using (show 2 ^ a < K * a * 2 ^ t by omega)
    exact (Nat.mul_lt_mul_right (by positivity : 0 < 2 ^ t)).mp step
  by_contra hlarge
  have htlarge : 2 * L + 2 ≤ t := by omega
  let e := t - (L + 1)
  have he : t = L + 1 + e := by dsimp [e]; omega
  have hte : t ≤ 2 * e := by dsimp [e]; omega
  have hexp : t ≤ 2 ^ e := hte.trans (Nat.mul_le_pow (by decide : 2 ≠ 1) e)
  have hlower : 2 ^ (L + 1) * t ≤ 2 ^ t := calc
    2 ^ (L + 1) * t ≤ 2 ^ (L + 1) * 2 ^ e := Nat.mul_le_mul_left _ hexp
    _ = 2 ^ t := by rw [← pow_add, ← he]
  have hK2 : 2 * K ≤ 2 ^ (L + 1) := by
    simpa [pow_succ, mul_comm] using Nat.mul_le_mul_left 2 hK
  have hupper : K * a ≤ 2 ^ (L + 1) * t := calc
    K * a = (2 * K) * t := by rw [ht]; ring
    _ ≤ 2 ^ (L + 1) * t := Nat.mul_le_mul_right _ hK2
  exact (not_lt_of_ge (hupper.trans hlower)) hpow

/-- The same conditional estimate bounds a logarithmically in K. -/
theorem logarithmic_bound {a K : ℕ} (ha : a % 2 = 0)
    (h : 2 ^ a + 1 ≤ K * a * 2 ^ (a / 2)) : a < 4 * K.log2 + 8 := by
  have hK : K ≤ 2 ^ (K.log2 + 1) := Nat.lt_log2_self.le
  have hb := power_budget_bound ha hK h
  omega

/-- The exact multiplier from the merged small-seed-part argument gives
a factorial/logarithmic bound, instead of an exponential-times-C bound. -/
theorem fixed_cutoff_bound {a B C : ℕ} (ha : a % 2 = 0)
    (h : 2 ^ a + 1 ≤ ((2 ^ (2 * B.factorial) - 1) * C) * a * 2 ^ (a / 2)) :
    a < 8 * B.factorial + 4 * C.log2 + 8 := by
  have hK : (2 ^ (2 * B.factorial) - 1) * C ≤
      2 ^ (2 * B.factorial + (C.log2 + 1)) := by
    rw [pow_add]
    exact Nat.mul_le_mul (Nat.sub_le _ _) Nat.lt_log2_self.le
  have hb := power_budget_bound ha hK h
  omega

/-- An application interface matching the parent seed factorization.
In particular, the unresolved tail estimate with C is still a premise. -/
theorem bound_from_seed_parts {a B C small tail : ℕ} (ha : a % 2 = 0)
    (hsplit : 2 ^ a + 1 = small * tail)
    (hsmall : small ≤ (2 ^ (2 * B.factorial) - 1) * a)
    (htail : tail ≤ C * 2 ^ (a / 2)) :
    a < 8 * B.factorial + 4 * C.log2 + 8 := by
  apply fixed_cutoff_bound ha
  calc
    2 ^ a + 1 = small * tail := hsplit
    _ ≤ ((2 ^ (2 * B.factorial) - 1) * a) * (C * 2 ^ (a / 2)) :=
      Nat.mul_le_mul hsmall htail
    _ = ((2 ^ (2 * B.factorial) - 1) * C) * a * 2 ^ (a / 2) := by ring

end Erdos1052SeedLogInversion

#print axioms Erdos1052SeedLogInversion.power_budget_bound
#print axioms Erdos1052SeedLogInversion.logarithmic_bound
#print axioms Erdos1052SeedLogInversion.fixed_cutoff_bound
#print axioms Erdos1052SeedLogInversion.bound_from_seed_parts
