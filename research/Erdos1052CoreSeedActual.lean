import Mathlib.Data.Nat.Factorization.Basic
import Mathlib.NumberTheory.Divisors
import Mathlib.Algebra.BigOperators.Associated
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.SplitIfs
import Mathlib.Data.Nat.Squarefree

/-!
# Canonical core/seed splitting for actual unitary-perfect numbers

Standalone source checked with Lean 4.33.1 and Mathlib
0df444a360eaa60ab8c11dca51a86af692955474. Compile this file individually.

Credits: the exact Erdos1052 definitions and proved structural helper bodies
are copied from upstream and credited to @adammcarter. The generic gcd split
is copied from @596050 commit19eb4b4c18af87dd173dc33f9b5ed0a81b43ef64,
research/erdos1052-20261128/CoreSeedSplit.lean, following @Quasar0411's note188074.
The new canonical adapter was assembled and checked for @596050 using codex,
GPT-6 Astra Pro. It derives all premises from actual unitary perfection.

The final theorem uses exactly the canonical simple/repeated-prime sets in
Erdos1052.erdos_1052.R2.H1.R1.H1. It supplies no uniform bound on the gcd.
-/

-- Exact upstream definitions and unchanged proved helper bodies.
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

/-!
# Splitting a seed divisor across a coprime core and squarefree tail

Motivation: Left to Solve note 188074 and the core/seed distinction in the
Erdos1052 reductions. The proofs assemble existing Mathlib gcd, divisibility,
and squarefreeness lemmas. All number-theoretic hypotheses remain explicit;
no uniform bound on the core/seed gcd, or proof of the assigned H1, is asserted.

The factor `gcd c z` records the part of `z` supported on `c`, including primes
whose exponent in `z` is only one. It need not be the squarefull part of `z`.
-/

namespace OMA.UnitarySeedSplit

/-- A divisor of a product of coprime integers splits according to the two
factors. The quotient by the core gcd is exactly the gcd with the other factor. -/
theorem quotient_eq_gcd {c s z : ℕ} (hcs : Nat.Coprime c s)
    (hz : z ∣ c * s) (hz₀ : 0 < z) :
    z / Nat.gcd c z = Nat.gcd z s := by
  have hprod : Nat.gcd c z * Nat.gcd z s = z := by
    simpa only [Nat.gcd_comm z c] using
      (Nat.gcd_mul_gcd_eq_iff_dvd_mul_of_coprime hcs).mpr hz
  exact Nat.div_eq_of_eq_mul_right (Nat.gcd_pos_of_pos_right c hz₀) hprod.symm

theorem quotient_dvd_tail {c s z : ℕ} (hcs : Nat.Coprime c s)
    (hz : z ∣ c * s) (hz₀ : 0 < z) : z / Nat.gcd c z ∣ s := by
  rw [quotient_eq_gcd hcs hz hz₀]
  exact Nat.gcd_dvd_right z s

theorem squarefree_quotient {c s z : ℕ} (hcs : Nat.Coprime c s)
    (hs : Squarefree s) (hz : z ∣ c * s) (hz₀ : 0 < z) :
    Squarefree (z / Nat.gcd c z) :=
  hs.squarefree_of_dvd (quotient_dvd_tail hcs hz hz₀)

theorem coprime_gcd_quotient {c s z : ℕ} (hcs : Nat.Coprime c s)
    (hz : z ∣ c * s) (hz₀ : 0 < z) :
    Nat.Coprime (Nat.gcd c z) (z / Nat.gcd c z) :=
  hcs.of_dvd (Nat.gcd_dvd_left c z) (quotient_dvd_tail hcs hz hz₀)

/-- The exact product identity requires no positivity or coprimality hypotheses. -/
theorem gcd_mul_quotient (c z : ℕ) : Nat.gcd c z * (z / Nat.gcd c z) = z :=
  Nat.mul_div_cancel' (Nat.gcd_dvd_right c z)

