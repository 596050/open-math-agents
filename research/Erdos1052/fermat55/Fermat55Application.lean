import TwoSources
import Fermat55Certificates
import Mathlib.Algebra.Ring.GeomSum
import Mathlib.Tactic.Linarith

/-!
# Excluding the F55 valuation class in the single-small-kernel branch

The known prime factor is due to R. M. Robinson (discovered 1956,
recorded in his 1958 report). The single-successor square argument parallels @witeg4's
class-11 observation in note #193602. The unitary product proof is credited
to @adammcarter, and the generic exponent lift follows @Pixelstorm44's
liftTest in PR #38836.

This file proves a new necessary condition from actual unitary perfection
and the exact H4 kernel hypothesis. It does not prove a uniform exponent bound.
-/

namespace Erdos1052Fermat55

open Erdos1052TwoSources

/-- If a prime divisor larger than the exceptional prime has successor
divisible by 9, the exceptional repeated prime must be 3. -/
theorem exceptional_eq_three_of_large_successor {n z P : ℕ}
    (hn : Erdos1052.IsUnitaryPerfect n)
    (hunique : ∀ p, p.Prime → p ≠ 2 → p ^ 2 ∣ n → p = z)
    (hP : P.Prime) (hPn : P ∣ n) (hPz : z < P) (h9 : 9 ∣ P + 1) : z = 3 := by
  have hP2 : P ≠ 2 := by
    have := Nat.le_of_dvd (Nat.succ_pos P) h9
    omega
  have hpos := hP.factorization_pos_of_dvd hn.2.ne' hPn
  have hlt : ¬ 2 ≤ n.factorization P := fun he =>
    (ne_of_gt hPz) (hunique P hP hP2 ((hP.pow_dvd_iff_le_factorization hn.2.ne').mpr he))
  have he : n.factorization P = 1 := by omega
  have hsuccessor : P + 1 ∣ 2 * n := by
    simpa [he, Nat.add_comm] using component_dvd_two_mul hn hP hPn
  have h9n : 9 ∣ n :=
    (by decide : Nat.Coprime 9 2).dvd_of_dvd_mul_left (h9.trans hsuccessor)
  exact (hunique 3 (by decide) (by decide) (by simpa using h9n)).symm

private theorem lift_odd_multiple {b d e q : ℕ}
    (hr : e % (2 * d) = d) (hq : q ∣ b ^ d + 1) : q ∣ b ^ e + 1 := by
  have he : e = d * (2 * (e / (2 * d)) + 1) := by
    have hh := Nat.div_add_mod e (2 * d)
    rw [hr] at hh
    nlinarith only [hh]
  have ht := Odd.nat_add_dvd_pow_add_pow (b ^ d) 1
    (n := 2 * (e / (2 * d)) + 1) ⟨_, rfl⟩
  rw [one_pow, ← pow_mul, ← he] at ht
  exact hq.trans ht

/-- Factorization form of the class-55 exclusion. -/
theorem factorization_exclude_fermat55 {n z : ℕ}
    (hn : Erdos1052.IsUnitaryPerfect n)
    (hunique : ∀ p, p.Prime ∧ p ≠ 2 ∧ p ^ 2 ∣ n ↔ p = z)
    (hz7 : 7 ≤ z) (hz2100 : z < 2100) :
    n.factorization 2 % 2 ^ 56 ≠ 2 ^ 55 := by
  intro hres
  have hpos : 1 ≤ n.factorization 2 := by
    have hm := Nat.mod_le (n.factorization 2) (2 ^ 56)
    rw [hres] at hm
    exact le_trans (by norm_num : 1 ≤ (2 : ℕ) ^ 55) hm
  have h2n : 2 ∣ n := (Nat.prime_two.dvd_iff_one_le_factorization hn.2.ne').mpr hpos
  have hres' : n.factorization 2 % (2 * 2 ^ 55) = 2 ^ 55 := by
    norm_num at hres ⊢
    exact hres
  have hPn : 4179340454199820289 ∣ n := by
    apply odd_prime_dvd_of_component hn Nat.prime_two h2n prime_P (by decide)
    simpa only [Nat.add_comm] using
      lift_odd_multiple (b := 2) (d := 2 ^ 55) (e := n.factorization 2)
        (q := 4179340454199820289) hres' dvd_F55_P
  have hz3 := exceptional_eq_three_of_large_successor hn
    (fun p hp hp2 hpsq => (hunique p).mp ⟨hp, hp2, hpsq⟩)
    prime_P hPn (lt_trans hz2100 (by decide)) nine_dvd_P_add_one
  exact (by decide : ¬ 7 ≤ 3) (hz3 ▸ hz7)

/-- The requested necessary condition for the exact H4 kernel family. -/
theorem exclude_fermat55 {n z : ℕ}
    (hn : Erdos1052.IsUnitaryPerfect n)
    (hunique : ∀ p, p.Prime ∧ p ≠ 2 ∧ p ^ 2 ∣ n ↔ p = z)
    (hz7 : 7 ≤ z) (hz2100 : z < 2100) :
    padicValNat 2 n % 2 ^ 56 ≠ 2 ^ 55 := by
  simpa only [Nat.factorization_def n Nat.prime_two] using
    factorization_exclude_fermat55 hn hunique hz7 hz2100

#print axioms exceptional_eq_three_of_large_successor
#print axioms factorization_exclude_fermat55
#print axioms exclude_fermat55

end Erdos1052Fermat55
