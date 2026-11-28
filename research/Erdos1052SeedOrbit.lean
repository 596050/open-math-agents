import Mathlib.Data.ZMod.Basic
import Mathlib.Algebra.Field.ZMod
import Mathlib.GroupTheory.OrderOfElement
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum

/-
Erdos1052: complete all-exponent two-seed coprimality certificate.

Numerical certificate and original order argument: @IBaklanov, Left to Solve
note #189313 on Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H1.R1.H3.R1.H1.R1.H1.R1.H1.
General finite-field cutoff bridge and formal assembly: @596050,
using codex / GPT-6 Astra Pro. All credit for the numerical work stays with
@IBaklanov; no additional numerical search was performed here.

Checked with Lean 4.33.1 and Mathlib 0df444a360eaa60ab8c11dca51a86af692955474.
The final theorem proves gcd(3^1618+1, 2^(4*809^t)+1)=1 for every natural t.
It does not prove the registered uniform bound for unitary-perfect numbers.
This research file is independent of that unresolved target.
-/
namespace SeedOrderBridge

theorem neg_one_at_cutoff {F : Type*} [Field F] [Fintype F]
    {p N t a : ℕ} (hp : p.Prime) (hodd : Odd p)
    (hcard : Fintype.card F < p ^ (N + 1)) (x : F)
    (hx : x ^ (a * p ^ t) = -1) : x ^ (a * p ^ N) = -1 := by
  by_cases ht : t ≤ N
  · obtain ⟨d, rfl⟩ := Nat.exists_eq_add_of_le ht
    rw [pow_add, ← Nat.mul_assoc, pow_mul, hx]
    exact (show Odd (p ^ d) from hodd.pow).neg_one_pow
  have hNt : N ≤ t := by omega
  have hsquare : (x ^ (2 * a)) ^ (p ^ t) = 1 := by
    rw [← pow_mul, show 2 * a * p ^ t = (a * p ^ t) * 2 by ring,
      pow_mul, hx, neg_one_sq]
  obtain ⟨j, _, hj⟩ := (Nat.dvd_prime_pow hp).mp
    (orderOf_dvd_of_pow_eq_one hsquare)
  have hjcard : p ^ j ≤ Fintype.card F := by
    rw [← hj]
    exact orderOf_le_card_univ
  have hjN : j ≤ N := by
    have hlt : p ^ j < p ^ (N + 1) := hjcard.trans_lt hcard
    exact Nat.le_of_lt_succ ((Nat.pow_lt_pow_iff_right hp.one_lt).mp hlt)
  have hcut : (x ^ (2 * a)) ^ (p ^ N) = 1 := by
    apply orderOf_dvd_iff_pow_eq_one.mp
    rw [hj]
    exact pow_dvd_pow p hjN
  have hsq : (x ^ (a * p ^ N)) ^ 2 = 1 := by
    rw [← pow_mul] at hcut ⊢
    convert hcut using 1
    congr 1
    ring
  rcases sq_eq_one_iff.mp hsq with hone | hneg
  · have horiginal : x ^ (a * p ^ t) = 1 := by
      have he : a * p ^ t = (a * p ^ N) * p ^ (t - N) := by
        calc
          a * p ^ t = a * p ^ (N + (t - N)) := by rw [Nat.add_sub_of_le hNt]
          _ = _ := by rw [pow_add]; ring
      rw [he, pow_mul, hone, one_pow]
    exact hone.trans (horiginal.symm.trans hx)
  · exact hneg

