import Mathlib.NumberTheory.Multiplicity
import Mathlib.Algebra.CharP.Lemmas
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Push
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Data.Rat.Defs
import Mathlib.Data.ZMod.Basic
import Mathlib.Tactic.Ring
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.ReduceModChar

/-!
# Five reserved successors sharpen a seed-prime multiplicity bound

The new lemmas below prove a kernel-cardinality cap of 119 and reserve five
specific primes outside the residue-two seed factors. Together with the
credited layer-counting argument, this gives v_r(m) <= 113 for every prime
r congruent to 2 modulo 3 dividing 2^m + 1, under the explicit assumptions.

Credit for copied support:
* @adammcarter: exists_prime_mod3 in reduction Erdos1052.erdos_1052.R1.H2.R1.
* @Rexarrior: the fresh-layer and layer-counting lemmas in PR43523,
  head 0fe7f2da8a4cf994c159e89ba84b58d29249aa06.
The support proofs are retained, with local namespace references and a short
Frobenius replacement for the two uses of ZMod.pow_card_pow.

Application sources: @AlfredMelson, PR41447, supplies the successor primality
certificates and four applicable repeatedness arguments; @jaredsaintaubin,
PR39881, supplies the component-collision lemma for the fifth factor in the
19423 branch. Membership of all five successors and seed-factor forcing are
explicit hypotheses here. This file does not prove that UPN adapter or a
uniform upper bound on m. See FermatSuccessorCounting.md for precise scope.
-/

open scoped BigOperators

namespace OMA.FermatSuccessorCounting.Support

theorem prime_power_frobenius {r k : ℕ} [Fact r.Prime] (x : ZMod r) :
    x ^ r ^ k = x := by
  have h := map_natCast (iterateFrobenius (ZMod r) r k) x.val
  change ((x.val : ZMod r) ^ r ^ k) = (x.val : ZMod r) at h
  simpa only [ZMod.natCast_zmod_val] using h

theorem exists_prime_mod3 : ∀ N : ℕ, N % 3 = 2 → ∃ p, p.Prime ∧ p ∣ N ∧ p % 3 = 2 := by
  intro N
  induction N using Nat.strong_induction_on with
  | _ N ih =>
    intro hN
    have hN1 : N ≠ 1 := by omega
    have hq := Nat.minFac_prime hN1
    have hqd := Nat.minFac_dvd N
    have h3 : N.minFac % 3 ≠ 0 := by
      intro h
      have : 3 ∣ N := (Nat.dvd_of_mod_eq_zero h).trans hqd
      omega
    by_cases h2 : N.minFac % 3 = 2
    · exact ⟨_, hq, hqd, h2⟩
    · have h1 : N.minFac % 3 = 1 := by omega
      obtain ⟨k, hk⟩ := hqd
      have hk2 : k % 3 = 2 := by
        have : (N.minFac * k) % 3 = 2 := by rw [← hk]; exact hN
        rw [Nat.mul_mod, h1] at this
        omega
      have hklt : k < N := by
        have := hq.two_le
        have hk0 : 0 < k := by omega
        calc k < N.minFac * k := by nlinarith
          _ = N := hk.symm
      obtain ⟨p, hp, hpd, hp2⟩ := ih k hklt hk2
      exact ⟨p, hp, hpd.trans (Dvd.intro_left _ hk.symm), hp2⟩

