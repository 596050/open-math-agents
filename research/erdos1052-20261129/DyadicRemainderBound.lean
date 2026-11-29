import Mathlib.Data.Nat.ModEq
import Mathlib.Data.Nat.Prime.Basic
import Mathlib.Data.Fintype.Pigeonhole
import Mathlib.Tactic.Push
import Lean.Elab.Tactic.Omega

/-!
# A finite bound for dyadic prime chains with bounded remainders

The remainder interval and recurrence are explicit hypotheses. This file does
not derive them from a unitary-perfect equation, and does not solve the general
Mersenne-terminal chain problem.

The private `multiplier_period` proof is copied from @intellicoins1, PR54618,
head eae2aa4b12ab25b7abbaf9b9e40c84580c3d99eb, source blob
b2f9a5e2c96b31ded94bc61a8f7103603f58dabe. Its proof body is unchanged.
The dyadic transition and finite remainder bound are added here.
-/

namespace OMA.DyadicRemainderBound

private theorem multiplier_period (x m : ℕ → ℕ) (d : ℕ) (hd : 0<d)
    (pr : ∀ i≤d*x 0,(x i).Prime) (larger : ∀ i : ℕ, 0 < i → i ≤ d*x 0 → x 0 < x i)
    (step : ∀ i<d*x 0,x (i+1)+1=x i*m i) (cop : ∀ i<d*x 0,(x 0).Coprime (m i)) :
    ∃ i<d*x 0, m i≠m (i%d) := by
  classical
  by_contra! periodic
  let r := x 0
  have pos : 0<r := (pr 0 (Nat.zero_le _)).pos
  let key : Fin (r+1) → Fin r := fun a => ⟨x (a.val*d)%r,Nat.mod_lt _ pos⟩
  obtain ⟨a,b,ne,eq⟩ := Fintype.exists_ne_map_eq_of_card_lt key (by simp)
  have collide (a b : Fin (r+1)) (lt : a<b) (eq : key a=key b) : False := by
    let gap := (b.val-a.val)*d
    have ab : a.val<b.val := lt
    have gap0 : 0<gap := Nat.mul_pos (by omega) hd
    have ends : a.val*d+gap=b.val*d := by rw [←Nat.add_mul]; congr 1; omega
    have upper : b.val*d≤d*r := by rw [mul_comm d r]; exact Nat.mul_le_mul_right _ (by omega)
    have modEq : x (a.val*d) ≡ x (a.val*d+gap) [MOD r] := by
      rw [ends]; exact congrArg Fin.val eq
    have rollback (i : ℕ) (hi : i≤a.val*d)
        (same : x i ≡ x (i+gap) [MOD r]) : x 0 ≡ x gap [MOD r] := by
      induction i with
      | zero => simpa using same
      | succ i ih =>
        have hi' : i<a.val*d := hi
        have p1 := periodic i (by change i<d*r; omega)
        have p2 := periodic (i+gap) (by change i+gap<d*r; omega)
        have rem : (i+gap)%d=i%d := by simp [gap,Nat.add_mod]
        have mult : m i=m (i+gap) := p1.trans ((rem ▸ p2).symm)
        have l1 : i<d*x 0 := by change i<d*r; omega
        have l2 : i+gap<d*x 0 := by change i+gap<d*r; omega
        apply ih (by omega)
        apply Nat.ModEq.cancel_right_of_coprime (cop i l1)
        have v := same.add_right 1
        change x (i+1)+1 ≡ x (i+1+gap)+1 [MOD r] at v
        rw [show i+1+gap=i+gap+1 by omega,step i l1,step (i+gap) l2,←mult] at v
        exact v
    have ret := rollback _ (Nat.le_refl _) modEq
    have hzero : x gap%r=0 := by
      change r%r=x gap%r at ret
      simpa using ret.symm
    have hdvd : x 0∣x gap := Nat.dvd_of_mod_eq_zero hzero
    have inside : gap≤d*x 0 := by change gap≤d*r; omega
    exact (ne_of_lt (larger _ gap0 inside)) ((Nat.prime_dvd_prime_iff_eq (pr 0 (Nat.zero_le _)) (pr gap inside)).mp hdvd)
  rcases lt_or_gt_of_ne ne with less|more
  · exact collide a b less eq
  · exact collide b a more eq.symm

