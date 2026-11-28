import Mathlib.NumberTheory.Fermat
import Mathlib.NumberTheory.Padics.PadicVal.Defs
import Mathlib.Tactic.Ring

/-!
Checker helper for the exponent-eleven branch of Erdos1052.
The order and quadratic-residue argument adapts Mathlib's
Nat.pow_pow_add_primeFactors_one_lt and Nat.fermat_primeFactors_one_lt.
It formalizes and sharpens the seed-prime observation in @jacklarmer team note 196590.
Formalized and independently checked for @596050 using codex, GPT-6 Astra Pro.
Lean 4.33.1; Mathlib 0df444a360eaa60ab8c11dca51a86af692955474.
The final theorem corrects the divisibility inference in team note 199372.
This file proves no unitary-perfect bound.
-/

namespace SeedPrimeCongruence

theorem prime_form {a p r : ℕ} (ha : 0 < a) (hr : 2 ≤ r)
    (har : 2 ^ r ∣ a) (hp : p.Prime) (hd : p ∣ 2 ^ a + 1) :
    ∃ k : ℕ, p = k * 2 ^ (r + 2) + 1 := by
  have hp2 : p ≠ 2 :=
    ((even_two : Even (2 : ℕ)).pow_of_ne_zero ha.ne').add_one.ne_two_of_dvd_nat hd
  let : Fact p.Prime := ⟨hp⟩
  obtain ⟨m, rfl⟩ := har
  have hd' : p ∣ (2 ^ m) ^ (2 ^ r) + 1 := by
    simpa only [← pow_mul, Nat.mul_comm m] using hd
  obtain ⟨k, hk⟩ := Nat.pow_pow_add_primeFactors_one_lt hp hp2 hd'
  have h8 : 8 ∣ 2 ^ (r + 1) := pow_dvd_pow 2 (by omega : 3 ≤ r + 1)
  have hp8 : p % 8 = 1 := by
    rw [hk]
    simp [Nat.add_mod, Nat.mul_mod, Nat.mod_eq_zero_of_dvd h8]
  obtain ⟨x, hx⟩ := (ZMod.exists_sq_eq_two_iff hp2).mpr (Or.inl hp8)
  have hsqrt : p ∣ (x.val ^ m) ^ (2 ^ (r + 1)) + 1 := by
    apply (ZMod.natCast_eq_zero_iff _ _).mp
    push_cast
    rw [ZMod.natCast_val, ZMod.cast_id, ← pow_mul,
      show m * 2 ^ (r + 1) = 2 * (2 ^ r * m) by rw [pow_succ]; ring,
      pow_mul, sq, ← hx]
    exact_mod_cast (ZMod.natCast_eq_zero_iff (2 ^ (2 ^ r * m) + 1) p).mpr hd
  exact Nat.pow_pow_add_primeFactors_one_lt hp hp2 hsqrt

theorem exponent_twenty {a p : ℕ} (ha : 0 < a) (ha20 : a % 1048576 = 0)
    (hp : p.Prime) (hd : p ∣ 2 ^ a + 1) :
    ∃ k : ℕ, p = k * 4194304 + 1 := by
  exact prime_form ha (by decide : 2 ≤ 20) (Nat.dvd_of_mod_eq_zero ha20) hp hd

theorem exponent_twenty_budget {a p : ℕ} (ha : 0 < a) (ha20 : a % 1048576 = 0)
    (hp : p.Prime) (hd : p ∣ 2 ^ a + 1) :
    4194304 < p ∧ p % 4194304 = 1 ∧ padicValNat 2 (p + 1) = 1 := by
  obtain ⟨k, hk⟩ := exponent_twenty ha ha20 hp hd
  have hp1 := hp.one_lt
  have h2 : 2 ∣ p + 1 := by omega
  have h4 : ¬ 4 ∣ p + 1 := by omega
  have hlow : 1 ≤ padicValNat 2 (p + 1) :=
    (Nat.pow_dvd_iff_le_padicValNat (by decide : 2 ≠ 1) (by omega : p + 1 ≠ 0)).mp h2
  have hhigh : ¬ 2 ≤ padicValNat 2 (p + 1) := fun h =>
    h4 ((Nat.pow_dvd_iff_le_padicValNat (by decide : 2 ≠ 1)
      (by omega : p + 1 ≠ 0)).mpr h)
  omega

/-- Divisibility of a by 2^r alone does not imply divisibility of the seed by F_r. -/
theorem fermat_sieve_caveat (r : ℕ) :
    2 ^ r ∣ 2 ^ (r + 1) ∧ ¬ Nat.fermatNumber r ∣ 2 ^ (2 ^ (r + 1)) + 1 := by
  refine ⟨pow_dvd_pow 2 (by omega), ?_⟩
  intro hd
  have hc := Nat.coprime_fermatNumber_fermatNumber (by omega : r ≠ r + 1)
  exact Nat.not_coprime_of_dvd_of_dvd (by have := Nat.three_le_fermatNumber r; omega)
    (dvd_refl _) hd hc


end SeedPrimeCongruence
