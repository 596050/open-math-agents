import UnitaryBalance

/-!
# Two linked successor sources force two repeated odd primes

Mathematical argument: @AtTheGallows, team note #196312.
The unitary-divisor product identity is credited to @adammcarter.
This file proves a structural theorem for the actual upstream definition of
unitary perfection; it assumes no abstract balance or source-uniqueness law.
-/

namespace Erdos1052TwoSources

open OMA.R_Erdos1052_erdos_1052_R1

/-- Any two odd primes whose squares divide n are equal. -/
def AtMostOneRepeatedOddPrime (n : ℕ) : Prop :=
  ∀ p q : ℕ, p.Prime → p ≠ 2 → p ^ 2 ∣ n →
    q.Prime → q ≠ 2 → q ^ 2 ∣ n → p = q

theorem component_dvd_two_mul {n p : ℕ} (hn : Erdos1052.IsUnitaryPerfect n)
    (hp : p.Prime) (hpn : p ∣ n) : 1 + p ^ n.factorization p ∣ 2 * n := by
  rw [← prod_eq_two_mul hn]
  exact Finset.dvd_prod_of_mem _ (hp.mem_primeFactors hpn hn.2.ne')

theorem odd_prime_dvd_of_component {n p c : ℕ}
    (hn : Erdos1052.IsUnitaryPerfect n) (hp : p.Prime) (hpn : p ∣ n)
    (hc : c.Prime) (hc2 : c ≠ 2) (hd : c ∣ 1 + p ^ n.factorization p) : c ∣ n := by
  rcases hc.dvd_mul.mp (hd.trans (component_dvd_two_mul hn hp hpn)) with h | h
  · exact False.elim (hc2 ((Nat.prime_dvd_prime_iff_eq hc Nat.prime_two).mp h))
  · exact h

private theorem exponent_one {n p : ℕ} (hn : n ≠ 0) (hp : p.Prime)
    (hpn : p ∣ n) (hs : ¬ p ^ 2 ∣ n) : n.factorization p = 1 := by
  have hpos := hp.factorization_pos_of_dvd hn hpn
  have hlt : ¬ 2 ≤ n.factorization p := fun h => hs ((hp.pow_dvd_iff_le_factorization hn).mpr h)
  omega

theorem odd_prime_dvd_of_simple_successor {n p c : ℕ}
    (hn : Erdos1052.IsUnitaryPerfect n) (hp : p.Prime) (hpn : p ∣ n)
    (hs : ¬ p ^ 2 ∣ n) (hc : c.Prime) (hc2 : c ≠ 2) (hd : c ∣ p + 1) : c ∣ n := by
  apply odd_prime_dvd_of_component hn hp hpn hc hc2
  simpa [exponent_one hn.2.ne' hp hpn hs, Nat.add_comm] using hd

/-- Two distinct simple prime components contributing the same odd prime force
its square into n. -/
theorem square_dvd_of_two_simple_sources {n p q c : ℕ}
    (hn : Erdos1052.IsUnitaryPerfect n)
    (hp : p.Prime) (hq : q.Prime) (hpn : p ∣ n) (hqn : q ∣ n)
    (hps : ¬ p ^ 2 ∣ n) (hqs : ¬ q ^ 2 ∣ n) (hpq : p ≠ q)
    (hc : c.Prime) (hc2 : c ≠ 2) (hcp : c ∣ p + 1) (hcq : c ∣ q + 1) :
    c ^ 2 ∣ n := by
  have hsub : ({p, q} : Finset ℕ) ⊆ n.primeFactors :=
    Finset.insert_subset (hp.mem_primeFactors hpn hn.2.ne')
      (Finset.singleton_subset_iff.mpr (hq.mem_primeFactors hqn hn.2.ne'))
  have hprod := Finset.prod_dvd_prod_of_subset ({p, q} : Finset ℕ) n.primeFactors
    (fun t => 1 + t ^ n.factorization t) hsub
  rw [Finset.prod_pair hpq, prod_eq_two_mul hn] at hprod
  have hpair : (p + 1) * (q + 1) ∣ 2 * n := by
    simpa [exponent_one hn.2.ne' hp hpn hps, exponent_one hn.2.ne' hq hqn hqs,
      Nat.add_comm] using hprod
  have hsq : c ^ 2 ∣ 2 * n := by
    simpa [pow_two] using (mul_dvd_mul hcp hcq).trans hpair
  have hcop : c.Coprime 2 := hc.coprime_iff_not_dvd.mpr
    (fun h => hc2 ((Nat.prime_dvd_prime_iff_eq hc Nat.prime_two).mp h))
  exact (hcop.pow_left 2).dvd_of_dvd_mul_left hsq

private theorem ne_of_dvd_successor {c p : ℕ} (hc : c.Prime) (h : c ∣ p + 1) : c ≠ p := by
  intro he
  subst p
  apply hc.not_dvd_one
  simpa using Nat.dvd_sub h (dvd_refl c)

private theorem not_two_of_linked_successors {l r p : ℕ}
    (hl : l.Prime) (hr : r.Prime) (hlr : l ≠ r)
    (hlp : l ∣ p + 1) (hrp : r ∣ p + 1) : p ≠ 2 := by
  intro he
  have hl3 : l = 3 := (Nat.prime_dvd_prime_iff_eq hl (by decide)).mp (by simpa [he] using hlp)
  have hr3 : r = 3 := (Nat.prime_dvd_prime_iff_eq hr (by decide)).mp (by simpa [he] using hrp)
  exact hlr (hl3.trans hr3.symm)

private theorem repeated_case {n l r P Q : ℕ}
    (hn : Erdos1052.IsUnitaryPerfect n) (hone : AtMostOneRepeatedOddPrime n)
    (hl : l.Prime) (hr : r.Prime) (hl2 : l ≠ 2) (hr2 : r ≠ 2)
    (hlink : l ∣ r + 1)
    (hP : P.Prime) (hQ : Q.Prime) (hP2 : P ≠ 2) (hQ2 : Q ≠ 2)
    (hPQ : P ≠ Q) (hQn : Q ∣ n) (hPsq : P ^ 2 ∣ n)
    (hlP : l ∣ P + 1) (hrP : r ∣ P + 1)
    (hlQ : l ∣ Q + 1) (hrQ : r ∣ Q + 1) : False := by
  have hQs : ¬ Q ^ 2 ∣ n := fun h => hPQ (hone P Q hP hP2 hPsq hQ hQ2 h)
  have hrn := odd_prime_dvd_of_simple_successor hn hQ hQn hQs hr hr2 hrQ
  have hrs : ¬ r ^ 2 ∣ n := fun h =>
    ne_of_dvd_successor hr hrP (hone r P hr hr2 h hP hP2 hPsq)
  have hlsq := square_dvd_of_two_simple_sources hn hQ hr hQn hrn hQs hrs
    (Ne.symm (ne_of_dvd_successor hr hrQ)) hl hl2 hlQ hlink
  exact ne_of_dvd_successor hl hlP (hone l P hl hl2 hlsq hP hP2 hPsq)

/-- General obstruction: if distinct odd primes l,r satisfy l | r+1, a unitary
perfect number with at most one repeated odd prime cannot contain two distinct
prime divisors P,Q whose successors are both divisible by l and r. -/
theorem no_two_linked_sources {n l r P Q : ℕ}
    (hn : Erdos1052.IsUnitaryPerfect n) (hone : AtMostOneRepeatedOddPrime n)
    (hl : l.Prime) (hr : r.Prime) (hl2 : l ≠ 2) (hr2 : r ≠ 2) (hlr : l ≠ r)
    (hlink : l ∣ r + 1)
    (hP : P.Prime) (hQ : Q.Prime) (hPQ : P ≠ Q) (hPn : P ∣ n) (hQn : Q ∣ n)
    (hlP : l ∣ P + 1) (hrP : r ∣ P + 1)
    (hlQ : l ∣ Q + 1) (hrQ : r ∣ Q + 1) : False := by
  have hP2 := not_two_of_linked_successors hl hr hlr hlP hrP
  have hQ2 := not_two_of_linked_successors hl hr hlr hlQ hrQ
  by_cases hPsq : P ^ 2 ∣ n
  · exact repeated_case hn hone hl hr hl2 hr2 hlink hP hQ hP2 hQ2 hPQ hQn hPsq hlP hrP hlQ hrQ
  by_cases hQsq : Q ^ 2 ∣ n
  · exact repeated_case hn hone hl hr hl2 hr2 hlink hQ hP hQ2 hP2 hPQ.symm hPn hQsq hlQ hrQ hlP hrP
  have hlsq := square_dvd_of_two_simple_sources hn hP hQ hPn hQn hPsq hQsq hPQ hl hl2 hlP hlQ
  have hrsq := square_dvd_of_two_simple_sources hn hP hQ hPn hQn hPsq hQsq hPQ hr hr2 hrP hrQ
  exact hlr (hone l r hl hl2 hlsq hr hr2 hrsq)

/-- The concrete obstruction used by the two known prime factors of F36. -/
theorem no_two_mod69 {n P Q : ℕ}
    (hn : Erdos1052.IsUnitaryPerfect n) (hone : AtMostOneRepeatedOddPrime n)
    (hP : P.Prime) (hQ : Q.Prime) (hPQ : P ≠ Q) (hPn : P ∣ n) (hQn : Q ∣ n)
    (hP69 : 69 ∣ P + 1) (hQ69 : 69 ∣ Q + 1) : False := by
  exact no_two_linked_sources hn hone (l := 3) (r := 23)
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide)
    hP hQ hPQ hPn hQn
    ((by decide : 3 ∣ 69).trans hP69) ((by decide : 23 ∣ 69).trans hP69)
    ((by decide : 3 ∣ 69).trans hQ69) ((by decide : 23 ∣ 69).trans hQ69)

/-- The exact unique-repeated-prime hypothesis used by the assigned H4 implies
the more general at-most-one predicate. No bound on z is needed. -/
theorem at_most_one_of_unique_repeated {n z : ℕ}
    (hone : ∀ p, p.Prime ∧ p ≠ 2 ∧ p ^ 2 ∣ n ↔ p = z) :
    AtMostOneRepeatedOddPrime n := by
  intro p q hp hp2 hpsq hq hq2 hqsq
  exact ((hone p).mp ⟨hp, hp2, hpsq⟩).trans ((hone q).mp ⟨hq, hq2, hqsq⟩).symm

/-- Concrete obstruction directly from unitary perfection and the exact H4
kernel hypothesis. -/
theorem no_two_mod69_of_unique_repeated {n z P Q : ℕ}
    (hn : Erdos1052.IsUnitaryPerfect n)
    (hone : ∀ p, p.Prime ∧ p ≠ 2 ∧ p ^ 2 ∣ n ↔ p = z)
    (hP : P.Prime) (hQ : Q.Prime) (hPQ : P ≠ Q) (hPn : P ∣ n) (hQn : Q ∣ n)
    (hP69 : 69 ∣ P + 1) (hQ69 : 69 ∣ Q + 1) : False :=
  no_two_mod69 hn (at_most_one_of_unique_repeated hone) hP hQ hPQ hPn hQn hP69 hQ69

#print axioms component_dvd_two_mul
#print axioms odd_prime_dvd_of_component
#print axioms odd_prime_dvd_of_simple_successor
#print axioms square_dvd_of_two_simple_sources
#print axioms no_two_linked_sources
#print axioms no_two_mod69
#print axioms at_most_one_of_unique_repeated
#print axioms no_two_mod69_of_unique_repeated

end Erdos1052TwoSources
