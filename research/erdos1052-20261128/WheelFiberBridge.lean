import Mathlib.Data.Rat.Defs
import Mathlib.Data.Finset.Max
import Mathlib.Algebra.Order.BigOperators.GroupWithZero.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-!
# Rational bridge for finite residue-wheel fiber certificates

The finite-product argument adapts @mattdorman's `fiber105` in PR 41762,
head `46095a20f3136e3252467bbbab04e2032c863f8b`.
The factor-four tail lemma is reproduced from `quad_tail` in
`reductions/Erdos1052.erdos_1052.R1.H2.R1.H2.R1.H1.R1.H1.R1.lean`.

This file separates the rational argument from any particular residue table.
All coefficient certificates and every positive-exponent hypothesis are explicit.
-/

open scoped BigOperators

namespace OMA.WheelFiberBridge

def combineNum (H a b : ℕ) : ℕ :=
  a + b + (a * b + H * 1000000 - 1) / (H * 1000000)

def partialNum (H : ℕ) (γ : ℕ → ℕ) : ℕ → ℕ
  | 0 => 0
  | k + 1 => combineNum H (partialNum H γ k) (γ (k + 1))

/-- The minimum of two admissible weights preserves a nonnegative edge factor.
This applies directly when both endpoints lie in the region using the minimum. -/
theorem min_edge {L Ap Bp Ac Bc : ℚ} (hL : 0 ≤ L)
    (hA : L * Ap ≤ Ac) (hB : L * Bp ≤ Bc) :
    L * min Ap Bp ≤ min Ac Bc :=
  le_min ((mul_le_mul_of_nonneg_left (min_le_left Ap Bp) hL).trans hA)
    ((mul_le_mul_of_nonneg_left (min_le_right Ap Bp) hL).trans hB)

/-- A cross-multiplied coefficient certificate controls one rational factor. -/
theorem single_factor_le {H u K t g : ℚ} (hH : 0 < H) (hu : H ≤ u)
    (hK : 0 ≤ K) (ht : 0 ≤ t) (hg : 0 ≤ g) (hden : t < K * H)
    (hcert : 1000000 * H * t ≤ g * (K * H - t)) :
    K * u / (K * u - t) ≤ 1 + g / 1000000 * (1 / u) := by
  have hu0 : 0 < u := lt_of_lt_of_le hH hu
  have hKH : K * H ≤ K * u := mul_le_mul_of_nonneg_left hu hK
  have hdu : 0 < K * u - t := by linarith
  have heq : K * u / (K * u - t) = 1 + t / (K * u - t) := by
    rw [one_add_div (ne_of_gt hdu)]
    congr 1
    ring
  rw [heq]
  suffices hs : t / (K * u - t) ≤ g / 1000000 * (1 / u) from add_le_add le_rfl hs
  rw [show g / 1000000 * (1 / u) = g / (1000000 * u) by ring]
  rw [div_le_div_iff₀ hdu (by positivity)]
  have hid : H * (g * (K * u - t) - t * (1000000 * u)) =
      u * (g * (K * H - t) - 1000000 * H * t) +
        (u - H) * (g * t) := by ring
  have h1 : 0 ≤ u * (g * (K * H - t) - 1000000 * H * t) :=
    mul_nonneg hu0.le (by linarith)
  have h2 : 0 ≤ (u - H) * (g * t) :=
    mul_nonneg (sub_nonneg.mpr hu) (mul_nonneg hg ht)
  nlinarith