/-- A dyadic multiplier is uniquely determined by one remainder in this window. -/
theorem dyadic_exponent_unique {B c b d : ℕ}
    (hbl : B < 2^b*c) (hbu : 2^b*c ≤ 2*B)
    (hdl : B < 2^d*c) (hdu : 2^d*c ≤ 2*B) : b = d := by
  have no_lt (b d : ℕ) (hb : B < 2^b*c) (hd : 2^d*c ≤ 2*B)
      (hbd : b < d) : False := by
    have hp : 2^(b+1) ≤ 2^d := Nat.pow_le_pow_right (by decide) hbd
    have hm : 2*(2^b*c) ≤ 2^d*c := by
      calc
        2*(2^b*c) = 2^(b+1)*c := by
          simp only [pow_succ, Nat.mul_comm, Nat.mul_left_comm]
        _ ≤ 2^d*c := Nat.mul_le_mul_right c hp
    omega
  rcases lt_trichotomy b d with h | h | h
  · exact (no_lt b d hbl hdu h).elim
  · exact h
  · exact (no_lt d b hdl hbu h).elim

/-- A finite prime chain cannot stay in a fixed positive rational-remainder window.
The denominator parameter B is unrelated to the repeated-support bound in the
original UPN problem. Strict growth and oddness are required only on the prefix. -/
theorem bounded_remainder_depth (x b c : ℕ → ℕ) {p B k : ℕ}
    (hx0 : x 0 = p)
    (hprime : ∀ i ≤ k, (x i).Prime)
    (hodd : ∀ i ≤ k, x i ≠ 2)
    (hinc : ∀ i j, i < j → j ≤ k → x i < x j)
    (hstep : ∀ i < k, x (i+1)+1 = 2^(b i)*x i)
    (hc : ∀ i ≤ k, 0 < c i ∧ c i ≤ B)
    (hcstep : ∀ i < k, c (i+1)+B = 2^(b i)*c i) :
    k < B + B * (p * (2*B)^B) := by
  classical
  by_contra! hlarge
  have hB : 0 < B := (hc 0 (Nat.zero_le _)).1.trans_le (hc 0 (Nat.zero_le _)).2
  have hBk : B ≤ k := by omega
  have window (i : ℕ) (hi : i < k) :
      B < 2^(b i)*c i ∧ 2^(b i)*c i ≤ 2*B := by
    have h := hc (i+1) (by omega)
    rw [← hcstep i hi]
    omega
  have advance (i j : ℕ) (hi : i < k) (hj : j < k) (heq : c i = c j) :
      b i = b j ∧ c (i+1) = c (j+1) := by
    have wi := window i hi
    have wj := window j hj
    rw [← heq] at wj
    have hb := dyadic_exponent_unique wi.1 wi.2 wj.1 wj.2
    refine ⟨hb, ?_⟩
    have si := hcstep i hi
    have sj := hcstep j hj
    rw [heq, hb] at si
    omega
  have coefficient (i : ℕ) (hi : i < k) : 2^(b i) ≤ 2*B := by
    have hci : 1 ≤ c i := (hc i (by omega)).1
    have hm := Nat.mul_le_mul_left (2^(b i)) hci
    have hw := (window i hi).2
    simpa only [Nat.mul_one] using hm.trans hw
  have growth : ∀ i, i ≤ k → x i ≤ p*(2*B)^i := by
    intro i
    induction i with
    | zero => intro _; simp [hx0]
    | succ i ih =>
      intro hi
      have hm := coefficient i (by omega)
      calc
        x (i+1) ≤ x (i+1)+1 := by omega
        _ = 2^(b i)*x i := hstep i (by omega)
        _ ≤ (2*B)*x i := Nat.mul_le_mul_right (x i) hm
        _ ≤ (2*B)*(p*(2*B)^i) := Nat.mul_le_mul_left _ (ih (by omega))
        _ = p*(2*B)^(i+1) := by
          simp only [pow_succ, Nat.mul_assoc, Nat.mul_comm, Nat.mul_left_comm]
  let key : Fin (B+1) → Fin B := fun i =>
    ⟨c i.val - 1, by have h := hc i.val (by omega); omega⟩
  obtain ⟨u, v, hne, heq⟩ := Fintype.exists_ne_map_eq_of_card_lt key (by simp)
  have huv : c u.val = c v.val := by
    have h := congrArg Fin.val heq
    have hu := hc u.val (by omega)
    have hv := hc v.val (by omega)
    change c u.val - 1 = c v.val - 1 at h
    omega
  have cycle : ∃ s t : ℕ, s < t ∧ t ≤ B ∧ c s = c t := by
    rcases lt_or_gt_of_ne hne with h | h
    · exact ⟨u.val, v.val, h, by omega, huv⟩
    · exact ⟨v.val, u.val, h, by omega, huv.symm⟩
  obtain ⟨s, t, hst, htB, hstc⟩ := cycle
  let d := t - s
  have hd : 0 < d := by dsimp [d]; omega
  have htd : t = s+d := by dsimp [d]; omega
  have same : ∀ j, t+j ≤ k → c (s+j) = c (t+j) := by
    intro j
    induction j with
    | zero => intro _; simpa only [Nat.add_zero] using hstc
    | succ j ih =>
      intro hj
      have hh := advance (s+j) (t+j) (by omega) (by omega) (ih (by omega))
      simpa only [Nat.add_assoc] using hh.2
  have periodic : ∀ i, s+i < k → b (s+i) = b (s+i%d) := by
    intro i
    induction i using Nat.strong_induction_on with
    | h i ih =>
      intro hi
      by_cases hid : i < d
      · rw [Nat.mod_eq_of_lt hid]
      · have hdi : d ≤ i := Nat.le_of_not_gt hid
        have hit : i-d < i := by omega
        have htshift : t+(i-d) = s+i := by omega
        have hsle : s+(i-d) < k := by omega
        have htlt : t+(i-d) < k := by omega
        have hh := (advance (s+(i-d)) (t+(i-d)) hsle htlt
          (same (i-d) (by omega))).1
        have hm : (i-d)%d = i%d := by
          calc
            (i-d)%d = ((i-d)+d)%d := by simp
            _ = i%d := by rw [Nat.sub_add_cancel hdi]
        calc
          b (s+i) = b (s+(i-d)) := by simpa only [htshift] using hh.symm
          _ = b (s+(i-d)%d) := ih (i-d) hit hsle
          _ = b (s+i%d) := by rw [hm]
  have hsB : s ≤ B := by omega
  have hxs : x s ≤ p*(2*B)^B :=
    (growth s (by omega)).trans
      (Nat.mul_le_mul_left p (Nat.pow_le_pow_right (by omega) hsB))
  have hdB : d ≤ B := by dsimp [d]; omega
  have hmul : d*x s ≤ B*(p*(2*B)^B) := Nat.mul_le_mul hdB hxs
  have hroom : s+d*x s ≤ k := by omega
  let y : ℕ → ℕ := fun i => x (s+i)
  let m : ℕ → ℕ := fun i => 2^(b (s+i))
  obtain ⟨i, hi, bad⟩ := multiplier_period y m d hd
    (fun i hi => hprime (s+i) (by change i ≤ d*x (s+0) at hi; simp only [Nat.add_zero] at hi; omega))
    (fun i hi hj => hinc s (s+i) (by omega)
      (by change i ≤ d*x (s+0) at hj; simp only [Nat.add_zero] at hj; omega))
    (fun i hi => by
      have hii : s+i < k := by change i < d*x (s+0) at hi; simp only [Nat.add_zero] at hi; omega
      simpa only [y, m, Nat.add_assoc, Nat.mul_comm] using hstep (s+i) hii)
    (fun i _ => by
      exact ((Nat.coprime_primes (hprime s (by omega)) Nat.prime_two).mpr
        (hodd s (by omega))).pow_right (b (s+i)))
  have hii : s+i < k := by change i < d*x (s+0) at hi; simp only [Nat.add_zero] at hi; omega
  exact bad (congrArg (fun j : ℕ => 2^j) (periodic i hii))

end OMA.DyadicRemainderBound
