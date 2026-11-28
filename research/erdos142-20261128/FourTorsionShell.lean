import Mathlib.Combinatorics.Additive.AP.Three.Behrend
import Mathlib.Data.BitVec
import Mathlib.Data.FinEnum
import Mathlib.Data.ZMod.Basic
import Mathlib.Analysis.SpecificLimits.Normed
import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity

/-! A boundary-weight certificate for proper three-term progressions in powers of Z/4.
Each coordinate is decomposed into its low and high binary digits. -/
namespace FourTorsionShell

abbrev Mask := BitVec 4
abbrev Code := Mask × Mask
abbrev Block := Fin 4 → ZMod 4

def digit (l h : Bool) : ZMod 4 :=
  (if l then 1 else 0) + (if h then 2 else 0)

def point (x : Code) : Block :=
  fun i => digit (x.1.getLsbD i.val) (x.2.getLsbD i.val)

private theorem digit_inj : ∀ a b c d : Bool,
    digit a b = digit c d → a = c ∧ b = d := by decide

theorem point_injective : Function.Injective point := by
  intro x y h
  have bits (i : ℕ) (hi : i < 4) := digit_inj _ _ _ _ (congrFun h ⟨i, hi⟩)
  exact Prod.ext (BitVec.eq_of_getLsbD_eq fun i hi => (bits i hi).1)
    (BitVec.eq_of_getLsbD_eq fun i hi => (bits i hi).2)

private theorem digit_mid : ∀ a b c d e f : Bool,
    digit a b + digit c d = digit e f + digit e f →
      a = c ∧ e = ((a ^^ b) ^^ d) := by decide

theorem midpoint_digits {x y z : Code} (h : point x + point z = point y + point y) :
    x.1 = z.1 ∧ y.1 = (x.1 ^^^ x.2 ^^^ z.2) := by
  have bits (i : ℕ) (hi : i < 4) := digit_mid _ _ _ _ _ _ (congrFun h ⟨i, hi⟩)
  exact ⟨BitVec.eq_of_getLsbD_eq fun i hi => (bits i hi).1,
    BitVec.eq_of_getLsbD_eq fun i hi => by simpa using (bits i hi).2⟩

/-- The earlier a doubled point is removed, the smaller its weight. -/
def weight (l : Mask) : ℕ :=
  #[9, 15, 14, 8, 13, 7, 12, 6, 11, 10, 5, 4, 3, 2, 1, 0][l.toNat]!

def fiber (l : Mask) : List Mask :=
  #[[0, 3, 12, 15],
    [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15],
    [0, 1, 4, 5, 8, 9, 12, 13],
    [0, 4, 8, 12],
    [0, 1, 2, 3, 8, 9, 10, 11],
    [0, 2, 8, 10],
    [0, 3, 5, 6, 8, 11, 13, 14],
    [0, 8],
    [0, 1, 2, 3, 4, 5, 6, 7],
    [0, 2, 4, 7, 14],
    [0, 1, 4, 5],
    [0, 4],
    [0, 1, 2, 3],
    [0, 2],
    [0, 1],
    [0]][l.toNat]!

def alphabet : Finset Code :=
  Finset.univ.filter fun p => p.2 ∈ fiber p.1

theorem alphabet_size : alphabet.card = 82 := by decide +kernel

private theorem fiber_rank : ∀ l : Mask, ∀ u ∈ fiber l, ∀ v ∈ fiber l,
    u ≠ v → weight (l ^^^ u ^^^ v) < weight l := by decide +kernel

theorem midpoint_weight {x y z : Code} (hx : x ∈ alphabet) (hz : z ∈ alphabet)
    (hm : point x + point z = point y + point y) :
    2 * weight y.1 ≤ weight x.1 + weight z.1 ∧
      (2 * weight y.1 = weight x.1 + weight z.1 → x = z) := by
  obtain ⟨hl, hc⟩ := midpoint_digits hm
  have hu := (Finset.mem_filter.mp hx).2
  have hv := (Finset.mem_filter.mp hz).2
  rw [← hl] at hv
  by_cases he : x.2 = z.2
  · have eq := Prod.ext hl he
    have hcenter : y.1 = x.1 := by rw [hc, ← he, BitVec.xor_assoc]; simp
    exact ⟨by rw [hcenter, ← hl]; omega, fun _ => eq⟩
  · have hlt := fiber_rank x.1 x.2 hu z.2 hv he
    rw [← hc] at hlt
    rw [← hl]
    omega