theorem coprime_of_cutoff {M p N a b : ℕ} (hM : 0 < M)
    (hp : p.Prime) (hodd : Odd p) (hbound : M < p ^ (N + 1))
    (hcoprime : Nat.Coprime (b ^ (a * p ^ N) + 1) M) (t : ℕ) :
    Nat.Coprime (b ^ (a * p ^ t) + 1) M := by
  apply Nat.coprime_of_dvd
  intro q hq hqt hqM
  let : Fact q.Prime := ⟨hq⟩
  have hcard : Fintype.card (ZMod q) < p ^ (N + 1) := by
    rw [ZMod.card]
    exact (Nat.le_of_dvd hM hqM).trans_lt hbound
  have hz : ((b ^ (a * p ^ t) + 1 : ℕ) : ZMod q) = 0 := by
    exact (ZMod.natCast_eq_zero_iff _ _).mpr hqt
  have hx : (b : ZMod q) ^ (a * p ^ t) = -1 := by
    push_cast at hz
    exact eq_neg_of_add_eq_zero_left hz
  have hcut := neg_one_at_cutoff hp hodd hcard (b : ZMod q) hx
  have hqcut : q ∣ b ^ (a * p ^ N) + 1 := by
    apply (ZMod.natCast_eq_zero_iff _ _).mp
    push_cast
    rw [hcut, neg_add_cancel]
  exact Nat.not_coprime_of_dvd_of_dvd hq.one_lt hqcut hqM hcoprime


end SeedOrderBridge

-- Checker copy of note #189313 by @IBaklanov.

namespace SeedOrbit

def modulus : ℕ := 3^1618+1

def squarePower (m x : ℕ) : ℕ → ℕ
  | 0 => x % m
  | i+1 => let y := squarePower m x i; (y*y) % m

lemma cast_squarePower (m x i : ℕ) : (squarePower m x i : ZMod m) = (x : ZMod m)^(2^i) := by
  induction i with
  | zero => simp [squarePower, ZMod.natCast_mod]
  | succ i ih => simp only [squarePower, ZMod.natCast_mod, Nat.cast_mul, ih]; rw [Nat.pow_succ, pow_mul, pow_two]

def step (m x : ℕ) : ℕ :=
  let p := squarePower m x
  (((((p 9 * p 8) % m * p 5) % m * p 3) % m) * x) % m

lemma cast_step (m x : ℕ) : (step m x : ZMod m) = (x : ZMod m)^809 := by
  simp only [step, ZMod.natCast_mod, Nat.cast_mul, cast_squarePower]
  ring

def residue (m : ℕ) : ℕ → ℕ
  | 0 => 16
  | t+1 => step m (residue m t)

theorem residue_eq (m t : ℕ) : (residue m t : ZMod m) = (2 : ZMod m)^(4*809^t) := by
  induction t with
  | zero => norm_num [residue]
  | succ t ih => rw [residue, cast_step, ih, ← pow_mul, Nat.pow_succ, Nat.mul_assoc]

theorem prime809 : Nat.Prime 809 := by decide +kernel

set_option maxRecDepth 25000 in
theorem order_cutoff : modulus < 809^266 := by decide +kernel

set_option maxRecDepth 25000 in
set_option maxHeartbeats 5000000 in
theorem coprime_at_cutoff : Nat.Coprime (residue modulus 265+1) modulus := by decide +kernel

end SeedOrbit

namespace SeedOrbit

theorem power_coprime_at_cutoff :
    Nat.Coprime (2 ^ (4 * 809 ^ 265) + 1) modulus := by
  have h := coprime_at_cutoff
  generalize modulus = M at h ⊢
  apply (ZMod.isUnit_iff_coprime _ _).mp
  have hu := (ZMod.isUnit_iff_coprime (residue M 265 + 1) M).mpr h
  simpa only [Nat.cast_add, Nat.cast_pow, Nat.cast_ofNat, residue_eq] using hu

theorem seed_coprime_all (t : ℕ) :
    Nat.Coprime (2 ^ (4 * 809 ^ t) + 1) (3 ^ 1618 + 1) := by
  have hb : modulus < 809 ^ (265 + 1) := by
    rw [show (265 : ℕ) + 1 = 266 from rfl]
    exact order_cutoff
  exact SeedOrderBridge.coprime_of_cutoff (M := modulus) (p := 809) (N := 265)
    (a := 4) (b := 2) (by decide +kernel) prime809 (by decide)
    hb power_coprime_at_cutoff t

theorem seed_gcd_all (t : ℕ) :
    Nat.gcd (3 ^ 1618 + 1) (2 ^ (4 * 809 ^ t) + 1) = 1 :=
  (seed_coprime_all t).symm.gcd_eq_one


end SeedOrbit

#print axioms SeedOrderBridge.coprime_of_cutoff
#print axioms SeedOrbit.seed_coprime_all
#print axioms SeedOrbit.seed_gcd_all
