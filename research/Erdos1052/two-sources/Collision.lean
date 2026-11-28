import Mathlib.Data.Nat.Factorization.Basic
import Mathlib.NumberTheory.Padics.PadicVal.Basic
import Mathlib.Tactic.NormNum.Prime
import Mathlib.Tactic.ReduceModChar
import Mathlib.NumberTheory.LucasPrimality

/-!
Two simple prime powers sharing an odd successor divisor force its square into
the unitary balance. All results are stated on the product identity so they
apply directly to the established unitary-perfect-number balance theorem
OMA.R_Erdos1052_erdos_1052_R1.prod_eq_two_mul.

The F36 prime factors used here are due to Seelhoff (1886) and Gostin and
McLaughlin (1981). Factor table: https://www.mersenne.ca/fermat.php
Both Lucas certificates and both modular powers are checked inside Lean.
-/
namespace UnitaryCollision

abbrev Balanced (n : ℕ) : Prop :=
  (∏ p ∈ n.primeFactors, (1 + p ^ n.factorization p)) = 2 * n

private theorem factor_dvd {n p : ℕ} (bal : Balanced n) (mem : p ∈ n.primeFactors) :
    1 + p ^ n.factorization p ∣ 2 * n := by
  rw [← bal]
  exact Finset.dvd_prod_of_mem _ mem

private theorem simple {n z p : ℕ} (pos : n ≠ 0) (pr : p.Prime) (odd : p ≠ 2)
    (mem : p ∈ n.primeFactors) (diff : p ≠ z)
    (unique : ∀ s, s.Prime → s ≠ 2 → s ^ 2 ∣ n → s = z) :
    n.factorization p = 1 := by
  have low := pr.factorization_pos_of_dvd pos (Nat.dvd_of_mem_primeFactors mem)
  by_contra bad
  have high : 2 ≤ n.factorization p := by omega
  exact diff (unique p pr odd ((pr.pow_dvd_iff_le_factorization pos).mpr high))

private theorem collision {n x y l : ℕ} (bal : Balanced n)
    (hx : x ∈ n.primeFactors) (hy : y ∈ n.primeFactors) (xy : x ≠ y)
    (sx : n.factorization x = 1) (sy : n.factorization y = 1)
    (cop : l.Coprime 2) (dx : l ∣ 1 + x) (dy : l ∣ 1 + y) : l^2 ∣ n := by
  have sub : ({x,y} : Finset ℕ) ⊆ n.primeFactors := by
    intro t ht
    simp only [Finset.mem_insert, Finset.mem_singleton] at ht
    rcases ht with rfl | rfl
    · exact hx
    · exact hy
  have divides := Finset.prod_dvd_prod_of_subset _ _ (fun p => 1 + p ^ n.factorization p) sub
  rw [Finset.prod_pair xy, sx, sy, pow_one, pow_one, bal] at divides
  apply (cop.pow_left 2).dvd_of_dvd_mul_left
  rw [pow_two]
  exact (mul_dvd_mul dx dy).trans divides

