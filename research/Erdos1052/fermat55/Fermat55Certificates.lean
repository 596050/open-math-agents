import Mathlib.Data.Nat.Factorization.Basic
import Mathlib.Tactic.NormNum.Prime
import Mathlib.Tactic.ReduceModChar
import Mathlib.NumberTheory.LucasPrimality

/-!
# Robinson's prime factor of F55

P = 29 * 2^57 + 1 was discovered by R. M. Robinson in 1956 and is recorded
in his 1958 Proc. AMS report, Table 2, journal page 679:
https://oeis.org/A002253/a002253_1.pdf

The Lucas/modular certificate layout follows @AtTheGallows's checked F36
certificates (Collision.lean, commit 7b32763cb12a8b97f9e31b4250a6747cefae456b).
All numerical certificates below are checked by Lean's kernel.
-/

namespace Erdos1052Fermat55

/-- Primality of the known factor 29 * 2^57 + 1. -/
theorem prime_P : Nat.Prime 4179340454199820289 := by
  refine lucas_primality 4179340454199820289 (3 : ZMod 4179340454199820289)
    ?_ (fun q hq hd => ?_)
  · change (3 : ZMod 4179340454199820289) ^ 4179340454199820288 = 1
    reduce_mod_char
  · have split : 4179340454199820289 - 1 = ([2 ^ 57, 29 ^ 1] : List ℕ).prod := by decide
    rw [split] at hd
    obtain ⟨x, hx, dx⟩ := (Prime.dvd_prod_iff hq.prime).mp hd
    simp only [List.mem_cons, List.mem_nil_iff, or_false] at hx
    rcases hx with rfl | rfl
    · have eq := (Nat.prime_dvd_prime_iff_eq hq (by norm_num : Nat.Prime 2)).mp
        (hq.dvd_of_dvd_pow dx)
      subst q
      change (3 : ZMod 4179340454199820289) ^ 2089670227099910144 ≠ 1
      have val : (3 : ZMod 4179340454199820289) ^ 2089670227099910144 =
          4179340454199820288 := by reduce_mod_char
      rw [val]
      decide
    · have eq := (Nat.prime_dvd_prime_iff_eq hq (by norm_num : Nat.Prime 29)).mp
        (hq.dvd_of_dvd_pow dx)
      subst q
      change (3 : ZMod 4179340454199820289) ^ 144115188075855872 ≠ 1
      have val : (3 : ZMod 4179340454199820289) ^ 144115188075855872 =
          4085804930199681271 := by reduce_mod_char
      rw [val]
      decide

/-- Divisibility into F55, proved by modular exponentiation without expanding F55. -/
theorem dvd_F55_P : 4179340454199820289 ∣ (2 : ℕ) ^ (2 ^ 55) + 1 := by
  rw [← ZMod.natCast_eq_zero_iff]
  simp only [Nat.cast_add, Nat.cast_pow, Nat.cast_ofNat, Nat.cast_one]
  reduce_mod_char

/-- The successor supplies the square of 3. -/
theorem nine_dvd_P_add_one : 9 ∣ 4179340454199820289 + 1 := by decide

#print axioms prime_P
#print axioms dvd_F55_P
#print axioms nine_dvd_P_add_one

end Erdos1052Fermat55