/-- A natural-number certificate for an alpha numerator with denominator `2^20`
implies the single-factor inequality used by `fiber_fourteen`. -/
theorem single_integer_factor_le {H u K a g : ℕ} (hH : 2 ≤ H) (hu : H ≤ u)
    (hK : 2 ≤ K) (ha : a ≤ 1048576)
    (hcert : 1000000 * H * (1048576 + a) ≤
      g * (H * 1048576 * K - (1048576 + a))) :
    ((((K * u - 1 : ℕ) : ℚ) + 1) /
      (((K * u - 1 : ℕ) : ℚ) - (a : ℚ) / 1048576)) ≤
        1 + (g : ℚ) / 1000000 * (1 / (u : ℚ)) := by
  have hHK : 4 ≤ H * K := by simpa using Nat.mul_le_mul hH hK
  have hKu : 4 ≤ K * u := by
    simpa using Nat.mul_le_mul hK (hH.trans hu)
  have hcut : 1048576 + a ≤ H * 1048576 * K := by nlinarith
  have hcast : ((H * 1048576 * K - (1048576 + a) : ℕ) : ℚ) =
      (H : ℚ) * 1048576 * K - (1048576 + (a : ℚ)) := by
    rw [Nat.cast_sub hcut]
    push_cast
    ring
  have hcq : ((1000000 * H * (1048576 + a) : ℕ) : ℚ) ≤
      ((g * (H * 1048576 * K - (1048576 + a)) : ℕ) : ℚ) := by
    exact_mod_cast hcert
  push_cast only [Nat.cast_mul, Nat.cast_add, Nat.cast_ofNat] at hcq
  rw [hcast] at hcq
  have hHq : (2 : ℚ) ≤ H := by exact_mod_cast hH
  have huq : (H : ℚ) ≤ u := by exact_mod_cast hu
  have hKq : (2 : ℚ) ≤ K := by exact_mod_cast hK
  have haq : (a : ℚ) ≤ 1048576 := by exact_mod_cast ha
  have hHKq : (4 : ℚ) ≤ (H : ℚ) * K := by exact_mod_cast hHK
  have hs := single_factor_le (by linarith : (0 : ℚ) < H) huq (by linarith : (0 : ℚ) ≤ K)
    (by positivity : (0 : ℚ) ≤ (1048576 + (a : ℚ)) / 1048576)
    (Nat.cast_nonneg g)
    (by nlinarith : (1048576 + (a : ℚ)) / 1048576 < (K : ℚ) * H)
    (by nlinarith : (1000000 : ℚ) * H * ((1048576 + (a : ℚ)) / 1048576) ≤
      (g : ℚ) * ((K : ℚ) * H - (1048576 + (a : ℚ)) / 1048576))
  have hKu_cast : ((K * u - 1 : ℕ) : ℚ) = (K : ℚ) * u - 1 := by
    rw [Nat.cast_sub (by omega : 1 ≤ K * u)]
    push_cast
    ring
  rw [hKu_cast]
  have hden : (K : ℚ) * u - 1 - (a : ℚ) / 1048576 =
      (K : ℚ) * u - (1048576 + (a : ℚ)) / 1048576 := by ring
  rw [hden, sub_add_cancel]
  exact hs

/-- Integer ceiling aggregation is sound at every denominator at least `H`. -/
theorem combineNum_spec {H a b : ℕ} {X Y u : ℚ} (hH : 1 ≤ H)
    (hu : (H : ℚ) ≤ u) (hY0 : 0 ≤ Y)
    (hX : X ≤ 1 + (a : ℚ) / 1000000 * (1 / u))
    (hY : Y ≤ 1 + (b : ℚ) / 1000000 * (1 / u)) :
    X * Y ≤ 1 + (combineNum H a b : ℚ) / 1000000 * (1 / u) := by
  have hHq : (1 : ℚ) ≤ H := by exact_mod_cast hH
  have hu0 : 0 < u := by linarith
  let c := (a * b + H * 1000000 - 1) / (H * 1000000)
  have hd : 0 < H * 1000000 := by omega
  have hmod := Nat.mod_lt (a * b + H * 1000000 - 1) hd
  have hdiv := Nat.mod_add_div (a * b + H * 1000000 - 1) (H * 1000000)
  have hceil : a * b ≤ H * 1000000 * c := by dsimp [c]; omega
  have hceilq : (a : ℚ) * b ≤ (H : ℚ) * 1000000 * c := by
    exact_mod_cast hceil
  have hnum : (a : ℚ) * b ≤ u * 1000000 * c :=
    hceilq.trans (by
      convert mul_le_mul_of_nonneg_right hu
        (by positivity : (0 : ℚ) ≤ 1000000 * (c : ℚ)) using 1 <;> ring)
  have hquad : ((a : ℚ) / 1000000 * (1 / u)) *
      ((b : ℚ) / 1000000 * (1 / u)) ≤ (c : ℚ) / 1000000 * (1 / u) := by
    rw [show ((a : ℚ) / 1000000 * (1 / u)) * ((b : ℚ) / 1000000 * (1 / u)) =
        (a : ℚ) * b / (1000000000000 * u ^ 2) by ring,
      show (c : ℚ) / 1000000 * (1 / u) = (c : ℚ) / (1000000 * u) by ring,
      div_le_div_iff₀ (by positivity) (by positivity)]
    convert mul_le_mul_of_nonneg_right hnum (by positivity : 0 ≤ 1000000 * u) using 1
    ring
  have hprod : X * Y ≤ (1 + (a : ℚ) / 1000000 * (1 / u)) *
      (1 + (b : ℚ) / 1000000 * (1 / u)) :=
    mul_le_mul hX hY hY0 (by positivity)
  have hc : (combineNum H a b : ℚ) = (a : ℚ) + b + c := by
    simp [combineNum, c]
  rw [hc]
  nlinarith

