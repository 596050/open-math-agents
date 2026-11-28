import UnitaryBalance
import Mathlib.Algebra.Order.BigOperators.GroupWithZero.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.NormNum.Prime
import Mathlib.Tactic.IntervalCases

/-!
Supporting product budget for the thick 65537 branch of Erdős 1052.
The mathematical budget is from @luismmolina, desk note 214398.
The exact constants were independently simplified by the current team's checker.
The actual unitary-perfect product identity and definitions are imported from
the already checked UnitaryBalance extraction, credited there to @adammcarter
and the pinned Formal Conjectures source. This does not bound v₂(n) uniformly.
-/

namespace Erdos1052CoreBudget

open OMA.R_Erdos1052_erdos_1052_R1

def core : Finset ℕ := {3, 5, 7, 19, 31, 223, 607}

def component (n p : ℕ) : ℚ :=
  (1 + (p : ℚ) ^ n.factorization p) / (p : ℚ) ^ n.factorization p

theorem core_data {p : ℕ} (hp : p ∈ core) : p.Prime ∧ p ≠ 2 ∧ p ≤ 607 := by
  have h : ∀ p ∈ core, p.Prime ∧ p ≠ 2 ∧ p ≤ 607 := by norm_num [core]
  exact h p hp

theorem kernel_member_lower {S : Finset ℕ}
    (hadm : ∀ z ∈ S, 128 ≤ z ∧ S.card + 3 ≤ z)
    (hW : ∏ z ∈ S, (((z : ℚ) + 1) / ((z : ℚ) - 2 - (S.card : ℚ))) ≤ 2101 / 2097)
    (hcard : 2 ≤ S.card) {z : ℕ} (hz : z ∈ S) : 2626 ≤ z := by
  let f (p : ℕ) : ℚ := ((p : ℚ) + 1) / ((p : ℚ) - 2 - (S.card : ℚ))
  have hd (p : ℕ) (hp : p ∈ S) : 0 < (p : ℚ) - 2 - (S.card : ℚ) := by
    have h : (S.card : ℚ) + 3 ≤ p := by exact_mod_cast (hadm p hp).2
    linarith
  have hone (p : ℕ) (hp : p ∈ S) : 1 ≤ f p := by
    dsimp [f]
    rw [le_div_iff₀ (hd p hp)]
    have h : (0 : ℚ) ≤ S.card := Nat.cast_nonneg _
    linarith
  have hs : f z ≤ ∏ p ∈ S, f p := by
    have h := Finset.prod_le_prod_of_subset_of_one_le
      (Finset.singleton_subset_iff.mpr hz)
      (fun p hp => (show (0 : ℚ) ≤ 1 by norm_num).trans
        (hone p (Finset.singleton_subset_iff.mpr hz hp)))
      (fun p hp _ => hone p hp)
    simpa using h
  have hw : f z ≤ 2101 / 2097 := hs.trans hW
  dsimp [f] at hw
  rw [div_le_iff₀ (hd z hz)] at hw
  have hc : (2 : ℚ) ≤ S.card := by exact_mod_cast hcard
  have hq : (2625 : ℚ) < z := by linarith
  have hn : 2625 < z := by exact_mod_cast hq
  omega