/-- Two primes whose successors are multiples of both l and r cannot coexist
if l also divides r+1 and at most one odd prime repeats. -/
theorem no_shared_successors {n z x y l r : ℕ} (pos : n ≠ 0) (bal : Balanced n)
    (unique : ∀ s, s.Prime → s ≠ 2 → s^2 ∣ n → s = z)
    (hx : x ∈ n.primeFactors) (hy : y ∈ n.primeFactors) (xy : x ≠ y)
    (x2 : x ≠ 2) (y2 : y ≠ 2)
    (lp : l.Prime) (rp : r.Prime) (l2 : l ≠ 2) (r2 : r ≠ 2) (lr : l ≠ r)
    (lx : l ∣ 1+x) (ly : l ∣ 1+y) (rx : r ∣ 1+x) (ry : r ∣ 1+y)
    (cross : l ∣ 1+r) : False := by
  have cop {p : ℕ} (hp : p.Prime) (ne : p ≠ 2) : p.Coprime 2 := by
    exact hp.coprime_iff_not_dvd.mpr (fun h => ne
      (((Nat.dvd_prime Nat.prime_two).mp h).resolve_left hp.ne_one))
  have different {p t : ℕ} (hp : p.Prime) (h : p ∣ 1 + t) : p ≠ t := by
    rintro rfl
    have := (Nat.dvd_add_left (dvd_refl p)).mp h
    exact hp.not_dvd_one this
  have exceptional {a : ℕ} (ha : a ∈ n.primeFactors) (a2 : a ≠ 2) (a_ne : a ≠ z)
      (bl : l ≠ z) (br : r ≠ z) (la : l ∣ 1+a) (ra : r ∣ 1+a) : False := by
    have sa := simple pos (Nat.prime_of_mem_primeFactors ha) a2 ha a_ne unique
    have f := factor_dvd bal ha
    rw [sa, pow_one] at f
    have rn := (cop rp r2).dvd_of_dvd_mul_left (ra.trans f)
    have hr := Nat.mem_primeFactors.mpr ⟨rp,rn,pos⟩
    have sr := simple pos rp r2 hr br unique
    exact bl (unique l lp l2 (collision bal ha hr (different rp ra).symm sa sr (cop lp l2) la cross))
  by_cases xz : x = z
  · subst z
    exact exceptional hy y2 xy.symm (different lp lx) (different rp rx) ly ry
  by_cases yz : y = z
  · subst z
    exact exceptional hx x2 xy (different lp ly) (different rp ry) lx rx
  have sx := simple pos (Nat.prime_of_mem_primeFactors hx) x2 hx xz unique
  have sy := simple pos (Nat.prime_of_mem_primeFactors hy) y2 hy yz unique
  exact lr ((unique l lp l2 (collision bal hx hy xy sx sy (cop lp l2) lx ly)).trans
    (unique r rp r2 (collision bal hx hy xy sx sy (cop rp r2) rx ry)).symm)

-- Arithmetic certificates for two known factors of the 36th Fermat number.
private theorem prime_2748779069441 : Nat.Prime 2748779069441 := by
  refine lucas_primality 2748779069441 (3 : ZMod 2748779069441) ?_ (fun q hq hd => ?_)
  · change (3 : ZMod 2748779069441) ^ 2748779069440 = 1
    reduce_mod_char
  · have split : 2748779069441 - 1 = ([2 ^ 39, 5 ^ 1] : List ℕ).prod := by decide
    rw [split] at hd
    obtain ⟨x,hx,dx⟩ := (Prime.dvd_prod_iff hq.prime).mp hd
    simp only [List.mem_cons, List.mem_nil_iff, or_false] at hx
    rcases hx with rfl | rfl
    · have eq := (Nat.prime_dvd_prime_iff_eq hq (by norm_num : Nat.Prime 2)).mp (hq.dvd_of_dvd_pow dx)
      subst q
      change (3 : ZMod 2748779069441) ^ 1374389534720 ≠ 1
      have val : (3 : ZMod 2748779069441) ^ 1374389534720 = 2748779069440 := by reduce_mod_char
      rw [val]
      decide
    · have eq := (Nat.prime_dvd_prime_iff_eq hq (by norm_num : Nat.Prime 5)).mp (hq.dvd_of_dvd_pow dx)
      subst q
      change (3 : ZMod 2748779069441) ^ 549755813888 ≠ 1
      have val : (3 : ZMod 2748779069441) ^ 549755813888 = 319891390327 := by reduce_mod_char
      rw [val]
      decide
private theorem seed_2748779069441 : 2748779069441 ∣ 2 ^ 68719476736 + 1 := by
  rw [← ZMod.natCast_eq_zero_iff]
  simp only [Nat.cast_add, Nat.cast_pow, Nat.cast_ofNat, Nat.cast_one]
  reduce_mod_char