theorem range_product_le {H : ℕ} {u : ℚ} (hH : 1 ≤ H) (hu : (H : ℚ) ≤ u)
    (F : ℕ → ℚ) (γ : ℕ → ℕ) : ∀ n,
    (∀ k < n, 0 ≤ F k ∧ F k ≤ 1 + (γ (k + 1) : ℚ) / 1000000 * (1 / u)) →
    ∏ k ∈ Finset.range n, F k ≤ 1 + (partialNum H γ n : ℚ) / 1000000 * (1 / u) := by
  intro n
  induction n with
  | zero => simp [partialNum]
  | succ n ih =>
    intro hF
    rw [Finset.prod_range_succ, partialNum]
    exact combineNum_spec hH hu (hF n (by omega)).1
      (ih (fun k hk => hF k (by omega))) (hF n (by omega)).2

theorem quad_tail : ∀ (n : ℕ) (Q : Finset ℕ) (X : ℕ), Q.card = n → 4 ≤ X →
    (∀ q ∈ Q, X ≤ q + 1) →
    (∀ q ∈ Q, ∀ q' ∈ Q, q < q' → 4 * (q + 1) ≤ q' + 1) →
    ∏ q ∈ Q, (((q : ℚ) + 1) / ((q : ℚ) - 1)) ≤ 3 * (X : ℚ) / (3 * (X : ℚ) - 8) := by
  intro n
  induction n with
  | zero =>
    intro Q X hQ hX _ _
    have hX' : (4 : ℚ) ≤ X := by exact_mod_cast hX
    rw [Finset.card_eq_zero.mp hQ, Finset.prod_empty, le_div_iff₀ (by linarith)]
    linarith
  | succ n ih =>
    intro Q X hcard hX hge hq4
    have hne : Q.Nonempty := Finset.card_pos.mp (by omega)
    obtain ⟨q, hqQ, hqmin⟩ : ∃ q ∈ Q, ∀ p ∈ Q, q ≤ p :=
      ⟨Q.min' hne, Finset.min'_mem Q hne, fun p hp => Finset.min'_le Q p hp⟩
    have hXq : X ≤ q + 1 := hge q hqQ
    have ih' := ih (Q.erase q) (4 * (q + 1)) (by rw [Finset.card_erase_of_mem hqQ, hcard]; rfl)
      (by omega)
      (fun x hx => hq4 q hqQ x (Finset.mem_of_mem_erase hx)
        (lt_of_le_of_ne (hqmin x (Finset.mem_of_mem_erase hx)) (Finset.ne_of_mem_erase hx).symm))
      (fun x hx y hy => hq4 x (Finset.mem_of_mem_erase hx) y (Finset.mem_of_mem_erase hy))
    have hX' : (4 : ℚ) ≤ X := by exact_mod_cast hX
    have hXq' : (X : ℚ) ≤ (q : ℚ) + 1 := by exact_mod_cast hXq
    have hB0 : (0 : ℚ) ≤ ((q : ℚ) + 1) / ((q : ℚ) - 1) :=
      div_nonneg (by linarith) (by linarith)
    rw [← Finset.mul_prod_erase Q _ hqQ]
    calc ((q : ℚ) + 1) / ((q : ℚ) - 1) * ∏ x ∈ Q.erase q, (((x : ℚ) + 1) / ((x : ℚ) - 1))
        ≤ ((q : ℚ) + 1) / ((q : ℚ) - 1) *
            (3 * ((4 * (q + 1) : ℕ) : ℚ) / (3 * ((4 * (q + 1) : ℕ) : ℚ) - 8)) :=
          mul_le_mul_of_nonneg_left ih' hB0
      _ ≤ 3 * ((q : ℚ) + 1) / (3 * ((q : ℚ) + 1) - 8) := by
          push_cast
          rw [div_mul_div_comm, div_le_div_iff₀ (by nlinarith) (by linarith)]
          nlinarith
      _ ≤ 3 * (X : ℚ) / (3 * (X : ℚ) - 8) := by
          rw [div_le_div_iff₀ (by linarith) (by linarith)]
          nlinarith

/-- Fourteen finite factors and one certified factor-four tail control a fiber.
No primality or coprimality is used beyond the explicit assumptions below. -/
theorem fiber_fourteen {H u tail C : ℕ} (hH : 2 ≤ H) (hu : H ≤ u)
    (F β : ℕ → ℚ) (γ : ℕ → ℕ) (Q : Finset ℕ)
    (hFone : ∀ k < 14, 1 ≤ F (2 ^ (k + 1) * u - 1))
    (hsingle : ∀ k < 14, F (2 ^ (k + 1) * u - 1) ≤
      1 + (γ (k + 1) : ℚ) / 1000000 * (1 / (u : ℚ)))
    (htail : 1000000 * 8 * H ≤ tail * (3 * 32768 * H - 8))
    (htotal : combineNum H (partialNum H γ 14) tail ≤ C)
    (hQ : ∀ q ∈ Q, 0 ≤ β q ∧ β q ≤ ((q : ℚ) + 1) / ((q : ℚ) - 1) ∧
      β q ≤ F q ∧ (q + 1) % 3 = 2 ∧ ∃ k, 1 ≤ k ∧ q + 1 = 2 ^ k * u) :
    ∏ q ∈ Q, β q ≤ 1 + (C : ℚ) / 1000000 * (1 / (u : ℚ)) := by
  classical
  have hu2 : 2 ≤ u := hH.trans hu
  have hu0 : 0 < u := by omega
  have huq : (H : ℚ) ≤ (u : ℚ) := by exact_mod_cast hu
  have hHq : (2 : ℚ) ≤ H := by exact_mod_cast hH
  have hsplit := Finset.prod_filter_mul_prod_filter_not Q (fun q => q + 1 < 32768 * u) β
  let Qs := Q.filter (fun q => q + 1 < 32768 * u)
  let Qt := Q.filter (fun q => ¬ q + 1 < 32768 * u)
  let f : ℕ → ℕ := fun k => 2 ^ (k + 1) * u - 1
  let R := (Finset.range 14).image f
  have hsmall_sub : Qs ⊆ R := by
    intro q hq
    obtain ⟨hqQ, hlt⟩ := Finset.mem_filter.mp hq
    obtain ⟨_, _, _, _, k, hk1, he⟩ := hQ q hqQ
    have hk15 : k < 15 := by
      by_contra hcon
      have hpow : 2 ^ 15 ≤ 2 ^ k := Nat.pow_le_pow_right (by norm_num) (by omega)
      have : 32768 * u ≤ 2 ^ k * u := Nat.mul_le_mul_right u hpow
      omega
    cases k with
    | zero => omega
    | succ k =>
      apply Finset.mem_image.mpr
      refine ⟨k, Finset.mem_range.mpr (by omega), ?_⟩
      dsimp [f]
      omega
  have hinj : Function.Injective f := by
    intro i j hij
    have hi : 1 ≤ 2 ^ (i + 1) * u :=
      Nat.mul_le_mul Nat.one_le_two_pow (show 1 ≤ u by omega)
    have hj : 1 ≤ 2 ^ (j + 1) * u :=
      Nat.mul_le_mul Nat.one_le_two_pow (show 1 ≤ u by omega)
    have hm : 2 ^ (i + 1) * u = 2 ^ (j + 1) * u := by dsimp [f] at hij; omega
    have hp := Nat.eq_of_mul_eq_mul_right hu0 hm
    have := Nat.pow_right_injective (by decide : 2 ≤ 2) hp
    omega
  have hRone : ∀ q ∈ R, 1 ≤ F q := by
    intro q hq
    obtain ⟨k, hk, rfl⟩ := Finset.mem_image.mp hq
    exact hFone k (Finset.mem_range.mp hk)
  have hsmall_le : ∏ q ∈ Qs, β q ≤
      ∏ k ∈ Finset.range 14, F (2 ^ (k + 1) * u - 1) := by
    calc ∏ q ∈ Qs, β q ≤ ∏ q ∈ Qs, F q :=
          Finset.prod_le_prod (fun q hq => (hQ q (Finset.mem_filter.mp hq).1).1)
            (fun q hq => (hQ q (Finset.mem_filter.mp hq).1).2.2.1)
      _ ≤ ∏ q ∈ R, F q := Finset.prod_le_prod_of_subset_of_one_le hsmall_sub
          (fun q hq => zero_le_one.trans (hRone q (hsmall_sub hq)))
          (fun q hq _ => hRone q hq)
      _ = ∏ k ∈ Finset.range 14, F (2 ^ (k + 1) * u - 1) := Finset.prod_image hinj.injOn
  have hsmall_bound : ∏ q ∈ Qs, β q ≤
      1 + (partialNum H γ 14 : ℚ) / 1000000 * (1 / (u : ℚ)) :=
    hsmall_le.trans (range_product_le (by omega) huq _ γ 14
      (fun k hk => ⟨zero_le_one.trans (hFone k hk), hsingle k hk⟩))
  have htail_bound : ∏ q ∈ Qt, β q ≤
      1 + (tail : ℚ) / 1000000 * (1 / (u : ℚ)) := by
    have h1 : ∏ q ∈ Qt, β q ≤ ∏ q ∈ Qt, (((q : ℚ) + 1) / ((q : ℚ) - 1)) :=
      Finset.prod_le_prod (fun q hq => (hQ q (Finset.mem_filter.mp hq).1).1)
        (fun q hq => (hQ q (Finset.mem_filter.mp hq).1).2.1)
    have hq4 : ∀ q ∈ Qt, ∀ q' ∈ Qt, q < q' → 4 * (q + 1) ≤ q' + 1 := by
      intro q hq q' hq' hlt
      obtain ⟨_, _, _, h3, k, hk, he⟩ := hQ q (Finset.mem_filter.mp hq).1
      obtain ⟨_, _, _, h3', k', hk', he'⟩ := hQ q' (Finset.mem_filter.mp hq').1
      have hkk : k < k' := by
        by_contra hcon
        have hpow : 2 ^ k' ≤ 2 ^ k := Nat.pow_le_pow_right (by norm_num) (by omega)
        have : 2 ^ k' * u ≤ 2 ^ k * u := Nat.mul_le_mul_right u hpow
        omega
      by_cases h1k : k' = k + 1
      · subst h1k
        rw [pow_succ] at he'
        have : q' + 1 = 2 * (q + 1) := by rw [he', he]; ring
        omega
      · have hpow : 2 ^ (k + 2) ≤ 2 ^ k' := Nat.pow_le_pow_right (by norm_num) (by omega)
        have : 2 ^ (k + 2) * u ≤ 2 ^ k' * u := Nat.mul_le_mul_right u hpow
        have e : 2 ^ (k + 2) * u = 4 * (2 ^ k * u) := by ring
        omega
    have hge : ∀ q ∈ Qt, 32768 * u ≤ q + 1 := fun q hq => by
      have := (Finset.mem_filter.mp hq).2
      omega
    have hqt := quad_tail Qt.card Qt (32768 * u) rfl (by omega) hge hq4
    have htq : (1000000 : ℚ) * H * 8 ≤ (tail : ℚ) * (98304 * (H : ℚ) - 8) := by
      have hc : ((3 * 32768 * H - 8 : ℕ) : ℚ) = 98304 * (H : ℚ) - 8 := by
        rw [Nat.cast_sub (by omega : 8 ≤ 3 * 32768 * H)]
        push_cast
        ring
      have htq' : ((1000000 * 8 * H : ℕ) : ℚ) ≤
          ((tail * (3 * 32768 * H - 8) : ℕ) : ℚ) := by exact_mod_cast htail
      push_cast only [Nat.cast_mul, Nat.cast_ofNat] at htq'
      rw [hc] at htq'
      nlinarith
    have ht := single_factor_le (by linarith : (0 : ℚ) < H) huq
      (by norm_num : (0 : ℚ) ≤ 98304) (by norm_num : (0 : ℚ) ≤ 8)
      (Nat.cast_nonneg tail) (by linarith : (8 : ℚ) < 98304 * H) htq
    apply h1.trans (hqt.trans ?_)
    rw [show (3 : ℚ) * ((32768 * u : ℕ) : ℚ) = 98304 * (u : ℚ) by push_cast; ring]
    exact ht
  have hnn : 0 ≤ ∏ q ∈ Qt, β q :=
    Finset.prod_nonneg fun q hq => (hQ q (Finset.mem_filter.mp hq).1).1
  have hcomb := combineNum_spec (by omega : 1 ≤ H) huq hnn hsmall_bound htail_bound
  have hC : (combineNum H (partialNum H γ 14) tail : ℚ) ≤ C := by exact_mod_cast htotal
  have hfinal : (∏ q ∈ Qs, β q) * (∏ q ∈ Qt, β q) ≤
      1 + (C : ℚ) / 1000000 * (1 / (u : ℚ)) := by
    refine hcomb.trans ?_
    have := mul_le_mul_of_nonneg_right hC (by positivity : (0 : ℚ) ≤ 1 / 1000000 * (1 / (u : ℚ)))
    nlinarith
  exact (le_of_eq hsplit.symm).trans hfinal


end OMA.WheelFiberBridge