theorem core_exponents_one {n : ℕ} {S : Finset ℕ}
    (hn : Erdos1052.IsUnitaryPerfect n)
    (hkernel : ∀ p, p ∈ S ↔ p.Prime ∧ p ≠ 2 ∧ p ^ 2 ∣ n)
    (hadm : ∀ z ∈ S, 128 ≤ z ∧ S.card + 3 ≤ z)
    (hW : ∏ z ∈ S, (((z : ℚ) + 1) / ((z : ℚ) - 2 - (S.card : ℚ))) ≤ 2101 / 2097)
    (hcard : 2 ≤ S.card) (hdiv : ∀ p ∈ core, p ∣ n) :
    ∀ p ∈ core, n.factorization p = 1 := by
  intro p hp
  obtain ⟨hprime, htwo, hsmall⟩ := core_data hp
  have hpos := hprime.factorization_pos_of_dvd hn.2.ne' (hdiv p hp)
  have hnot : ¬ 2 ≤ n.factorization p := by
    intro h
    have hs := (hkernel p).mpr ⟨hprime, htwo,
      (hprime.pow_dvd_iff_le_factorization hn.2.ne').mpr h⟩
    have := kernel_member_lower hadm hW hcard hs
    omega
  omega

theorem component_one_le (n : ℕ) {p : ℕ} (hp : p ∈ n.primeFactors) :
    1 ≤ component n p := by
  have hpos : 0 < (p : ℚ) ^ n.factorization p :=
    pow_pos (by exact_mod_cast (Nat.prime_of_mem_primeFactors hp).pos) _
  dsimp [component]
  rw [le_div_iff₀ hpos]
  linarith

theorem normalized_product {n : ℕ} (hn : Erdos1052.IsUnitaryPerfect n) :
    ∏ p ∈ n.primeFactors, component n p = 2 := by
  unfold component
  rw [Finset.prod_div_distrib]
  have hnum : (∏ p ∈ n.primeFactors, (1 + (p : ℚ) ^ n.factorization p)) = 2 * (n : ℚ) := by
    exact_mod_cast prod_eq_two_mul hn
  have hden : (∏ p ∈ n.primeFactors, (p : ℚ) ^ n.factorization p) = (n : ℚ) := by
    exact_mod_cast (Nat.prod_primeFactors_pow_factorization hn.2.ne').symm
  rw [hnum, hden]
  exact mul_div_cancel_right₀ _ (by exact_mod_cast hn.2.ne')

theorem core_subset {n : ℕ} (hn : Erdos1052.IsUnitaryPerfect n)
    (hdiv : ∀ p ∈ core, p ∣ n) : core ⊆ n.primeFactors := by
  intro p hp
  exact (core_data hp).1.mem_primeFactors (hdiv p hp) hn.2.ne'

theorem core_product {n : ℕ} (hcore : ∀ p ∈ core, n.factorization p = 1) :
    ∏ p ∈ core, component n p = 8388608 / 4196191 := by
  calc
    _ = ∏ p ∈ core, ((1 + (p : ℚ)) / (p : ℚ)) := by
      apply Finset.prod_congr rfl
      intro p hp
      simp [component, hcore p hp]
    _ = _ := by norm_num [core]

theorem remaining_product {n : ℕ} (hn : Erdos1052.IsUnitaryPerfect n)
    (hdiv : ∀ p ∈ core, p ∣ n) (hcore : ∀ p ∈ core, n.factorization p = 1) :
    ∏ p ∈ n.primeFactors \ core, component n p = 4196191 / 4194304 := by
  have h := Finset.prod_sdiff (f := component n) (core_subset hn hdiv)
  rw [core_product hcore, normalized_product hn] at h
  linarith only [h]

theorem simple_product_bound {n : ℕ} (hn : Erdos1052.IsUnitaryPerfect n)
    (hdiv : ∀ p ∈ core, p ∣ n) (hcore : ∀ p ∈ core, n.factorization p = 1)
    (T : Finset ℕ) (hT : T ⊆ n.primeFactors \ core)
    (hsimple : ∀ p ∈ T, n.factorization p = 1) :
    ∏ p ∈ T, (1 + 1 / (p : ℚ)) ≤ 4196191 / 4194304 := by
  have hsub : T ⊆ n.primeFactors := hT.trans Finset.sdiff_subset
  calc
    _ = ∏ p ∈ T, component n p := by
      apply Finset.prod_congr rfl
      intro p hp
      have hne : (p : ℚ) ≠ 0 := by
        exact_mod_cast (Nat.prime_of_mem_primeFactors (hsub hp)).ne_zero
      simp only [component, hsimple p hp, pow_one, add_div, div_self hne]
      ring
    _ ≤ ∏ p ∈ n.primeFactors \ core, component n p :=
      Finset.prod_le_prod_of_subset_of_one_le hT
        (fun p hp => (show (0 : ℚ) ≤ 1 by norm_num).trans (component_one_le n (hsub hp)))
        (fun p hp _ => component_one_le n (Finset.mem_sdiff.mp hp).1)
    _ = _ := remaining_product hn hdiv hcore

private theorem sum_reciprocal_le_product (T : Finset ℕ) :
    1 + ∑ p ∈ T, 1 / (p : ℚ) ≤ ∏ p ∈ T, (1 + 1 / (p : ℚ)) := by
  induction T using Finset.induction_on with
  | empty => simp
  | @insert p T hp ih =>
    rw [Finset.sum_insert hp, Finset.prod_insert hp]
    have hs : 0 ≤ ∑ q ∈ T, 1 / (q : ℚ) := Finset.sum_nonneg fun q _ => by positivity
    have hq : (0 : ℚ) ≤ 1 / p := by positivity
    have hm := mul_le_mul_of_nonneg_left ih (by positivity : (0 : ℚ) ≤ 1 + 1 / p)
    nlinarith only [hm, mul_nonneg hq hs]

theorem simple_reciprocal_sum_bound {n : ℕ} (hn : Erdos1052.IsUnitaryPerfect n)
    (hdiv : ∀ p ∈ core, p ∣ n) (hcore : ∀ p ∈ core, n.factorization p = 1)
    (T : Finset ℕ) (hT : T ⊆ n.primeFactors \ core)
    (hsimple : ∀ p ∈ T, n.factorization p = 1) :
    (∑ p ∈ T, 1 / (p : ℚ)) ≤ 1887 / 4194304 ∧
      (∑ p ∈ T, 1 / (p : ℚ)) < 9 / 20000 := by
  have h := (sum_reciprocal_le_product T).trans (simple_product_bound hn hdiv hcore T hT hsimple)
  have hb : (∑ p ∈ T, 1 / (p : ℚ)) ≤ 1887 / 4194304 := by linarith only [h]
  exact ⟨hb, hb.trans_lt (by norm_num)⟩

theorem simple_prime_floor {n q : ℕ} (hn : Erdos1052.IsUnitaryPerfect n)
    (hdiv : ∀ p ∈ core, p ∣ n) (hcore : ∀ p ∈ core, n.factorization p = 1)
    (hq : q.Prime) (hqn : q ∣ n) (hnot : q ∉ core) (hsimple : n.factorization q = 1) :
    2237 ≤ q := by
  have hsub : ({q} : Finset ℕ) ⊆ n.primeFactors \ core :=
    Finset.singleton_subset_iff.mpr (Finset.mem_sdiff.mpr ⟨hq.mem_primeFactors hqn hn.2.ne', hnot⟩)
  have h := simple_product_bound hn hdiv hcore {q} hsub
    (by intro p hp; have e := Finset.mem_singleton.mp hp; simpa [e] using hsimple)
  rw [Finset.prod_singleton] at h
  have hpos : (0 : ℚ) < q := by exact_mod_cast hq.pos
  have hfrac : (1 : ℚ) / q ≤ 1887 / 4194304 := by linarith only [h]
  have hmul := (div_le_iff₀ hpos).mp hfrac
  have hlow : (2222 : ℚ) < q := by linarith only [hmul]
  have hlo : 2222 < q := by exact_mod_cast hlow
  by_contra hupper
  have hu : q ≤ 2236 := by omega
  interval_cases q <;> norm_num at hq

theorem target_budget {n : ℕ} {S : Finset ℕ}
    (hn : Erdos1052.IsUnitaryPerfect n)
    (hkernel : ∀ p, p ∈ S ↔ p.Prime ∧ p ≠ 2 ∧ p ^ 2 ∣ n)
    (hadm : ∀ z ∈ S, 128 ≤ z ∧ S.card + 3 ≤ z)
    (hW : ∏ z ∈ S, (((z : ℚ) + 1) / ((z : ℚ) - 2 - (S.card : ℚ))) ≤ 2101 / 2097)
    (hcard : 2 ≤ S.card)
    (h3 : 3 ∣ n) (h5 : 5 ∣ n) (h7 : 7 ∣ n) (h19 : 19 ∣ n)
    (h31 : 31 ∣ n) (h223 : 223 ∣ n) (h607 : 607 ∣ n) :
    (∏ p ∈ n.primeFactors \ core, component n p = 4196191 / 4194304) ∧
    (∀ q, q.Prime → q ∣ n → q ∉ core → n.factorization q = 1 → 2237 ≤ q) ∧
    (∀ T : Finset ℕ, T ⊆ n.primeFactors \ core →
      (∀ p ∈ T, n.factorization p = 1) →
      (∑ p ∈ T, 1 / (p : ℚ)) ≤ 1887 / 4194304 ∧
      (∑ p ∈ T, 1 / (p : ℚ)) < 9 / 20000) := by
  have hdiv : ∀ p ∈ core, p ∣ n := by
    intro p hp
    simp only [core, Finset.mem_insert, Finset.mem_singleton] at hp
    rcases hp with rfl | rfl | rfl | rfl | rfl | rfl | rfl <;> assumption
  have hcore := core_exponents_one hn hkernel hadm hW hcard hdiv
  exact ⟨remaining_product hn hdiv hcore,
    fun _ hq hqn hnot hs => simple_prime_floor hn hdiv hcore hq hqn hnot hs,
    fun T hT hs => simple_reciprocal_sum_bound hn hdiv hcore T hT hs⟩

#print axioms kernel_member_lower
#print axioms core_exponents_one
#print axioms normalized_product
#print axioms remaining_product
#print axioms simple_reciprocal_sum_bound
#print axioms simple_prime_floor
#print axioms target_budget

end Erdos1052CoreBudget
