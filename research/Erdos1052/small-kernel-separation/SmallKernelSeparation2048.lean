import Mathlib.Data.Nat.Totient
import Mathlib.GroupTheory.OrderOfElement
import Mathlib.Algebra.Order.BigOperators.GroupWithZero.Finset
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Push

namespace Erdos1052SmallKernel2048

-- The order argument adapts @stubbi's seed_prime_dvd_sub_one in PR #42322.
-- Working in the finite unit group avoids the stronger quadratic-residue step.
private theorem neg_one_of_seed {z a : ℕ} (hd : z ∣ 2 ^ a + 1) :
    (2 : ZMod z) ^ a = -1 := by
  have h0 : ((2 ^ a + 1 : ℕ) : ZMod z) = 0 :=
    (ZMod.natCast_eq_zero_iff _ _).mpr hd
  push_cast at h0
  exact eq_neg_of_add_eq_zero_left h0

private theorem neg_one_ne_one {z : ℕ} (hz : 2 < z) : (-1 : ZMod z) ≠ 1 := by
  intro h
  have htwo : (2 : ZMod z) = 0 := by linear_combination -h
  have hdiv : z ∣ 2 := (ZMod.natCast_eq_zero_iff 2 z).mp htwo
  have := Nat.le_of_dvd (by decide : 0 < 2) hdiv
  omega

theorem seed_mod_4096 {p a : ℕ} (hp : p.Prime) (hp2 : p ≠ 2)
    (ha : 2048 ∣ a) (hd : p ∣ 2 ^ a + 1) : p % 4096 = 1 := by
  let : NeZero p := ⟨hp.ne_zero⟩
  let : Fact (Nat.Prime 2) := ⟨Nat.prime_two⟩
  have hcop : Nat.Coprime 2 p := (hp.coprime_iff_not_dvd.mpr
    (fun h => hp2 ((Nat.prime_dvd_prime_iff_eq hp Nat.prime_two).mp h))).symm
  obtain ⟨u, rfl⟩ := ha
  let v : (ZMod p)ˣ := (ZMod.unitOfCoprime 2 hcop) ^ u
  have hnegative : (v : ZMod p) ^ (2 ^ 11) = -1 := by
    change ((2 : ZMod p) ^ u) ^ (2 ^ 11) = -1
    rw [← pow_mul, Nat.mul_comm u]
    exact neg_one_of_seed hd
  have hnot : v ^ (2 ^ 11) ≠ 1 := by
    intro h
    apply neg_one_ne_one (show 2 < p by have := hp.two_le; omega)
    calc
      (-1 : ZMod p) = (v : ZMod p) ^ (2 ^ 11) := hnegative.symm
      _ = 1 := by simpa using congrArg (fun w : (ZMod p)ˣ => (w : ZMod p)) h
  have hfin : v ^ (2 ^ (11 + 1)) = 1 := by
    apply Units.ext
    change (v : ZMod p) ^ (2 ^ (11 + 1)) = 1
    rw [pow_succ 2 11, pow_mul, hnegative]
    norm_num
  have hord := orderOf_eq_prime_pow hnot hfin
  have hcard := orderOf_dvd_card (x := v)
  rw [hord, ZMod.card_units_eq_totient p, Nat.totient_prime hp] at hcard
  have hdiv : 4096 ∣ p - 1 := by simpa using hcard
  have := hp.one_lt
  omega

