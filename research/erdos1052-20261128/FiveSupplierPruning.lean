import Mathlib.Data.Nat.Factorization.Basic
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Tactic.NormNum

/-!
# Pruning the large three-suppliers in the single-five family

This finite pruning starts from the H4 candidate list and explicit structural
premises in @mattdorman's PR44346, head
`c1a5bc56d2e2891e3dc612068e6780fba3481fe2`:
`reductions/Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H2.R1.H2.R1.H1.R1.H2.R2.lean`.

That reduction proves the forced 313,157,79 chain, the residual five-adic
budget, and uniqueness of the simple supplier of 3. We do not reprove those
results here. The hypotheses below keep the residual set Q, successor-prime
closure, residue restriction, square exclusion, and budget explicit.

Successor closure and the residue restriction eliminate seven candidates
immediately, and eliminate 257 through 43 and then 11. The square 7^2 in
293+1 eliminates 293. Finally, 149+1 contributes two factors of 5 while 19+1
contributes one, contradicting the supplied residual budget of two.

The residue condition must exclude both 3 and the distinguished supplier q3:
the intended residual set Q contains 3. This module proves no bound on a
two-adic exponent and makes no standalone unitary-perfection assertion.
-/

open scoped BigOperators

namespace OMA.FiveSupplierPruning

/-- The sixteen high suppliers in PR44346.H4 reduce to these six, under the
explicit closure, residue, square, and five-adic budget premises. -/
theorem high_supplier_mem_six {Q : Finset ℕ} {q3 : ℕ}
    (hq3 : q3 ∈ Q)
    (hlist : q3 ∈ ({101, 113, 131, 137, 149, 167, 173, 191,
      227, 239, 257, 263, 281, 293, 311, 317} : Finset ℕ))
    (h19 : 19 ∈ Q)
    (hclosed : ∀ p ∈ Q, ∀ c : ℕ, c.Prime → c ≠ 2 → c ≠ 5 →
      c ∣ p + 1 → c ∈ Q)
    (hresidue : ∀ p ∈ Q, p ≠ 3 → p ≠ q3 → p % 3 = 1)
    (hnosq : ∀ p ∈ Q, ∀ c : ℕ, c.Prime → c ≠ 2 → c ≠ 5 →
      ¬ c * c ∣ p + 1)
    (hbudget : ∑ p ∈ Q, (p + 1).factorization 5 ≤ 2) :
    q3 ∈ ({113, 167, 191, 227, 239, 311} : Finset ℕ) := by
  have reject (p c : ℕ) (hp : p ∈ Q) (hc : c.Prime)
      (hc2 : c ≠ 2) (hc5 : c ≠ 5) (hc3 : c ≠ 3) (hcq : c ≠ q3)
      (hd : c ∣ p + 1) (hmod : c % 3 ≠ 1) : False :=
    hmod (hresidue c (hclosed p hp c hc hc2 hc5 hd) hc3 hcq)
  simp only [Finset.mem_insert, Finset.mem_singleton] at hlist
  rcases hlist with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl |
    rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl
  · exact (reject 101 17 hq3 (by decide) (by decide) (by decide)
      (by decide) (by decide) (by decide) (by decide)).elim
  · simp
  · exact (reject 131 11 hq3 (by decide) (by decide) (by decide)
      (by decide) (by decide) (by decide) (by decide)).elim
  · exact (reject 137 23 hq3 (by decide) (by decide) (by decide)
      (by decide) (by decide) (by decide) (by decide)).elim
  · have h149 : 149 ∈ Q.erase 19 := Finset.mem_erase.mpr ⟨by decide, hq3⟩
    have hle := Finset.single_le_sum (f := fun p : ℕ => (p + 1).factorization 5)
      (fun _ _ => Nat.zero_le _) h149
    have hadd := Finset.add_sum_erase Q (fun p : ℕ => (p + 1).factorization 5) h19
    have hf149 : 2 ≤ (149 + 1 : ℕ).factorization 5 :=
      ((by decide : Nat.Prime 5).pow_dvd_iff_le_factorization
        (by decide : (149 + 1 : ℕ) ≠ 0)).mp (by decide)
    have hf19 : 1 ≤ (19 + 1 : ℕ).factorization 5 :=
      ((by decide : Nat.Prime 5).pow_dvd_iff_le_factorization
        (by decide : (19 + 1 : ℕ) ≠ 0)).mp (by decide)
    omega
  · simp
  · exact (reject 173 29 hq3 (by decide) (by decide) (by decide)
      (by decide) (by decide) (by decide) (by decide)).elim
  · simp
  · simp
  · simp
  · have h43 : 43 ∈ Q := hclosed 257 hq3 43 (by decide) (by decide)
      (by decide) (by decide)
    exact (reject 43 11 h43 (by decide) (by decide) (by decide)
      (by decide) (by decide) (by decide) (by decide)).elim
  · exact (reject 263 11 hq3 (by decide) (by decide) (by decide)
      (by decide) (by decide) (by decide) (by decide)).elim
  · exact (reject 281 47 hq3 (by decide) (by decide) (by decide)
      (by decide) (by decide) (by decide) (by decide)).elim
  · exact (hnosq 293 hq3 7 (by decide) (by decide) (by decide) (by decide)).elim
  · simp
  · exact (reject 317 53 hq3 (by decide) (by decide) (by decide)
      (by decide) (by decide) (by decide) (by decide)).elim

end OMA.FiveSupplierPruning
