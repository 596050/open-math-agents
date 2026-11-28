import Mathlib.Data.Nat.Squarefree
import Mathlib.Data.Nat.ModEq
import Mathlib.Algebra.Ring.Parity
import Mathlib.Tactic.NormNum.Prime
import Mathlib.Tactic.Ring

/-!
A countermodel to a generic split-and-balance inference, following @596050 note 196865.
Formalized and independently checked for @596050 using codex / GPT-6 Astra Pro.
Checked with Lean 4.33.1 and Mathlib 0df444a360eaa60ab8c11dca51a86af692955474.
These freely chosen quantities are not asserted to arise from a unitary-perfect number.
-/

namespace CoreSeedCountermodel

def a (k : ℕ) : ℕ := 60 * (k + 1)
def z (k : ℕ) : ℕ := 2 ^ a k + 1
def c (k : ℕ) : ℕ := z k ^ 2
def s : ℕ := 1155
def Q (k : ℕ) : ℕ := 2 ^ (a k + 1) * z k * s

theorem a_pos (k : ℕ) : 0 < a k := by
  unfold a
  omega

theorem s_squarefree : Squarefree s := by
  decide +kernel

theorem s_primeFactors : s.primeFactors = {3, 5, 7, 11} := by
  decide +kernel

theorem s_primeFactors_card : s.primeFactors.card = 4 := by
  rw [s_primeFactors]
  decide

theorem z_odd (k : ℕ) : Odd (z k) :=
  ((even_two : Even (2 : ℕ)).pow_of_ne_zero (a_pos k).ne').add_one

theorem c_odd (k : ℕ) : Odd (c k) :=
  (z_odd k).pow

theorem c_squareful (k : ℕ) : ∀ p ∈ (c k).primeFactors, 2 ≤ (c k).factorization p := by
  intro p hp
  have hn : (c k).factorization p ≠ 0 := by
    rw [← Finsupp.mem_support_iff, Nat.support_factorization]
    exact hp
  simp only [c, Nat.factorization_pow, Finsupp.smul_apply, smul_eq_mul] at hn ⊢
  omega

theorem z_mod (k : ℕ) : z k % 1155 = 2 := by
  unfold z a
  rw [pow_mul, Nat.add_mod, Nat.pow_mod]
  norm_num

theorem z_coprime_s (k : ℕ) : Nat.Coprime (z k) s := by
  change Nat.gcd (z k) 1155 = 1
  rw [Nat.gcd_comm (z k) 1155, Nat.gcd_rec 1155 (z k), z_mod]
  decide

theorem c_coprime_s (k : ℕ) : Nat.Coprime (c k) s :=
  (z_coprime_s k).pow_left 2

theorem z_dvd_c (k : ℕ) : z k ∣ c k := by
  exact ⟨z k, by simp [c, pow_two]⟩

theorem z_dvd_cs (k : ℕ) : z k ∣ c k * s :=
  dvd_mul_of_dvd_left (z_dvd_c k) s

theorem gcd_eq_z (k : ℕ) : Nat.gcd (c k) (z k) = z k :=
  Nat.gcd_eq_right (z_dvd_c k)

theorem balance (k : ℕ) : z k * Q k = 2 ^ (a k + 1) * (c k * s) := by
  simp only [Q, c, pow_two]
  ring

theorem gcd_unbounded : ∀ B : ℕ, ∃ k : ℕ, B < Nat.gcd (c k) (z k) := by
  intro B
  refine ⟨B, ?_⟩
  rw [gcd_eq_z]
  have h : B < 2 ^ B := Nat.lt_two_pow_self
  have hpow : 2 ^ B ≤ 2 ^ a B := Nat.pow_le_pow_right (by decide) (by unfold a; omega)
  unfold z
  omega

/-- All the generic split-and-balance premises hold while the core/seed gcd exceeds any bound.
The factor `Q` is freely chosen and is not asserted to be a unitary divisor sum. -/
theorem countermodels (B : ℕ) : ∃ k : ℕ,
    0 < a k ∧
    z k = 2 ^ a k + 1 ∧
    Squarefree s ∧
    s.primeFactors.card = 4 ∧
    Odd (c k) ∧
    (∀ p ∈ (c k).primeFactors, 2 ≤ (c k).factorization p) ∧
    Nat.Coprime (c k) s ∧
    z k ∣ c k * s ∧
    z k * Q k = 2 ^ (a k + 1) * (c k * s) ∧
    B < Nat.gcd (c k) (z k) := by
  obtain ⟨k, hk⟩ := gcd_unbounded B
  exact ⟨k, a_pos k, rfl, s_squarefree, s_primeFactors_card, c_odd k, c_squareful k,
    c_coprime_s k, z_dvd_cs k, balance k, hk⟩


end CoreSeedCountermodel