abbrev Word (t : ℕ) := Fin t → ↥alphabet

def total {t : ℕ} (w : Word t) : ℕ := ∑ i, weight (w i).val.1

private theorem weight_bound : ∀ l : Mask, weight l ≤ 15 := by decide

theorem total_le {t : ℕ} (w : Word t) : total w ≤ 15 * t := by
  calc
    _ ≤ ∑ _i : Fin t, 15 := Finset.sum_le_sum fun i _ => weight_bound _
    _ = _ := by simp [Nat.mul_comm]

theorem level_rigid {t : ℕ} {x y z : Word t}
    (hx : total x = total y) (hz : total z = total y)
    (hm : ∀ i, point (x i) + point (z i) = point (y i) + point (y i)) : x = z := by
  have cert (i : Fin t) := midpoint_weight (x i).property (z i).property (hm i)
  have heq : ∑ i, 2 * weight (y i).val.1 =
      ∑ i, (weight (x i).val.1 + weight (z i).val.1) := by
    rw [← Finset.mul_sum, Finset.sum_add_distrib]
    change 2 * total y = total x + total z
    omega
  have allEq := (Finset.sum_eq_sum_iff_of_le (fun i (_ : i ∈ Finset.univ) => (cert i).1)).mp heq
  funext i
  exact Subtype.ext ((cert i).2 (allEq i (Finset.mem_univ _)))

def level {t : ℕ} (w : Word t) : Fin (15 * t + 1) :=
  ⟨total w, Nat.lt_succ_of_le (total_le w)⟩

theorem large_level (t : ℕ) : ∃ j : Fin (15 * t + 1),
    82 ^ t ≤ (15 * t + 1) * (Finset.univ.filter (fun w : Word t => level w = j)).card := by
  classical
  let cap (j : Fin (15*t+1)) := (Finset.univ.filter (fun w : Word t => level w = j)).card
  have hsum : ∑ j, cap j = 82 ^ t := by
    dsimp [cap]
    rw [Finset.sum_card_fiberwise_eq_card_filter]
    simp [Fintype.card_pi, Fintype.card_coe, alphabet_size]
  obtain ⟨j, _, hj⟩ := Finset.exists_max_image Finset.univ cap Finset.univ_nonempty
  refine ⟨j, ?_⟩
  calc
    82 ^ t = ∑ k, cap k := hsum.symm
    _ ≤ ∑ _k : Fin (15*t+1), cap j := Finset.sum_le_sum hj
    _ = _ := by simp [cap]


def digits {t : ℕ} (w : Word t) (k : Fin (t * 4)) : ℕ :=
  let ij := finProdFinEquiv.symm k
  (point (w ij.1) ij.2).val

private theorem digits_at {t : ℕ} (w : Word t) (i : Fin t) (j : Fin 4) :
    digits w (finProdFinEquiv (i,j)) = (point (w i) j).val := by simp [digits]

private theorem small_digit {t : ℕ} (w : Word t) (i : Fin (t * 4)) : digits w i < 4 :=
  ZMod.val_lt (n := 4) (point (w (finProdFinEquiv.symm i).1) (finProdFinEquiv.symm i).2)

def encode {t : ℕ} (w : Word t) : ℕ := Behrend.map 7 (digits w)

private theorem encode_injective {t : ℕ} : Function.Injective (@encode t) := by
  intro x y h
  have he : digits x = digits y := Behrend.map_injOn
    (fun i => (small_digit x i).trans (by decide : 4 < 7))
    (fun i => (small_digit y i).trans (by decide : 4 < 7)) h
  funext i
  apply Subtype.ext
  apply point_injective
  funext j
  apply ZMod.val_injective
  simpa only [digits_at] using congrFun he (finProdFinEquiv (i,j))

private theorem encode_lt {t : ℕ} (w : Word t) : encode w < 7 ^ (t * 4) :=
  (Behrend.map_le_of_mem_box (d := 4) (Behrend.mem_box.mpr (small_digit w))).trans_lt
    (Behrend.sum_lt (d := 3))

