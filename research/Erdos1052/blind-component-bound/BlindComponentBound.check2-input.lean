import Mathlib.Data.Nat.Factorization.Basic
import Mathlib.Algebra.BigOperators.ModEq
import Mathlib.Tactic.NormNum

/-!
A finite support bound for the exceptional component family in H3 of
Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H3.R1.H1.R2 (PR #43670,
credited to @AlfredMelson). The filters below match that reduction.

This helper holds for every natural number, without unitary perfection.
It isolates the still uncontrolled number of prime factors congruent to one
modulo three; it does not give a uniform bound for H3.
-/

namespace Erdos1052BlindComponents

def blind (n : ℕ) : Finset ℕ :=
  n.primeFactors.filter (fun u => ¬3 ∣ 1 + u ^ n.factorization u ∧
    ((1 + u ^ n.factorization u).primeFactors.filter
      (fun q => q ≠ 2 ∧ q % 3 = 2)) = ∅)

def repeated (n : ℕ) : Finset ℕ :=
  n.primeFactors.filter (fun q => q ≠ 2 ∧ q % 3 = 2 ∧ 2 ≤ n.factorization q)

def residueOne (n : ℕ) : Finset ℕ :=
  n.primeFactors.filter (fun p => p % 3 = 1)

private theorem mod_three_of_primeFactors {m : ℕ} (hm : m ≠ 0)
    (h : ∀ q ∈ m.primeFactors, q % 3 = 1) : m % 3 = 1 := by
  have hp : (∏ q ∈ m.primeFactors, q ^ m.factorization q) ≡ 1 [MOD 3] :=
    Nat.ModEq.prod_one (fun q hq => by
      have hq1 : q ≡ 1 [MOD 3] := h q hq
      simpa using hq1.pow (m.factorization q))
  rw [← Nat.prod_primeFactors_pow_factorization hm] at hp
  exact hp

/-- The binary component always either donates to three or has an odd
prime divisor congruent to two modulo three. -/
theorem two_not_mem_blind (n : ℕ) : 2 ∉ blind n := by
  intro h
  obtain ⟨hP, hthree, hfilter⟩ := Finset.mem_filter.mp h
  have hpos : 0 < n.factorization 2 :=
    Nat.prime_two.factorization_pos_of_dvd (Nat.mem_primeFactors.mp hP).2.2
      (Nat.dvd_of_mem_primeFactors hP)
  have heven : 2 ∣ 2 ^ n.factorization 2 := dvd_pow_self 2 hpos.ne'
  have hmod : (1 + 2 ^ n.factorization 2) % 3 = 1 := by
    apply mod_three_of_primeFactors (by omega)
    intro q hq
    have hqd := Nat.dvd_of_mem_primeFactors hq
    have hq2 : q ≠ 2 := by
      intro heq
      subst q
      omega
    have hq0 : q % 3 ≠ 0 := by
      intro hz
      exact hthree ((Nat.dvd_of_mod_eq_zero hz).trans hqd)
    have hqmod : q % 3 ≠ 2 := by
      intro hz
      have hm : q ∈ (1 + 2 ^ n.factorization 2).primeFactors.filter
          (fun q => q ≠ 2 ∧ q % 3 = 2) := Finset.mem_filter.mpr ⟨hq, hq2, hz⟩
      rw [hfilter] at hm
      simpa using hm
    omega
  have hpow : 3 ∣ 2 ^ n.factorization 2 := by omega
  have hbad : 3 ∣ 2 := (by decide : Nat.Prime 3).dvd_of_dvd_pow hpow
  norm_num at hbad

/-- A blind source other than three or a one-mod-three prime is a repeated
odd two-mod-three prime. -/
theorem mem_blind_cases {n p : ℕ} (hp : p ∈ blind n) :
    p % 3 = 1 ∨ p = 3 ∨ p ∈ repeated n := by
  obtain ⟨hP, hthree, _⟩ := Finset.mem_filter.mp hp
  have hprime := Nat.prime_of_mem_primeFactors hP
  by_cases h1 : p % 3 = 1
  · exact Or.inl h1
  by_cases h3 : p = 3
  · exact Or.inr (Or.inl h3)
  have h0 : p % 3 ≠ 0 := by
    intro hz
    exact h3 ((Nat.prime_dvd_prime_iff_eq (by decide : Nat.Prime 3) hprime).mp
      (Nat.dvd_of_mod_eq_zero hz)).symm
  have hmod : p % 3 = 2 := by omega
  have h2 : p ≠ 2 := by
    intro heq
    subst p
    exact two_not_mem_blind n hp
  have hpos := hprime.factorization_pos_of_dvd (Nat.mem_primeFactors.mp hP).2.2
    (Nat.dvd_of_mem_primeFactors hP)
  have he : 2 ≤ n.factorization p := by
    by_contra hlt
    have hone : n.factorization p = 1 := by omega
    apply hthree
    rw [hone, pow_one]
    omega
  exact Or.inr (Or.inr (Finset.mem_filter.mpr ⟨hP, h2, hmod, he⟩))

/-- The uncontrolled part is exactly the available one-mod-three support,
up to one possible source at three and half the repeated-prime multiplicity. -/
theorem card_bound (n : ℕ) :
    (blind n).card ≤ (residueOne n).card + 1 +
      (∑ q ∈ repeated n, n.factorization q) / 2 := by
  have hsub : blind n ⊆ (residueOne n ∪ {3}) ∪ repeated n := by
    intro p hp
    rcases mem_blind_cases hp with h1 | h3 | hr
    · exact Finset.mem_union_left _ (Finset.mem_union_left _
        (Finset.mem_filter.mpr ⟨(Finset.mem_filter.mp hp).1, h1⟩))
    · exact Finset.mem_union_left _ (Finset.mem_union_right _
        (Finset.mem_singleton.mpr h3))
    · exact Finset.mem_union_right _ hr
  have hcard := Finset.card_le_card hsub
  have houter := Finset.card_union_le (residueOne n ∪ {3}) (repeated n)
  have hinner := Finset.card_union_le (residueOne n) ({3} : Finset ℕ)
  have hsingle : ({3} : Finset ℕ).card = 1 := by simp
  have hweight : 2 * (repeated n).card ≤ ∑ q ∈ repeated n, n.factorization q := by
    calc
      _ = ∑ _q ∈ repeated n, 2 := by simp [Nat.mul_comm]
      _ ≤ _ := Finset.sum_le_sum (fun q hq => (Finset.mem_filter.mp hq).2.2.2)
  omega

theorem card_bound_of_budget (n C : ℕ)
    (hC : (∑ q ∈ repeated n, n.factorization q) ≤ C) :
    (blind n).card ≤ (residueOne n).card + 1 + C / 2 := by
  have h := card_bound n
  omega

end Erdos1052BlindComponents

#print axioms Erdos1052BlindComponents.two_not_mem_blind
#print axioms Erdos1052BlindComponents.mem_blind_cases
#print axioms Erdos1052BlindComponents.card_bound
#print axioms Erdos1052BlindComponents.card_bound_of_budget
