import SeedSourceRigidity
import Mathlib.Algebra.BigOperators.Associated
import Mathlib.Algebra.Ring.GeomSum
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-!
# Exceptional core shifts in the balanced five-prime family

The balance lemmas `S_mem`, `S_sq`, and the five used components of `facts`
are extracted from @adammcarter's `Erdos1052.erdos_1052.R1.H2.R1`
(Git blob `9a775dfe13dc1cb9b6a25ce9198272af8b55f882`). The two prime-power helpers come from that author's
`Erdos1052.erdos_1052.R1.H2.R1.H1.R1`
(Git blob `dd8a4a6af2d243cac340f70e7afbbe40cb9192bb`). No weight or abundance lemmas are imported.

`core_shift_primes` and `four_dvd_core17` are extracted from @PianothShaveck's
PR40871, head `68da8751a964a96958dc669248ef935a58a2e88c`,
Git blob `c88edbbd38c30255b409c72414fba373f9645e5a`.
Their only changes are private visibility, destructuring the reduced
five-component `facts` conjunction, and proving primality of 17 by `decide`.
The final theorem combines these existing
proofs with `OMA.SeedSourceRigidity.no_source_only17`.

The balanced product is an explicit hypothesis. This module asserts no uniform
bound on the two-adic exponent and does not import the unitary-perfect reduction.
-/

namespace OMA.SeedSourceBalance

