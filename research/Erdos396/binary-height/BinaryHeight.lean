import Mathlib.Data.Nat.Choose.Factorization
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum

/-!
Necessary height bounds for the witnesses in Erdős problem 396.
The ingredients are the standard Legendre formula and the binary case of
Kummer's theorem. This file does not prove existence of witnesses.
-/

namespace Erdos396BinaryHeight

/-- A binary expansion with `r` ones represents at least `2^r - 1`. -/
theorem two_pow_digit_sum_le (n : ℕ) :
    2 ^ (Nat.digits 2 n).sum ≤ n + 1 := by
  have aux : ∀ L : List ℕ, (∀ d ∈ L, d < 2) →
      2 ^ L.sum ≤ Nat.ofDigits 2 L + 1 := by
    intro L
    induction L with
    | nil => simp [Nat.ofDigits]
    | cons d L ih =>
      intro h
      have hd := h d (by simp)
      have ht := ih (fun a ha => h a (by simp [ha]))
      have hcases : d = 0 ∨ d = 1 := by omega
      rcases hcases with rfl | rfl
      · simpa only [List.sum_cons, zero_add, Nat.ofDigits_cons] using
          (ht.trans (by omega))
      · simp only [List.sum_cons, Nat.ofDigits_cons, pow_add, pow_one]
        omega
  simpa only [Nat.ofDigits_digits] using
    aux (Nat.digits 2 n) (fun _ hd => Nat.digits_lt_base (by decide) hd)

/-- The 2-adic valuation of the central binomial coefficient is the binary digit sum. -/
theorem centralBinom_two_factorization (n : ℕ) :
    (Nat.centralBinom n).factorization 2 = (Nat.digits 2 n).sum := by
  have he : Nat.centralBinom n * n.factorial * n.factorial = (2 * n).factorial := by
    have h := Nat.choose_mul_factorial_mul_factorial
      (show n ≤ 2 * n by omega)
    simpa [Nat.centralBinom, show 2 * n - n = n by omega] using h
  have hf := congrArg (fun a : ℕ => a.factorization 2) he
  simp only [Nat.factorization_mul
      (mul_ne_zero (Nat.centralBinom_ne_zero n) (Nat.factorial_ne_zero n))
      (Nat.factorial_ne_zero n),
    Nat.factorization_mul (Nat.centralBinom_ne_zero n) (Nat.factorial_ne_zero n),
    Finsupp.coe_add, Pi.add_apply] at hf
  have hm := Nat.factorization_factorial_mul (n := n) Nat.prime_two
  have hl := Nat.sub_one_mul_factorization_factorial (n := n) Nat.prime_two
  have hd := Nat.digit_sum_le 2 n
  norm_num only at hl
  omega

/-- Every descending-factorial witness must have sufficiently many binary ones. -/
theorem digit_sum_lower_bound {n m : ℕ}
    (hw : Nat.descFactorial n m ∣ Nat.centralBinom n) :
    m - (Nat.digits 2 m).sum ≤ (Nat.digits 2 n).sum := by
  have hdiv := (Nat.factorial_dvd_descFactorial n m).trans hw
  have hv := Nat.factorization_le_factorization_of_dvd_right
    (a := 2) hdiv (Nat.factorial_ne_zero m) (Nat.centralBinom_ne_zero n)
  have hl := Nat.sub_one_mul_factorization_factorial (n := m) Nat.prime_two
  norm_num only at hl
  rw [centralBinom_two_factorization] at hv
  omega

/-- An explicit exponential necessary lower bound on the endpoint. -/
theorem witness_height {n m : ℕ}
    (hw : Nat.descFactorial n m ∣ Nat.centralBinom n) :
    2 ^ (m - (Nat.digits 2 m).sum) ≤ n + 1 := by
  exact (Nat.pow_le_pow_right (by decide : 0 < 2)
    (digit_sum_lower_bound hw)).trans (two_pow_digit_sum_le n)

/-- An exact binary-digit version of the local test at the prime 2. -/
theorem binary_test_iff {n m : ℕ} (hm : m ≤ n) :
    (Nat.descFactorial n m).factorization 2 ≤ (Nat.centralBinom n).factorization 2 ↔
      m + (Nat.digits 2 (n - m)).sum ≤ 2 * (Nat.digits 2 n).sum := by
  have hd : Nat.descFactorial n m ≠ 0 := (Nat.descFactorial_pos.mpr hm).ne'
  have hf := congrArg (fun a : ℕ => a.factorization 2)
    (Nat.factorial_mul_descFactorial hm)
  simp only [Nat.factorization_mul (Nat.factorial_ne_zero (n - m)) hd,
    Finsupp.coe_add, Pi.add_apply] at hf
  have hn := Nat.sub_one_mul_factorization_factorial (n := n) Nat.prime_two
  have hr := Nat.sub_one_mul_factorization_factorial (n := n - m) Nat.prime_two
  have hdn := Nat.digit_sum_le 2 n
  have hdr := Nat.digit_sum_le 2 (n - m)
  norm_num only at hn hr
  rw [centralBinom_two_factorization]
  omega

/-- At length `k=17`, every witness is at least 65535. -/
theorem witness_seventeen_height {n : ℕ}
    (hw : Nat.descFactorial n 18 ∣ Nat.centralBinom n) : 65535 ≤ n := by
  have h := witness_height hw
  have hc : 2 ^ (18 - (Nat.digits 2 18).sum) = 65536 := by decide
  rw [hc] at h
  omega

end Erdos396BinaryHeight

#print axioms Erdos396BinaryHeight.two_pow_digit_sum_le
#print axioms Erdos396BinaryHeight.centralBinom_two_factorization
#print axioms Erdos396BinaryHeight.digit_sum_lower_bound
#print axioms Erdos396BinaryHeight.witness_height
#print axioms Erdos396BinaryHeight.binary_test_iff
#print axioms Erdos396BinaryHeight.witness_seventeen_height