private theorem prime_1033434552359452673 : Nat.Prime 1033434552359452673 := by
  refine lucas_primality 1033434552359452673 (3 : ZMod 1033434552359452673) ?_ (fun q hq hd => ?_)
  · change (3 : ZMod 1033434552359452673) ^ 1033434552359452672 = 1
    reduce_mod_char
  · have split : 1033434552359452673 - 1 = ([2 ^ 38, 11 ^ 1, 13 ^ 1, 61 ^ 1, 431 ^ 1] : List ℕ).prod := by decide
    rw [split] at hd
    obtain ⟨x,hx,dx⟩ := (Prime.dvd_prod_iff hq.prime).mp hd
    simp only [List.mem_cons, List.mem_nil_iff, or_false] at hx
    rcases hx with rfl | rfl | rfl | rfl | rfl
    · have eq := (Nat.prime_dvd_prime_iff_eq hq (by norm_num : Nat.Prime 2)).mp (hq.dvd_of_dvd_pow dx)
      subst q
      change (3 : ZMod 1033434552359452673) ^ 516717276179726336 ≠ 1
      have val : (3 : ZMod 1033434552359452673) ^ 516717276179726336 = 1033434552359452672 := by reduce_mod_char
      rw [val]
      decide
    · have eq := (Nat.prime_dvd_prime_iff_eq hq (by norm_num : Nat.Prime 11)).mp (hq.dvd_of_dvd_pow dx)
      subst q
      change (3 : ZMod 1033434552359452673) ^ 93948595669041152 ≠ 1
      have val : (3 : ZMod 1033434552359452673) ^ 93948595669041152 = 304084998019615298 := by reduce_mod_char
      rw [val]
      decide
    · have eq := (Nat.prime_dvd_prime_iff_eq hq (by norm_num : Nat.Prime 13)).mp (hq.dvd_of_dvd_pow dx)
      subst q
      change (3 : ZMod 1033434552359452673) ^ 79494965566111744 ≠ 1
      have val : (3 : ZMod 1033434552359452673) ^ 79494965566111744 = 207690687917139545 := by reduce_mod_char
      rw [val]
      decide
    · have eq := (Nat.prime_dvd_prime_iff_eq hq (by norm_num : Nat.Prime 61)).mp (hq.dvd_of_dvd_pow dx)
      subst q
      change (3 : ZMod 1033434552359452673) ^ 16941550038679552 ≠ 1
      have val : (3 : ZMod 1033434552359452673) ^ 16941550038679552 = 746433572081039228 := by reduce_mod_char
      rw [val]
      decide
    · have eq := (Nat.prime_dvd_prime_iff_eq hq (by norm_num : Nat.Prime 431)).mp (hq.dvd_of_dvd_pow dx)
      subst q
      change (3 : ZMod 1033434552359452673) ^ 2397759982272512 ≠ 1
      have val : (3 : ZMod 1033434552359452673) ^ 2397759982272512 = 921038176088846237 := by reduce_mod_char
      rw [val]
      decide
private theorem seed_1033434552359452673 : 1033434552359452673 ∣ 2 ^ 68719476736 + 1 := by
  rw [← ZMod.natCast_eq_zero_iff]
  simp only [Nat.cast_add, Nat.cast_pow, Nat.cast_ofNat, Nat.cast_one]
  reduce_mod_char

/-- The exponent of two cannot be an odd multiple of 2^36 when at most
one odd prime repeats in the unitary product identity. -/
theorem exclude_fermat36 {n z : ℕ} (pos : n ≠ 0) (bal : Balanced n)
    (unique : ∀ s, s.Prime → s ≠ 2 → s^2 ∣ n → s = z) :
    padicValNat 2 n % (2^37) ≠ 2^36 := by
  intro rem
  let m := padicValNat 2 n
  change m % 137438953472 = 68719476736 at rem
  let v := 2*(m/137438953472)+1
  have odd : Odd v := ⟨m/137438953472, rfl⟩
  have eq : m = 68719476736 * v := by dsimp [v]; omega
  have two : 2 ∣ n := by
    by_contra no
    have zero := Nat.factorization_eq_zero_of_not_dvd no
    rw [Nat.factorization_def n Nat.prime_two] at zero
    change m = 0 at zero
    omega
  have component := factor_dvd bal (Nat.mem_primeFactors.mpr ⟨Nat.prime_two,two,pos⟩)
  rw [Nat.factorization_def n Nat.prime_two,add_comm 1] at component
  have seed : 2^68719476736+1 ∣ 2^m+1 := by
    rw [eq, pow_mul]
    simpa only [one_pow] using odd.nat_add_dvd_pow_add_pow (2^68719476736) 1
  have member {p : ℕ} (prime : p.Prime) (cop : p.Coprime 2)
      (fac : p ∣ 2^68719476736+1) : p ∈ n.primeFactors :=
    Nat.mem_primeFactors.mpr ⟨prime,cop.dvd_of_dvd_mul_left ((fac.trans seed).trans component),pos⟩
  exact no_shared_successors pos bal unique
    (member prime_2748779069441 (by decide) seed_2748779069441)
    (member prime_1033434552359452673 (by decide) seed_1033434552359452673)
    (by decide) (by decide) (by decide) (l := 3) (r := 23)
    (by norm_num) (by norm_num) (by decide) (by decide) (by decide)
    (by decide) (by decide) (by decide) (by decide) (by decide)

end UnitaryCollision

