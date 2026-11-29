import OMAReductions.R_Erdos101_erdos_101_R1_H2_R2_H2_R1

/-!
# Vertical four-point line bound (`Erdos101.R1.H2.R2.H2.R1.H1`)

Every vertical line `L` carrying two distinct points of `S` with equal first coordinate `c`
equals `{x : ℝ² | x 0 = c}`. Hence distinct vertical four-point lines in `A` have pairwise
disjoint four-point intersections with `S`, giving `4 * V.card ≤ S.card`.
-/

namespace OMA.E101_R1_H2_R2_H2_R1_H1

open EuclideanGeometry
open scoped Classical

private lemma eq_of_vertical_mem {L₁ L₂ : AffineSubspace ℝ ℝ²}
    {p₁ q₁ p₂ q₂ r : ℝ²}
    (hL₁ : L₁ = line[ℝ, p₁, q₁]) (hL₂ : L₂ = line[ℝ, p₂, q₂])
    (hne₁ : p₁ ≠ q₁) (hvx₁ : p₁ 0 = q₁ 0)
    (hne₂ : p₂ ≠ q₂) (hvx₂ : p₂ 0 = q₂ 0)
    (hr₁ : r ∈ L₁) (hr₂ : r ∈ L₂) : L₁ = L₂ := by
  have hchar : ∀ (L : AffineSubspace ℝ ℝ²) (p q : ℝ²),
      L = line[ℝ, p, q] → p ≠ q → p 0 = q 0 →
      ∀ x : ℝ², x ∈ L ↔ x 0 = p 0 := by
    intro L p q hL hne hvx x
    rw [hL, mem_affineSpan_pair_iff_exists_lineMap_eq]
    constructor
    · rintro ⟨t, rfl⟩
      simp [AffineMap.lineMap_apply_module, hvx]
      ring
    · intro hx0
      have hy : q 1 - p 1 ≠ 0 := by
        intro h
        apply hne
        ext i
        fin_cases i
        · exact hvx
        · exact (sub_eq_zero.mp h).symm
      refine ⟨(x 1 - p 1) / (q 1 - p 1), ?_⟩
      ext i
      fin_cases i
      · simp [AffineMap.lineMap_apply_module, hvx, hx0]
        ring
      · simp [AffineMap.lineMap_apply_module]
        field_simp [hy]
        ring
  have hc₁ := hchar L₁ p₁ q₁ hL₁ hne₁ hvx₁
  have hc₂ := hchar L₂ p₂ q₂ hL₂ hne₂ hvx₂
  have h1 : r 0 = p₁ 0 := (hc₁ r).mp hr₁
  have h2 : r 0 = p₂ 0 := (hc₂ r).mp hr₂
  apply SetLike.ext
  intro x
  rw [hc₁, hc₂, ← h1, ← h2]

theorem vertical_four_lines_le : OMA.R_Erdos101_erdos_101_R1_H2_R2_H2_R1.H1 := by
  intro S A hA
  let V := A.filter (fun L => ∃ p ∈ S, ∃ q ∈ S, p ∈ L ∧ q ∈ L ∧ p ≠ q ∧ p 0 = q 0)
  let pts : AffineSubspace ℝ ℝ² → Finset ℝ² := fun L => S.filter (fun p => p ∈ L)
  have hcard4 : ∀ L ∈ V, (pts L).card = 4 := by
    intro L hL
    have hL4 := hA L (Finset.mem_filter.mp hL).1
    have heq : ((pts L : Finset ℝ²) : Set ℝ²) = (L : Set ℝ²) ∩ (S : Set ℝ²) := by
      ext p; simp [pts, and_comm]
    rw [← Set.ncard_coe_finset, heq]
    exact hL4.2
  have hdisj : (V : Set (AffineSubspace ℝ ℝ²)).PairwiseDisjoint pts := by
    intro L₁ hL₁ L₂ hL₂ hne
    change Disjoint (pts L₁) (pts L₂)
    rw [Finset.disjoint_left]
    intro r hr₁ hr₂
    apply hne
    obtain ⟨hA₁, p₁, _, q₁, _, hp₁, hq₁, hne₁, hvx₁⟩ := Finset.mem_filter.mp hL₁
    obtain ⟨hA₂, p₂, _, q₂, _, hp₂, hq₂, hne₂, hvx₂⟩ := Finset.mem_filter.mp hL₂
    obtain ⟨⟨a₁, _, b₁, _, _, hspan₁⟩, _⟩ := hA L₁ hA₁
    obtain ⟨⟨a₂, _, b₂, _, _, hspan₂⟩, _⟩ := hA L₂ hA₂
    have hL₁_eq : L₁ = line[ℝ, p₁, q₁] := by
      rw [← hspan₁] at hp₁ hq₁ ⊢
      exact (affineSpan_pair_eq_of_mem_of_mem_of_ne hp₁ hq₁ hne₁).symm
    have hL₂_eq : L₂ = line[ℝ, p₂, q₂] := by
      rw [← hspan₂] at hp₂ hq₂ ⊢
      exact (affineSpan_pair_eq_of_mem_of_mem_of_ne hp₂ hq₂ hne₂).symm
    exact eq_of_vertical_mem hL₁_eq hL₂_eq hne₁ hvx₁ hne₂ hvx₂
      (Finset.mem_filter.mp hr₁).2 (Finset.mem_filter.mp hr₂).2
  have hsub : V.biUnion pts ⊆ S := by
    intro p hp
    obtain ⟨L, _, hpL⟩ := Finset.mem_biUnion.mp hp
    exact (Finset.mem_filter.mp hpL).1
  calc
    4 * V.card = ∑ _L ∈ V, 4 := by simp [mul_comm]
    _ = ∑ L ∈ V, (pts L).card := Finset.sum_congr rfl (fun L hL => (hcard4 L hL).symm)
    _ = (V.biUnion pts).card := (Finset.card_biUnion hdisj).symm
    _ ≤ S.card := Finset.card_le_card hsub

end OMA.E101_R1_H2_R2_H2_R1_H1

theorem OMA.solution : OMA.R_Erdos101_erdos_101_R1_H2_R2_H2_R1.H1 :=
  OMA.E101_R1_H2_R2_H2_R1_H1.vertical_four_lines_le
