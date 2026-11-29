import Mathlib.NumberTheory.Multiplicity
import Mathlib.Data.Nat.Factorization.Basic
import Mathlib.Tactic.NormNum
import Mathlib.Algebra.Ring.GeomSum
import Mathlib.Data.Nat.PrimeFin
import Mathlib.Data.Finset.Card
import Lean.Elab.Tactic.Omega

/-!
# Exact five-adic balance for a binary exponent congruent to two modulo four

The balance equation is an explicit hypothesis. The generic lemmas keep `D`
arbitrary. The fixed-core wrappers identify `D` with the product of the shifted
prime-power components of the odd core. This module asserts no bound on the
size of a seed prime.

The prime-product valuation calculation adapts the private
`FixedCoreBudget.prime_product_val` from @jakubkrcmar's merged PR43325,
head `e467d4bbd3f41b8fd92748216b098d4628c4be8a`, in
`reductions/Erdos1052.erdos_1052.R2.H2.R6.lean`.
The same source's public `FixedCoreIsolatedThree.sigma_power_two_times` is
copied verbatim below, under this module's namespace; Git blob
`a3c3c529032ebfd45136fa7f04d96ca566bcb44e`.
The lifting-the-exponent step uses Mathlib's `padicValNat.pow_add_pow`.
-/

open scoped BigOperators

namespace OMA.FiveAdicBalance

/-- The seed consumes one five, plus one for every five in its exponent. -/
theorem seed_valuation {a : ℕ} (ha : a % 4 = 2) :
    padicValNat 5 (2 ^ a + 1) = 1 + padicValNat 5 a := by
  let : Fact (Nat.Prime 5) := ⟨by decide⟩
  let m : ℕ := 2 * (a / 4) + 1
  have hm : Odd m := ⟨a / 4, rfl⟩
  have ha_eq : a = 2 * m := by dsimp [m]; omega
  have ha_val : padicValNat 5 a = padicValNat 5 m := by
    rw [ha_eq, padicValNat.mul (by decide : (2 : ℕ) ≠ 0) hm.pos.ne',
      padicValNat.eq_zero_of_not_dvd (by decide : ¬ (5 : ℕ) ∣ 2), zero_add]
  have hself : padicValNat 5 5 = 1 := padicValNat_self
  have hLTE := padicValNat.pow_add_pow (p := 5) (x := 4) (y := 1)
    (n := m) (by decide : Odd (5 : ℕ)) (by decide : (5 : ℕ) ∣ 4 + 1)
    (by decide : ¬ (5 : ℕ) ∣ 4) hm
  have hseed : (2 : ℕ) ^ a + 1 = 4 ^ m + 1 := by
    rw [ha_eq, pow_mul]
    norm_num
  rw [hseed, ha_val]
  simpa only [one_pow, show (4 : ℕ) + 1 = 5 from rfl, hself] using hLTE

private theorem prime_product_valuation (S : Finset ℕ)
    (hS : ∀ q ∈ S, q.Prime) :
    padicValNat 5 (∏ q ∈ S, q) = if 5 ∈ S then 1 else 0 := by
  rw [← Nat.factorization_def _ (by decide : Nat.Prime 5),
    Nat.factorization_prod (fun q hq => (hS q hq).ne_zero),
    Finsupp.finsetSum_apply]
  rw [Finset.sum_congr rfl (fun q hq => by
    rw [(hS q hq).factorization, Finsupp.single_apply])]
  exact Finset.sum_ite_eq' S 5 _

private theorem successor_product_valuation (S : Finset ℕ) :
    padicValNat 5 (∏ q ∈ S, (q + 1)) =
      ∑ q ∈ S, padicValNat 5 (q + 1) := by
  rw [← Nat.factorization_def _ (by decide : Nat.Prime 5),
    Nat.factorization_prod_apply (fun q _ => Nat.succ_ne_zero q)]
  exact Finset.sum_congr rfl fun q _ =>
    Nat.factorization_def (q + 1) (by decide : Nat.Prime 5)

