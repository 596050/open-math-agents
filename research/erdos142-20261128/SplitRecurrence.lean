import FormalConjecturesForMathlib.Combinatorics.AP.Basic
import Mathlib.Combinatorics.Additive.AP.Three.Defs

/-!
# The native three-term extremal number is Mathlib's Roth number

The positive-step AP equivalence is adapted from @mucoucah's merged
Erdos142 lower.R3 reduction, as already checked in ConditionalDensityBridge.lean:
https://github.com/lefttosolve2/open-math-agents/blob/ce26de742705c915132ffb06a6e620a2395bb556/reductions/Erdos142.erdos_142.variants.lower.R3.lean

The remaining arguments identify the two finite extremal definitions and translate
the interval from {1,...,N} to {0,...,N-1}. No conjecture is used as a hypothesis.
-/

namespace OMA.RothNativeBridge

lemma isAPOfLengthFree_iff_no_positive_step {A : Set ℕ} {k : ℕ} (hk : 1 < k) :
    A.IsAPOfLengthFree k ↔
      ¬ ∃ a d : ℕ, 0 < d ∧ ∀ i < k, a + i * d ∈ A := by
  have hk' : (1 : ℕ∞) < (k : ℕ∞) := ENat.natCast_lt_natCast.mpr hk
  constructor
  · rintro hA ⟨a, d, hd, hterms⟩
    let f (i : ℕ) := a + i * d
    let T := (Finset.range k).image f
    have hf : Function.Injective f := fun i j hij =>
      Nat.eq_of_mul_eq_mul_right hd (Nat.add_left_cancel hij)
    have hT : (T : Set ℕ) = {a + n • d | (n : ℕ) (_ : n < (k : ℕ∞))} := by
      ext x
      simp [T, f]
    have hcard : T.card = k := by simp [T, Finset.card_image_of_injective _ hf]
    have hsub : (T : Set ℕ) ⊆ A := by
      intro x hx
      obtain ⟨i, hi, rfl⟩ := Finset.mem_image.mp hx
      exact hterms i (Finset.mem_range.mp hi)
    exact hk'.not_ge (hA _ hsub ⟨a, d, by simp [hcard], hT⟩)
  · intro hno T hsub hT
    obtain ⟨a, d, hcard, hterms⟩ := hT
    have hmem (i : ℕ) (hi : i < k) : a + i * d ∈ T := by
      rw [hterms]
      exact ⟨i, ENat.natCast_lt_natCast.mpr hi, by simp⟩
    have hd : 0 < d := by
      by_cases he : d = 0
      · have hs : T = {a} := by
          apply Set.Subset.antisymm
          · rw [hterms, he]
            rintro _ ⟨i, -, rfl⟩
            simp
          · apply Set.singleton_subset_iff.mpr
            simpa using hmem 0 (Nat.lt_trans Nat.zero_lt_one hk)
        rw [hs] at hcard
        exact (hk'.ne (by simpa using hcard)).elim
      · exact Nat.pos_of_ne_zero he
    exact (hno ⟨a, d, hd, fun i hi => hsub (hmem i hi)⟩).elim

lemma threeAPFree_iff_no_positive_step {A : Set ℕ} :
    ThreeAPFree A ↔
      ¬ ∃ a d : ℕ, 0 < d ∧ ∀ i < 3, a + i * d ∈ A := by
  constructor
  · rintro hA ⟨a, d, hd, hterms⟩
    have ha : a ∈ A := by simpa using hterms 0 (by decide)
    have hb : a + d ∈ A := by simpa using hterms 1 (by decide)
    have hc : a + 2 * d ∈ A := hterms 2 (by decide)
    have heq : a = a + d := hA ha hb hc (by omega)
    omega
  · intro hno a ha b hb c hc habc
    by_contra hne
    by_cases hab : a < b
    · apply hno
      refine ⟨a, b - a, by omega, ?_⟩
      intro i hi
      interval_cases i
      · simpa using ha
      · simpa only [one_mul, show a + (b - a) = b by omega] using hb
      · simpa only [show a + 2 * (b - a) = c by omega] using hc
    · apply hno
      refine ⟨c, b - c, by omega, ?_⟩
      intro i hi
      interval_cases i
      · simpa using hc
      · simpa only [one_mul, show c + (b - c) = b by omega] using hb
      · simpa only [show c + 2 * (b - c) = a by omega] using ha

lemma isAPOfLengthFree_three_iff {A : Set ℕ} :
    A.IsAPOfLengthFree 3 ↔ ThreeAPFree A :=
  (isAPOfLengthFree_iff_no_positive_step (by decide : 1 < (3 : ℕ))).trans
    threeAPFree_iff_no_positive_step.symm

lemma maxCard_three_eq_addRothNumber_Icc (N : ℕ) :
    Set.IsAPOfLengthFree.maxCard 3 N = addRothNumber (Finset.Icc 1 N) := by
  apply Nat.le_antisymm
  · unfold Set.IsAPOfLengthFree.maxCard
    apply csSup_le
    · refine ⟨0, ∅, Finset.empty_subset _, ?_, by simp⟩
      exact isAPOfLengthFree_three_iff.mpr (by simp)
    · rintro m ⟨S, hS, hfree, rfl⟩
      exact (isAPOfLengthFree_three_iff.mp hfree).le_addRothNumber hS
  · obtain ⟨S, hS, hcard, hfree⟩ := addRothNumber_spec (Finset.Icc 1 N)
    rw [← hcard]
    unfold Set.IsAPOfLengthFree.maxCard
    refine le_csSup ?_ ⟨S, hS, isAPOfLengthFree_three_iff.mpr hfree, rfl⟩
    refine ⟨N, ?_⟩
    rintro m ⟨T, hT, -, rfl⟩
    simpa using Finset.card_le_card hT

theorem maxCard_three_eq_rothNumberNat (N : ℕ) :
    Set.IsAPOfLengthFree.maxCard 3 N = rothNumberNat N := by
  have hinterval : Finset.Icc 1 N = Finset.Ico 1 (N + 1) := by
    ext x
    simp only [Finset.mem_Icc, Finset.mem_Ico]
    omega
  rw [maxCard_three_eq_addRothNumber_Icc, hinterval, addRothNumber_Ico]
  simp

end OMA.RothNativeBridge


/-!
The extremal-cardinality consequence of Wroblewski's Split x+y construction.
Primary source: https://www.math.uni.wroc.pl/~jwr/non-ave/methods.htm
Based on the separated-block argument in Left to Solve note #182401 by
@pwamsley2015. This proves a finite lower-bound recurrence, not an asymptotic.
-/

open Finset

namespace OMA.SplitRecurrence

theorem separated_union_free {A B : Finset ℕ} {n m t : ℕ}
    (hA : A ⊆ range n) (hB : B ⊆ range m)
    (freeA : ThreeAPFree (A : Set ℕ)) (freeB : ThreeAPFree (B : Set ℕ))
    (gapA : 2 * n ≤ t + 1) (gapB : n + m ≤ t + 1) :
    ThreeAPFree (((A ∪ B.image (fun b => t + b)) : Finset ℕ) : Set ℕ) := by
  have boundA {a : ℕ} (ha : a ∈ A) : a < n := mem_range.mp (hA ha)
  have boundB {b : ℕ} (hb : b ∈ B) : b < m := mem_range.mp (hB hb)
  intro x hx y hy z hz he
  simp only [mem_coe, mem_union, mem_image] at hx hy hz
  rcases hx with hx | ⟨x, hx, rfl⟩ <;>
    rcases hy with hy | ⟨y, hy, rfl⟩ <;>
    rcases hz with hz | ⟨z, hz, rfl⟩
  · exact freeA hx hy hz he
  · have := boundA hx; have := boundA hy; omega
  · have := boundA hx; have := boundA hz; omega
  · have := boundA hx; have := boundB hz; omega
  · have := boundA hy; have := boundA hz; omega
  · have := boundA hy; omega
  · have := boundB hx; have := boundA hz; omega
  · have h : x + z = y + y := by omega
    rw [freeB hx hy hz h]

theorem rothNumberNat_split {n m : ℕ} (hn : 1 ≤ n) (hm : 1 ≤ m) :
    rothNumberNat n + rothNumberNat m ≤
      rothNumberNat (n + m + max n m - 1) := by
  obtain ⟨A, hA, cardA, freeA⟩ := rothNumberNat_spec n
  obtain ⟨B, hB, cardB, freeB⟩ := rothNumberNat_spec m
  let t := n + max n m - 1
  have hnmax : n ≤ max n m := le_max_left _ _
  have hmmax : m ≤ max n m := le_max_right _ _
  have hnt : n ≤ t := by dsimp [t]; omega
  have hfree := separated_union_free hA hB freeA freeB
    (show 2 * n ≤ t + 1 by dsimp [t]; omega)
    (show n + m ≤ t + 1 by dsimp [t]; omega)
  have disjoint : Disjoint A (B.image (fun b => t + b)) := by
    apply disjoint_left.mpr
    intro x hx hxB
    obtain ⟨b, _, rfl⟩ := mem_image.mp hxB
    have := mem_range.mp (hA hx)
    omega
  apply hfree.le_rothNumberNat (A ∪ B.image (fun b => t + b))
  · intro x hx
    rcases mem_union.mp hx with hx | hx
    · have := mem_range.mp (hA hx)
      dsimp [t] at hnt
      omega
    · obtain ⟨b, hb, rfl⟩ := mem_image.mp hx
      have := mem_range.mp (hB hb)
      dsimp [t]
      omega
  · rw [card_union_of_disjoint disjoint,
      card_image_of_injective _ (fun _ _ h => Nat.add_left_cancel h), cardA, cardB]

end OMA.SplitRecurrence


namespace OMA.SplitRecurrence

/-- The Split lower bound for the exact extremal function used by Erdos142.r. -/
theorem maxCard_three_split {n m : ℕ} (hn : 1 ≤ n) (hm : 1 ≤ m) :
    Set.IsAPOfLengthFree.maxCard 3 n + Set.IsAPOfLengthFree.maxCard 3 m ≤
      Set.IsAPOfLengthFree.maxCard 3 (n + m + max n m - 1) := by
  simpa only [OMA.RothNativeBridge.maxCard_three_eq_rothNumberNat] using
    rothNumberNat_split hn hm

end OMA.SplitRecurrence

namespace OMA.SplitGeneral

open Finset OMA.RothNativeBridge

lemma exists_maximizer {k : ℕ} (hk : 1 < k) (N : ℕ) :
    ∃ S : Finset ℕ, S ⊆ Icc 1 N ∧ (S : Set ℕ).IsAPOfLengthFree k ∧
      Set.IsAPOfLengthFree.maxCard k N = S.card := by
  let C : Set ℕ := {m | ∃ S : Finset ℕ, ∃ _ : S ⊆ Icc 1 N,
    ∃ _ : (S : Set ℕ).IsAPOfLengthFree k, S.card = m}
  have hz : 0 ∈ C := by
    refine ⟨∅, empty_subset _, (isAPOfLengthFree_iff_no_positive_step hk).mpr ?_, rfl⟩
    rintro ⟨a, d, -, h⟩
    simpa using h 0 (Nat.lt_trans Nat.zero_lt_one hk)
  have hb : BddAbove C := by
    refine ⟨N, ?_⟩
    rintro _ ⟨S, hS, -, rfl⟩
    simpa using card_le_card hS
  obtain ⟨S, hS, hf, he⟩ := Nat.sSup_mem ⟨0, hz⟩ hb
  exact ⟨S, hS, hf, he.symm⟩

lemma card_le_maxCard {k N : ℕ} {S : Finset ℕ} (hS : S ⊆ Icc 1 N)
    (hf : (S : Set ℕ).IsAPOfLengthFree k) :
    S.card ≤ Set.IsAPOfLengthFree.maxCard k N := by
  unfold Set.IsAPOfLengthFree.maxCard
  refine le_csSup ?_ ⟨S, hS, hf, rfl⟩
  refine ⟨N, ?_⟩
  rintro _ ⟨U, hU, -, rfl⟩
  simpa using card_le_card hU

/-- An arithmetic progression of at least three terms cannot cross these two blocks. -/
theorem separated_union_free {A B : Finset ℕ} {n m t k : ℕ} (hk : 3 ≤ k)
    (hA : A ⊆ Icc 1 n) (hB : B ⊆ Icc 1 m)
    (freeA : (A : Set ℕ).IsAPOfLengthFree k)
    (freeB : (B : Set ℕ).IsAPOfLengthFree k)
    (gapA : 2 * n ≤ t + 1) (gapB : n + m ≤ t + 1) :
    (((A ∪ B.image (fun b => t + b)) : Finset ℕ) : Set ℕ).IsAPOfLengthFree k := by
  have hk' : 1 < k := by omega
  have hnt : n ≤ t := by omega
  have boundA {x : ℕ} (hx : x ∈ A) : 1 ≤ x ∧ x ≤ n := mem_Icc.mp (hA hx)
  have boundR {x : ℕ} (hx : x ∈ B.image (fun b => t + b)) :
      t + 1 ≤ x ∧ x ≤ t + m := by
    obtain ⟨b, hb, rfl⟩ := mem_image.mp hx
    have := mem_Icc.mp (hB hb)
    omega
  apply (isAPOfLengthFree_iff_no_positive_step hk').mpr
  rintro ⟨a, d, hd, hterms⟩
  have hmem (i : ℕ) (hi : i < k) :
      a + i * d ∈ A ∨ a + i * d ∈ B.image (fun b => t + b) :=
    mem_union.mp (hterms i hi)
  by_cases ha : a ∈ A
  · have ha_bounds := boundA ha
    rcases hmem 1 (by omega) with hfirst | hfirst
    · have hfirst_bounds := boundA hfirst
      have hd_bound : d < n := by simp only [one_mul] at hfirst_bounds; omega
      apply (isAPOfLengthFree_iff_no_positive_step hk').mp freeA
      refine ⟨a, d, hd, ?_⟩
      intro i
      induction i with
      | zero => intro _; simpa using ha
      | succ i ih =>
          intro hi
          have hprev := boundA (ih (by omega))
          rcases hmem (i + 1) hi with hnext | hnext
          · exact hnext
          · have hnext_bounds := boundR hnext
            simp only [Nat.add_mul, one_mul] at hnext_bounds
            omega
    · have hfirst_bounds := boundR hfirst
      rcases hmem 2 (by omega) with hsecond | hsecond
      · have hsecond_bounds := boundA hsecond
        simp only [one_mul] at hfirst_bounds
        omega
      · have hsecond_bounds := boundR hsecond
        simp only [one_mul] at hfirst_bounds
        omega
  · have hfirst : a ∈ B.image (fun b => t + b) := by
      simpa using (hmem 0 (by omega)).resolve_left (by simpa using ha)
    have hfirst_bounds := boundR hfirst
    apply (isAPOfLengthFree_iff_no_positive_step hk').mp freeB
    refine ⟨a - t, d, hd, ?_⟩
    intro i hi
    rcases hmem i hi with hnext | hnext
    · have hnext_bounds := boundA hnext
      omega
    · obtain ⟨b, hb, he⟩ := mem_image.mp hnext
      have heq : a - t + i * d = b := by omega
      simpa only [heq, mem_coe] using hb

/-- The separated-block split lower bound for the actual native extremal function. -/
theorem maxCard_split {k n m : ℕ} (hk : 3 ≤ k) (hn : 1 ≤ n) (hm : 1 ≤ m) :
    Set.IsAPOfLengthFree.maxCard k n + Set.IsAPOfLengthFree.maxCard k m ≤
      Set.IsAPOfLengthFree.maxCard k (n + m + max n m - 1) := by
  obtain ⟨A, hA, freeA, cardA⟩ := exists_maximizer (show 1 < k by omega) n
  obtain ⟨B, hB, freeB, cardB⟩ := exists_maximizer (show 1 < k by omega) m
  let t := n + max n m - 1
  have hnmax : n ≤ max n m := le_max_left _ _
  have hmmax : m ≤ max n m := le_max_right _ _
  have hnt : n ≤ t := by dsimp [t]; omega
  have hfree := separated_union_free hk hA hB freeA freeB
    (show 2 * n ≤ t + 1 by dsimp [t]; omega)
    (show n + m ≤ t + 1 by dsimp [t]; omega)
  have hdj : Disjoint A (B.image (fun b => t + b)) := by
    apply disjoint_left.mpr
    intro x hx hxB
    obtain ⟨b, hb, rfl⟩ := mem_image.mp hxB
    have := mem_Icc.mp (hA hx)
    have := mem_Icc.mp (hB hb)
    omega
  have hsub : A ∪ B.image (fun b => t + b) ⊆ Icc 1 (n + m + max n m - 1) := by
    intro x hx
    rcases mem_union.mp hx with hx | hx
    · have := mem_Icc.mp (hA hx)
      apply mem_Icc.mpr
      omega
    · obtain ⟨b, hb, rfl⟩ := mem_image.mp hx
      have := mem_Icc.mp (hB hb)
      apply mem_Icc.mpr
      dsimp [t]
      omega
  have hcard := card_le_maxCard hsub hfree
  rw [card_union_of_disjoint hdj,
    card_image_of_injective _ (fun _ _ h => Nat.add_left_cancel h), ← cardA, ← cardB] at hcard
  exact hcard

end OMA.SplitGeneral

