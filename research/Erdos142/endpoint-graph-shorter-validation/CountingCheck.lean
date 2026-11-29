import Mathlib.Combinatorics.SimpleGraph.DegreeSum

open Finset SimpleGraph

/-- Intended isolated check of the exact two changed counting lines.
This file has not been compiled: its required DegreeSum import is not cached. -/
theorem counting_check {V : Type*} [Fintype V] (G : SimpleGraph V) [DecidableRel G.Adj] :
    2 * G.edgeFinset.card +
      (univ.filter fun u : V × V => ¬ G.Adj u.1 u.2).card = Fintype.card V ^ 2 := by
  have tt := card_filter_add_card_filter_not (s := univ) (fun u : V × V => G.Adj u.1 u.2)
  rw [← G.two_mul_card_edgeFinset, card_univ, Fintype.card_prod, ← sq] at tt
  exact tt

#print axioms counting_check