/-- Exact accounting of all fives in the explicit completion balance. -/
theorem exact_balance {a c D : ℕ} {S : Finset ℕ}
    (hc : c ≠ 0) (hD : D ≠ 0)
    (hS : ∀ q ∈ S, q.Prime) (ha : a % 4 = 2)
    (hbalance : (2 ^ a + 1) * D * (∏ q ∈ S, (q + 1)) =
      2 ^ (a + 1) * c * (∏ q ∈ S, q)) :
    1 + padicValNat 5 a + padicValNat 5 D +
        (∑ q ∈ S, padicValNat 5 (q + 1)) =
      padicValNat 5 c + (if 5 ∈ S then 1 else 0) := by
  let : Fact (Nat.Prime 5) := ⟨by decide⟩
  have hseed : (2 : ℕ) ^ a + 1 ≠ 0 := Nat.succ_ne_zero _
  have htwo : (2 : ℕ) ^ (a + 1) ≠ 0 := pow_ne_zero _ (by decide)
  have hprod : (∏ q ∈ S, q) ≠ 0 :=
    Finset.prod_ne_zero_iff.mpr fun q hq => (hS q hq).ne_zero
  have hsucc : (∏ q ∈ S, (q + 1)) ≠ 0 :=
    Finset.prod_ne_zero_iff.mpr fun q _ => Nat.succ_ne_zero q
  have h := congrArg (padicValNat 5) hbalance
  rw [padicValNat.mul (mul_ne_zero hseed hD) hsucc,
    padicValNat.mul hseed hD,
    padicValNat.mul (mul_ne_zero htwo hc) hprod,
    padicValNat.mul htwo hc,
    seed_valuation ha, successor_product_valuation S,
    prime_product_valuation S hS, padicValNat.pow,
    padicValNat.eq_zero_of_not_dvd (by decide : ¬ (5 : ℕ) ∣ 2),
    mul_zero, zero_add] at h
  exact h

/-- With no five in the core, the seed exhausts the five-adic capacity.
No disjointness assumption between `S` and the divisors of `c` is needed. -/
theorem five_free_core {a c D : ℕ} {S : Finset ℕ}
    (hc : c ≠ 0) (hD : D ≠ 0)
    (hS : ∀ q ∈ S, q.Prime) (ha : a % 4 = 2)
    (hbalance : (2 ^ a + 1) * D * (∏ q ∈ S, (q + 1)) =
      2 ^ (a + 1) * c * (∏ q ∈ S, q))
    (hc5 : ¬ 5 ∣ c) :
    5 ∈ S ∧ padicValNat 5 a = 0 ∧ padicValNat 5 D = 0 ∧
      (∑ q ∈ S, padicValNat 5 (q + 1)) = 0 := by
  have h := exact_balance hc hD hS ha hbalance
  rw [padicValNat.eq_zero_of_not_dvd hc5, zero_add] at h
  by_cases h5 : 5 ∈ S
  · rw [if_pos h5] at h
    exact ⟨h5, by omega, by omega, by omega⟩
  · rw [if_neg h5] at h
    omega

/-- If five is absent from the simple support, the seed's initial five must
be paid for by the core. -/
theorem five_absent_support {a c D : ℕ} {S : Finset ℕ}
    (hc : c ≠ 0) (hD : D ≠ 0)
    (hS : ∀ q ∈ S, q.Prime) (ha : a % 4 = 2)
    (hbalance : (2 ^ a + 1) * D * (∏ q ∈ S, (q + 1)) =
      2 ^ (a + 1) * c * (∏ q ∈ S, q))
    (h5 : 5 ∉ S) :
    1 + padicValNat 5 a + padicValNat 5 D +
        (∑ q ∈ S, padicValNat 5 (q + 1)) = padicValNat 5 c := by
  simpa only [if_neg h5, add_zero] using
    exact_balance hc hD hS ha hbalance

