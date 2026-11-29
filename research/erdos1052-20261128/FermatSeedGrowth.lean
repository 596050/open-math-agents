import FermatSuccessorCounting
import Mathlib.Data.Int.GCD
import Mathlib.Tactic.NormNum.Prime

/-!
# A fresh marked seed prime must be larger than its layer prime

The fresh-layer existence theorem and Frobenius helper are imported from
`FermatSuccessorCounting.Support`. The former is credited there to @Rexarrior,
PR43523, head 0fe7f2da8a4cf994c159e89ba84b58d29249aa06; its marked-prime
existence input is credited to @adammcarter. No copied support is modified here.

The new exponent-coprimality argument implies that an odd marked seed prime
cannot divide the seed exponent when every marked seed prime is at most that
prime. The seven-slot corollaries use the five seed exclusions already checked in
`FermatSuccessorCounting`.

Application source: @Dolcruz, PR49474, head
bb0535af3992b8d0723cc53fa8e0da61a0574a63, proves the seven-prime support and
5717 <= q < 40828 in its H1 branch. The seven-slot corollaries leave seed-prime
forcing and support containment explicit. A separate endpoint derives the
65537 nondivisibility directly from the literal prime-power balance. No theorem
here supplies a uniform bound on the seed exponent.
-/

namespace OMA.FermatSeedGrowth

open OMA.FermatSuccessorCounting

/-- A fresh divisor of an odd prime-power layer is 1 modulo the layer prime. -/
theorem dvd_sub_one_of_fresh_prime_divisor {r q x : ℕ}
    (hr : r.Prime) (hrOdd : Odd r) (hq : q.Prime)
    (hqd : q ∣ x ^ r + 1) (hqx : ¬ q ∣ x + 1) : r ∣ q - 1 := by
  let : Fact q.Prime := ⟨hq⟩
  let y : ZMod q := -(x : ZMod q)
  have hxpow : (x : ZMod q) ^ r + 1 = 0 := by
    have h := (ZMod.natCast_eq_zero_iff _ q).mpr hqd
    push_cast at h
    exact h
  have hypow : y ^ r = 1 := by
    dsimp [y]
    rw [hrOdd.neg_pow]
    linear_combination -hxpow
  have hyone : y ≠ 1 := by
    intro h
    apply hqx
    apply (ZMod.natCast_eq_zero_iff _ q).mp
    push_cast
    dsimp [y] at h
    linear_combination -h
  have hyunit : IsUnit y := IsUnit.of_pow_eq_one hypow hr.ne_zero
  have hFrob : y ^ q = y := by
    simpa only [pow_one] using Support.prime_power_frobenius (k := 1) y
  have hFermat : y ^ (q - 1) = 1 := by
    apply hyunit.mul_right_cancel
    rw [← pow_succ, Nat.sub_add_cancel hq.one_lt.le, one_mul]
    exact hFrob
  by_contra hdiv
  have hc : r.Coprime (q - 1) := hr.coprime_iff_not_dvd.mpr hdiv
  exact hyone ((pow_eq_one_iff_of_coprime hc).mp ⟨hypow, hFermat⟩)

/-- Fresh prime divisors are strictly larger than the odd layer prime. -/
theorem lt_of_fresh_prime_divisor {r q x : ℕ}
    (hr : r.Prime) (hrOdd : Odd r) (hq : q.Prime)
    (hqd : q ∣ x ^ r + 1) (hqx : ¬ q ∣ x + 1) : r < q := by
  have hd := dvd_sub_one_of_fresh_prime_divisor hr hrOdd hq hqd hqx
  have hle := Nat.le_of_dvd (show 0 < q - 1 by have := hq.two_le; omega) hd
  exact hle.trans_lt (Nat.sub_lt hq.pos (by decide : 0 < 1))

/-- The marked fresh divisor supplied by the existing layer lemma exceeds r. -/
theorem fresh_layer_above {r x : ℕ} (hr : r.Prime) (hrOdd : Odd r)
    (hr3 : r % 3 = 2) (hx3 : x % 3 = 1) (hrx : r ∣ x + 1) :
    ∃ q : ℕ, q.Prime ∧ r < q ∧ q % 3 = 2 ∧
      q ∣ x ^ r + 1 ∧ ¬ q ∣ x + 1 := by
  obtain ⟨q, hq, _, hq3, hqd, hqx⟩ :=
    Support.erdos1052_fresh_layer_general hr hrOdd hr3 hx3 hrx
  exact ⟨q, hq, lt_of_fresh_prime_divisor hr hrOdd hq hqd hqx, hq3, hqd, hqx⟩

