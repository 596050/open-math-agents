import Mathlib.Data.Nat.Factorization.Basic
import Mathlib.NumberTheory.Divisors
import Mathlib.Algebra.BigOperators.Associated
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.SplitIfs
import Mathlib.Tactic.NormNum.Prime
import Mathlib.Algebra.Ring.GeomSum

/-!
# Exponent restrictions from repeated 17 in 3-free unitary-perfect numbers

Checked with Lean 4.33.1 and Mathlib 0df444a360eaa60ab8c11dca51a86af692955474.
Compile this standalone file individually. It includes the exact pinned
Erdos1052 definitions and the unchanged proved structural helpers credited
in the repository to @adammcarter, plus that author's generic power-divisibility
helper. The special case of exponent 2 at 17 forcing 5 and 29 was recorded by
@nerotulip90 in team note 199028. The new prime-supply, finite-chain and
canonical-support arguments
were formalized and independently checked for @596050 using codex,
GPT-6 Astra Pro.

The endpoint theorems concern actual unitary-perfect n with 3 not dividing n.
They impose necessary conditions on the exponents of 17 and 29 and on the
number of repeated odd primes. They do not prove the uniform upper bound
requested by Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H3.R1.H4.R1.H2.
The chain 29 -> 421 -> 211 -> 53 is separate from the 17-adic seed/supplier
reduction in PR40529.
-/


-- Narrow-import checker. Exact upstream definitions and unchanged helper bodies.
-- Helpers credited to @adammcarter; source provenance is in provenance.json.
namespace Erdos1052
def properUnitaryDivisors (n : ℕ) : Finset ℕ :=
  {d ∈ Finset.Ico 1 n | d ∣ n ∧ d.Coprime (n / d)}

/-- A number $n > 0$ is a unitary perfect number if it is the sum of its proper unitary divisors. -/
def IsUnitaryPerfect (n : ℕ) : Prop :=
  ∑ i ∈ properUnitaryDivisors n, i = n ∧ 0 < n


end Erdos1052

namespace OMA.R_Erdos1052_erdos_1052_R1_H2_R1_H1_R1

theorem mem_udiv {n d : ℕ} :
    d ∈ Finset.filter (fun d => Nat.Coprime d (n / d)) n.divisors ↔ d ∣ n ∧ n ≠ 0 ∧ d.Coprime (n / d) := by
  simp [and_assoc]

theorem self_mem_udiv {n : ℕ} (hn : n ≠ 0) :
    n ∈ Finset.filter (fun d => Nat.Coprime d (n / d)) n.divisors := by
  rw [mem_udiv, Nat.div_self (Nat.pos_of_ne_zero hn)]
  exact ⟨dvd_rfl, hn, Nat.coprime_one_right n⟩

theorem proper_eq_erase (n : ℕ) :
    Erdos1052.properUnitaryDivisors n = (Finset.filter (fun d => Nat.Coprime d (n / d)) n.divisors).erase n := by
  ext d
  simp only [Erdos1052.properUnitaryDivisors, Finset.mem_filter, Finset.mem_Ico, Finset.mem_erase,
    Nat.mem_divisors]
  constructor
  · rintro ⟨⟨h1, h2⟩, hd, hc⟩
    exact ⟨h2.ne, ⟨hd, by omega⟩, hc⟩
  · rintro ⟨hne, ⟨hd, hn⟩, hc⟩
    have hd0 : d ≠ 0 := by rintro rfl; exact hn (zero_dvd_iff.mp hd)
    exact ⟨⟨Nat.pos_of_ne_zero hd0,
      lt_of_le_of_ne (Nat.le_of_dvd (Nat.pos_of_ne_zero hn) hd) hne⟩, hd, hc⟩

theorem sum_udiv_eq_sum_proper_add {n : ℕ} (hn : n ≠ 0) :
    ∑ d ∈ Finset.filter (fun d => Nat.Coprime d (n / d)) n.divisors, d =
      (∑ i ∈ Erdos1052.properUnitaryDivisors n, i) + n := by
  rw [proper_eq_erase, Finset.sum_erase_add _ _ (self_mem_udiv hn)]