private theorem decode_mid {t : ℕ} {x y z : Word t} (h : encode x + encode z = encode y + encode y) :
    ∀ i, point (x i) + point (z i) = point (y i) + point (y i) := by
  have small (u v : Word t) (i : Fin (t*4)) : (digits u + digits v) i < 7 := by
    have := small_digit u i
    have := small_digit v i
    change digits u i + digits v i < 7
    omega
  have m : Behrend.map 7 (digits x + digits z) = Behrend.map 7 (digits y + digits y) := by
    simpa only [map_add, encode] using h
  have he := Behrend.map_injOn (small x z) (small y y) m
  intro i
  funext j
  have hj := congrFun he (finProdFinEquiv (i,j))
  simp only [Pi.add_apply, digits_at] at hj
  have hm := congrArg (fun n : ℕ => (n : ZMod 4)) hj
  simpa only [Pi.add_apply, Nat.cast_add, ZMod.natCast_zmod_val] using hm

/-- A numerical lower bound for the actual interval Roth number at every block length. -/
theorem interval_bound (t : ℕ) :
    82 ^ t ≤ (15 * t + 1) * rothNumberNat (7 ^ (t * 4)) := by
  classical
  obtain ⟨j, hj⟩ := large_level t
  let S := Finset.univ.filter (fun w : Word t => level w = j)
  have free : ThreeAPFree ((S.image encode : Finset ℕ) : Set ℕ) := by
    intro a ha b hb c hc h
    obtain ⟨x, hx, rfl⟩ := Finset.mem_image.mp ha
    obtain ⟨y, hy, rfl⟩ := Finset.mem_image.mp hb
    obtain ⟨z, hz, rfl⟩ := Finset.mem_image.mp hc
    have tot {v : Word t} (hv : v ∈ S) : total v = j.val :=
      congrArg Fin.val (Finset.mem_filter.mp hv).2
    have eq := level_rigid ((tot hx).trans (tot hy).symm)
      ((tot hz).trans (tot hy).symm) (decode_mid h)
    rw [eq] at h ⊢
    omega
  apply hj.trans (Nat.mul_le_mul_left _ (free.le_rothNumberNat _ _ _))
  · intro a ha
    obtain ⟨v, _, rfl⟩ := Finset.mem_image.mp ha
    exact encode_lt v
  · exact Finset.card_image_of_injective _ encode_injective


/-- The extremal problem here excludes proper progressions, meaning distinct endpoints. -/
def ProperFree {n : ℕ} (s : Finset (Fin n → ZMod 4)) : Prop :=
  ∀ x ∈ s, ∀ y ∈ s, ∀ z ∈ s, x + z = y + y → x = z

def flatten {t : ℕ} (w : Word t) (k : Fin (t*4)) : ZMod 4 :=
  let ij := finProdFinEquiv.symm k
  point (w ij.1) ij.2

private theorem flatten_at {t : ℕ} (w : Word t) (i : Fin t) (j : Fin 4) :
    flatten w (finProdFinEquiv (i,j)) = point (w i) j := by simp [flatten]

private theorem flatten_injective {t : ℕ} : Function.Injective (@flatten t) := by
  intro x y h
  funext i
  apply Subtype.ext
  apply point_injective
  funext j
  simpa only [flatten_at] using congrFun h (finProdFinEquiv (i,j))

theorem group_bound (t : ℕ) : ∃ S : Finset (Fin (t*4) → ZMod 4),
    ProperFree S ∧ 82 ^ t ≤ (15*t+1) * S.card := by
  classical
  obtain ⟨j, hj⟩ := large_level t
  let L := Finset.univ.filter (fun w : Word t => level w = j)
  refine ⟨L.image flatten, ?_, ?_⟩
  · intro a ha b hb c hc h
    obtain ⟨x, hx, rfl⟩ := Finset.mem_image.mp ha
    obtain ⟨y, hy, rfl⟩ := Finset.mem_image.mp hb
    obtain ⟨z, hz, rfl⟩ := Finset.mem_image.mp hc
    have tot {v : Word t} (hv : v ∈ L) : total v = j.val :=
      congrArg Fin.val (Finset.mem_filter.mp hv).2
    apply congrArg flatten
    apply level_rigid ((tot hx).trans (tot hy).symm) ((tot hz).trans (tot hy).symm)
    intro i
    funext k
    simpa only [Pi.add_apply, flatten_at] using congrFun h (finProdFinEquiv (i,k))
  · rwa [Finset.card_image_of_injective _ flatten_injective]