/-- The fixed-core product adapter from @jakubkrcmar's PR43325, copied verbatim. -/
theorem sigma_power_two_times {a c : ℕ} (ha : 0 < a) (hc : Odd c) (hc0 : c ≠ 0) :
    (∏ p ∈ (2^a*c).primeFactors, (1+p^(2^a*c).factorization p)) = (2^a+1)*(∏ p ∈ c.primeFactors, (1+p^c.factorization p)) := by
  have hb : (2:ℕ)^a ≠ 0 := pow_ne_zero _ (by decide)
  have h2c : ¬2 ∣ c := by obtain ⟨i,hi⟩ := hc; omega
  have h2 : 2 ∉ c.primeFactors := fun h => h2c (Nat.dvd_of_mem_primeFactors h)
  have hfac (p : ℕ) : (2^a*c).factorization p =
      (if 2=p then a else 0) + c.factorization p := by
    rw [Nat.factorization_mul hb hc0,Nat.prime_two.factorization_pow]
    simp [Finsupp.single_apply,eq_comm]
  have h2val : c.factorization 2 = 0 := Nat.factorization_eq_zero_of_not_dvd h2c
  rw [Nat.primeFactors_mul hb hc0,Nat.primeFactors_prime_pow ha.ne' Nat.prime_two,
    Finset.singleton_union,Finset.prod_insert h2,hfac]
  simp only [if_true,h2val,add_zero,Nat.add_comm 1 (2^a)]
  congr 1
  apply Finset.prod_congr rfl
  intro p hp
  have he : 2 ≠ p := fun e => h2 (e ▸ hp)
  rw [hfac, if_neg he, zero_add]

/-- Exact five-adic accounting for the literal fixed-core completion equation.
The core need only be odd; no powerfulness or support-disjointness premise is used. -/
theorem exact_fixed_core_balance {a c : ℕ} {S : Finset ℕ}
    (hc : Odd c) (hS : ∀ q ∈ S, q.Prime) (ha : a % 4 = 2)
    (hbalance :
      (∏ p ∈ (2 ^ a * c).primeFactors,
        (1 + p ^ (2 ^ a * c).factorization p)) *
          (∏ q ∈ S, (1 + q)) =
        (2 * (2 ^ a * c)) * (∏ q ∈ S, q)) :
    1 + padicValNat 5 a +
        padicValNat 5 (∏ p ∈ c.primeFactors, (1 + p ^ c.factorization p)) +
        (∑ q ∈ S, padicValNat 5 (1 + q)) =
      padicValNat 5 c + (if 5 ∈ S then 1 else 0) := by
  let D : ℕ := ∏ p ∈ c.primeFactors, (1 + p ^ c.factorization p)
  have hc0 : c ≠ 0 := hc.pos.ne'
  have hD : D ≠ 0 := Finset.prod_ne_zero_iff.mpr fun p _ => by omega
  have hscale : 2 ^ (a + 1) * c = 2 * (2 ^ a * c) := by
    rw [pow_succ]
    ac_rfl
  have hgeneric : (2 ^ a + 1) * D * (∏ q ∈ S, (q + 1)) =
      2 ^ (a + 1) * c * (∏ q ∈ S, q) := by
    rw [sigma_power_two_times (by omega : 0 < a) hc hc0] at hbalance
    simpa only [D, Nat.add_comm 1, hscale] using hbalance
  have h := exact_balance hc0 hD hS ha hgeneric
  simpa only [D, Nat.add_comm 1] using h

/-- For the literal fixed-core equation, a core without five leaves no
five-adic capacity after the seed's mandatory factor of five. -/
theorem five_free_fixed_core {a c : ℕ} {S : Finset ℕ}
    (hc : Odd c) (hS : ∀ q ∈ S, q.Prime) (ha : a % 4 = 2)
    (hbalance :
      (∏ p ∈ (2 ^ a * c).primeFactors,
        (1 + p ^ (2 ^ a * c).factorization p)) *
          (∏ q ∈ S, (1 + q)) =
        (2 * (2 ^ a * c)) * (∏ q ∈ S, q))
    (hc5 : ¬ 5 ∣ c) :
    5 ∈ S ∧ padicValNat 5 a = 0 ∧
      padicValNat 5 (∏ p ∈ c.primeFactors, (1 + p ^ c.factorization p)) = 0 ∧
      (∑ q ∈ S, padicValNat 5 (1 + q)) = 0 := by
  have h := exact_fixed_core_balance hc hS ha hbalance
  rw [padicValNat.eq_zero_of_not_dvd hc5, zero_add] at h
  by_cases h5 : 5 ∈ S
  · rw [if_pos h5] at h
    exact ⟨h5, by omega, by omega, by omega⟩
  · rw [if_neg h5] at h
    omega