theorem erdos1052_fresh_layer_general {r x : ℕ} (hr : r.Prime) (hro : Odd r)
    (hr3 : r % 3 = 2) (hx3 : x % 3 = 1) (hrx : r ∣ x + 1) :
    ∃ q : ℕ, q.Prime ∧ q ≠ r ∧ q % 3 = 2 ∧ q ∣ (x ^ r + 1) ∧ ¬ q ∣ (x + 1) := by
  let : Fact r.Prime := ⟨hr⟩
  have hnrx : ¬ r ∣ x := by
    intro h
    exact hr.ne_one (Nat.dvd_one.mp ((Nat.dvd_add_right h).mp hrx))
  obtain ⟨m, hm⟩ : x + 1 ∣ x ^ r + 1 := by
    simpa only [one_pow] using hro.nat_add_dvd_pow_add_pow x 1
  have hm0 : m ≠ 0 := by
    intro h
    simp [h] at hm
  have hmval : padicValNat r m = 1 := by
    have h : padicValNat r (x ^ r + 1) = padicValNat r (x + 1) + 1 := by
      simpa only [one_pow, padicValNat_self] using
        (padicValNat.pow_add_pow (p := r) (x := x) (y := 1) hro hrx hnrx hro)
    rw [hm, padicValNat.mul (Nat.succ_ne_zero x) hm0] at h
    exact Nat.add_left_cancel h
  obtain ⟨k, hk⟩ : r ∣ m :=
    (dvd_iff_padicValNat_ne_zero hm0).mpr (hmval.trans_ne (by decide))
  have hk0 : k ≠ 0 := by
    intro h
    exact hm0 (by simp [hk, h])
  have hkn : ¬ r ∣ k := by
    rw [hk, padicValNat.mul hr.ne_zero hk0, padicValNat_self] at hmval
    exact mt (one_le_padicValNat_of_dvd hk0) (by omega)
  have hxmod : x ≡ 1 [MOD 3] := hx3
  have hv3 : (x ^ r + 1) % 3 = 2 := by
    have h := (hxmod.pow r).add (Nat.ModEq.refl 1)
    rw [one_pow] at h
    exact h
  have hbase3 : (x + 1) % 3 = 2 := hxmod.add (Nat.ModEq.refl 1)
  have hm3 : m % 3 = 1 := by
    rw [hm, Nat.mul_mod (x + 1) m 3, hbase3] at hv3
    omega
  have hk3 : k % 3 = 2 := by
    rw [hk, Nat.mul_mod r k 3, hr3] at hm3
    omega
  obtain ⟨q, hq, hqk, hq3⟩ := OMA.FermatSuccessorCounting.Support.exists_prime_mod3 k hk3
  have hqne : q ≠ r := by
    rintro rfl
    exact hkn hqk
  have hqm : q ∣ m := hk ▸ dvd_mul_of_dvd_right hqk r
  refine ⟨q, hq, hqne, hq3, hm ▸ dvd_mul_of_dvd_right hqm (x + 1), ?_⟩
  intro hqx
  let s : ℤ := ∑ j ∈ Finset.range r, (x : ℤ) ^ j * (-1 : ℤ) ^ (r - 1 - j)
  have hs : s * ((x : ℤ) + 1) = (x : ℤ) ^ r + 1 := by
    simpa only [s, sub_neg_eq_add, Odd.neg_pow hro, one_pow] using geom_sum₂_mul (x : ℤ) (-1) r
  have hmZ : (x : ℤ) ^ r + 1 = ((x : ℤ) + 1) * (m : ℤ) := by exact_mod_cast hm
  have hsm : s = (m : ℤ) := by
    apply mul_right_cancel₀ (show (x : ℤ) + 1 ≠ 0 by positivity)
    rw [hs, hmZ, mul_comm]
  have hqZ : (q : ℤ) ∣ (x : ℤ) - (-1 : ℤ) := by
    rw [sub_neg_eq_add]
    exact_mod_cast hqx
  have hqs : (q : ℤ) ∣ s := by
    rw [hsm]
    exact_mod_cast hqm
  have hqr := (dvd_geom_sum₂_iff_of_dvd_sub (n := r) hqZ).mp hqs
  have he : Even (r - 1) := by
    obtain ⟨a, ha⟩ := hro
    exact ⟨a, by omega⟩
  rw [he.neg_one_pow, mul_one] at hqr
  exact hqne ((Nat.prime_dvd_prime_iff_eq hq hr).mp (by exact_mod_cast hqr))

