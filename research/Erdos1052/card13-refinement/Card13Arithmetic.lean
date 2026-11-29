import Mathlib.Data.Nat.Factorization.Basic
import Mathlib.Tactic.IntervalCases
import Mathlib.Tactic.NormNum.Prime
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace Erdos1052Card13Arithmetic

-- The factorization helpers are copied from the merged Erdos1052C9 source.
private theorem odd_prime_factor {m : ℕ} (hmo : Odd m) (hm1 : m ≠ 1) :
    ∃ r k : ℕ, r.Prime ∧ r ≠ 2 ∧ m = r * k ∧ 1 ≤ k := by
  have hm0 : 0 < m := hmo.pos
  refine ⟨m.minFac, m / m.minFac, Nat.minFac_prime hm1, fun h => ?_, ?_, ?_⟩
  · have := Nat.minFac_dvd m
    rw [h] at this
    exact (Nat.not_even_iff_odd.mpr hmo) (even_iff_two_dvd.mpr this)
  · exact (Nat.mul_div_cancel' (Nat.minFac_dvd m)).symm
  · exact Nat.div_pos (Nat.minFac_le hm0) (Nat.minFac_pos m)

private theorem split_odd {p c : ℕ} (hp : p.Prime) (hp2 : p ≠ 2)
    (hc : Nat.Coprime 2 c) (hd : c ∣ p + 1) :
    ∃ e m : ℕ, Odd m ∧ p + 1 = 2 * c * (2 ^ e * m) := by
  have h2 : 2 ∣ p + 1 := by
    rcases hp.eq_two_or_odd with h | h
    · exact absurd h hp2
    · omega
  obtain ⟨j, hj⟩ : 2 * c ∣ p + 1 := Nat.Coprime.mul_dvd_of_dvd_of_dvd hc h2 hd
  have hj0 : j ≠ 0 := by rintro rfl; omega
  obtain ⟨e, m, hmo, rfl⟩ := Nat.exists_eq_two_pow_mul_odd hj0
  exact ⟨e, m, hmo, hj⟩

theorem core_gap {q : ℕ}
    (h : (q + 1) * 386188542298030080 ≤ 2 * (q * 193171615906768485)) :
    2497 ≤ q := by omega

theorem member_floor {s z : ℕ} (h14 : 14 ≤ s) (hsize : s + 3 ≤ z)
    (h : ((z : ℚ) + 1) / ((z : ℚ) - 2 - s) ≤ 2101 / 2097) : 7927 ≤ z := by
  have hzq : (s : ℚ) + 3 ≤ z := by exact_mod_cast hsize
  have hs : (14 : ℚ) ≤ s := by exact_mod_cast h14
  rw [div_le_iff₀ (by linarith : (0 : ℚ) < z - 2 - s)] at h
  exact_mod_cast (show (7927 : ℚ) ≤ z by linarith only [h, hs])

-- Refines @CBaquero's checked19 in #42046 using the nine-prime core gap.
theorem nineteen_supplier {p : ℕ} (hp : p.Prime) (hfloor : 34959 ≤ p)
    (hd : 19 ∣ p + 1) (hsq : ¬19 * 19 ∣ p + 1)
    (allowed : ∀ r : ℕ, r.Prime → r ≠ 2 → r ∣ p + 1 →
      r = 19 ∨ r = 1783 ∨ 2497 ≤ r) : 94885 ≤ p := by
  by_contra hlt
  obtain ⟨e, m, hodd, hfac⟩ := split_odd hp (by omega) (by decide : Nat.Coprime 2 19) hd
  by_cases h1 : m = 1
  · subst m
    simp only [mul_one] at hfac
    have he1 : 2 ^ 9 < 2 ^ e := by norm_num; omega
    have he2 : 2 ^ e < 2 ^ 12 := by norm_num; omega
    have h1 := (Nat.pow_lt_pow_iff_right (by decide : 1 < 2)).mp he1
    have h2 := (Nat.pow_lt_pow_iff_right (by decide : 1 < 2)).mp he2
    have he : e = 10 ∨ e = 11 := by omega
    rcases he with rfl | rfl
    · norm_num at hfac
      obtain rfl : p = 38911 := by omega
      exact (Nat.not_prime_of_dvd_of_lt (by decide : 167 ∣ 38911)
        (by decide) (by decide)) hp
    · norm_num at hfac
      obtain rfl : p = 77823 := by omega
      exact (Nat.not_prime_of_dvd_of_lt (by decide : 3 ∣ 77823)
        (by decide) (by decide)) hp
  obtain ⟨r, j, hr, hr2, rfl, hj⟩ := odd_prime_factor hodd h1
  have hrd : r ∣ p + 1 := ⟨2 * 19 * 2 ^ e * j, by rw [hfac]; ring⟩
  let b := 2 ^ e * j
  have hb : 0 < b := Nat.mul_pos (Nat.two_pow_pos _) hj
  have hb' : p + 1 = 38 * (r * b) := by dsimp [b]; rw [hfac]; ring
  rcases allowed r hr hr2 hrd with rfl | rfl | hrlo
  · exact hsq ⟨2 * b, by rw [hb']; ring⟩
  · have hb1 : b = 1 := by
      by_contra hn
      have htwo := Nat.mul_le_mul_left 1783 (show 2 ≤ b by omega)
      omega
    rw [hb1, mul_one] at hb'
    obtain rfl : p = 67753 := by omega
    exact (Nat.not_prime_of_dvd_of_lt (by decide : 7 ∣ 67753)
      (by decide) (by decide)) hp
  · have hrb : r ≤ r * b := Nat.le_mul_of_pos_right r hb
    omega

theorem final_weight :
    (1048577 / 1048576 : ℚ) *
      ((4 / 3 * (6 / 5 * (20 / 19 * (94886 / 94884)))) *
        (8 / 7 * (224 / 223 * (1784 / 1783 * (228224 / 228222)))) *
        (32 / 31 * (992 / 991 * (7928 / 7927 * (1014656 / 1014654)))) * 1) *
      ((8192 / 8191 * (16382 / 16381 * (1048384 / 1048382))) * (32768 / 32767)) *
      ((1 + 1 / (2097 * 2100)) *
        (1 / (1 - (4 / 3 * (6300 / 6296) * (1 / 17 * (4 / 2097)))))) < 2 := by
  norm_num

#print axioms core_gap
#print axioms member_floor
#print axioms nineteen_supplier
#print axioms final_weight

end Erdos1052Card13Arithmetic