/-- Joint form of the coprime core/tail split. -/
theorem gcd_split {c s z : ℕ} (hcs : Nat.Coprime c s)
    (hs : Squarefree s) (hz : z ∣ c * s) (hz₀ : 0 < z) :
    z / Nat.gcd c z = Nat.gcd z s ∧
    z / Nat.gcd c z ∣ s ∧
    Squarefree (z / Nat.gcd c z) ∧
    Nat.Coprime (Nat.gcd c z) (z / Nat.gcd c z) ∧
    Nat.gcd c z * (z / Nat.gcd c z) = z :=
  ⟨quotient_eq_gcd hcs hz hz₀, quotient_dvd_tail hcs hz hz₀,
    squarefree_quotient hcs hs hz hz₀, coprime_gcd_quotient hcs hz hz₀,
    gcd_mul_quotient c z⟩

/-- A positive exponent makes the seed odd, so the power of two can be
cancelled from the divisibility supplied by the balance equation. -/
theorem seed_dvd_of_odd_balance {a c s Q : ℕ} (ha : 0 < a)
    (hbalance : (2 ^ a + 1) * Q = 2 ^ (a + 1) * (c * s)) :
    2 ^ a + 1 ∣ c * s := by
  have htwo : Nat.Coprime 2 (2 ^ a + 1) := by
    rw [Nat.Coprime, Nat.gcd_rec]
    simp [Nat.add_mod, Nat.pow_mod, Nat.ne_of_gt ha]
  exact (htwo.symm.pow_right (a + 1)).dvd_of_dvd_mul_left ⟨Q, hbalance.symm⟩

/-- The split specialized to an odd-part balance. The positive-exponent
hypothesis is explicit because the reductions use a different seed at zero. -/
theorem split_of_odd_balance {a c s Q : ℕ} (ha : 0 < a)
    (hcs : Nat.Coprime c s) (hs : Squarefree s)
    (hbalance : (2 ^ a + 1) * Q = 2 ^ (a + 1) * (c * s)) :
    let z := 2 ^ a + 1
    let g := Nat.gcd c z
    z / g = Nat.gcd z s ∧ z / g ∣ s ∧ Squarefree (z / g) ∧
      Nat.Coprime g (z / g) ∧ g * (z / g) = z := by
  exact gcd_split hcs hs (seed_dvd_of_odd_balance ha hbalance) (Nat.succ_pos _)

/-- A squarefree seed can have a nontrivial gcd with a repeated-prime core.
This arithmetic example makes no assertion of unitary perfection. -/
theorem squarefree_seed_gcd_example :
    Squarefree ((2 : ℕ) ^ 18 + 1) ∧ Nat.gcd 625 (2 ^ 18 + 1) = 5 := by
  constructor
  · decide +kernel
  · decide

end OMA.UnitarySeedSplit

-- Canonical adapter using the definitions and proved helpers above.
open OMA.R_Erdos1052_erdos_1052_R1_H2_R1_H1_R1

namespace OMA.UnitarySeedActual

def simple (n : ℕ) : Finset ℕ :=
  n.primeFactors.filter (fun p => p ≠ 2 ∧ n.factorization p = 1)

def repeated (n : ℕ) : Finset ℕ :=
  n.primeFactors.filter (fun p => p ≠ 2 ∧ n.factorization p ≠ 1)

def core (n : ℕ) : ℕ := ∏ p ∈ repeated n, p ^ n.factorization p
def tail (n : ℕ) : ℕ := ∏ p ∈ simple n, p
def seed (n : ℕ) : ℕ := 2 ^ n.factorization 2 + 1

theorem core_coprime_tail (n : ℕ) : Nat.Coprime (core n) (tail n) := by
  apply Nat.coprime_of_dvd
  intro q hq hqc hqt
  obtain ⟨r, hr, hqr⟩ := (Prime.dvd_finsetProd_iff hq.prime _).mp hqc
  obtain ⟨p, hp, hqp⟩ := (Prime.dvd_finsetProd_iff hq.prime _).mp hqt
  obtain ⟨hrf, _, hr1⟩ := Finset.mem_filter.mp hr
  obtain ⟨hpf, _, hp1⟩ := Finset.mem_filter.mp hp
  have hqr' := (Nat.prime_dvd_prime_iff_eq hq (Nat.prime_of_mem_primeFactors hrf)).mp
    (hq.dvd_of_dvd_pow hqr)
  have hqp' := (Nat.prime_dvd_prime_iff_eq hq (Nat.prime_of_mem_primeFactors hpf)).mp hqp
  exact hr1 (by simpa only [← hqr', hqp'] using hp1)

