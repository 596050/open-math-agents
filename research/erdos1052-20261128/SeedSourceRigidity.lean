import Mathlib.Data.Finset.Basic
import Mathlib.Data.Nat.Prime.Basic
import Mathlib.Tactic.NormNum

/-!
# An absent seed source determines the exceptional core

Arithmetic refinement of `core_shift_primes` in @PianothShaveck's PR40871
(head `68da8751a964a96958dc669248ef935a58a2e88c`). That theorem supplies the
`noSource` premise from an exceptional prime divisor of the core shift.
The present statements keep this premise and the seed-divisor membership rule
explicit; they do not assume or conclude a bound for unitary perfect numbers.

The prime-divisor argument below is adapted from @adammcarter's
`exists_prime_mod3` in `Erdos1052.erdos_1052.R1.H2.R1`.
The five-core application complements @heavydawson's PR41281 and
@Masselorc's checker notes 197993–198000, without importing either reduction.
-/

namespace OMA.SeedSourceRigidity

private lemma exists_prime_mod_three_two :
    ∀ N : ℕ, N % 3 = 2 → ∃ p, p.Prime ∧ p ∣ N ∧ p % 3 = 2 := by
  intro N
  induction N using Nat.strong_induction_on with
  | _ N ih =>
    intro hN
    have hN1 : N ≠ 1 := by omega
    have hq := Nat.minFac_prime hN1
    have hqd := Nat.minFac_dvd N
    have h3 : N.minFac % 3 ≠ 0 := by
      intro h
      have : 3 ∣ N := (Nat.dvd_of_mod_eq_zero h).trans hqd
      omega
    by_cases h2 : N.minFac % 3 = 2
    · exact ⟨_, hq, hqd, h2⟩
    have h1 : N.minFac % 3 = 1 := by omega
    obtain ⟨k, hk⟩ := hqd
    have hk2 : k % 3 = 2 := by
      have : (N.minFac * k) % 3 = 2 := by rw [← hk]; exact hN
      rw [Nat.mul_mod, h1] at this
      omega
    have hklt : k < N := by
      have hk0 : 0 < k := by omega
      calc
        k = 1 * k := (one_mul _).symm
        _ < N.minFac * k := Nat.mul_lt_mul_of_pos_right hq.one_lt hk0
        _ = N := hk.symm
    obtain ⟨p, hp, hpd, hp2⟩ := ih k hklt hk2
    exact ⟨p, hp, hpd.trans (Dvd.intro_left _ hk.symm), hp2⟩

private lemma seed_mod_period (a d m : ℕ) (hperiod : 2 ^ d % m = 1) :
    (2 ^ a + 1) % m = (2 ^ (a % d) + 1) % m := by
  have hsplit : 2 ^ a = 2 ^ (a % d) * (2 ^ d) ^ (a / d) := by
    rw [← pow_mul, ← pow_add, Nat.mod_add_div]
  rw [hsplit, Nat.add_mod, Nat.mul_mod, Nat.pow_mod (2 ^ d) (a / d) m,
    hperiod, one_pow, ← Nat.mul_mod, mul_one, ← Nat.add_mod]

/-- If the positive seed supplies neither 3 nor a simple divisor whose
successor is divisible by 3, its prime divisor congruent to 2 modulo 3
must be the exceptional core itself. -/
theorem no_source_forces_core_seed {a z : ℕ} {P : Finset ℕ}
    (ha : 0 < a)
    (fromSeed : ∀ q : ℕ, q.Prime → q ≠ 2 → q ≠ z → q ∣ 2 ^ a + 1 → q ∈ P)
    (noSource : ¬ (3 ∣ 2 ^ a + 1 ∨
      ∃ q ∈ P, q ∣ 2 ^ a + 1 ∧ 3 ∣ q + 1)) :
    a % 2 = 0 ∧ z.Prime ∧ z % 3 = 2 ∧ z ∣ 2 ^ a + 1 := by
  have heven : a % 2 = 0 := by
    by_contra h
    have hodd : a % 2 = 1 := by omega
    have hmod : (2 ^ a + 1) % 3 = 0 := by
      rw [seed_mod_period a 2 3 (by decide), hodd]
      decide
    exact noSource (Or.inl (Nat.dvd_of_mod_eq_zero hmod))
  have hmod : (2 ^ a + 1) % 3 = 2 := by
    rw [seed_mod_period a 2 3 (by decide), heven]
    decide
  obtain ⟨q, hq, hqseed, hq3⟩ := exists_prime_mod_three_two _ hmod
  have hq2 : q ≠ 2 := by
    rintro rfl
    have hpow : 2 ∣ 2 ^ a := dvd_pow_self 2 (Nat.ne_of_gt ha)
    have : 2 ∣ 1 := (Nat.dvd_add_right hpow).mp hqseed
    norm_num at this
  have hqz : q = z := by
    by_contra h
    have hmem := fromSeed q hq hq2 h hqseed
    have hthree : 3 ∣ q + 1 := Nat.dvd_of_mod_eq_zero (by omega)
    exact noSource (Or.inr ⟨q, hmem, hqseed, hthree⟩)
  subst q
  exact ⟨heven, hq, hq3, hqseed⟩

/-- In the five-prime bundle, an absent seed source leaves only core 17
and the exponent class 4 modulo 8. -/
theorem no_source_only17 {a z : ℕ} {P : Finset ℕ}
    (ha : 0 < a) (hzset : z ∈ ({7, 11, 17, 19, 31} : Finset ℕ))
    (fromSeed : ∀ q : ℕ, q.Prime → q ≠ 2 → q ≠ z → q ∣ 2 ^ a + 1 → q ∈ P)
    (noSource : ¬ (3 ∣ 2 ^ a + 1 ∨
      ∃ q ∈ P, q ∣ 2 ^ a + 1 ∧ 3 ∣ q + 1)) :
    z = 17 ∧ a % 8 = 4 := by
  obtain ⟨heven, _, hz3, hzseed⟩ := no_source_forces_core_seed ha fromSeed noSource
  simp only [Finset.mem_insert, Finset.mem_singleton] at hzset
  rcases hzset with rfl | rfl | rfl | rfl | rfl
  · norm_num at hz3
  · have hmod := Nat.mod_eq_zero_of_dvd hzseed
    rw [seed_mod_period a 10 11 (by decide)] at hmod
    have hlt : a % 10 < 10 := Nat.mod_lt _ (by decide)
    have hcases : a % 10 = 0 ∨ a % 10 = 2 ∨ a % 10 = 4 ∨
        a % 10 = 6 ∨ a % 10 = 8 := by omega
    rcases hcases with h | h | h | h | h <;> norm_num [h] at hmod
  · refine ⟨rfl, ?_⟩
    have hmod := Nat.mod_eq_zero_of_dvd hzseed
    rw [seed_mod_period a 8 17 (by decide)] at hmod
    have hlt : a % 8 < 8 := Nat.mod_lt _ (by decide)
    have hcases : a % 8 = 0 ∨ a % 8 = 2 ∨ a % 8 = 4 ∨ a % 8 = 6 := by omega
    rcases hcases with h | h | h | h
    · norm_num [h] at hmod
    · norm_num [h] at hmod
    · exact h
    · norm_num [h] at hmod
  · norm_num at hz3
  · norm_num at hz3

end OMA.SeedSourceRigidity

#print axioms OMA.SeedSourceRigidity.no_source_forces_core_seed
#print axioms OMA.SeedSourceRigidity.no_source_only17
