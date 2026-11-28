import FormalConjecturesForMathlib.Combinatorics.AP.Basic
import Mathlib.Data.Finset.Powerset

/-!
Finite-certificate bridges for the pinned Erdős 142 extremal function.
These lemmas express finite maxima and upper-bound certificates; they do not
provide a comparison function for the open asymptotic-order question.
-/

namespace Erdos142FiniteCertificate

theorem maxAPFreeCard_le_iff (k m : ℕ) (s : Finset ℕ) :
    s.maxAPFreeCard k ≤ m ↔
      ∀ t ⊆ s, (t : Set ℕ).IsAPOfLengthFree k → t.card ≤ m := by
  classical
  simp [Finset.maxAPFreeCard, Finset.sup_le_iff]

theorem maxCard_le_iff (k N m : ℕ) :
    Set.IsAPOfLengthFree.maxCard k N ≤ m ↔
      ∀ s ⊆ Finset.Icc 1 N, (s : Set ℕ).IsAPOfLengthFree k → s.card ≤ m := by
  unfold Set.IsAPOfLengthFree.maxCard
  rw [csSup_le_iff' (show BddAbove
    {Finset.card s | (s) (_ : s ⊆ Finset.Icc 1 N)
      (_ : (s : Set ℕ).IsAPOfLengthFree k)} from ?_)]
  · constructor
    · intro h s hs hf
      exact h _ ⟨s, hs, hf, rfl⟩
    · rintro h _ ⟨s, hs, hf, rfl⟩
      exact h s hs hf
  · refine ⟨N, ?_⟩
    rintro _ ⟨s, hs, _, rfl⟩
    simpa using Finset.card_le_card hs

theorem maxCard_eq_maxAPFreeCard (k N : ℕ) :
    Set.IsAPOfLengthFree.maxCard k N = (Finset.Icc 1 N).maxAPFreeCard k := by
  exact eq_of_forall_ge_iff fun m =>
    (maxCard_le_iff k N m).trans (maxAPFreeCard_le_iff k m _).symm

theorem maxCard_le_iff_fixed_card (k N m : ℕ) :
    Set.IsAPOfLengthFree.maxCard k N ≤ m ↔
      ∀ s ∈ (Finset.Icc 1 N).powersetCard (m + 1),
        ¬ (s : Set ℕ).IsAPOfLengthFree k := by
  rw [maxCard_le_iff]
  constructor
  · intro h s hs hf
    obtain ⟨hsub, hcard⟩ := Finset.mem_powersetCard.mp hs
    have := h s hsub hf
    omega
  · intro h s hs hf
    by_contra hcard
    obtain ⟨t, ht, hsize⟩ := Finset.exists_subset_card_eq (by omega : m + 1 ≤ s.card)
    apply h t (Finset.mem_powersetCard.mpr ⟨ht.trans hs, hsize⟩)
    exact fun u hu hAP => hf u (hu.trans ht) hAP

theorem exists_maximizer (k N : ℕ) :
    ∃ s ⊆ Finset.Icc 1 N, (s : Set ℕ).IsAPOfLengthFree k ∧
      s.card = Set.IsAPOfLengthFree.maxCard k N := by
  classical
  let t := (Finset.Icc 1 N).powerset.filter
    (fun s : Finset ℕ => (s : Set ℕ).IsAPOfLengthFree k)
  have he : (∅ : Set ℕ).IsAPOfLengthFree k := by
    intro a ha hAP
    have ha0 : a = ∅ := Set.subset_empty_iff.mp ha
    have hk : (k : ℕ∞) = 0 := by simpa [ha0] using hAP.card.symm
    simp [hk]
  have ht : t.Nonempty := ⟨∅, by simp [t, he]⟩
  obtain ⟨s, hs, hcard⟩ := Finset.sup_mem_of_nonempty (f := Finset.card) ht
  obtain ⟨hs, hf⟩ := Finset.mem_filter.mp hs
  refine ⟨s, Finset.mem_powerset.mp hs, hf, ?_⟩
  rw [maxCard_eq_maxAPFreeCard]
  exact hcard

theorem le_maxCard_iff_fixed_card (k N m : ℕ) :
    m ≤ Set.IsAPOfLengthFree.maxCard k N ↔
      ∃ s ∈ (Finset.Icc 1 N).powersetCard m,
        (s : Set ℕ).IsAPOfLengthFree k := by
  constructor
  · intro h
    obtain ⟨s, hs, hf, hmax⟩ := exists_maximizer k N
    obtain ⟨t, ht, hcard⟩ := Finset.exists_subset_card_eq (h.trans hmax.ge)
    refine ⟨t, Finset.mem_powersetCard.mpr ⟨ht.trans hs, hcard⟩, ?_⟩
    exact fun u hu hAP => hf u (hu.trans ht) hAP
  · rintro ⟨s, hs, hf⟩
    obtain ⟨hsub, hcard⟩ := Finset.mem_powersetCard.mp hs
    rw [← hcard]
    exact (maxCard_le_iff k N _).mp le_rfl s hsub hf

theorem maxCard_eq_iff_fixed_card (k N m : ℕ) :
    Set.IsAPOfLengthFree.maxCard k N = m ↔
      (∃ s ∈ (Finset.Icc 1 N).powersetCard m,
        (s : Set ℕ).IsAPOfLengthFree k) ∧
      ∀ s ∈ (Finset.Icc 1 N).powersetCard (m + 1),
        ¬ (s : Set ℕ).IsAPOfLengthFree k := by
  rw [le_antisymm_iff, maxCard_le_iff_fixed_card, le_maxCard_iff_fixed_card]
  exact and_comm

#print axioms maxAPFreeCard_le_iff
#print axioms maxCard_le_iff
#print axioms maxCard_eq_maxAPFreeCard
#print axioms maxCard_le_iff_fixed_card
#print axioms exists_maximizer
#print axioms le_maxCard_iff_fixed_card
#print axioms maxCard_eq_iff_fixed_card

end Erdos142FiniteCertificate