end OMA.FiveAdicBalance

/-!
# A seed-support bound after removing the fixed core

This refines @ChristFollower873461's desk note 229694 (`OMA.twoSeedSupport`).
The earlier lemma assumes that the entire seed has at most two distinct prime
divisors. Here only prime divisors outside the fixed core are counted. The
fixed core is not divisible by 5; neither chosen prime divides the core.

This is a conditional support lemma. It does not bound the size of the seed
support in a unitary-perfect-number instance and does not prove the uniform
fixed-core seed-pair bound.
-/

namespace OMA.RelativeSeedSupport

theorem min_le_five_of_relative_support_le_two {a c p r : ℕ}
    (ha : a % 4 = 2) (hp : p.Prime) (hr : r.Prime) (hne : p ≠ r)
    (hd : p * r ∣ 2 ^ a + 1)
    (hpc : ¬ p ∣ c) (hrc : ¬ r ∣ c) (h5c : ¬ 5 ∣ c)
    (hc : ((2 ^ a + 1).primeFactors \ c.primeFactors).card ≤ 2) :
    min p r ≤ 5 := by
  classical
  have h0 : (2 : ℕ) ^ a + 1 ≠ 0 := Nat.succ_ne_zero _
  have h5 : 5 ∣ 2 ^ a + 1 := by
    have hx : a = 2 * (2 * (a / 4) + 1) := by omega
    rw [hx, pow_mul]
    change 5 ∣ 4 ^ (2 * (a / 4) + 1) + 1
    have ho : Odd (2 * (a / 4) + 1) := ⟨_, rfl⟩
    have hdiv := ho.nat_add_dvd_pow_add_pow (4 : ℕ) 1
    simpa only [one_pow] using hdiv
  by_cases hsmall : min p r ≤ 5
  · exact hsmall
  have hp5 : p ≠ 5 := by omega
  have hr5 : r ≠ 5 := by omega
  have hpT : p ∈ (2 ^ a + 1).primeFactors \ c.primeFactors := by
    refine Finset.mem_sdiff.mpr ⟨?_, ?_⟩
    · exact Nat.mem_primeFactors.mpr ⟨hp, (dvd_mul_right p r).trans hd, h0⟩
    · intro h
      exact hpc (Nat.mem_primeFactors.mp h).2.1
  have hrT : r ∈ (2 ^ a + 1).primeFactors \ c.primeFactors := by
    refine Finset.mem_sdiff.mpr ⟨?_, ?_⟩
    · exact Nat.mem_primeFactors.mpr ⟨hr, (dvd_mul_left r p).trans hd, h0⟩
    · intro h
      exact hrc (Nat.mem_primeFactors.mp h).2.1
  have h5T : 5 ∈ (2 ^ a + 1).primeFactors \ c.primeFactors := by
    refine Finset.mem_sdiff.mpr ⟨?_, ?_⟩
    · exact Nat.mem_primeFactors.mpr ⟨by decide, h5, h0⟩
    · intro h
      exact h5c (Nat.mem_primeFactors.mp h).2.1
  have hs : ({p, r, 5} : Finset ℕ) ⊆
      (2 ^ a + 1).primeFactors \ c.primeFactors := by
    simp only [Finset.insert_subset_iff, Finset.singleton_subset_iff]
    exact ⟨hpT, hrT, h5T⟩
  have hcard := Finset.card_le_card hs
  simp [hne, hp5, hr5] at hcard
  omega

end OMA.RelativeSeedSupport