/-- A marked seed prime dividing an even exponent forces a larger marked seed prime. -/
theorem larger_marked_seed_of_dvd_exponent {m r : ℕ}
    (hm : Even m) (hr : r.Prime) (hrOdd : Odd r) (hr3 : r % 3 = 2)
    (hrd : r ∣ 2 ^ m + 1) (hrm : r ∣ m) :
    ∃ q : ℕ, q.Prime ∧ r < q ∧ r ∣ q - 1 ∧ q % 3 = 2 ∧ q ∣ 2 ^ m + 1 := by
  obtain ⟨u, hu⟩ := hrm
  have huEven : Even u := by
    rw [hu, Nat.even_mul] at hm
    exact hm.resolve_left (Nat.not_even_iff_odd.mpr hrOdd)
  let : Fact r.Prime := ⟨hr⟩
  have hFrob : ((2 : ZMod r) ^ u) ^ r = (2 : ZMod r) ^ u := by
    simpa only [pow_one] using
      Support.prime_power_frobenius (k := 1) ((2 : ZMod r) ^ u)
  have hrbase : r ∣ 2 ^ u + 1 := by
    have h := (ZMod.natCast_eq_zero_iff _ r).mpr hrd
    push_cast at h
    rw [hu, mul_comm r u, pow_mul, hFrob] at h
    apply (ZMod.natCast_eq_zero_iff _ r).mp
    push_cast
    exact h
  have hx3 : 2 ^ u % 3 = 1 := by
    obtain ⟨j, hj⟩ := huEven.two_dvd
    rw [hj, pow_mul]
    change 4 ^ j ≡ 1 [MOD 3]
    simpa using (show 4 ≡ 1 [MOD 3] by decide).pow j
  obtain ⟨q, hq, hqr, hq3, hqd, hqx⟩ := fresh_layer_above hr hrOdd hr3 hx3 hrbase
  have hqseed : q ∣ 2 ^ m + 1 := by
    rw [hu, mul_comm r u, pow_mul]
    exact hqd
  exact ⟨q, hq, hqr, dvd_sub_one_of_fresh_prime_divisor hr hrOdd hq hqd hqx,
    hq3, hqseed⟩

/-- A maximal marked seed prime cannot divide an even seed exponent. -/
theorem not_dvd_exponent_of_bounded_marked_seed {m r : ℕ}
    (hm : Even m) (hr : r.Prime) (hrOdd : Odd r) (hr3 : r % 3 = 2)
    (hrd : r ∣ 2 ^ m + 1)
    (hbound : ∀ q : ℕ, q.Prime → q % 3 = 2 → q ∣ 2 ^ m + 1 → q ≤ r) :
    ¬ r ∣ m := by
  intro hrm
  obtain ⟨q, hq, hqr, _, hq3, hqseed⟩ :=
    larger_marked_seed_of_dvd_exponent hm hr hrOdd hr3 hrd hrm
  exact (not_lt_of_ge (hbound q hq hq3 hqseed)) hqr

/-- Seven-slot support with the extra prime below 65537 excludes 65537 | m. -/
theorem not_dvd65537_of_seven_slot_support {m q : ℕ} {S : Finset ℕ}
    (hm : m % 32 = 16) (hq : q < 65537)
    (hforce : ∀ p : ℕ, p.Prime → p % 3 = 2 → p ∣ 2 ^ m + 1 → p ∈ S)
    (hS : S ⊆ successorPrimes ∪ ({65537, q} : Finset ℕ)) : ¬ 65537 ∣ m := by
  have hm16 : 16 ∣ m := by omega
  have hseed : 65537 ∣ 2 ^ m + 1 := by
    let k := m / 32
    have he : m = 16 * (2 * k + 1) := by dsimp [k]; omega
    rw [he, pow_mul]
    have hodd : Odd (2 * k + 1) := ⟨k, by omega⟩
    convert hodd.nat_add_dvd_pow_add_pow (2 ^ 16) 1 using 1 <;> norm_num
  apply not_dvd_exponent_of_bounded_marked_seed
    (Nat.even_iff.mpr (by omega)) (by norm_num) (by decide) (by decide) hseed
  intro p hp hp3 hpd
  have hpS := hS (hforce p hp hp3 hpd)
  rcases Finset.mem_union.mp hpS with hpF | hpPair
  · exact False.elim (seed_not_mem_successorPrimes hm16 hp3 hpd hpF)
  · simp only [Finset.mem_insert, Finset.mem_singleton] at hpPair
    rcases hpPair with rfl | rfl <;> omega

