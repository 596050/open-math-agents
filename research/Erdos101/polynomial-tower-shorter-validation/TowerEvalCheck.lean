import Mathlib.Algebra.MvPolynomial.Equiv
import Mathlib.Data.Real.Basic
import Mathlib.Tactic.FinCases

open MvPolynomial
open scoped Classical

private noncomputable def towerEquiv :=
  (finSuccEquiv ℝ 1).trans (Polynomial.mapAlgEquiv (uniqueAlgEquiv ℝ (Fin 1)))

private lemma tower_eval (Q : MvPolynomial (Fin 2) ℝ) (x y : ℝ) :
    ((towerEquiv Q).map (Polynomial.evalRingHom x)).eval y = eval (![y,x] : Fin 2 → ℝ) Q := by
  have h : (Polynomial.evalRingHom x).comp (uniqueAlgEquiv ℝ (Fin 1)).toRingHom =
      eval (fun _ : Fin 1 => x) := by
    apply RingHom.ext
    intro f
    exact eval₂_const_uniqueAlgEquiv
  change Polynomial.eval y (Polynomial.map (Polynomial.evalRingHom x)
    (Polynomial.map (uniqueAlgEquiv ℝ (Fin 1)).toRingHom (finSuccEquiv ℝ 1 Q))) = _
  rw [Polynomial.map_map, h, ← eval_eq_eval_mv_eval']
  have hv : (Fin.cons y (fun _ : Fin 1 => x) : Fin 2 → ℝ) = ![y,x] := by
    funext i
    fin_cases i <;> rfl
  rw [hv]


#print axioms tower_eval