-- Adapted from the merged parent Erdos1052C17.no_div.
private theorem no_div_odd_period {z a c t : ℕ} (hz : 2 < z) (ht : Odd t)
    (hperiod : (2 ^ c) ^ t % z = 1) (hc : c ∣ a)
    (hd : z ∣ 2 ^ a + 1) : False := by
  obtain ⟨k, rfl⟩ := hc
  have hnegative := neg_one_of_seed hd
  have hunit : ((2 : ZMod z) ^ c) ^ t = 1 := by
    have h0 : (((2 ^ c) ^ t : ℕ) : ZMod z) = ((1 : ℕ) : ZMod z) := by
      rw [ZMod.natCast_eq_natCast_iff', hperiod, Nat.mod_eq_of_lt (by omega)]
    push_cast at h0
    exact h0
  have hminus : ((2 : ZMod z) ^ (c * k)) ^ t = -1 := by
    rw [hnegative, ht.neg_one_pow]
  have hone : ((2 : ZMod z) ^ (c * k)) ^ t = 1 := by
    rw [← pow_mul, mul_right_comm, pow_mul, pow_mul, hunit, one_pow]
  exact neg_one_ne_one hz (hminus.symm.trans hone)

private theorem composite {p d : ℕ} (hp : p.Prime) (hd : 1 < d)
    (hlt : d < p) (hdiv : d ∣ p) : False :=
  (Nat.not_prime_of_dvd_of_lt hdiv hd hlt) hp

-- A small modular certificate: every evaluated exponent is at most21.
private theorem period_from_stages {z r16 r128 r2048 t : ℕ}
    (h16 : 2 ^ 16 % z = r16) (h128 : r16 ^ 8 % z = r128)
    (h2048 : r128 ^ 16 % z = r2048) (ht : r2048 ^ t % z = 1) :
    (2 ^ 2048) ^ t % z = 1 := by
  have h128' : 2 ^ 128 % z = r128 := by
    rw [show 128 = 16 * 8 from rfl, pow_mul, Nat.pow_mod, h16]
    exact h128
  have h2048' : 2 ^ 2048 % z = r2048 := by
    rw [show 2048 = 128 * 16 from rfl, pow_mul, Nat.pow_mod, h128']
    exact h2048
  rw [Nat.pow_mod, h2048']
  exact ht

theorem small_prime_not_seed {p a : ℕ} (hp : p.Prime) (hp2 : p ≠ 2)
    (ha : 2048 ∣ a) (hsmall : p < 87515) : ¬p ∣ 2 ^ a + 1 := by
  intro hd
  have hmod := seed_mod_4096 hp hp2 ha hd
  have hcases : p = 1 ∨ p = 4097 ∨ p = 8193 ∨ p = 12289 ∨ p = 16385 ∨
      p = 20481 ∨ p = 24577 ∨ p = 28673 ∨ p = 32769 ∨ p = 36865 ∨
      p = 40961 ∨ p = 45057 ∨ p = 49153 ∨ p = 53249 ∨ p = 57345 ∨
      p = 61441 ∨ p = 65537 ∨ p = 69633 ∨ p = 73729 ∨ p = 77825 ∨
      p = 81921 ∨ p = 86017 := by omega
  rcases hcases with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl
  · exact hp.ne_one rfl
  · exact composite hp (d := 17) (by decide) (by decide) (by decide)
  · exact composite hp (d := 3) (by decide) (by decide) (by decide)
  · exact no_div_odd_period (z := 12289) (c := 2048) (t := 3)
      (by decide) (by decide)
      (period_from_stages (r16 := 4091) (r128 := 6606) (r2048 := 6048)
        (by decide) (by decide) (by decide) (by decide)) ha hd
  · exact composite hp (d := 5) (by decide) (by decide) (by decide)
  · exact composite hp (d := 3) (by decide) (by decide) (by decide)
  · exact composite hp (d := 7) (by decide) (by decide) (by decide)
  · exact composite hp (d := 53) (by decide) (by decide) (by decide)
  · exact composite hp (d := 3) (by decide) (by decide) (by decide)
  · exact composite hp (d := 5) (by decide) (by decide) (by decide)
  · exact no_div_odd_period (z := 40961) (c := 2048) (t := 5)
      (by decide) (by decide)
      (period_from_stages (r16 := 24575) (r128 := 28871) (r2048 := 5114)
        (by decide) (by decide) (by decide) (by decide)) ha hd
  · exact composite hp (d := 3) (by decide) (by decide) (by decide)
  · exact composite hp (d := 13) (by decide) (by decide) (by decide)
  · exact composite hp (d := 7) (by decide) (by decide) (by decide)
  · exact composite hp (d := 3) (by decide) (by decide) (by decide)
  · exact no_div_odd_period (z := 61441) (c := 2048) (t := 5)
      (by decide) (by decide)
      (period_from_stages (r16 := 4095) (r128 := 26458) (r2048 := 49200)
        (by decide) (by decide) (by decide) (by decide)) ha hd
  · exact no_div_odd_period (z := 65537) (c := 2048) (t := 1)
      (by decide) (by decide)
      (period_from_stages (r16 := 65536) (r128 := 1) (r2048 := 1)
        (by decide) (by decide) (by decide) (by decide)) ha hd
  · exact composite hp (d := 3) (by decide) (by decide) (by decide)
  · exact composite hp (d := 17) (by decide) (by decide) (by decide)
  · exact composite hp (d := 5) (by decide) (by decide) (by decide)
  · exact composite hp (d := 3) (by decide) (by decide) (by decide)
  · exact no_div_odd_period (z := 86017) (c := 2048) (t := 21)
      (by decide) (by decide)
      (period_from_stages (r16 := 65536) (r128 := 46805) (r2048 := 51331)
        (by decide) (by decide) (by decide) (by decide)) ha hd

-- Specializes the product-majorization method in @ionut3836's note #192919
-- and @stubbi's finite_kernel_range to the new seven-element branch.
theorem exists_small (S : Finset ℕ) (hc : S.card ≤ 7)
    (hY : (2501 / 2500 : ℚ) < ∏ z ∈ S, (1 + 5 / (z : ℚ))) :
    ∃ z ∈ S, z < 87515 := by
  by_contra hn
  push Not at hn
  have major (z : ℕ) (hz : z ∈ S) : (1 : ℚ) + 5 / z ≤ 1 + 5 / 87515 := by
    have hzq : (87515 : ℚ) ≤ z := by exact_mod_cast hn z hz
    have hdiv : (5 : ℚ) / z ≤ 5 / 87515 := div_le_div_of_nonneg_left
      (by norm_num : (0 : ℚ) ≤ 5) (by norm_num : (0 : ℚ) < 87515) hzq
    simpa only [add_comm] using add_le_add_left hdiv 1
  have bound := Finset.prod_le_prod
    (fun (z : ℕ) (_ : z ∈ S) => show (0 : ℚ) ≤ 1 + 5 / z by positivity) major
  rw [Finset.prod_const] at bound
  have cap : (1 + 5 / 87515 : ℚ) ^ S.card ≤ (1 + 5 / 87515 : ℚ) ^ 7 :=
    pow_le_pow_right₀ (by norm_num) hc
  have arithmetic : (1 + 5 / 87515 : ℚ) ^ 7 ≤ 2501 / 2500 := by norm_num
  exact (not_lt_of_ge ((bound.trans cap).trans arithmetic)) hY

theorem exists_small_nonseed {a : ℕ} (S : Finset ℕ) (hc : S.card ≤ 7)
    (hS : ∀ z ∈ S, z.Prime ∧ z ≠ 2)
    (hY : (2501 / 2500 : ℚ) < ∏ z ∈ S, (1 + 5 / (z : ℚ)))
    (ha : 2048 ∣ a) :
    ∃ z ∈ S, z < 87515 ∧ ¬z ∣ 2 ^ a + 1 := by
  obtain ⟨z, hz, hsmall⟩ := exists_small S hc hY
  exact ⟨z, hz, hsmall, small_prime_not_seed (hS z hz).1 (hS z hz).2 ha hsmall⟩

end Erdos1052SmallKernel2048

#print axioms Erdos1052SmallKernel2048.seed_mod_4096
#print axioms Erdos1052SmallKernel2048.small_prime_not_seed
#print axioms Erdos1052SmallKernel2048.exists_small
#print axioms Erdos1052SmallKernel2048.exists_small_nonseed

