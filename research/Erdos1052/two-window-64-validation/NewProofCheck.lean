import Mathlib.Data.Rat.Cast.Order
import Mathlib.Data.Fintype.BigOperators
import Mathlib.Algebra.Order.BigOperators.GroupWithZero.Finset
import Mathlib.Data.Nat.Prime.Basic
import Mathlib.Algebra.Ring.GeomSum
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Ring

namespace R3NewProofCheck

private theorem pair_budget (S : Finset ℕ) (hpos : ∀ z ∈ S, 0 < z)
    (hY : ∏ z ∈ S, (1 + 5 / (z : ℚ)) ≤ 5001 / 5000)
    {p z : ℕ} (hp : p ∈ S) (hz : z ∈ S) (hne : p ≠ z) :
    25000 * (p + z + 5) ≤ p * z := by
  have hpq : (0 : ℚ) < p := by exact_mod_cast hpos p hp
  have hzq : (0 : ℚ) < z := by exact_mod_cast hpos z hz
  have hpair : (1 + 5 / (p : ℚ)) * (1 + 5 / (z : ℚ)) ≤ 5001 / 5000 := by
    calc
      _ = ∏ x ∈ ({p, z} : Finset ℕ), (1 + 5 / (x : ℚ)) := by simp [hne]
      _ ≤ ∏ x ∈ S, (1 + 5 / (x : ℚ)) :=
        Finset.prod_le_prod_of_subset_of_one_le
          (Finset.insert_subset_iff.mpr ⟨hp, Finset.singleton_subset_iff.mpr hz⟩)
          (fun x _ => by positivity)
          (fun x _ _ => le_add_of_nonneg_right (by positivity))
      _ ≤ _ := hY
  have he : (1 + 5 / (p : ℚ)) * (1 + 5 / (z : ℚ)) =
      ((p : ℚ) + 5) * ((z : ℚ) + 5) / ((p : ℚ) * z) := by
    field_simp
  rw [he, div_le_iff₀ (mul_pos hpq hzq)] at hpair
  have hb : (25000 : ℚ) * ((p : ℚ) + z + 5) ≤ (p : ℚ) * z := by nlinarith
  exact_mod_cast hb

private theorem floor65537 (S : Finset ℕ)
    (hpos : ∀ z ∈ S, 0 < z)
    (hY : ∏ z ∈ S, (1 + 5 / (z : ℚ)) ≤ 5001 / 5000)
    (h65537 : 65537 ∈ S) : ∀ z ∈ S, 40422 ≤ z := by
  intro z hz
  by_cases he : z = 65537
  · omega
  · have hb := pair_budget S hpos hY h65537 hz (Ne.symm he)
    omega

private theorem residual65537 (S : Finset ℕ)
    (hY : ∏ z ∈ S, (1 + 5 / (z : ℚ)) ≤ 5001 / 5000)
    (h65537 : 65537 ∈ S) :
    ∏ z ∈ S.erase 65537, (1 + 5 / (z : ℚ)) ≤ 327750537 / 327710000 := by
  rw [← Finset.mul_prod_erase S (fun z => 1 + 5 / (z : ℚ)) h65537] at hY
  norm_num at hY ⊢
  linarith