/-- Under the same seven-slot support, no marked seed prime divides the exponent. -/
theorem marked_seed_not_dvd_of_seven_slot_support {m q r : ℕ} {S : Finset ℕ}
    (hm : m % 32 = 16) (hq : q < 65537)
    (hforce : ∀ p : ℕ, p.Prime → p % 3 = 2 → p ∣ 2 ^ m + 1 → p ∈ S)
    (hS : S ⊆ successorPrimes ∪ ({65537, q} : Finset ℕ))
    (hr : r.Prime) (hr3 : r % 3 = 2) (hrd : r ∣ 2 ^ m + 1) : ¬ r ∣ m := by
  have hm16 : 16 ∣ m := by omega
  have hr2 : r ≠ 2 := by
    rintro rfl
    have hd : 2 ∣ 2 ^ m := dvd_pow_self 2 (by omega)
    have hbad := (Nat.dvd_add_right hd).mp hrd
    norm_num at hbad
  have pair (p : ℕ) (hp : p.Prime) (hp3 : p % 3 = 2)
      (hpd : p ∣ 2 ^ m + 1) : p = 65537 ∨ p = q := by
    rcases Finset.mem_union.mp (hS (hforce p hp hp3 hpd)) with hpF | hpPair
    · exact False.elim (seed_not_mem_successorPrimes hm16 hp3 hpd hpF)
    · simpa only [Finset.mem_insert, Finset.mem_singleton] using hpPair
  intro hrm
  obtain ⟨p, hp, hrp, hrpdiv, hp3, hpseed⟩ :=
    larger_marked_seed_of_dvd_exponent (Nat.even_iff.mpr (by omega))
      hr (hr.odd_of_ne_two hr2) hr3 hrd hrm
  rcases pair p hp hp3 hpseed with hpF | hpq
  · have hd : r ∣ (2 : ℕ) ^ 16 := by
      simpa only [hpF, show 65537 - 1 = (2 : ℕ) ^ 16 by norm_num] using hrpdiv
    exact hr2 ((Nat.prime_dvd_prime_iff_eq hr Nat.prime_two).mp (hr.dvd_of_dvd_pow hd))
  · rcases pair r hr hr3 hrd with hrF | hrq <;> omega

end OMA.FermatSeedGrowth

/-!
## Adapter from the literal prime-power balance

The component and two-component collision arguments are adapted from
@dalenz50010, desk note 231906, and @Dolcruz, PR49474
(`Unitary607Support.collide` and its simple-prime argument). The literal balance
replaces their `IsUnitaryPerfect`/`prod_eq_two_mul` interface. The theorem below
requires no global marked-seed forcing premise.
-/

namespace OMA.FermatSeedGrowth

open scoped BigOperators
open OMA.FermatSuccessorCounting

private theorem square_dvd_of_balance_collision {n p q d : ℕ}
    (hbal : (∏ z ∈ n.primeFactors, (1 + z ^ n.factorization z)) = 2 * n)
    (hp : p ∈ n.primeFactors) (hq : q ∈ n.primeFactors) (hpq : p ≠ q)
    (hd : d.Coprime 2)
    (h1 : d ∣ 1 + p ^ n.factorization p)
    (h2 : d ∣ 1 + q ^ n.factorization q) : d ^ 2 ∣ n := by
  apply (hd.pow_left 2).dvd_of_dvd_mul_left
  rw [← hbal, ← Finset.mul_prod_erase _ _ hp,
    ← Finset.mul_prod_erase _ _ (Finset.mem_erase.mpr ⟨Ne.symm hpq, hq⟩),
    ← mul_assoc, pow_two]
  exact (mul_dvd_mul h1 h2).mul_right _

