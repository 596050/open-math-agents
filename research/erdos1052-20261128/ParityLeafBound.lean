import Mathlib.Data.Rat.Defs
import Mathlib.Data.Nat.Prime.Basic
import Mathlib.Data.Finset.Max
import Mathlib.Algebra.Order.BigOperators.GroupWithZero.Finset
import Mathlib.Tactic.Choose
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

/-!
# A parity-refined bound for leaves over one odd core

The parity refinement follows @MechaNuggan's Left to Solve note 198399,
motivated by @ChristFollower873461's missing-Mersenne argument in note 198260.

The finite geometric-product lemma below is reproduced from @adammcarter's
`geom_bound` in `reductions/Erdos1052.erdos_1052.R1.H2.R1.H1.R1.lean`.
The remaining proofs group leaves by their core exponent and use the fact that
a prime `q` with `q + 1 = 2 ^ k * z ^ j`, `z = 1 mod 3`, and `z ^ j >= 7`
forces `k` to be odd.

All hypotheses are explicit. This file proves finite rational-product bounds,
not a uniform bound on unitary perfect numbers.
-/

open scoped BigOperators

namespace OMA.ParityLeafBound

theorem geom_bound {z c v : ℕ} (hz : c + 1 ≤ z) : ∀ (n : ℕ) (T : Finset ℕ) (i : ℕ), T.card = n →
    c + 2 ≤ v * z ^ i → (∀ j ∈ T, i ≤ j) →
    ∏ j ∈ T, (((v : ℚ) * (z : ℚ) ^ j) / ((v : ℚ) * (z : ℚ) ^ j - (c : ℚ))) ≤
      ((v : ℚ) * (z : ℚ) ^ i) / ((v : ℚ) * (z : ℚ) ^ i - ((c : ℚ) + 1)) := by
  have hc0 : (0 : ℚ) ≤ c := Nat.cast_nonneg c
  have hzq : (c : ℚ) + 1 ≤ z := by exact_mod_cast hz
  have hz1 : (1 : ℚ) ≤ z := by linarith
  have hv0 : (0 : ℚ) ≤ v := Nat.cast_nonneg v
  intro n
  induction n with
  | zero =>
    intro T i hT hi _
    have hY : (c : ℚ) + 2 ≤ (v : ℚ) * (z : ℚ) ^ i := by exact_mod_cast hi
    rw [Finset.card_eq_zero.mp hT, Finset.prod_empty, le_div_iff₀ (by linarith)]
    linarith
  | succ n ih =>
    intro T i hcard hi hge
    have hne : T.Nonempty := Finset.card_pos.mp (by omega)
    obtain ⟨j0, hj0T, hj0min⟩ : ∃ q ∈ T, ∀ p ∈ T, q ≤ p :=
      ⟨T.min' hne, Finset.min'_mem T hne, fun p hp => Finset.min'_le T p hp⟩
    have hij0 : i ≤ j0 := hge j0 hj0T
    have hzpos : 0 < z := by omega
    have hi' : c + 2 ≤ v * z ^ (j0 + 1) :=
      hi.trans (Nat.mul_le_mul_left v (Nat.pow_le_pow_right hzpos (by omega)))
    have ih' := ih (T.erase j0) (j0 + 1) (by rw [Finset.card_erase_of_mem hj0T, hcard]; rfl)
      hi'
      (fun x hx => by
        have h1 := hj0min x (Finset.mem_of_mem_erase hx)
        have h2 := Finset.ne_of_mem_erase hx
        omega)
    have hY : (c : ℚ) + 2 ≤ (v : ℚ) * (z : ℚ) ^ i := by exact_mod_cast hi
    have hYX : (v : ℚ) * (z : ℚ) ^ i ≤ (v : ℚ) * (z : ℚ) ^ j0 :=
      mul_le_mul_of_nonneg_left (pow_le_pow_right₀ hz1 hij0) hv0
    have e : (v : ℚ) * (z : ℚ) ^ (j0 + 1) = (v : ℚ) * (z : ℚ) ^ j0 * z := by ring
    rw [← Finset.mul_prod_erase T _ hj0T]
    rw [e] at ih'
    generalize (v : ℚ) * (z : ℚ) ^ j0 = X at ih' hYX ⊢
    generalize (v : ℚ) * (z : ℚ) ^ i = Y at hY hYX ⊢
    have hX0 : (0 : ℚ) ≤ X := by linarith
    have hB0 : (0 : ℚ) ≤ X / (X - c) := div_nonneg hX0 (by linarith)
    have hXz : X ≤ X * z := by nlinarith
    calc X / (X - c) * ∏ x ∈ T.erase j0, ((v : ℚ) * (z : ℚ) ^ x / ((v : ℚ) * (z : ℚ) ^ x - c))
        ≤ X / (X - c) * (X * z / (X * z - (c + 1))) := mul_le_mul_of_nonneg_left ih' hB0
      _ ≤ X / (X - (c + 1)) := by
          rw [div_mul_div_comm, div_le_div_iff₀ (mul_pos (by linarith) (by linarith)) (by linarith)]
          nlinarith [mul_nonneg (mul_nonneg hX0 hX0) (by linarith : (0 : ℚ) ≤ (z : ℚ) - c - 1),
            mul_nonneg hX0 (mul_nonneg hc0 (by linarith : (0 : ℚ) ≤ (c : ℚ) + 1))]
      _ ≤ Y / (Y - (c + 1)) := by
          rw [div_le_div_iff₀ (by linarith) (by linarith)]
          nlinarith [mul_le_mul_of_nonneg_left hYX (by linarith : (0 : ℚ) ≤ (c : ℚ) + 1)]

