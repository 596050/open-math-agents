import FourTorsionShell

/-!
# Consequences of the FourTorsionShell construction

The 82-point weighted alphabet and product construction are due to
@Takkun-kohinata, Left to Solve notes 184377, 184391, 184398, 184404, and 184412.
This file gives a smaller explicit dimension for the same coarse bound and
preserves the exact cardinality of any chosen total-weight level. It does not
evaluate generating-function coefficients or assert the dimension-1764 bound.
-/

namespace FourTorsionRefinements

open FourTorsionShell

/-- The original coarse averaging bound already exceeds `3^n` at dimension 3048. -/
theorem exceeds_three_pow_3048 : ∃ S : Finset (Fin 3048 → ZMod 4),
    ProperFree S ∧ 3 ^ 3048 < S.card := by
  obtain ⟨S, hs, h⟩ := group_bound 762
  refine ⟨S, hs, ?_⟩
  have numerical : (15 * 762 + 1) * 3 ^ 3048 < 82 ^ 762 := by decide +kernel
  exact Nat.lt_of_mul_lt_mul_left (numerical.trans_le h)

/-- Every total-weight level gives a proper-progression-free set of the same size. -/
theorem group_weight_level (t j : ℕ) : ∃ S : Finset (Fin (t * 4) → ZMod 4),
    ProperFree S ∧
      S.card = (Finset.univ.filter (fun w : Word t => total w = j)).card := by
  classical
  let L := Finset.univ.filter (fun w : Word t => total w = j)
  refine ⟨L.image flatten, ?_, ?_⟩
  · intro a ha b hb c hc h
    obtain ⟨x, hx, rfl⟩ := Finset.mem_image.mp ha
    obtain ⟨y, hy, rfl⟩ := Finset.mem_image.mp hb
    obtain ⟨z, hz, rfl⟩ := Finset.mem_image.mp hc
    have tot {v : Word t} (hv : v ∈ L) : total v = j :=
      (Finset.mem_filter.mp hv).2
    apply congrArg flatten
    apply level_rigid ((tot hx).trans (tot hy).symm) ((tot hz).trans (tot hy).symm)
    intro i
    funext k
    simpa [flatten] using congrFun h (finProdFinEquiv (i, k))
  · apply Finset.card_image_of_injective
    intro x y h
    funext i
    apply Subtype.ext
    apply point_injective
    funext k
    simpa [flatten] using congrFun h (finProdFinEquiv (i, k))

end FourTorsionRefinements

#print axioms FourTorsionRefinements.exceeds_three_pow_3048
#print axioms FourTorsionRefinements.group_weight_level
