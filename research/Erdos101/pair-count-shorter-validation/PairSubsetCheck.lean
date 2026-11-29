import Mathlib.Data.Finset.Prod
import Mathlib.Data.Finset.Union

/-! Isolated check of the exact changed ordered-pair inclusion; no geometry or full target check. -/

open Finset
open scoped Classical

theorem pair_subset_check {α β : Type*} (S : Finset α) (A : Finset β)
    (R : β → α → Prop) :
    A.biUnion (fun L => (S.filter (R L)).offDiag) ⊆ S.offDiag := by
  let points := fun L : β => S.filter (R L)
  let pairs := fun L => (points L).offDiag
  have sub : A.biUnion pairs ⊆ S.offDiag :=
    biUnion_subset.mpr (fun _ _ => offDiag_mono (filter_subset _ _))
  exact sub

#print axioms pair_subset_check