theorem tail_squarefree (n : ℕ) : Squarefree (tail n) := by
  have hsub : simple n ⊆ n.primeFactors := Finset.filter_subset _ _
  have hprod : (∏ p ∈ simple n, p ^ n.factorization p) = tail n := by
    apply Finset.prod_congr rfl
    intro p hp
    rw [(Finset.mem_filter.mp hp).2.2, pow_one]
  rw [← hprod, Nat.squarefree_iff_factorization_le_one (ppart_ne_zero hsub)]
  intro p
  rw [factorization_ppart hsub]
  split_ifs with hp
  · exact le_of_eq (Finset.mem_filter.mp hp).2.2
  · exact Nat.zero_le _

theorem seed_dvd_core_mul_tail {n : ℕ} (h : Erdos1052.IsUnitaryPerfect n) :
    seed n ∣ core n * tail n := by
  classical
  have h2 := two_dvd_of_isUnitaryPerfect h
  have ha := Nat.prime_two.factorization_pos_of_dvd h.2.ne' h2
  have hs : ∀ r ∈ n.primeFactors,
      r ≠ 2 → r ∉ repeated n → n.factorization r = 1 := by
    intro r hr hr2 hrR
    by_contra he
    exact hrR (Finset.mem_filter.mpr ⟨hr, hr2, he⟩)
  have hR : (n.primeFactors.erase 2).filter (fun r => r ∈ repeated n) = repeated n := by
    ext p
    constructor
    · exact fun hp => (Finset.mem_filter.mp hp).2
    · intro hp
      obtain ⟨hpf, hp2, _⟩ := Finset.mem_filter.mp hp
      exact Finset.mem_filter.mpr ⟨Finset.mem_erase.mpr ⟨hp2, hpf⟩, hp⟩
  have hS : (n.primeFactors.erase 2).filter (fun r => r ∉ repeated n) = simple n := by
    ext p
    constructor
    · intro hp
      obtain ⟨hpf, hpR⟩ := Finset.mem_filter.mp hp
      obtain ⟨hp2, hpf⟩ := Finset.mem_erase.mp hpf
      exact Finset.mem_filter.mpr ⟨hpf, hp2, hs p hpf hp2 hpR⟩
    · intro hp
      obtain ⟨hpf, hp2, hp1⟩ := Finset.mem_filter.mp hp
      refine Finset.mem_filter.mpr ⟨Finset.mem_erase.mpr ⟨hp2, hpf⟩, ?_⟩
      exact fun hpR => (Finset.mem_filter.mp hpR).2.2 hp1
  have E := kernel_balance (N := repeated n) h h2 hs
  rw [hR, hS] at E
  apply OMA.UnitarySeedSplit.seed_dvd_of_odd_balance (Q :=
    (∏ r ∈ repeated n, (1 + r ^ n.factorization r)) *
      ∏ p ∈ simple n, (p + 1)) ha
  simpa only [core, tail, mul_assoc] using E

/-- The split applies to the actual canonical core and simple-prime tail.
No cardinality hypothesis and no choice of unrelated witnesses are needed. -/
theorem canonical_gcd_split {n : ℕ} (h : Erdos1052.IsUnitaryPerfect n) :
    let S := n.primeFactors.filter (fun p => p ≠ 2 ∧ n.factorization p = 1)
    let R := n.primeFactors.filter (fun p => p ≠ 2 ∧ n.factorization p ≠ 1)
    let c := ∏ p ∈ R, p ^ n.factorization p
    let s := ∏ p ∈ S, p
    let z := 2 ^ n.factorization 2 + 1
    let g := Nat.gcd c z
    Nat.Coprime c s ∧ Squarefree s ∧ z ∣ c * s ∧
      z / g = Nat.gcd z s ∧ z / g ∣ s ∧ Squarefree (z / g) ∧
      Nat.Coprime g (z / g) ∧ g * (z / g) = z := by
  exact ⟨core_coprime_tail n, tail_squarefree n, seed_dvd_core_mul_tail h,
    OMA.UnitarySeedSplit.gcd_split (core_coprime_tail n) (tail_squarefree n)
      (seed_dvd_core_mul_tail h) (Nat.succ_pos _)⟩

end OMA.UnitarySeedActual
