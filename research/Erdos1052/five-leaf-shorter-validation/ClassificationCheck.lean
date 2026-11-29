import Mathlib.Data.Nat.Prime.Defs
import Mathlib.Data.Fintype.Basic

/-! Exact classification replacement; the downstream product proof is not compiled here. -/

private lemma classify_lt_499 {q : ℕ} (hqlt : q < 499) (hp : q.Prime) (h5 : 5 ∣ q + 1)
    (honly : ∀ c : ℕ, c.Prime → c ≠ 2 → c ∣ q + 1 → c = 5) :
    q = 19 ∨ q = 79 ∨ q = 199 := by
  have hcases : ∀ q : Fin 499, 5 ∣ q.val + 1 → q.val.Prime →
      (∀ c : Fin 42, c.val.Prime → c.val ≠ 2 → c.val ∣ q.val + 1 → c.val = 5) →
      q.val = 19 ∨ q.val = 79 ∨ q.val = 199 := by
    decide +kernel
  exact hcases ⟨q, hqlt⟩ h5 hp (fun c hc hc2 hd => honly c hc hc2 hd)

#print axioms classify_lt_499