private theorem smallKernel65537 (S : Finset ℕ)
    (hpos : ∀ z ∈ S, 0 < z)
    (hY : ∏ z ∈ S, (1 + 5 / (z : ℚ)) ≤ 5001 / 5000)
    (h65537 : 65537 ∈ S)
    {x y : ℕ} (hx : x ∈ S) (hxB : x ≤ 63472)
    (hy : y ∈ S) (hyB : y ≤ 63472) : x = y := by
  by_contra hne
  have hxT : x ∈ S.erase 65537 := Finset.mem_erase.mpr ⟨by omega, hx⟩
  have hyT : y ∈ S.erase 65537 := Finset.mem_erase.mpr ⟨by omega, hy⟩
  have hpair : (1 + 5 / (x : ℚ)) * (1 + 5 / (y : ℚ)) ≤
      327750537 / 327710000 := by
    calc
      _ = ∏ z ∈ ({x, y} : Finset ℕ), (1 + 5 / (z : ℚ)) := by simp [hne]
      _ ≤ ∏ z ∈ S.erase 65537, (1 + 5 / (z : ℚ)) :=
        Finset.prod_le_prod_of_subset_of_one_le
          (Finset.insert_subset_iff.mpr ⟨hxT, Finset.singleton_subset_iff.mpr hyT⟩)
          (fun z _ => by positivity)
          (fun z _ _ => le_add_of_nonneg_right (by positivity))
      _ ≤ _ := residual65537 S hY h65537
  have hxq : (0 : ℚ) < x := by exact_mod_cast hpos x hx
  have hyq : (0 : ℚ) < y := by exact_mod_cast hpos y hy
  have hxBq : (x : ℚ) ≤ 63472 := by exact_mod_cast hxB
  have hyBq : (y : ℚ) ≤ 63472 := by exact_mod_cast hyB
  have hfx : (1 + 5 / 63472 : ℚ) ≤ 1 + 5 / (x : ℚ) := by
    have := div_le_div_of_nonneg_left (show (0 : ℚ) ≤ 5 by norm_num) hxq hxBq
    linarith only [this]
  have hfy : (1 + 5 / 63472 : ℚ) ≤ 1 + 5 / (y : ℚ) := by
    have := div_le_div_of_nonneg_left (show (0 : ℚ) ≤ 5 by norm_num) hyq hyBq
    linarith only [this]
  have hlow := mul_le_mul hfx hfy (by norm_num : (0 : ℚ) ≤ 1 + 5 / 63472)
    (by positivity : (0 : ℚ) ≤ 1 + 5 / (x : ℚ))
  have hcontra := hlow.trans hpair
  norm_num at hcontra

private theorem liftTest {b d e q : ℕ} (hr : e % (2 * d) = d)
    (hq : q ∣ b ^ d + 1) : q ∣ b ^ e + 1 := by
  have he : e = d * (2 * (e / (2 * d)) + 1) := by
    have hh := Nat.div_add_mod e (2 * d)
    rw [hr] at hh
    nlinarith only [hh]
  have ht := Odd.nat_add_dvd_pow_add_pow (b ^ d) 1
    (n := 2 * (e / (2 * d)) + 1) ⟨_, rfl⟩
  rw [one_pow, ← pow_mul, ← he] at ht
  exact hq.trans ht

private theorem prime65537 : Nat.Prime 65537 := by
  refine Nat.prime_def_le_sqrt.mpr ⟨by decide, ?_⟩
  have cert : ∀ d : Fin 257, 2 ≤ (d : ℕ) → ¬ (d : ℕ) ∣ 65537 := by decide +kernel
  intro d hd hds
  exact cert ⟨d, lt_of_le_of_lt hds (Nat.sqrt_lt.mpr (by decide))⟩ hd

/-- A Fermat divisor outside the repeated kernel would be a simple prime whose
successor contains the forbidden square 3*3. -/
private theorem mem65537 {m : ℕ} {S P : Finset ℕ}
    (hge : ∀ z ∈ S, 25000 ≤ z)
    (fromTwo : ∀ c : ℕ, c.Prime → c ≠ 2 → c ∉ S → c ∣ 2 ^ m + 1 → c ∈ P)
    (sq : ∀ c : ℕ, c.Prime → c ≠ 2 → c ∉ S → ∀ p ∈ P, ¬ c * c ∣ p + 1)
    (hm : m % 32 = 16) : 65537 ∈ S := by
  by_contra hs
  have hp : 65537 ∈ P := fromTwo 65537 prime65537 (by decide) hs
    (liftTest (d := 16) hm (by decide))
  exact sq 3 (by decide) (by decide)
    (fun h => (by decide : ¬ 25000 ≤ 3) (hge 3 h)) 65537 hp (by decide)