/-- A literal prime-power balance and the seven-slot containment exclude
65537 from the binary exponent. No global marked-prime forcing assumption
or unitary-perfect-number definition is needed in this interface. -/
theorem not_dvd65537_of_prime_power_balance {n m q : ℕ} {S : Finset ℕ}
    (hn : n ≠ 0) (hmfac : m = n.factorization 2) (hm : m % 32 = 16)
    (hbal : (∏ p ∈ n.primeFactors, (1 + p ^ n.factorization p)) = 2 * n)
    (hS : ∀ p, p ∈ S ↔ p.Prime ∧ p ≠ 2 ∧ p ^ 2 ∣ n)
    (hfloor : ∀ p ∈ S, 128 ≤ p) (h5 : 5 ∣ n)
    (hsupport : S ⊆ successorPrimes ∪ ({65537, q} : Finset ℕ))
    (hq : q < 65537) : ¬ 65537 ∣ m := by
  classical
  have hm16 : 16 ∣ m := by omega
  have htwo : 2 ∈ n.primeFactors := by
    apply Nat.mem_primeFactors.mpr
    refine ⟨Nat.prime_two, ?_, hn⟩
    apply Nat.dvd_of_factorization_pos
    rw [← hmfac]
    omega
  have simple (z : ℕ) (hz : z.Prime) (hzn : z ∣ n) (hz2 : z ≠ 2)
      (hzS : z ∉ S) : n.factorization z = 1 := by
    have hpos := hz.factorization_pos_of_dvd hn hzn
    have hlow : ¬ 2 ≤ n.factorization z := fun he =>
      hzS ((hS z).mpr ⟨hz, hz2, (hz.pow_dvd_iff_le_factorization hn).mpr he⟩)
    omega
  have e5 : n.factorization 5 = 1 :=
    simple 5 Nat.prime_five h5 (by decide) (fun h => by
      have := hfloor 5 h
      omega)
  have h5mem : 5 ∈ n.primeFactors := Nat.mem_primeFactors.mpr
    ⟨Nat.prime_five, h5, hn⟩
  have hseed : 65537 ∣ 2 ^ m + 1 := by
    let k := m / 32
    have he : m = 16 * (2 * k + 1) := by dsimp [k]; omega
    rw [he, pow_mul]
    have hodd : Odd (2 * k + 1) := ⟨k, by omega⟩
    convert hodd.nat_add_dvd_pow_add_pow (2 ^ 16) 1 using 1 <;> norm_num
  apply not_dvd_exponent_of_bounded_marked_seed
    (Nat.even_iff.mpr (by omega)) (by norm_num) (by decide) (by decide) hseed
  intro p hp hp3 hpseed
  by_cases hsmall : p ≤ 65537
  · exact hsmall
  have hlarge : 65537 < p := by omega
  have hp2 : p ≠ 2 := by omega
  have h5p : 5 ≠ p := by omega
  have hblock : p ∣ 1 + 2 ^ n.factorization 2 := by
    rw [← hmfac]
    simpa only [Nat.add_comm] using hpseed
  have hp2n : p ∣ 2 * n := by
    rw [← hbal]
    exact hblock.trans (Finset.dvd_prod_of_mem
      (fun z : ℕ => 1 + z ^ n.factorization z) htwo)
  have hpn : p ∣ n := (hp.dvd_mul.mp hp2n).resolve_left (fun hd => by
    have := Nat.le_of_dvd (by decide : 0 < 2) hd
    omega)
  have hpmem : p ∈ n.primeFactors := Nat.mem_primeFactors.mpr ⟨hp, hpn, hn⟩
  have hpS : p ∈ S := by
    by_contra hnot
    have ep : n.factorization p = 1 := simple p hp hpn hp2 hnot
    have hsquare : 3 ^ 2 ∣ n := square_dvd_of_balance_collision hbal
      h5mem hpmem h5p (by decide)
      (by rw [e5]; norm_num)
      (by rw [ep, pow_one]; omega)
    have hthree : 3 ∈ S := (hS 3).mpr ⟨Nat.prime_three, by decide, hsquare⟩
    have := hfloor 3 hthree
    omega
  rcases Finset.mem_union.mp (hsupport hpS) with hreserved | hpair
  · exact False.elim (seed_not_mem_successorPrimes hm16 hp3 hpseed hreserved)
  · simp only [Finset.mem_insert, Finset.mem_singleton] at hpair
    rcases hpair with rfl | rfl <;> omega

end OMA.FermatSeedGrowth
