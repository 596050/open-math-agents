import Mathlib.Data.Finset.Card
import Mathlib.Order.Interval.Finset.Nat
import Mathlib.Data.Nat.Log
import Mathlib.Data.Nat.Prime.Basic
import Mathlib.Tactic.Linarith

namespace OMA.R_Erdos396_erdos_396_R1_H2_R2_H2_R1_H2_R1

def H1 : Prop :=
  ∀ n p : ℕ, p.Prime → 1 ≤ n →
    ((Finset.Icc 1 (Nat.log p (2 * n))).filter (fun j => p ≤ 2 * ((n / p ^ (j - 1)) % p))).card ≤
      ((Finset.Icc 1 (Nat.log p (2 * n))).filter (fun j => p ^ j ≤ 2 * (n % p ^ j))).card

end OMA.R_Erdos396_erdos_396_R1_H2_R2_H2_R1_H2_R1

theorem OMA.solution : OMA.R_Erdos396_erdos_396_R1_H2_R2_H2_R1_H2_R1.H1 := by
  intro n p _ _
  apply Finset.card_le_card
  intro j hj
  obtain ⟨hjI, hd⟩ := Finset.mem_filter.mp hj
  refine Finset.mem_filter.mpr ⟨hjI, ?_⟩
  have he : p ^ (j - 1) * p = p ^ j := by
    rw [← pow_succ, Nat.sub_add_cancel (Finset.mem_Icc.mp hjI).1]
  have hm := Nat.div_mul_le_self (n % p ^ j) (p ^ (j - 1))
  rw [← he, Nat.mod_mul_right_div_self, he] at hm
  nlinarith [Nat.mul_le_mul_right (p ^ (j - 1)) hd]

#print axioms OMA.solution
