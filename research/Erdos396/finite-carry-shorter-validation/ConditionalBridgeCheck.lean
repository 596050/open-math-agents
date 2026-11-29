import Mathlib.Data.Nat.Factorial.BigOperators
import Mathlib.Data.Nat.Factorization.Basic
import Mathlib.Data.Nat.Choose.Central
import Mathlib.Data.Nat.Choose.Factorization

namespace OMA.R_Erdos396_erdos_396_R1_H2_R3_H2_R1

def H1 : Prop :=
  ∀ k : ℕ, 5 ≤ k → k ≤ 16 → ∃ n : ℕ, k < n ∧
    (∀ p : ℕ, p.Prime → p ≤ k → ∑ i ∈ Finset.range (k + 1), padicValNat p (n - i) ≤
        ((Finset.Ico 1 (2 * n + 1)).filter fun j => p ^ j ≤ 2 * (n % p ^ j)).card) ∧
    (∀ p : ℕ, p.Prime → k < p → ∀ i : ℕ, i ≤ k → p ∣ n - i → padicValNat p (n - i) ≤
        ((Finset.Ico 1 (2 * n + 1)).filter fun j => p ^ j ≤ 2 * (n % p ^ j)).card)

end OMA.R_Erdos396_erdos_396_R1_H2_R3_H2_R1

open Finset

private def witness : ℕ := 20021368432952099

private theorem full_carries (witnessDivides : witness.descFactorial 17 ∣ witness.centralBinom) (p : ℕ) (hp : p.Prime) :
    ∑ i ∈ range 17, padicValNat p (witness - i) ≤
      ((Ico 1 (2 * witness + 1)).filter fun j => p ^ j ≤ 2 * (witness % p ^ j)).card := by
  have hne : ∀ i ∈ range 17, witness - i ≠ 0 := by
    intro i hi
    have := mem_range.mp hi
    dsimp [witness]
    omega
  have hle := Nat.factorization_le_factorization_of_dvd_right (a := p) witnessDivides
    ((Nat.descFactorial_pos.mpr (by decide : 17 ≤ witness)).ne')
    (ne_of_gt (Nat.centralBinom_pos witness))
  have hlog : Nat.log p (witness + witness) < 2 * witness + 1 := by
    have := Nat.log_le_self p (witness + witness)
    omega
  rw [Nat.descFactorial_eq_prod_range, Nat.factorization_prod_apply hne,
    Nat.centralBinom_eq_two_mul_choose, two_mul, Nat.factorization_choose' hp hlog] at hle
  simpa only [Nat.factorization_def _ hp, two_mul] using hle

theorem OMA.conditional_solution (witnessDivides : witness.descFactorial 17 ∣ witness.centralBinom) : OMA.R_Erdos396_erdos_396_R1_H2_R3_H2_R1.H1 := by
  intro k _ hk
  refine ⟨witness, by dsimp [witness]; omega, ?_, ?_⟩
  · intro p hp _
    refine le_trans ?_ (full_carries witnessDivides p hp)
    exact sum_le_sum_of_subset (range_mono (by omega))
  · intro p hp _ i hi _
    refine le_trans ?_ (full_carries witnessDivides p hp)
    exact single_le_sum (f := fun j => padicValNat p (witness - j))
      (fun _ _ => Nat.zero_le _) (mem_range.mpr (by omega))

#print axioms full_carries
#print axioms OMA.conditional_solution