/-- Primality removes the even powers of two from each leaf fiber. -/
theorem exponent_mod_two {z q k j : ℕ} (hz : 7 ≤ z) (hz3 : z % 3 = 1)
    (hq : q.Prime) (hj : 1 ≤ j) (he : q + 1 = 2 ^ k * z ^ j) :
    k % 2 = 1 := by
  by_contra hk
  have hk0 : k % 2 = 0 := by omega
  have hk' : k = 2 * (k / 2) := by omega
  have htwo : 2 ^ k % 3 = 1 := by
    rw [hk', pow_mul, Nat.pow_mod]
    norm_num
  have hzj : z ^ j % 3 = 1 := by
    rw [Nat.pow_mod, hz3]
    simp
  have hmod := congrArg (fun t : ℕ => t % 3) he
  rw [Nat.add_mod, Nat.mul_mod, htwo, hzj] at hmod
  have h3q : 3 ∣ q := Nat.dvd_of_mod_eq_zero (by omega)
  have hq3 : 3 = q :=
    (Nat.prime_dvd_prime_iff_eq (by decide) hq).mp h3q
  have hzpow : 7 ≤ z ^ j :=
    hz.trans (by simpa using Nat.pow_le_pow_right (show 0 < z by omega) hj)
  have htwo1 : 1 ≤ 2 ^ k := Nat.one_le_pow _ _ (by omega)
  have hlarge : z ^ j ≤ 2 ^ k * z ^ j := by
    simpa using Nat.mul_le_mul_right (z ^ j) htwo1
  omega

/-- A fiber with only odd powers of two has geometric ratio four. -/
theorem odd_fiber_bound {u : ℕ} (hu : 2 ≤ u) (Q : Finset ℕ)
    (hQ : ∀ q ∈ Q, ∃ r : ℕ, q + 1 = 2 * u * 4 ^ r) :
    ∏ q ∈ Q, (((q : ℚ) + 1) / ((q : ℚ) - 1)) ≤
      (3 * (u : ℚ)) / (3 * (u : ℚ) - 4) := by
  classical
  choose! R hR using hQ
  have hinj : ∀ a ∈ Q, ∀ b ∈ Q, R a = R b → a = b := by
    intro a ha b hb hab
    have ea := hR a ha
    have eb := hR b hb
    rw [hab] at ea
    omega
  have hg := geom_bound (z := 4) (c := 3) (v := 3 * u) (by omega)
    (Q.image R).card (Q.image R) 0 rfl (by simpa using (by omega : 5 ≤ 3 * u))
    (fun _ _ => Nat.zero_le _)
  have hrewrite :
      (∏ q ∈ Q, (((q : ℚ) + 1) / ((q : ℚ) - 1))) =
      ∏ r ∈ Q.image R,
        (((3 * u : ℕ) : ℚ) * (4 : ℚ) ^ r /
          (((3 * u : ℕ) : ℚ) * (4 : ℚ) ^ r - 3)) := by
    rw [Finset.prod_image hinj]
    apply Finset.prod_congr rfl
    intro q hq
    have huq : (2 : ℚ) ≤ u := by exact_mod_cast hu
    have hp : (1 : ℚ) ≤ (4 : ℚ) ^ R q := one_le_pow₀ (by norm_num)
    have hmul : (2 : ℚ) ≤ (u : ℚ) * (4 : ℚ) ^ R q := by nlinarith
    have heq : (q : ℚ) + 1 = 2 * (u : ℚ) * (4 : ℚ) ^ R q := by
      exact_mod_cast hR q hq
    have hq1 : (1 : ℚ) < q := by nlinarith
    push_cast
    apply (div_eq_div_iff (by linarith : (q : ℚ) - 1 ≠ 0)
      (by nlinarith : 3 * (u : ℚ) * (4 : ℚ) ^ R q - 3 ≠ 0)).mpr
    nlinarith
  rw [hrewrite]
  norm_num only [Nat.cast_mul, Nat.cast_ofNat, pow_zero, mul_one] at hg ⊢
  exact hg

/-- The parity-refined leaf bound, starting at core exponent `J`. -/
theorem zleaf_bound {z : ℕ} (hz : 7 ≤ z) (hz3 : z % 3 = 1)
    (J : ℕ) (hJ : 1 ≤ J) (L : Finset ℕ) (hLp : ∀ q ∈ L, q.Prime)
    (hL : ∀ q ∈ L, ∃ k j : ℕ, 1 ≤ k ∧ J ≤ j ∧ q + 1 = 2 ^ k * z ^ j) :
    ∏ q ∈ L, (((q : ℚ) + 1) / ((q : ℚ) - 1)) ≤
      (3 * (z : ℚ) ^ J) / (3 * (z : ℚ) ^ J - 5) := by
  classical
  choose! K E hKE using hL
  have hzi : ∀ j, J ≤ j → 7 ≤ z ^ j := fun j hj => by
    calc 7 ≤ z := hz
      _ = z ^ 1 := (pow_one z).symm
      _ ≤ z ^ j := Nat.pow_le_pow_right (by omega) (by omega)
  rw [← Finset.prod_fiberwise_of_maps_to (g := E) (t := L.image E)
    (fun q hq => Finset.mem_image_of_mem _ hq)]
  have hfib : ∀ j ∈ L.image E,
      ∏ q ∈ L.filter (fun q => E q = j), (((q : ℚ) + 1) / ((q : ℚ) - 1)) ≤
        (3 * (z : ℚ) ^ j) / (3 * (z : ℚ) ^ j - 4) := by
    intro j hj
    obtain ⟨q0, hq0, rfl⟩ := Finset.mem_image.mp hj
    have hu : 2 ≤ z ^ E q0 := (by omega : 2 ≤ 7).trans (hzi _ (hKE q0 hq0).2.1)
    have hf := odd_fiber_bound hu (L.filter (fun q => E q = E q0)) (fun q hq => by
      obtain ⟨hqL, hE⟩ := Finset.mem_filter.mp hq
      have hodd := exponent_mod_two hz hz3 (hLp q hqL)
        (hJ.trans (hKE q hqL).2.1) (hKE q hqL).2.2
      have hk : K q = 2 * (K q / 2) + 1 := by omega
      have hepow : 2 ^ K q = 2 * 4 ^ (K q / 2) := by
        calc 2 ^ K q = 2 ^ (2 * (K q / 2) + 1) := congrArg (fun t : ℕ => 2 ^ t) hk
          _ = 2 * 4 ^ (K q / 2) := by
            rw [pow_add, pow_mul]
            norm_num
            ring
      refine ⟨K q / 2, ?_⟩
      rw [← hE, (hKE q hqL).2.2, hepow]
      ring)
    push_cast at hf
    exact hf
  refine (Finset.prod_le_prod (fun j _ => Finset.prod_nonneg fun q hq => ?_) hfib).trans ?_
  · have hq2 : (2 : ℚ) ≤ q := by
      exact_mod_cast (hLp q (Finset.mem_filter.mp hq).1).two_le
    exact div_nonneg (by linarith) (by linarith)
  · have hg := geom_bound (z := z) (c := 4) (v := 3) (by omega)
      (L.image E).card (L.image E) J rfl
      (by have := hzi J le_rfl; omega)
      (fun j hj => by
        obtain ⟨q0, hq0, rfl⟩ := Finset.mem_image.mp hj
        exact (hKE q0 hq0).2.1)
    norm_num only [Nat.cast_ofNat] at hg
    exact hg

/-- The same bound applies to any nonnegative weights below the leaf weights. -/
theorem weighted_zleaf_bound {z : ℕ} (hz : 7 ≤ z) (hz3 : z % 3 = 1)
    (J : ℕ) (hJ : 1 ≤ J) (L : Finset ℕ) (hLp : ∀ q ∈ L, q.Prime)
    (hL : ∀ q ∈ L, ∃ k j : ℕ, 1 ≤ k ∧ J ≤ j ∧ q + 1 = 2 ^ k * z ^ j)
    (β : ℕ → ℚ)
    (hβ : ∀ q ∈ L, 0 ≤ β q ∧ β q ≤ ((q : ℚ) + 1) / ((q : ℚ) - 1)) :
    ∏ q ∈ L, β q ≤ (3 * (z : ℚ) ^ J) / (3 * (z : ℚ) ^ J - 5) :=
  (Finset.prod_le_prod (fun q hq => (hβ q hq).1)
    (fun q hq => (hβ q hq).2)).trans (zleaf_bound hz hz3 J hJ L hLp hL)

end OMA.ParityLeafBound

#print axioms OMA.ParityLeafBound.exponent_mod_two
#print axioms OMA.ParityLeafBound.odd_fiber_bound
#print axioms OMA.ParityLeafBound.zleaf_bound
#print axioms OMA.ParityLeafBound.weighted_zleaf_bound