theorem sum_udiv_of_isUnitaryPerfect {n : ℕ} (h : Erdos1052.IsUnitaryPerfect n) :
    0 < n ∧ ∑ d ∈ Finset.filter (fun d => Nat.Coprime d (n / d)) n.divisors, d = 2 * n := by
  obtain ⟨hs, hpos⟩ := h
  refine ⟨hpos, ?_⟩
  rw [sum_udiv_eq_sum_proper_add hpos.ne', hs]
  ring

theorem factorization_of_mem_udiv {n d : ℕ}
    (h : d ∈ Finset.filter (fun d => Nat.Coprime d (n / d)) n.divisors) (p : ℕ) :
    d.factorization p = if p ∈ d.primeFactors then n.factorization p else 0 := by
  obtain ⟨hd, hn, hc⟩ := mem_udiv.mp h
  have hd0 : d ≠ 0 := by rintro rfl; exact hn (zero_dvd_iff.mp hd)
  have hq : n / d ≠ 0 :=
    (Nat.div_pos (Nat.le_of_dvd (Nat.pos_of_ne_zero hn) hd) (Nat.pos_of_ne_zero hd0)).ne'
  have hmul : n = d * (n / d) := (Nat.mul_div_cancel' hd).symm
  split_ifs with hp
  · have hpp := Nat.prime_of_mem_primeFactors hp
    have hpd := Nat.dvd_of_mem_primeFactors hp
    have hnd : ¬ p ∣ n / d := by
      intro h'
      have := Nat.dvd_gcd hpd h'
      rw [hc.gcd_eq_one] at this
      exact hpp.not_dvd_one this
    conv_rhs => rw [hmul]
    rw [Nat.factorization_mul hd0 hq, Finsupp.add_apply,
      Nat.factorization_eq_zero_of_not_dvd hnd, add_zero]
  · by_contra h'
    exact hp (Nat.support_factorization d ▸ Finsupp.mem_support_iff.mpr h')

theorem ppart_ne_zero {n : ℕ} {S : Finset ℕ} (hS : S ⊆ n.primeFactors) :
    ∏ p ∈ S, p ^ n.factorization p ≠ 0 :=
  Finset.prod_ne_zero_iff.mpr fun _p hp =>
    pow_ne_zero _ (Nat.prime_of_mem_primeFactors (hS hp)).ne_zero

theorem factorization_ppart {n : ℕ} {S : Finset ℕ} (hS : S ⊆ n.primeFactors) (q : ℕ) :
    (∏ p ∈ S, p ^ n.factorization p).factorization q = if q ∈ S then n.factorization q else 0 := by
  rw [Nat.factorization_prod (fun p hp =>
    pow_ne_zero _ (Nat.prime_of_mem_primeFactors (hS hp)).ne_zero), Finsupp.finsetSum_apply]
  rw [Finset.sum_congr rfl (fun p hp => by
    rw [(Nat.prime_of_mem_primeFactors (hS hp)).factorization_pow, Finsupp.single_apply])]
  exact Finset.sum_ite_eq' S q _

theorem primeFactors_ppart {n : ℕ} {S : Finset ℕ} (hS : S ⊆ n.primeFactors) :
    (∏ p ∈ S, p ^ n.factorization p).primeFactors = S := by
  ext q
  rw [← Nat.support_factorization, Finsupp.mem_support_iff, factorization_ppart hS]
  split_ifs with h
  · simp only [h, iff_true]
    exact Finsupp.mem_support_iff.mp (by rw [Nat.support_factorization]; exact hS h)
  · simp [h]

theorem ppart_mem_udiv {n : ℕ} (hn : n ≠ 0) {S : Finset ℕ} (hS : S ⊆ n.primeFactors) :
    (∏ p ∈ S, p ^ n.factorization p) ∈ Finset.filter (fun d => Nat.Coprime d (n / d)) n.divisors := by
  have h0 := ppart_ne_zero hS
  have hdvd : (∏ p ∈ S, p ^ n.factorization p) ∣ n := by
    rw [← Nat.factorization_le_iff_dvd h0 hn]
    intro q
    rw [factorization_ppart hS]
    split_ifs <;> simp
  refine mem_udiv.mpr ⟨hdvd, hn, Nat.coprime_of_dvd fun p hp h1 h2 => ?_⟩
  have hq : n / (∏ p ∈ S, p ^ n.factorization p) ≠ 0 :=
    (Nat.div_pos (Nat.le_of_dvd (Nat.pos_of_ne_zero hn) hdvd) (Nat.pos_of_ne_zero h0)).ne'
  have e1 := (hp.dvd_iff_one_le_factorization h0).mp h1
  have e2 := (hp.dvd_iff_one_le_factorization hq).mp h2
  rw [factorization_ppart hS] at e1
  rw [Nat.factorization_div hdvd, Finsupp.tsub_apply, factorization_ppart hS] at e2
  split_ifs at e1 e2 <;> omega

theorem eq_ppart_of_mem_udiv {n d : ℕ}
    (h : d ∈ Finset.filter (fun d => Nat.Coprime d (n / d)) n.divisors) :
    d = ∏ p ∈ d.primeFactors, p ^ n.factorization p := by
  obtain ⟨hd, hn, -⟩ := mem_udiv.mp h
  have hd0 : d ≠ 0 := by rintro rfl; exact hn (zero_dvd_iff.mp hd)
  have hsub := Nat.primeFactors_mono hd hn
  exact Nat.eq_of_factorization_eq hd0 (ppart_ne_zero hsub) fun q => by
    rw [factorization_of_mem_udiv h, factorization_ppart hsub]

theorem sum_udiv_eq_prod {n : ℕ} (hn : n ≠ 0) :
    ∑ d ∈ Finset.filter (fun d => Nat.Coprime d (n / d)) n.divisors, d =
      ∏ p ∈ n.primeFactors, (1 + p ^ n.factorization p) := by
  rw [Finset.prod_one_add]
  exact Finset.sum_nbij' (fun d => d.primeFactors) (fun S => ∏ p ∈ S, p ^ n.factorization p)
    (fun d hd => Finset.mem_powerset.mpr (Nat.primeFactors_mono (mem_udiv.mp hd).1 hn))
    (fun S hS => ppart_mem_udiv hn (Finset.mem_powerset.mp hS))
    (fun d hd => (eq_ppart_of_mem_udiv hd).symm)
    (fun S hS => primeFactors_ppart (Finset.mem_powerset.mp hS))
    (fun d hd => eq_ppart_of_mem_udiv hd)

theorem prod_primeFactors_pow_self {n : ℕ} (hn : n ≠ 0) :
    ∏ p ∈ n.primeFactors, p ^ n.factorization p = n :=
  (eq_ppart_of_mem_udiv (self_mem_udiv hn)).symm

theorem prod_eq_two_mul {n : ℕ} (h : Erdos1052.IsUnitaryPerfect n) :
    ∏ p ∈ n.primeFactors, (1 + p ^ n.factorization p) = 2 * n := by
  obtain ⟨hpos, hs⟩ := sum_udiv_of_isUnitaryPerfect h
  rw [← sum_udiv_eq_prod hpos.ne']
  exact hs

theorem S_mem {m K K' : ℕ} {N P : Finset ℕ} (hP : ∀ p ∈ P, p.Prime ∧ p ≠ 2)
    (hK : ∀ c : ℕ, c.Prime → c ∣ K → c ∈ N)
    (E : (2 ^ m + 1) * K' * ∏ p ∈ P, (p + 1) = 2 ^ (m + 1) * K * ∏ p ∈ P, p)
    {c : ℕ} (hc : c.Prime) (hc2 : c ≠ 2) (hcz : c ∉ N)
    (hd : c ∣ (2 ^ m + 1) * K' * ∏ p ∈ P, (p + 1)) : c ∈ P := by
  rw [E] at hd
  rcases (Nat.Prime.dvd_mul hc).mp hd with h | h
  · rcases (Nat.Prime.dvd_mul hc).mp h with h | h
    · exact absurd ((Nat.prime_dvd_prime_iff_eq hc Nat.prime_two).mp (hc.dvd_of_dvd_pow h)) hc2
    · exact absurd (hK c hc h) hcz
  · obtain ⟨p, hp, hcp⟩ := (Prime.dvd_finsetProd_iff hc.prime _).mp h
    rwa [(Nat.prime_dvd_prime_iff_eq hc (hP p hp).1).mp hcp]

theorem S_sq {m K K' : ℕ} {N P : Finset ℕ} (hP : ∀ p ∈ P, p.Prime ∧ p ≠ 2)
    (hK : ∀ c : ℕ, c.Prime → c ∣ K → c ∈ N)
    (E : (2 ^ m + 1) * K' * ∏ p ∈ P, (p + 1) = 2 ^ (m + 1) * K * ∏ p ∈ P, p)
    {c : ℕ} (hc : c.Prime) (hc2 : c ≠ 2) (hcz : c ∉ N) :
    ¬ c * c ∣ (2 ^ m + 1) * K' * ∏ p ∈ P, (p + 1) := by
  intro hd
  have hcP : c ∈ P := S_mem hP hK E hc hc2 hcz ((dvd_mul_right c c).trans hd)
  rw [E, ← Finset.mul_prod_erase P (fun p => p) hcP, mul_left_comm] at hd
  have h1 : c ∣ 2 ^ (m + 1) * K * ∏ p ∈ P.erase c, p := Nat.dvd_of_mul_dvd_mul_left hc.pos hd
  rcases (Nat.Prime.dvd_mul hc).mp h1 with h | h
  · rcases (Nat.Prime.dvd_mul hc).mp h with h | h
    · exact absurd ((Nat.prime_dvd_prime_iff_eq hc Nat.prime_two).mp (hc.dvd_of_dvd_pow h)) hc2
    · exact absurd (hK c hc h) hcz
  · obtain ⟨p, hp, hcp⟩ := (Prime.dvd_finsetProd_iff hc.prime _).mp h
    have := (Nat.prime_dvd_prime_iff_eq hc (hP p (Finset.mem_of_mem_erase hp)).1).mp hcp
    exact (Finset.ne_of_mem_erase hp) this.symm

theorem kernel_balance {n : ℕ} {N : Finset ℕ} (h : Erdos1052.IsUnitaryPerfect n) (h2 : 2 ∣ n)
    (hs : ∀ r ∈ n.primeFactors, r ≠ 2 → r ∉ N → n.factorization r = 1) :
    (2 ^ n.factorization 2 + 1) *
        (∏ z ∈ (n.primeFactors.erase 2).filter (fun r => r ∈ N), (1 + z ^ n.factorization z)) *
        ∏ p ∈ (n.primeFactors.erase 2).filter (fun r => ¬ r ∈ N), (p + 1) =
      2 ^ (n.factorization 2 + 1) *
        (∏ z ∈ (n.primeFactors.erase 2).filter (fun r => r ∈ N), z ^ n.factorization z) *
        ∏ p ∈ (n.primeFactors.erase 2).filter (fun r => ¬ r ∈ N), p := by
  have hn0 : n ≠ 0 := h.2.ne'
  have hprod := prod_eq_two_mul h
  have hself := prod_primeFactors_pow_self hn0
  have h2mem : 2 ∈ n.primeFactors := Nat.mem_primeFactors.mpr ⟨Nat.prime_two, h2, hn0⟩
  rw [← Finset.mul_prod_erase _ _ h2mem,
    ← Finset.prod_filter_mul_prod_filter_not (n.primeFactors.erase 2) (fun r => r ∈ N)] at hprod hself
  have hPs : ∀ p ∈ (n.primeFactors.erase 2).filter (fun r => ¬ r ∈ N), n.factorization p = 1 :=
    fun p hp => by
      obtain ⟨h1, hpN⟩ := Finset.mem_filter.mp hp
      exact hs p (Finset.mem_of_mem_erase h1) (Finset.ne_of_mem_erase h1) hpN
  have e1 : ∏ p ∈ (n.primeFactors.erase 2).filter (fun r => ¬ r ∈ N), (1 + p ^ n.factorization p) =
      ∏ p ∈ (n.primeFactors.erase 2).filter (fun r => ¬ r ∈ N), (p + 1) :=
    Finset.prod_congr rfl fun p hp => by rw [hPs p hp, pow_one, add_comm]
  have e2 : ∏ p ∈ (n.primeFactors.erase 2).filter (fun r => ¬ r ∈ N), p ^ n.factorization p =
      ∏ p ∈ (n.primeFactors.erase 2).filter (fun r => ¬ r ∈ N), p :=
    Finset.prod_congr rfl fun p hp => by rw [hPs p hp, pow_one]
  rw [e1] at hprod
  rw [e2] at hself
  rw [pow_succ]
  linarith

theorem two_dvd_of_isUnitaryPerfect {n : ℕ} (h : Erdos1052.IsUnitaryPerfect n) : 2 ∣ n := by
  have hn0 : n ≠ 0 := h.2.ne'
  have hprod := prod_eq_two_mul h
  by_contra h2
  have hev : ∀ p ∈ n.primeFactors, 2 ∣ 1 + p ^ n.factorization p := by
    intro p hp
    have hpp := Nat.prime_of_mem_primeFactors hp
    have hp2 : p ≠ 2 := fun e => h2 (e ▸ Nat.dvd_of_mem_primeFactors hp)
    have hpo : Odd p := hpp.odd_of_ne_two hp2
    have := (hpo.pow (n := n.factorization p)).add_one
    rw [add_comm]
    exact even_iff_two_dvd.mp this
  have h2k : 2 ^ n.primeFactors.card ∣ 2 * n := by
    rw [← hprod, ← Finset.prod_const]
    exact Finset.prod_dvd_prod_of_dvd _ _ hev
  have hcard : n.primeFactors.card ≤ 1 := by
    by_contra hc
    have h4 : 2 ^ 2 ∣ 2 * n := (pow_dvd_pow 2 (by omega)).trans h2k
    norm_num at h4
    omega
  rcases Nat.lt_or_ge n.primeFactors.card 1 with hc | hc
  · have h0 : n.primeFactors = ∅ := Finset.card_eq_zero.mp (by omega)
    have hself := prod_primeFactors_pow_self hn0
    rw [h0, Finset.prod_empty] at hprod hself
    omega
  · obtain ⟨p, hp⟩ := Finset.card_eq_one.mp (by omega : n.primeFactors.card = 1)
    have hself := prod_primeFactors_pow_self hn0
    rw [hp, Finset.prod_singleton] at hprod hself
    have h1 : n = 1 := by omega
    rw [h1] at hp
    simp at hp

theorem filter_mem_singleton {n z : ℕ} (hz : z ∈ n.primeFactors) (hz2 : z ≠ 2) :
    (n.primeFactors.erase 2).filter (fun r => r ∈ ({z} : Finset ℕ)) = {z} := by
  ext x
  simp only [Finset.mem_filter, Finset.mem_erase, Finset.mem_singleton]
  constructor
  · rintro ⟨-, rfl⟩
    rfl
  · rintro rfl
    exact ⟨⟨hz2, hz⟩, rfl⟩

theorem prime_dvd_prime_pow {z e : ℕ} (hz : z.Prime) :
    ∀ c : ℕ, c.Prime → c ∣ z ^ e → c ∈ ({z} : Finset ℕ) :=
  fun _ hc hd => Finset.mem_singleton.mpr ((Nat.prime_dvd_prime_iff_eq hc hz).mp
    (hc.dvd_of_dvd_pow hd))

theorem kernel_balance_one {n z : ℕ} (h : Erdos1052.IsUnitaryPerfect n) (hz : z ∈ n.primeFactors)
    (hz2 : z ≠ 2) (hs : ∀ r ∈ n.primeFactors, r ≠ 2 → r ≠ z → n.factorization r = 1) :
    (∀ p ∈ (n.primeFactors.erase 2).filter (fun r => ¬ r ∈ ({z} : Finset ℕ)), p.Prime ∧ p ≠ 2) ∧
    (2 ^ n.factorization 2 + 1) * (1 + z ^ n.factorization z) *
        ∏ p ∈ (n.primeFactors.erase 2).filter (fun r => ¬ r ∈ ({z} : Finset ℕ)), (p + 1) =
      2 ^ (n.factorization 2 + 1) * z ^ n.factorization z *
        ∏ p ∈ (n.primeFactors.erase 2).filter (fun r => ¬ r ∈ ({z} : Finset ℕ)), p := by
  have h2 := two_dvd_of_isUnitaryPerfect h
  have hs' : ∀ r ∈ n.primeFactors, r ≠ 2 → r ∉ ({z} : Finset ℕ) → n.factorization r = 1 :=
    fun r hr hr2 hrN => hs r hr hr2 (fun e => hrN (Finset.mem_singleton.mpr e))
  have E := kernel_balance (N := {z}) h h2 hs'
  rw [filter_mem_singleton hz hz2, Finset.prod_singleton, Finset.prod_singleton] at E
  refine ⟨fun p hp => ?_, E⟩
  have h1 := (Finset.mem_filter.mp hp).1
  exact ⟨Nat.prime_of_mem_primeFactors (Finset.mem_of_mem_erase h1), Finset.ne_of_mem_erase h1⟩

end OMA.R_Erdos1052_erdos_1052_R1_H2_R1_H1_R1

namespace OMA.R_Erdos1052_erdos_1052_R1_H2_R1_H1_R1

theorem one_add_pow_dvd_of_odd_mul {z e0 e : ℕ} (h : e % (2 * e0) = e0) :
    1 + z ^ e0 ∣ 1 + z ^ e := by
  obtain ⟨t, rfl⟩ : ∃ t, e = e0 * (2 * t + 1) := ⟨e / (2 * e0), by
    have := Nat.div_add_mod e (2 * e0)
    rw [h] at this
    linarith [this]⟩
  have hd := Odd.nat_add_dvd_pow_add_pow (z ^ e0) 1 (n := 2 * t + 1) ⟨t, rfl⟩
  rw [one_pow, ← pow_mul] at hd
  simpa [add_comm] using hd

end OMA.R_Erdos1052_erdos_1052_R1_H2_R1_H1_R1


open OMA.R_Erdos1052_erdos_1052_R1_H2_R1_H1_R1

namespace ThreeFree17

theorem prime_supply {n p q : ℕ} (hn : Erdos1052.IsUnitaryPerfect n)
    (hp : p ∈ n.primeFactors) (hq : q.Prime) (hq2 : q ≠ 2)
    (hd : q ∣ 1 + p ^ n.factorization p) : q ∣ n := by
  have hprod : q ∣ ∏ r ∈ n.primeFactors, (1 + r ^ n.factorization r) :=
    hd.trans (Finset.dvd_prod_of_mem _ hp)
  rw [prod_eq_two_mul hn] at hprod
  rcases hq.dvd_mul.mp hprod with hqTwo | hqn
  · exact False.elim (hq2 ((Nat.prime_dvd_prime_iff_eq hq Nat.prime_two).mp hqTwo))
  · exact hqn

theorem factorization_even_mod_three {n p : ℕ}
    (hn : Erdos1052.IsUnitaryPerfect n) (h3 : ¬ 3 ∣ n)
    (hp : p ∈ n.primeFactors) (hp3 : p % 3 = 2) :
    n.factorization p % 2 = 0 := by
  by_contra hOdd
  have he : n.factorization p = 2 * (n.factorization p / 2) + 1 := by
    have h := Nat.mod_add_div (n.factorization p) 2
    omega
  have hd : 3 ∣ 1 + p ^ n.factorization p := by
    rw [Nat.dvd_iff_mod_eq_zero, Nat.add_mod, Nat.pow_mod, hp3, he,
      pow_add, pow_mul]
    norm_num [Nat.add_mod, Nat.mul_mod, Nat.pow_mod]
  exact h3 (prime_supply hn hp (by norm_num) (by decide) hd)

theorem mod_three_prime_repeated {n p : ℕ}
    (hn : Erdos1052.IsUnitaryPerfect n) (h3 : ¬ 3 ∣ n)
    (hp : p.Prime) (hpn : p ∣ n) (hp3 : p % 3 = 2) : p ^ 2 ∣ n := by
  have hpMem := Nat.mem_primeFactors.mpr ⟨hp, hpn, hn.2.ne'⟩
  have hEven := factorization_even_mod_three hn h3 hpMem hp3
  have hPos := hp.factorization_pos_of_dvd hn.2.ne' hpn
  exact (hp.pow_dvd_iff_le_factorization hn.2.ne').mpr (by omega)

theorem simple_outside {n p : ℕ} {S : Finset ℕ}
    (hn : Erdos1052.IsUnitaryPerfect n)
    (hS : ∀ q, q ∈ S ↔ q.Prime ∧ q ≠ 2 ∧ q ^ 2 ∣ n)
    (hp : p.Prime) (hp2 : p ≠ 2) (hpn : p ∣ n) (hpS : p ∉ S) :
    n.factorization p = 1 := by
  have hPos := hp.factorization_pos_of_dvd hn.2.ne' hpn
  have hNot : ¬ 2 ≤ n.factorization p := by
    intro hh
    exact hpS ((hS p).mpr ⟨hp, hp2, (hp.pow_dvd_iff_le_factorization hn.2.ne').mpr hh⟩)
  omega

theorem seventeen_forces_five_twenty_nine {n : ℕ}
    (hn : Erdos1052.IsUnitaryPerfect n) (h3 : ¬ 3 ∣ n)
    (h17 : 17 ∣ n) (he : n.factorization 17 % 4 = 2) :
    5 ^ 2 ∣ n ∧ 29 ^ 2 ∣ n := by
  have hp17 : 17 ∈ n.primeFactors := Nat.mem_primeFactors.mpr
    ⟨by norm_num, h17, hn.2.ne'⟩
  have heq : n.factorization 17 = 4 * (n.factorization 17 / 4) + 2 := by
    have h := Nat.mod_add_div (n.factorization 17) 4
    omega
  have h5 : 5 ∣ 1 + 17 ^ n.factorization 17 := by
    rw [heq, pow_add, pow_mul]
    norm_num [Nat.dvd_iff_mod_eq_zero, Nat.add_mod, Nat.mul_mod, Nat.pow_mod]
  have h29 : 29 ∣ 1 + 17 ^ n.factorization 17 := by
    rw [heq, pow_add, pow_mul]
    norm_num [Nat.dvd_iff_mod_eq_zero, Nat.add_mod, Nat.mul_mod, Nat.pow_mod]
  exact ⟨mod_three_prime_repeated hn h3 (by norm_num)
      (prime_supply hn hp17 (by norm_num) (by decide) h5) (by decide),
    mod_three_prime_repeated hn h3 (by norm_num)
      (prime_supply hn hp17 (by norm_num) (by decide) h29) (by decide)⟩

end ThreeFree17



open OMA.R_Erdos1052_erdos_1052_R1_H2_R1_H1_R1

namespace ThreeFree17

/-- The finite supplier chain 29 → 421 → 211 → 53 prevents the 29-exponent
from being 2 modulo 4 when the repeated support is already filled by 5,17,29.
The callback hypotheses expose exactly which actual unitary-perfect facts are needed. -/
theorem four_dvd_exponent29_of_callbacks {P S : Finset ℕ} {e : ℕ → ℕ}
    (hcard : S.card ≤ 3) (h5 : 5 ∈ S) (h17 : 17 ∈ S) (h29 : 29 ∈ S)
    (h29P : 29 ∈ P) (heven : e 29 % 2 = 0)
    (supply : ∀ p ∈ P, ∀ q : ℕ, q.Prime → q ≠ 2 →
      q ∣ 1 + p ^ e p → q ∈ P)
    (simple : ∀ p ∈ P, p ≠ 2 → p ∉ S → e p = 1)
    (repeated_mem : ∀ p ∈ P, p ≠ 2 → p % 3 = 2 → p ∈ S) : 4 ∣ e 29 := by
  classical
  have hsub : ({5, 17, 29} : Finset ℕ) ⊆ S := by
    intro p hp
    simp only [Finset.mem_insert, Finset.mem_singleton] at hp
    rcases hp with rfl | rfl | rfl
    · exact h5
    · exact h17
    · exact h29
  have hEq : ({5, 17, 29} : Finset ℕ) = S :=
    Finset.eq_of_subset_of_card_le hsub (by simpa using hcard)
  have h421S : 421 ∉ S := by rw [← hEq]; norm_num
  have h211S : 211 ∉ S := by rw [← hEq]; norm_num
  have h53S : 53 ∉ S := by rw [← hEq]; norm_num
  apply Nat.dvd_of_mod_eq_zero
  by_contra hmod
  have he : e 29 % 4 = 2 := by omega
  have hd421 : 421 ∣ 1 + 29 ^ e 29 :=
    (by norm_num : 421 ∣ 1 + 29 ^ 2).trans
      (one_add_pow_dvd_of_odd_mul (z := 29) (e0 := 2) he)
  have h421P := supply 29 h29P 421 (by norm_num) (by norm_num) hd421
  have h421e := simple 421 h421P (by norm_num) h421S
  have h211P := supply 421 h421P 211 (by norm_num) (by norm_num)
    (by rw [h421e]; norm_num)
  have h211e := simple 211 h211P (by norm_num) h211S
  have h53P := supply 211 h211P 53 (by norm_num) (by norm_num)
    (by rw [h211e]; norm_num)
  exact h53S (repeated_mem 53 h53P (by norm_num) (by norm_num))

end ThreeFree17



namespace ThreeFree17

theorem three_le_repeated_card {n : ℕ} {S : Finset ℕ}
    (hn : Erdos1052.IsUnitaryPerfect n) (h3 : ¬ 3 ∣ n)
    (hS : ∀ p, p ∈ S ↔ p.Prime ∧ p ≠ 2 ∧ p ^ 2 ∣ n)
    (h17 : 17 ∈ S) (he17 : n.factorization 17 % 4 = 2) : 3 ≤ S.card := by
  have h17n : 17 ∣ n :=
    (dvd_pow_self 17 (by decide : (2 : ℕ) ≠ 0)).trans ((hS 17).mp h17).2.2
  obtain ⟨h5sq, h29sq⟩ := seventeen_forces_five_twenty_nine hn h3 h17n he17
  have h5S : 5 ∈ S := (hS 5).mpr ⟨by norm_num, by norm_num, h5sq⟩
  have h29S : 29 ∈ S := (hS 29).mpr ⟨by norm_num, by norm_num, h29sq⟩
  have hsub : ({5, 17, 29} : Finset ℕ) ⊆ S := by
    intro p hp
    simp only [Finset.mem_insert, Finset.mem_singleton] at hp
    rcases hp with rfl | rfl | rfl
    · exact h5S
    · exact h17
    · exact h29S
  simpa using Finset.card_le_card hsub

theorem four_dvd_exponent17_of_card_le_two {n : ℕ} {S : Finset ℕ}
    (hn : Erdos1052.IsUnitaryPerfect n) (h3 : ¬ 3 ∣ n)
    (hS : ∀ p, p ∈ S ↔ p.Prime ∧ p ≠ 2 ∧ p ^ 2 ∣ n)
    (hcard : S.card ≤ 2) (h17 : 17 ∈ S) : 4 ∣ n.factorization 17 := by
  have h17n : 17 ∣ n :=
    (dvd_pow_self 17 (by decide : (2 : ℕ) ≠ 0)).trans ((hS 17).mp h17).2.2
  have h17P : 17 ∈ n.primeFactors :=
    Nat.mem_primeFactors.mpr ⟨by norm_num, h17n, hn.2.ne'⟩
  have heven := factorization_even_mod_three hn h3 h17P (by norm_num)
  apply Nat.dvd_of_mod_eq_zero
  by_contra hmod
  have he17 : n.factorization 17 % 4 = 2 := by omega
  have hthree := three_le_repeated_card hn h3 hS h17 he17
  omega

/-- For an actual 3-free unitary-perfect n, the 17-exponent being 2 mod 4
forces the 29-exponent to be divisible by 4 whenever at most three odd primes repeat. -/
theorem four_dvd_exponent29 {n : ℕ} {S : Finset ℕ}
    (hn : Erdos1052.IsUnitaryPerfect n) (h3 : ¬ 3 ∣ n)
    (hS : ∀ p, p ∈ S ↔ p.Prime ∧ p ≠ 2 ∧ p ^ 2 ∣ n)
    (hcard : S.card ≤ 3) (h17 : 17 ∈ S)
    (he17 : n.factorization 17 % 4 = 2) : 4 ∣ n.factorization 29 := by
  have h17n : 17 ∣ n :=
    (dvd_pow_self 17 (by decide : (2 : ℕ) ≠ 0)).trans ((hS 17).mp h17).2.2
  obtain ⟨h5sq, h29sq⟩ := seventeen_forces_five_twenty_nine hn h3 h17n he17
  have h5S : 5 ∈ S := (hS 5).mpr ⟨by norm_num, by norm_num, h5sq⟩
  have h29S : 29 ∈ S := (hS 29).mpr ⟨by norm_num, by norm_num, h29sq⟩
  have h29n : 29 ∣ n :=
    (dvd_pow_self 29 (by decide : (2 : ℕ) ≠ 0)).trans h29sq
  have h29P : 29 ∈ n.primeFactors :=
    Nat.mem_primeFactors.mpr ⟨by norm_num, h29n, hn.2.ne'⟩
  apply four_dvd_exponent29_of_callbacks hcard h5S h17 h29S h29P
    (factorization_even_mod_three hn h3 h29P (by norm_num))
  · intro p hp q hq hq2 hd
    exact Nat.mem_primeFactors.mpr ⟨hq, prime_supply hn hp hq hq2 hd, hn.2.ne'⟩
  · intro p hp hp2 hpS
    exact simple_outside hn hS (Nat.prime_of_mem_primeFactors hp) hp2
      (Nat.dvd_of_mem_primeFactors hp) hpS
  · intro p hp hp2 hp3
    have hpp := Nat.prime_of_mem_primeFactors hp
    exact (hS p).mpr ⟨hpp, hp2,
      mod_three_prime_repeated hn h3 hpp (Nat.dvd_of_mem_primeFactors hp) hp3⟩

theorem four_le_repeated_card {n : ℕ} {S : Finset ℕ}
    (hn : Erdos1052.IsUnitaryPerfect n) (h3 : ¬ 3 ∣ n)
    (hS : ∀ p, p ∈ S ↔ p.Prime ∧ p ≠ 2 ∧ p ^ 2 ∣ n)
    (h17 : 17 ∈ S) (he17 : n.factorization 17 % 4 = 2)
    (he29 : n.factorization 29 % 4 = 2) : 4 ≤ S.card := by
  by_contra hcard
  have hd := four_dvd_exponent29 hn h3 hS (by omega) h17 he17
  have hz := Nat.mod_eq_zero_of_dvd hd
  omega

end ThreeFree17