theorem general_layer_count {m r : ℕ} {S : Finset ℕ} (hm : m % 32 = 16)
    (hr : r.Prime) (hrOdd : Odd r) (hr3 : r % 3 = 2) (hrd : r ∣ 2 ^ m + 1)
    (hforce : ∀ q : ℕ, q.Prime → q % 3 = 2 → q ∣ 2 ^ m + 1 → q ∈ S)
    (hlayer : ∀ x r : ℕ, r.Prime → Odd r → r % 3 = 2 → x % 3 = 1 →
      r ∣ x + 1 → ∃ q : ℕ, q.Prime ∧ q ≠ r ∧ q % 3 = 2 ∧
        q ∣ x ^ r + 1 ∧ ¬ q ∣ x + 1) :
    padicValNat r m < S.card := by
  classical
  let k := padicValNat r m
  obtain ⟨u, hu⟩ : r ^ k ∣ m := pow_padicValNat_dvd
  have hmEven : Even m := Nat.even_iff.mpr (by omega)
  have huEven : Even u := by
    rw [hu, Nat.even_mul] at hmEven
    exact hmEven.resolve_left (Nat.not_even_iff_odd.mpr (hrOdd.pow (n := k)))
  let a (i : ℕ) := u * r ^ i
  have ha_succ (i : ℕ) : a (i + 1) = a i * r := by
    dsimp [a]
    rw [pow_succ, mul_assoc]
  have hlevel_m (i : ℕ) (hi : i ≤ k) : 2 ^ a i + 1 ∣ 2 ^ m + 1 := by
    have ha : m = a i * r ^ (k - i) := by
      calc
        m = r ^ k * u := hu
        _ = u * (r ^ i * r ^ (k - i)) := by
          rw [← pow_add, Nat.add_sub_of_le hi, mul_comm]
        _ = a i * r ^ (k - i) := by rw [mul_assoc]
    rw [ha, pow_mul (2 : ℕ) (a i) (r ^ (k - i))]
    simpa using (hrOdd.pow (n := k - i)).nat_add_dvd_pow_add_pow (2 ^ a i) 1
  have hlevel_succ (i : ℕ) : 2 ^ a i + 1 ∣ 2 ^ a (i + 1) + 1 := by
    rw [ha_succ, pow_mul (2 : ℕ) (a i) r]
    simpa using hrOdd.nat_add_dvd_pow_add_pow (2 ^ a i) 1
  let : Fact r.Prime := ⟨hr⟩
  have hzero : (2 : ZMod r) ^ u + 1 = 0 := by
    have hz := (ZMod.natCast_eq_zero_iff _ r).mpr hrd
    push_cast at hz
    rw [hu, mul_comm (r ^ k) u, pow_mul, prime_power_frobenius] at hz
    exact hz
  have hbase (i : ℕ) : r ∣ 2 ^ a i + 1 := by
    apply (ZMod.natCast_eq_zero_iff _ r).mp
    push_cast
    dsimp [a]
    rw [pow_mul, prime_power_frobenius]
    exact hzero
  have hmod (i : ℕ) : 2 ^ a i % 3 = 1 := by
    have hEven : Even (a i) := huEven.mul_right _
    obtain ⟨j, hj⟩ := hEven.two_dvd
    rw [hj, pow_mul]
    change 4 ^ j ≡ 1 [MOD 3]
    simpa using (show 4 ≡ 1 [MOD 3] by decide).pow j
  let T (i : ℕ) := S.filter (fun q => q ∣ 2 ^ a i + 1)
  have hcard (i : ℕ) (hi : i ≤ k) : i + 1 ≤ (T i).card := by
    induction i with
    | zero =>
      have hmem : r ∈ T 0 := Finset.mem_filter.mpr ⟨hforce r hr hr3 hrd, hbase 0⟩
      exact Finset.card_pos.mpr ⟨_, hmem⟩
    | succ i ih =>
      obtain ⟨q, hq, _, hq3, hqnext, hqprev⟩ :=
        hlayer (2 ^ a i) r hr hrOdd hr3 (hmod i) (hbase i)
      have hqdiv : q ∣ 2 ^ a (i + 1) + 1 := by
        rwa [ha_succ, pow_mul]
      have hqS := hforce q hq hq3 (hqdiv.trans (hlevel_m (i + 1) hi))
      have hqT : q ∈ T (i + 1) := Finset.mem_filter.mpr ⟨hqS, hqdiv⟩
      have hqnot : q ∉ T i := fun h => hqprev (Finset.mem_filter.mp h).2
      have hsub : insert q (T i) ⊆ T (i + 1) := by
        intro p hp
        rcases Finset.mem_insert.mp hp with rfl | hp
        · exact hqT
        · obtain ⟨hpS, hpd⟩ := Finset.mem_filter.mp hp
          exact Finset.mem_filter.mpr ⟨hpS, hpd.trans (hlevel_succ i)⟩
      have hle := Finset.card_le_card hsub
      rw [Finset.card_insert_of_notMem hqnot] at hle
      exact (Nat.add_le_add_right (ih (Nat.le_of_succ_le hi)) 1).trans hle
  exact (hcard k le_rfl).trans (Finset.card_le_card (Finset.filter_subset _ _))

end OMA.FermatSuccessorCounting.Support

namespace OMA.FermatSuccessorCounting