private theorem S_mem {m K K' : ℕ} {N P : Finset ℕ} (hP : ∀ p ∈ P, p.Prime ∧ p ≠ 2)
    (hK : ∀ c : ℕ, c.Prime → c ∣ K → c ∈ N)
    (E : (2 ^ m + 1) * K' * ∏ p ∈ P, (p + 1) = 2 ^ (m + 1) * K * ∏ p ∈ P, p)
    {c : ℕ} (hc : c.Prime) (hc2 : c ≠ 2) (hcz : c ∉ N)
    (hd : c ∣ (2 ^ m + 1) * K' * ∏ p ∈ P, (p + 1)) : c ∈ P := by
  rw [E] at hd
  rcases (Nat.Prime.dvd_mul hc).mp hd with h | h
  · rcases (Nat.Prime.dvd_mul hc).mp h with h | h
    · exact absurd ((Nat.prime_dvd_prime_iff_eq hc Nat.prime_two).mp (hc.dvd_of_dvd_pow h)) hc2
    · exact absurd (hK c hc h) hcz
  · obtain ⟨p, hp, hcp⟩ := (Prime.dvd_finsetProd_iff hc.prime _).mp h
    rwa [(Nat.prime_dvd_prime_iff_eq hc (hP p hp).1).mp hcp]

private theorem S_sq {m K K' : ℕ} {N P : Finset ℕ} (hP : ∀ p ∈ P, p.Prime ∧ p ≠ 2)
    (hK : ∀ c : ℕ, c.Prime → c ∣ K → c ∈ N)
    (E : (2 ^ m + 1) * K' * ∏ p ∈ P, (p + 1) = 2 ^ (m + 1) * K * ∏ p ∈ P, p)
    {c : ℕ} (hc : c.Prime) (hc2 : c ≠ 2) (hcz : c ∉ N) :
    ¬ c * c ∣ (2 ^ m + 1) * K' * ∏ p ∈ P, (p + 1) := by
  intro hd
  have hcP : c ∈ P := S_mem hP hK E hc hc2 hcz ((dvd_mul_right c c).trans hd)
  rw [E, ← Finset.mul_prod_erase P (fun p => p) hcP, mul_left_comm] at hd
  have h1 : c ∣ 2 ^ (m + 1) * K * ∏ p ∈ P.erase c, p := Nat.dvd_of_mul_dvd_mul_left hc.pos hd
  rcases (Nat.Prime.dvd_mul hc).mp h1 with h | h
  · rcases (Nat.Prime.dvd_mul hc).mp h with h | h
    · exact absurd ((Nat.prime_dvd_prime_iff_eq hc Nat.prime_two).mp (hc.dvd_of_dvd_pow h)) hc2
    · exact absurd (hK c hc h) hcz
  · obtain ⟨p, hp, hcp⟩ := (Prime.dvd_finsetProd_iff hc.prime _).mp h
    have := (Nat.prime_dvd_prime_iff_eq hc (hP p (Finset.mem_of_mem_erase hp)).1).mp hcp
    exact (Finset.ne_of_mem_erase hp) this.symm

private theorem facts {m K K' : ℕ} {N P : Finset ℕ} (hP : ∀ p ∈ P, p.Prime ∧ p ≠ 2)
    (hK : ∀ c : ℕ, c.Prime → c ∣ K → c ∈ N)
    (E : (2 ^ m + 1) * K' * ∏ p ∈ P, (p + 1) = 2 ^ (m + 1) * K * ∏ p ∈ P, p) :
    (∀ c : ℕ, c.Prime → c ≠ 2 → c ∉ N → c ∣ 2 ^ m + 1 → c ∈ P) ∧
    (∀ c : ℕ, c.Prime → c ≠ 2 → c ∉ N → ∀ p ∈ P, ∀ p' ∈ P, c ∣ p + 1 → c ∣ p' + 1 → p = p') ∧
    (∀ c : ℕ, c.Prime → c ≠ 2 → c ∉ N → c ∣ 2 ^ m + 1 → ∀ p ∈ P, ¬ c ∣ p + 1) ∧
    (∀ c : ℕ, c.Prime → c ≠ 2 → c ∉ N → c ∣ K' → c ∈ P) ∧
    (∀ c : ℕ, c.Prime → c ≠ 2 → c ∉ N → c ∣ K' → ∀ p ∈ P, ¬ c ∣ p + 1) := by
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · intro c hc hc2 hcz hd
    exact S_mem hP hK E hc hc2 hcz ((hd.mul_right _).mul_right _)
  · intro c hc hc2 hcz p hp p' hp' hd hd'
    by_contra hne
    apply S_sq hP hK E hc hc2 hcz
    have hsub : ({p, p'} : Finset ℕ) ⊆ P := by
      intro x hx
      rcases Finset.mem_insert.mp hx with rfl | hx
      · exact hp
      · rw [Finset.mem_singleton.mp hx]; exact hp'
    have h1 : (p + 1) * (p' + 1) ∣ ∏ x ∈ P, (x + 1) := by
      have := Finset.prod_dvd_prod_of_subset _ _ (fun x => x + 1) hsub
      rwa [Finset.prod_pair hne] at this
    exact ((mul_dvd_mul hd hd').trans h1).mul_left _
  · intro c hc hc2 hcz hd p hp hd'
    apply S_sq hP hK E hc hc2 hcz
    have h := (mul_dvd_mul hd (hd'.trans (Finset.dvd_prod_of_mem (fun p => p + 1) hp))).mul_left K'
    have e : K' * ((2 ^ m + 1) * ∏ p ∈ P, (p + 1)) = (2 ^ m + 1) * K' * ∏ p ∈ P, (p + 1) := by ring
    rwa [e] at h
  · intro c hc hc2 hcz hd
    exact S_mem hP hK E hc hc2 hcz ((hd.mul_left _).mul_right _)
  · intro c hc hc2 hcz hd p hp hd'
    apply S_sq hP hK E hc hc2 hcz
    have h := (mul_dvd_mul hd (hd'.trans (Finset.dvd_prod_of_mem (fun p => p + 1) hp))).mul_left
      (2 ^ m + 1)
    rwa [← mul_assoc] at h

private theorem prime_dvd_prime_pow {z e : ℕ} (hz : z.Prime) :
    ∀ c : ℕ, c.Prime → c ∣ z ^ e → c ∈ ({z} : Finset ℕ) :=
  fun _ hc hd => Finset.mem_singleton.mpr ((Nat.prime_dvd_prime_iff_eq hc hz).mp
    (hc.dvd_of_dvd_pow hd))

private theorem one_add_pow_dvd_of_odd_mul {z e0 e : ℕ} (h : e % (2 * e0) = e0) :
    1 + z ^ e0 ∣ 1 + z ^ e := by
  obtain ⟨t, rfl⟩ : ∃ t, e = e0 * (2 * t + 1) := ⟨e / (2 * e0), by
    have := Nat.div_add_mod e (2 * e0)
    rw [h] at this
    linarith [this]⟩
  have hd := Odd.nat_add_dvd_pow_add_pow (z ^ e0) 1 (n := 2 * t + 1) ⟨t, rfl⟩
  rw [one_pow, ← pow_mul] at hd
  simpa [add_comm] using hd

/-- If the seed supplies 3 directly, or supplies a simple prime whose successor
is divisible by 3, every odd prime of the core shift is 1 modulo 3. -/
private theorem core_shift_primes {m z e : ℕ} {P : Finset ℕ}
    (hP : ∀ p ∈ P, p.Prime ∧ p ≠ 2) (hz : z.Prime) (hz3 : z ≠ 3)
    (E : (2 ^ m + 1) * (1 + z ^ e) * ∏ p ∈ P, (p + 1) =
       2 ^ (m + 1) * z ^ e * ∏ p ∈ P, p)
    (source : 3 ∣ 2 ^ m + 1 ∨ ∃ p ∈ P, p ∣ 2 ^ m + 1 ∧ 3 ∣ p + 1) :
    ∀ q : ℕ, q.Prime → q ≠ 2 → q ∣ 1 + z ^ e → q % 3 = 1 := by
  have hK := prime_dvd_prime_pow (e := e) hz
  obtain ⟨_, unique, seed_shift, from_core, core_shift⟩ := facts hP hK E
  have outside : 3 ∉ ({z} : Finset ℕ) := by simpa [eq_comm] using hz3
  have disjoint (q : ℕ) (hq : q.Prime) (h2 : q ≠ 2) (hout : q ∉ ({z} : Finset ℕ))
      (hs : q ∣ 2 ^ m + 1) (hc : q ∣ 1 + z ^ e) : False :=
    S_sq hP hK E hq h2 hout ((mul_dvd_mul hs hc).mul_right _)
  have no_three : ¬ 3 ∣ 1 + z ^ e := by
    intro hc
    rcases source with hs | ⟨p, hp, _, h3⟩
    · exact disjoint 3 (by decide) (by decide) outside hs hc
    · exact core_shift 3 (by decide) (by decide) outside hc p hp h3
  intro q hq h2 hc
  have hqz : q ∉ ({z} : Finset ℕ) := by
    intro hmem
    have heq := Finset.mem_singleton.mp hmem
    rw [heq] at hc h2
    cases e with
    | zero => simp only [pow_zero] at hc; exact h2 ((Nat.prime_dvd_prime_iff_eq hz Nat.prime_two).mp hc)
    | succ k =>
      have hd : z ∣ z ^ (k + 1) := dvd_pow_self _ (by omega)
      have h := Nat.dvd_sub hc hd
      exact hz.not_dvd_one (by simpa only [Nat.add_sub_cancel] using h)
  have hq3 : ¬ 3 ∣ q := fun hd => no_three (hd.trans hc)
  by_contra hbad
  have shift : 3 ∣ q + 1 := by omega
  have hmem := from_core q hq h2 hqz hc
  rcases source with hs | ⟨p, hp, hs, h3⟩
  · exact seed_shift 3 (by decide) (by decide) outside hs q hmem shift
  · have heq := unique 3 (by decide) (by decide) outside p hp q hmem h3 shift
    exact disjoint q hq h2 hqz (heq ▸ hs) hc

/-- With repeated prime 17, an odd exponent contributes 9 through 17+1.
An exponent twice an odd number forces both 5 and 29 through 17²+1;
their successors would both contribute 3. -/
private theorem four_dvd_core17 {m e : ℕ} {P : Finset ℕ}
    (hP : ∀ p ∈ P, p.Prime ∧ p ≠ 2)
    (E : (2 ^ m + 1) * (1 + 17 ^ e) * ∏ p ∈ P, (p + 1) =
       2 ^ (m + 1) * 17 ^ e * ∏ p ∈ P, p) : 4 ∣ e := by
  have hK := prime_dvd_prime_pow (e := e) (by decide : Nat.Prime 17)
  obtain ⟨_, unique, _, from_core, _⟩ := facts hP hK E
  have oddImpossible : e % 2 ≠ 1 := by
    intro hr
    have hd := one_add_pow_dvd_of_odd_mul (e0 := 1) (z := 17) hr
    exact S_sq hP hK E (c := 3) (by decide) (by decide) (by decide)
      ((((by decide : 3 * 3 ∣ 1 + 17 ^ 1).trans hd).mul_left _).mul_right _)
  have twiceImpossible : e % 4 ≠ 2 := by
    intro hr
    have hd := one_add_pow_dvd_of_odd_mul (e0 := 2) (z := 17) hr
    have h5 := from_core 5 (by decide) (by decide) (by decide) ((by decide : 5 ∣ 1 + 17 ^ 2).trans hd)
    have h29 := from_core 29 (by decide) (by decide) (by decide) ((by decide : 29 ∣ 1 + 17 ^ 2).trans hd)
    exact (by decide : (5 : ℕ) ≠ 29) (unique 3 (by decide) (by decide) (by decide) 5 h5 29 h29 (by decide) (by decide))
  omega

/-- An exceptional odd prime factor of the core shift in this balanced
five-prime family forces core 17, an exponent divisible by four, and a
positive two-adic exponent congruent to four modulo eight. -/
theorem exceptional_core_only17 {a z e : ℕ} {P : Finset ℕ}
    (ha : 0 < a) (hzset : z ∈ ({7, 11, 17, 19, 31} : Finset ℕ))
    (hP : ∀ p ∈ P, p.Prime ∧ p ≠ 2)
    (E : (2 ^ a + 1) * (1 + z ^ e) * ∏ p ∈ P, (p + 1) =
      2 ^ (a + 1) * z ^ e * ∏ p ∈ P, p)
    (hbad : ∃ q : ℕ, q.Prime ∧ q ≠ 2 ∧ q ∣ 1 + z ^ e ∧ q % 3 ≠ 1) :
    z = 17 ∧ 4 ∣ e ∧ a % 8 = 4 := by
  have hzlist : z = 7 ∨ z = 11 ∨ z = 17 ∨ z = 19 ∨ z = 31 := by simpa using hzset
  have hz : z.Prime ∧ z ≠ 3 := by
    rcases hzlist with rfl | rfl | rfl | rfl | rfl <;> decide
  have noSource : ¬ (3 ∣ 2 ^ a + 1 ∨
      ∃ q ∈ P, q ∣ 2 ^ a + 1 ∧ 3 ∣ q + 1) := by
    intro hs
    obtain ⟨q, hq, hq2, hqd, hq3⟩ := hbad
    exact hq3 (core_shift_primes hP hz.1 hz.2 E hs q hq hq2 hqd)
  have fromSeed : ∀ q : ℕ, q.Prime → q ≠ 2 → q ≠ z → q ∣ 2 ^ a + 1 → q ∈ P := by
    intro q hq hq2 hqz hd
    exact (facts hP (prime_dvd_prime_pow hz.1) E).1 q hq hq2 (by simpa using hqz) hd
  obtain ⟨rfl, ha8⟩ := OMA.SeedSourceRigidity.no_source_only17 ha hzset fromSeed noSource
  exact ⟨rfl, four_dvd_core17 hP E, ha8⟩

end OMA.SeedSourceBalance

#print axioms OMA.SeedSourceBalance.exceptional_core_only17
