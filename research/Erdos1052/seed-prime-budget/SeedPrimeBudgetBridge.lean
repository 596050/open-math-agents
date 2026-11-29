import OMAReductions.R_Erdos1052_erdos_1052_R1_H2_R1_H1_R1_H3_R1_H4_R1_H1_R3
import SeedPrimeBudget

/-!
# Concrete seed-budget application

This bridge uses the merged parent of the assigned H2, PR #43763 by
@rodolfoquint, including its credits to @krezojh's note #206895 and
@adammcarter's product identity. The product-divisibility argument below
is adapted directly from that parent's `Erdos1052Supply.seed_power_bound`.

The generic `SeedPrimeBudget.lean` is checked separately. This bridge's
original OMAReductions import has not been checked locally; no ancestor
build or whole-Mathlib build is requested by this research packet.
-/

namespace Erdos1052SeedPrimeBudgetApplication

open scoped BigOperators
open OMA.R_Erdos1052_erdos_1052_R1_H2_R1_H1_R1_H3_R1_H4_R1_H1_R3

theorem seed_count_budget_of_even {n : ℕ} (ha : Even (n.factorization 2))
    (ha0 : 0 < n.factorization 2) :
    7 * (n.primeFactors.filter
      (fun p => p ≠ 2 ∧ p ∣ 2 ^ n.factorization 2 + 1)).card ≤
      n.factorization 2 + 22 := by
  let P := n.primeFactors.filter (fun p => p ≠ 2 ∧ p ∣ 2 ^ n.factorization 2 + 1)
  have hp : ∀ p ∈ P, p.Prime ∧ p % 4 = 1 := by
    intro p hmem
    exact ⟨Nat.prime_of_mem_primeFactors (Finset.mem_filter.mp hmem).1,
      Erdos1052Supply.seed_prime_mod_four ha hmem⟩
  have hP : P ⊆ (2 ^ n.factorization 2 + 1).primeFactors := by
    intro p hmem
    obtain ⟨hpn, _, hd⟩ := Finset.mem_filter.mp hmem
    exact Nat.mem_primeFactors.mpr
      ⟨Nat.prime_of_mem_primeFactors hpn, hd, by positivity⟩
  have hprod : ∏ p ∈ P, p ≤ 2 ^ n.factorization 2 + 1 :=
    Nat.le_of_dvd (by positivity)
      ((Finset.prod_dvd_prod_of_subset _ _ _ hP).trans (Nat.prod_primeFactors_dvd _))
  exact Erdos1052SeedPrimeBudget.seed_count_budget ha0
    ((Erdos1052SeedPrimeBudget.seed_product_budget P hp).trans
      (Nat.mul_le_mul_left _ hprod))

theorem seed_complement_five_sixths {n : ℕ}
    (hn : Erdos1052.IsUnitaryPerfect n) (h3 : ¬ 3 ∣ n)
    (hparity : ∀ p ∈ n.primeFactors, p % 3 = 2 → n.factorization p % 2 = 0)
    (ha : Even (n.factorization 2)) (ha126 : 126 ≤ n.factorization 2) :
    let Q := n.primeFactors.erase 2 \ n.primeFactors.filter
      (fun p => p ≠ 2 ∧ p ∣ 2 ^ n.factorization 2 + 1)
    let E := ∑ p ∈ Q.filter (fun p => p % 12 = 7 ∧ n.factorization p % 2 = 1),
      (padicValNat 2 (p + 1) - 1)
    5 * (n.factorization 2 + 1) < 6 * (Q.card + E) := by
  exact Erdos1052SeedPrimeBudget.complement_five_sixths ha126
    (seed_count_budget_of_even ha (by omega))
    (Erdos1052Supply.seed_complement_weighted_balance_mod_two hn h3 hparity ha (by omega))

theorem assigned_branch_excess_lower_bound {n : ℕ}
    (hn : Erdos1052.IsUnitaryPerfect n) (h3 : ¬ 3 ∣ n)
    (hparity : ∀ p ∈ n.primeFactors, p % 3 = 2 → n.factorization p % 2 = 0)
    (ha : 125 ≤ padicValNat 2 n) (ha4 : padicValNat 2 n % 4 = 2) :
    let Q := n.primeFactors.erase 2 \ n.primeFactors.filter
      (fun p => p ≠ 2 ∧ p ∣ 2 ^ n.factorization 2 + 1)
    let E := ∑ p ∈ Q.filter (fun p => p % 12 = 7 ∧ n.factorization p % 2 = 1),
      (padicValNat 2 (p + 1) - 1)
    Q.card < E → 5 * (padicValNat 2 n + 1) < 12 * E := by
  dsimp only
  intro hq
  have hfact := Nat.factorization_def n Nat.prime_two
  have heven : Even (n.factorization 2) := Nat.even_iff.mpr (by omega)
  have hlarge := seed_complement_five_sixths hn h3 hparity heven (by omega)
  dsimp only at hlarge
  omega

end Erdos1052SeedPrimeBudgetApplication

#print axioms Erdos1052SeedPrimeBudgetApplication.seed_count_budget_of_even
#print axioms Erdos1052SeedPrimeBudgetApplication.seed_complement_five_sixths
#print axioms Erdos1052SeedPrimeBudgetApplication.assigned_branch_excess_lower_bound
