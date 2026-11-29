import Mathlib.Data.Fintype.Card
import Mathlib.Data.Finset.Image

open scoped Classical

namespace OMA.Helpers

variable {α : Type*}

noncomputable def e101rb_col (V : Finset α) (g : V → Fin 4) (p : α) : Fin 4 :=
  if h : p ∈ V then g ⟨p, h⟩ else 0

noncomputable def e101rb_M (V : Finset α) (L : Set α) : Finset V :=
  Finset.univ.filter (fun x : V => (x : α) ∈ L)

theorem e101rb_class_card (V : Finset α) (L : Set α) (g : V → Fin 4) (i : Fin 4) :
    ((V.filter (fun p => e101rb_col V g p = i)).filter (fun p => p ∈ L)).card
      = ((e101rb_M V L).filter (fun x => g x = i)).card := by
  rw [← Finset.card_map (Function.Embedding.subtype _) (s := (e101rb_M V L).filter _)]
  congr 1
  ext p
  rw [Finset.mem_map, Finset.mem_filter, Finset.mem_filter]
  by_cases hp : p ∈ V <;>
    simp [Finset.mem_filter, e101rb_M, e101rb_col, hp, and_comm]

end OMA.Helpers

#print axioms OMA.Helpers.e101rb_class_card
