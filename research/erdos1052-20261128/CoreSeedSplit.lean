import Mathlib.Data.Nat.Squarefree

/-!
# Splitting a seed divisor across a coprime core and squarefree tail

Motivation: Left to Solve note 188074 and the core/seed distinction in the
Erdos1052 reductions. The proofs assemble existing Mathlib gcd, divisibility,
and squarefreeness lemmas. All number-theoretic hypotheses remain explicit;
no uniform bound on the core/seed gcd, or proof of the assigned H1, is asserted.

The factor `gcd c z` records the part of `z` supported on `c`, including primes
whose exponent in `z` is only one. It need not be the squarefull part of `z`.
-/

namespace OMA.UnitarySeedSplit

/-- A divisor of a product of coprime integers splits according to the two
factors. The quotient by the core gcd is exactly the gcd with the other factor. -/
theorem quotient_eq_gcd {c s z : ℕ} (hcs : Nat.Coprime c s)
    (hz : z ∣ c * s) (hz₀ : 0 < z) :
    z / Nat.gcd c z = Nat.gcd z s := by
  have hprod : Nat.gcd c z * Nat.gcd z s = z := by
    simpa only [Nat.gcd_comm z c] using
      (Nat.gcd_mul_gcd_eq_iff_dvd_mul_of_coprime hcs).mpr hz
  exact Nat.div_eq_of_eq_mul_right (Nat.gcd_pos_of_pos_right c hz₀) hprod.symm

theorem quotient_dvd_tail {c s z : ℕ} (hcs : Nat.Coprime c s)
    (hz : z ∣ c * s) (hz₀ : 0 < z) : z / Nat.gcd c z ∣ s := by
  rw [quotient_eq_gcd hcs hz hz₀]
  exact Nat.gcd_dvd_right z s

theorem squarefree_quotient {c s z : ℕ} (hcs : Nat.Coprime c s)
    (hs : Squarefree s) (hz : z ∣ c * s) (hz₀ : 0 < z) :
    Squarefree (z / Nat.gcd c z) :=
  hs.squarefree_of_dvd (quotient_dvd_tail hcs hz hz₀)

theorem coprime_gcd_quotient {c s z : ℕ} (hcs : Nat.Coprime c s)
    (hz : z ∣ c * s) (hz₀ : 0 < z) :
    Nat.Coprime (Nat.gcd c z) (z / Nat.gcd c z) :=
  hcs.of_dvd (Nat.gcd_dvd_left c z) (quotient_dvd_tail hcs hz hz₀)

/-- The exact product identity requires no positivity or coprimality hypotheses. -/
theorem gcd_mul_quotient (c z : ℕ) : Nat.gcd c z * (z / Nat.gcd c z) = z :=
  Nat.mul_div_cancel' (Nat.gcd_dvd_right c z)

/-- Joint form of the coprime core/tail split. -/
theorem gcd_split {c s z : ℕ} (hcs : Nat.Coprime c s)
    (hs : Squarefree s) (hz : z ∣ c * s) (hz₀ : 0 < z) :
    z / Nat.gcd c z = Nat.gcd z s ∧
    z / Nat.gcd c z ∣ s ∧
    Squarefree (z / Nat.gcd c z) ∧
    Nat.Coprime (Nat.gcd c z) (z / Nat.gcd c z) ∧
    Nat.gcd c z * (z / Nat.gcd c z) = z :=
  ⟨quotient_eq_gcd hcs hz hz₀, quotient_dvd_tail hcs hz hz₀,
    squarefree_quotient hcs hs hz hz₀, coprime_gcd_quotient hcs hz hz₀,
    gcd_mul_quotient c z⟩

/-- A positive exponent makes the seed odd, so the power of two can be
cancelled from the divisibility supplied by the balance equation. -/
theorem seed_dvd_of_odd_balance {a c s Q : ℕ} (ha : 0 < a)
    (hbalance : (2 ^ a + 1) * Q = 2 ^ (a + 1) * (c * s)) :
    2 ^ a + 1 ∣ c * s := by
  have htwo : Nat.Coprime 2 (2 ^ a + 1) := by
    rw [Nat.Coprime, Nat.gcd_rec]
    simp [Nat.add_mod, Nat.pow_mod, Nat.ne_of_gt ha]
  exact (htwo.symm.pow_right (a + 1)).dvd_of_dvd_mul_left ⟨Q, hbalance.symm⟩

/-- The split specialized to an odd-part balance. The positive-exponent
hypothesis is explicit because the reductions use a different seed at zero. -/
theorem split_of_odd_balance {a c s Q : ℕ} (ha : 0 < a)
    (hcs : Nat.Coprime c s) (hs : Squarefree s)
    (hbalance : (2 ^ a + 1) * Q = 2 ^ (a + 1) * (c * s)) :
    let z := 2 ^ a + 1
    let g := Nat.gcd c z
    z / g = Nat.gcd z s ∧ z / g ∣ s ∧ Squarefree (z / g) ∧
      Nat.Coprime g (z / g) ∧ g * (z / g) = z := by
  exact gcd_split hcs hs (seed_dvd_of_odd_balance ha hbalance) (Nat.succ_pos _)

/-- A squarefree seed can have a nontrivial gcd with a repeated-prime core.
This arithmetic example makes no assertion of unitary perfection. -/
theorem squarefree_seed_gcd_example :
    Squarefree ((2 : ℕ) ^ 18 + 1) ∧ Nat.gcd 625 (2 ^ 18 + 1) = 5 := by
  constructor
  · decide +kernel
  · decide

end OMA.UnitarySeedSplit

#print axioms OMA.UnitarySeedSplit.quotient_eq_gcd
#print axioms OMA.UnitarySeedSplit.quotient_dvd_tail
#print axioms OMA.UnitarySeedSplit.squarefree_quotient
#print axioms OMA.UnitarySeedSplit.coprime_gcd_quotient
#print axioms OMA.UnitarySeedSplit.gcd_mul_quotient
#print axioms OMA.UnitarySeedSplit.gcd_split
#print axioms OMA.UnitarySeedSplit.seed_dvd_of_odd_balance
#print axioms OMA.UnitarySeedSplit.split_of_odd_balance
#print axioms OMA.UnitarySeedSplit.squarefree_seed_gcd_example