theorem card_le_119 {S : Finset ℕ}
    (h65537 : 65537 ∈ S) (h4365089 : 4365089 ∈ S) (h58689313 : 58689313 ∈ S)
    (hsize : ∀ z ∈ S, S.card + 3 ≤ z)
    (hprod : ∏ z ∈ S, (((z : ℚ) + 1) / ((z : ℚ) - 2 - (S.card : ℚ))) ≤
      2101 / 2097) : S.card ≤ 119 := by
  classical
  by_contra hnot
  have hlarge : 120 ≤ S.card := by omega
  let f (z : ℕ) : ℚ := ((z : ℚ) + 1) / ((z : ℚ) - 2 - (S.card : ℚ))
  let T : Finset ℕ := {65537, 4365089, 58689313}
  have hTS : T ⊆ S := by
    intro z hz
    simp only [T, Finset.mem_insert, Finset.mem_singleton] at hz
    rcases hz with rfl | rfl | rfl <;> assumption
  have hden (z : ℕ) (hz : z ∈ S) : 0 < (z : ℚ) - 2 - (S.card : ℚ) := by
    have hc : (S.card : ℚ) + 3 ≤ z := by exact_mod_cast hsize z hz
    linarith
  have hone (z : ℕ) (hz : z ∈ S) : 1 ≤ f z := by
    apply (le_div_iff₀ (hden z hz)).mpr
    have hc : (0 : ℚ) ≤ S.card := Nat.cast_nonneg _
    linarith
  have hsub : (∏ z ∈ T, f z) ≤ ∏ z ∈ S, f z :=
    Finset.prod_le_prod_of_subset_of_one_le hTS
      (fun z hz => (by norm_num : (0 : ℚ) ≤ 1).trans (hone z (hTS hz)))
      (fun z hz _ => hone z hz)
  have hlower (z : ℕ) (hz : z ∈ T) :
      ((z : ℚ) + 1) / ((z : ℚ) - 122) ≤ f z := by
    have hzbig : 122 < z := by
      simp only [T, Finset.mem_insert, Finset.mem_singleton] at hz
      rcases hz with rfl | rfl | rfl <;> norm_num
    have hzq : (122 : ℚ) < z := by exact_mod_cast hzbig
    have hc : (120 : ℚ) ≤ S.card := by exact_mod_cast hlarge
    apply (div_le_div_iff₀ (by linarith) (hden z (hTS hz))).mpr
    have hnn := mul_nonneg (show (0 : ℚ) ≤ (z : ℚ) + 1 by positivity)
      (show 0 ≤ (S.card : ℚ) - 120 by linarith)
    nlinarith
  have hlow : (∏ z ∈ T, (((z : ℚ) + 1) / ((z : ℚ) - 122))) ≤
      ∏ z ∈ T, f z := by
    apply Finset.prod_le_prod
    · intro z hz
      have hzbig : 122 < z := by
        simp only [T, Finset.mem_insert, Finset.mem_singleton] at hz
        rcases hz with rfl | rfl | rfl <;> norm_num
      have hzq : (122 : ℚ) < z := by exact_mod_cast hzbig
      exact div_nonneg (by positivity) (by linarith)
    · exact hlower
  have hbound := hlow.trans (hsub.trans hprod)
  norm_num [T] at hbound

theorem not_dvd_seed_of_odd_period {q t m : ℕ} (hq : 2 < q)
    (ht : Odd t) (hm : 16 ∣ m)
    (hperiod : ((2 : ZMod q) ^ 16) ^ t = 1) : ¬ q ∣ 2 ^ m + 1 := by
  obtain ⟨u, rfl⟩ := hm
  intro hd
  have hneg : (2 : ZMod q) ^ (16 * u) = -1 := by
    have hz := (ZMod.natCast_eq_zero_iff (2 ^ (16 * u) + 1) q).mpr hd
    push_cast at hz
    exact eq_neg_of_add_eq_zero_left hz
  have hone : ((2 : ZMod q) ^ (16 * u)) ^ t = 1 := by
    calc
      _ = (((2 : ZMod q) ^ 16) ^ t) ^ u := by
        simp only [← pow_mul]
        congr 1
        ring
      _ = 1 := by rw [hperiod, one_pow]
  rw [hneg, ht.neg_one_pow] at hone
  have hzero : (2 : ZMod q) = 0 := by linear_combination -hone
  have hqd := (ZMod.natCast_eq_zero_iff 2 q).mp hzero
  exact (not_le_of_gt hq) (Nat.le_of_dvd (by decide : 0 < 2) hqd)