theorem exceeds_three_pow : ∃ S : Finset (Fin 4096 → ZMod 4),
    ProperFree S ∧ 3 ^ 4096 < S.card := by
  obtain ⟨S, hs, h⟩ := group_bound 1024
  refine ⟨S, hs, ?_⟩
  have numerical : (15*1024+1) * 3^4096 < 82^1024 := by decide +kernel
  exact Nat.lt_of_mul_lt_mul_left (numerical.trans_le h)


open Filter Topology

/-- Extremal number for three pairwise distinct terms in the group of exponent four. -/
noncomputable def properRoth (n : ℕ) : ℕ := by
  classical
  exact (Finset.univ.filter (fun S : Finset (Fin n → ZMod 4) => ProperFree S)).sup Finset.card

private theorem card_le_properRoth {n : ℕ} {S : Finset (Fin n → ZMod 4)}
    (h : ProperFree S) : S.card ≤ properRoth n := by
  classical
  exact Finset.le_sup (f := Finset.card) (Finset.mem_filter.mpr ⟨Finset.mem_univ _, h⟩)

theorem no_eventual_upper {c : ℝ} (hc : 0 < c) (h4 : c ^ 4 < 82) :
    ¬ (∀ᶠ n : ℕ in atTop, (properRoth n : ℝ) ≤ c ^ n) := by
  intro h
  obtain ⟨N, hN⟩ := eventually_atTop.1 h
  let q := c^4 / 82
  have hq : 0 ≤ q := by dsimp [q]; positivity
  have hq' : q < 1 := by dsimp [q]; linarith
  have hp := tendsto_pow_atTop_nhds_zero_of_lt_one hq hq'
  have ht := tendsto_self_mul_const_pow_of_lt_one hq hq'
  have lim : Tendsto (fun t : ℕ => 15 * ((t:ℝ)*q^t) + q^t) atTop (𝓝 0) := by
    simpa using (ht.const_mul 15).add hp
  obtain ⟨t, htN, hsmall⟩ := ((eventually_ge_atTop N).and
    (lim.eventually_lt_const (by norm_num : (0 : ℝ) < 1))).exists
  obtain ⟨S, hS, hsize⟩ := group_bound t
  have hbig : (82:ℝ)^t ≤ (15*(t:ℝ)+1) * (properRoth (t*4) : ℝ) := by
    exact_mod_cast hsize.trans (Nat.mul_le_mul_left _ (card_le_properRoth hS))
  have upper := hN (t*4) (by omega)
  have prod := hbig.trans (mul_le_mul_of_nonneg_left upper (by positivity))
  rw [Nat.mul_comm t 4, pow_mul] at prod
  have hsmall' : (15*(t:ℝ)+1)*q^t < 1 := by linarith
  dsimp [q] at hsmall'
  rw [div_pow, ← mul_div_assoc, div_lt_iff₀ (by positivity : (0:ℝ) < 82^t), one_mul] at hsmall'
  linarith

/-- The growth constant asserted in Elsholtz–Pach, published Conjecture 3.10,
cannot equal three. -/
theorem not_growth_three :
    ¬ Tendsto (fun n : ℕ => (properRoth n : ℝ) ^ (1 / (n:ℝ))) atTop (𝓝 3) := by
  intro h
  let c : ℝ := 3001/1000
  apply no_eventual_upper (c := c) (by norm_num [c]) (by norm_num [c])
  filter_upwards [h.eventually_lt_const (by norm_num [c] : (3:ℝ) < c),
    eventually_gt_atTop (0:ℕ)] with n hroot hn
  have hpow := pow_le_pow_left₀ (Real.rpow_nonneg (Nat.cast_nonneg _) _) hroot.le n
  have hn' : (n:ℝ) ≠ 0 := by exact_mod_cast hn.ne'
  rwa [← Real.rpow_natCast ((properRoth n : ℝ) ^ (1/(n:ℝ))) n,
    ← Real.rpow_mul (Nat.cast_nonneg _), one_div_mul_cancel hn', Real.rpow_one] at hpow

end FourTorsionShell

#print axioms FourTorsionShell.alphabet_size
#print axioms FourTorsionShell.fiber_rank
#print axioms FourTorsionShell.midpoint_weight
#print axioms FourTorsionShell.level_rigid
#print axioms FourTorsionShell.group_bound
#print axioms FourTorsionShell.interval_bound
#print axioms FourTorsionShell.exceeds_three_pow
#print axioms FourTorsionShell.no_eventual_upper
#print axioms FourTorsionShell.not_growth_three
