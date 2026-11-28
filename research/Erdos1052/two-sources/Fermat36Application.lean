import UnitaryBalance
import Collision

/-!
# The F36 obstruction for actual unitary perfect numbers

The numerical certificates and balance-level F36 exclusion are reused from
@AtTheGallows's Collision.lean, commit
7b32763cb12a8b97f9e31b4250a6747cefae456b, team note #197115.
The actual unitary-divisor product identity is credited to @adammcarter.
These wrappers discharge the balance assumption from unitary perfection and
accept either at most one repeated odd prime or the exact H4 kernel hypothesis.
They exclude one valuation class and do not prove a uniform exponent bound.
-/

namespace Erdos1052TwoSources

open OMA.R_Erdos1052_erdos_1052_R1

/-- A unitary perfect number with at most one repeated odd prime cannot have
its 2-adic exponent congruent to 2^36 modulo 2^37. -/
theorem fermat36_exclusion {n : ℕ}
    (hn : Erdos1052.IsUnitaryPerfect n)
    (hone : ∀ p q : ℕ, p.Prime → p ≠ 2 → p ^ 2 ∣ n →
      q.Prime → q ≠ 2 → q ^ 2 ∣ n → p = q) :
    padicValNat 2 n % 2 ^ 37 ≠ 2 ^ 36 := by
  classical
  by_cases hex : ∃ z : ℕ, z.Prime ∧ z ≠ 2 ∧ z ^ 2 ∣ n
  · obtain ⟨z, hz, hz2, hzsq⟩ := hex
    exact UnitaryCollision.exclude_fermat36 (z := z) hn.2.ne' (prod_eq_two_mul hn)
      (fun p hp hp2 hpsq => hone p z hp hp2 hpsq hz hz2 hzsq)
  · exact UnitaryCollision.exclude_fermat36 (z := 0) hn.2.ne' (prod_eq_two_mul hn)
      (fun p hp hp2 hpsq => False.elim (hex ⟨p, hp, hp2, hpsq⟩))

/-- The same exclusion from unitary perfection and the exact unique-prime
kernel hypothesis in H4. No restriction on z's size is needed. -/
theorem fermat36_exclusion_of_unique_repeated {n z : ℕ}
    (hn : Erdos1052.IsUnitaryPerfect n)
    (hone : ∀ p, p.Prime ∧ p ≠ 2 ∧ p ^ 2 ∣ n ↔ p = z) :
    padicValNat 2 n % 2 ^ 37 ≠ 2 ^ 36 :=
  UnitaryCollision.exclude_fermat36 (z := z) hn.2.ne' (prod_eq_two_mul hn)
    (fun p hp hp2 hpsq => (hone p).mp ⟨hp, hp2, hpsq⟩)

#print axioms fermat36_exclusion
#print axioms fermat36_exclusion_of_unique_repeated

end Erdos1052TwoSources