theorem nonseed4365089 {m : ℕ} (hm : 16 ∣ m) : ¬ 4365089 ∣ 2 ^ m + 1 := by
  apply not_dvd_seed_of_odd_period (t := 136409) (by norm_num) (by decide) hm
  rw [← pow_mul]
  reduce_mod_char

theorem nonseed7941317009635833532183463618657 {m : ℕ} (hm : 16 ∣ m) :
    ¬ 7941317009635833532183463618657 ∣ 2 ^ m + 1 := by
  apply not_dvd_seed_of_odd_period (t := 248166156551119797880733238083)
    (by norm_num) (by decide) hm
  rw [← pow_mul]
  reduce_mod_char

def successorPrimes : Finset ℕ :=
  {4365089, 58689313, 38899171806337, 731762088686190817,
    7941317009635833532183463618657}

theorem successorPrimes_card : successorPrimes.card = 5 := by
  norm_num [successorPrimes]

theorem seed_not_mem_successorPrimes {m q : ℕ} (hm : 16 ∣ m)
    (hq3 : q % 3 = 2) (hqd : q ∣ 2 ^ m + 1) : q ∉ successorPrimes := by
  intro hq
  simp only [successorPrimes, Finset.mem_insert, Finset.mem_singleton] at hq
  rcases hq with rfl | rfl | rfl | rfl | rfl
  · exact nonseed4365089 hm hqd
  · norm_num at hq3
  · norm_num at hq3
  · norm_num at hq3
  · exact nonseed7941317009635833532183463618657 hm hqd

theorem layer_count_with_five_reserved {m r : ℕ} {S : Finset ℕ}
    (hm : m % 32 = 16) (hr : r.Prime) (hr3 : r % 3 = 2)
    (hrd : r ∣ 2 ^ m + 1)
    (hforce : ∀ q : ℕ, q.Prime → q % 3 = 2 → q ∣ 2 ^ m + 1 → q ∈ S)
    (hreserved : successorPrimes ⊆ S) : padicValNat r m + 6 ≤ S.card := by
  classical
  have hm16 : 16 ∣ m := by omega
  have hr2 : r ≠ 2 := by
    rintro rfl
    have hpow : 2 ∣ 2 ^ m := dvd_pow_self 2 (by omega)
    have hbad := (Nat.dvd_add_right hpow).mp hrd
    norm_num at hbad
  let T := S \ successorPrimes
  have hforceT (q : ℕ) (hq : q.Prime) (hq3 : q % 3 = 2)
      (hqd : q ∣ 2 ^ m + 1) : q ∈ T :=
    Finset.mem_sdiff.mpr ⟨hforce q hq hq3 hqd,
      seed_not_mem_successorPrimes hm16 hq3 hqd⟩
  have hcount := Support.general_layer_count hm hr (hr.odd_of_ne_two hr2) hr3 hrd
    hforceT (fun _ _ => Support.erdos1052_fresh_layer_general)
  have hcard : T.card + 5 = S.card := by
    simpa only [T, successorPrimes_card] using
      Finset.card_sdiff_add_card_eq_card hreserved
  omega

theorem seed_multiplicity_le_113 {m r : ℕ} {S : Finset ℕ}
    (hm : m % 32 = 16) (hr : r.Prime) (hr3 : r % 3 = 2)
    (hrd : r ∣ 2 ^ m + 1)
    (hforce : ∀ q : ℕ, q.Prime → q % 3 = 2 → q ∣ 2 ^ m + 1 → q ∈ S)
    (h65537 : 65537 ∈ S) (hreserved : successorPrimes ⊆ S)
    (hsize : ∀ z ∈ S, S.card + 3 ≤ z)
    (hprod : ∏ z ∈ S, (((z : ℚ) + 1) / ((z : ℚ) - 2 - (S.card : ℚ))) ≤
      2101 / 2097) : padicValNat r m ≤ 113 := by
  have h4365089 : 4365089 ∈ S := hreserved (by simp [successorPrimes])
  have h58689313 : 58689313 ∈ S := hreserved (by simp [successorPrimes])
  have hcap := card_le_119 h65537 h4365089 h58689313 hsize hprod
  have hcount := layer_count_with_five_reserved hm hr hr3 hrd hforce hreserved
  omega

end OMA.FermatSuccessorCounting
