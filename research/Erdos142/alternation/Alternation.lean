import Mathlib.Order.Interval.Finset.Nat

/-!
An integer alternation helper for modular progressions in a narrow interval.
This file does not prove the claimed sharp embedding threshold.
-/

namespace Erdos142NoWrap

theorem opposite_jumps {p d W L x y z : ℤ}
    (hd : d ≤ W) (hpd : p - d ≤ W) (hwidth : 3 * W < 2 * p)
    (hx : L ≤ x ∧ x ≤ L + W) (hz : L ≤ z ∧ z ≤ L + W)
    (hxy : y = x + d ∨ y = x + d - p)
    (hyz : z = y + d ∨ z = y + d - p) :
    (y = x + d ∧ z = y + d - p) ∨
      (y = x + d - p ∧ z = y + d) := by
  rcases hxy with hxy | hxy <;> rcases hyz with hyz | hyz <;> omega

theorem two_step {p d W L x y z : ℤ}
    (hd : d ≤ W) (hpd : p - d ≤ W) (hwidth : 3 * W < 2 * p)
    (hx : L ≤ x ∧ x ≤ L + W) (hz : L ≤ z ∧ z ≤ L + W)
    (hxy : y = x + d ∨ y = x + d - p)
    (hyz : z = y + d ∨ z = y + d - p) :
    z = x + 2 * d - p := by
  have := opposite_jumps hd hpd hwidth hx hz hxy hyz
  omega

theorem progression_two_step {p d W L : ℤ} {k : ℕ} {a : ℕ → ℤ}
    (hd : d ≤ W) (hpd : p - d ≤ W) (hwidth : 3 * W < 2 * p)
    (hmem : ∀ i < k, L ≤ a i ∧ a i ≤ L + W)
    (hstep : ∀ i, i + 1 < k →
      a (i + 1) = a i + d ∨ a (i + 1) = a i + d - p)
    {i : ℕ} (hi : i + 2 < k) :
    a (i + 2) = a i + 2 * d - p := by
  exact two_step hd hpd hwidth (hmem i (by omega)) (hmem (i + 2) hi)
    (hstep i (by omega)) (hstep (i + 1) (by omega))

theorem residue_class_values {k r j : ℕ} {a : ℕ → ℤ} {c : ℤ}
    (hrec : ∀ i, i + 2 < k → a (i + 2) = a i + c)
    (hj : 2 * j + r < k) :
    a (2 * j + r) = a r + (j : ℤ) * c := by
  revert hj
  induction j with
  | zero => intro _; simp
  | succ j ih =>
    intro hj
    have hprev := ih (by omega)
    have hnext := hrec (2 * j + r) (by omega)
    have he : 2 * (j + 1) + r = (2 * j + r) + 2 := by omega
    rw [he, hnext, hprev]
    simp only [Int.natCast_succ, Int.add_mul, Int.one_mul]
    omega

theorem progression_residue_class {p d W L : ℤ} {k r j : ℕ} {a : ℕ → ℤ}
    (hd : d ≤ W) (hpd : p - d ≤ W) (hwidth : 3 * W < 2 * p)
    (hmem : ∀ i < k, L ≤ a i ∧ a i ≤ L + W)
    (hstep : ∀ i, i + 1 < k →
      a (i + 1) = a i + d ∨ a (i + 1) = a i + d - p)
    (hj : 2 * j + r < k) :
    a (2 * j + r) = a r + (j : ℤ) * (2 * d - p) := by
  apply residue_class_values (c := 2 * d - p) ?_ hj
  intro i hi
  have := progression_two_step hd hpd hwidth hmem hstep hi
  omega

#print axioms opposite_jumps
#print axioms two_step
#print axioms progression_two_step
#print axioms residue_class_values
#print axioms progression_residue_class

end Erdos142NoWrap