/-- With the distinguished repeated prime present, the classified window is unique. -/
private theorem singleWindow65537 {n : ℕ} {S : Finset ℕ}
    (hge : ∀ z ∈ S, 25000 ≤ z)
    (thin : ∏ z ∈ S, (1+5/(z:ℚ)) ≤ 5001/5000)
    (h65537 : 65537 ∈ S)
    (shape : ∀ q, ((19423 < q ∧ Nat.Prime q ∧ q ∣ n ∧ ¬ q ^ 2 ∣ n) ∧ q < 126943) → ∃ z ∈ S, z ≤ 63472 ∧ ((q+1 = 2*z ∧ z%3 = 1) ∨ (q+1 = 4*z ∧ z%3 = 2) ∨
      (q+3 = 4*z ∧ z%3 = 1 ∧ (19423 < (2*z-1) ∧ Nat.Prime (2*z-1) ∧ (2*z-1) ∣ n ∧ ¬ (2*z-1) ^ 2 ∣ n))))
    {a b : ℕ}
    (ha : ((19423 < a ∧ Nat.Prime a ∧ a ∣ n ∧ ¬ a ^ 2 ∣ n) ∧ a < 126943))
    (hb : ((19423 < b ∧ Nat.Prime b ∧ b ∣ n ∧ ¬ b ^ 2 ∣ n) ∧ b < 126943)) : a = b := by
  have pos : ∀ z ∈ S, 0 < z := fun z hz => lt_of_lt_of_le (by decide) (hge z hz)
  obtain ⟨x, hx, hxB, hax⟩ := shape a ha
  obtain ⟨y, hy, hyB, hby⟩ := shape b hb
  have hxlo := floor65537 S pos thin h65537 x hx
  have hylo := floor65537 S pos thin h65537 y hy
  have ea : a + 1 = 2 * x := by have := ha.2; omega
  have eb : b + 1 = 2 * y := by have := hb.2; omega
  have := smallKernel65537 S pos thin h65537 hx hxB hy hyB
  omega


private theorem high_of_residues {a : ℕ}
    (h16 : 16 ∣ a) (h32 : a % 64 ≠ 32) (hn16 : a % 32 ≠ 16) : 64 ∣ a := by
  omega

theorem high_of_two_window {n m : ℕ} {S P : Finset ℕ}
    (hge : ∀ z ∈ S, 25000 ≤ z)
    (thin : ∏ z ∈ S, (1+5/(z:ℚ)) ≤ 5001/5000)
    (fromTwo : ∀ c : ℕ, c.Prime → c ≠ 2 → c ∉ S → c ∣ 2 ^ m + 1 → c ∈ P)
    (sq : ∀ c : ℕ, c.Prime → c ≠ 2 → c ∉ S → ∀ p ∈ P, ¬ c * c ∣ p + 1)
    (h16 : 16 ∣ m) (h32 : m % 64 ≠ 32)
    (shape : ∀ q, ((19423 < q ∧ Nat.Prime q ∧ q ∣ n ∧ ¬ q ^ 2 ∣ n) ∧ q < 126943) → ∃ z ∈ S, z ≤ 63472 ∧ ((q+1 = 2*z ∧ z%3 = 1) ∨ (q+1 = 4*z ∧ z%3 = 2) ∨
      (q+3 = 4*z ∧ z%3 = 1 ∧ (19423 < (2*z-1) ∧ Nat.Prime (2*z-1) ∧ (2*z-1) ∣ n ∧ ¬ (2*z-1) ^ 2 ∣ n))))
    {a b : ℕ}
    (ha : ((19423 < a ∧ Nat.Prime a ∧ a ∣ n ∧ ¬ a ^ 2 ∣ n) ∧ a < 126943))
    (hb : ((19423 < b ∧ Nat.Prime b ∧ b ∣ n ∧ ¬ b ^ 2 ∣ n) ∧ b < 126943))
    (ab : a < b) : 64 ∣ m := by
  have hn16 : m % 32 ≠ 16 := by
    intro hm
    have hs65537 := mem65537 hge fromTwo sq hm
    exact (ne_of_lt ab) (singleWindow65537 hge thin hs65537 shape ha hb)
  exact high_of_residues h16 h32 hn16

#print axioms pair_budget
#print axioms floor65537
#print axioms residual65537
#print axioms smallKernel65537
#print axioms liftTest
#print axioms prime65537
#print axioms mem65537
#print axioms singleWindow65537
#print axioms high_of_residues
#print axioms high_of_two_window

end R3NewProofCheck
