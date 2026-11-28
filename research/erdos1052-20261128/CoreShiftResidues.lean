import SeedSourceBalance

/-!
# Core-shift residues in the balanced five-prime family

The local balance primitives are the `S_mem`, `S_sq`, and two used components
of `facts` from @adammcarter's Erdos1052.erdos_1052.R1.H2.R1. The prime-divisor
argument is adapted from that author's `exists_prime_mod3`. Source Git blobs
and PR40871 attribution are recorded in the imported SeedSourceBalance module.

The new residue argument divides an even-exponent 17-core shift by two.
Its odd part is 1 modulo 3. A prime factor 2 modulo 3 would force another
such factor in the quotient. Unique sourcing of 3 makes those factors equal,
contradicting the exclusion of a squared prime outside the repeated core.

The final theorem combines this argument with the checked five-core refinement
in SeedSourceBalance. The balance equation remains an explicit hypothesis;
this is a structural theorem, not a uniform bound on unitary perfect numbers.
-/

namespace OMA.CoreShiftResidues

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

private theorem core_facts {m K K' : ℕ} {N P : Finset ℕ}
    (hP : ∀ p ∈ P, p.Prime ∧ p ≠ 2)
    (hK : ∀ c : ℕ, c.Prime → c ∣ K → c ∈ N)
    (E : (2 ^ m + 1) * K' * ∏ p ∈ P, (p + 1) = 2 ^ (m + 1) * K * ∏ p ∈ P, p) :
    (∀ c : ℕ, c.Prime → c ≠ 2 → c ∉ N → ∀ p ∈ P, ∀ p' ∈ P,
      c ∣ p + 1 → c ∣ p' + 1 → p = p') ∧
    (∀ c : ℕ, c.Prime → c ≠ 2 → c ∉ N → c ∣ K' → c ∈ P) := by
  constructor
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
  · intro c hc hc2 hcz hd
    exact S_mem hP hK E hc hc2 hcz ((hd.mul_left _).mul_right _)

private theorem prime_dvd_prime_pow {z e : ℕ} (hz : z.Prime) :
    ∀ c : ℕ, c.Prime → c ∣ z ^ e → c ∈ ({z} : Finset ℕ) :=
  fun _ hc hd => Finset.mem_singleton.mpr ((Nat.prime_dvd_prime_iff_eq hc hz).mp
    (hc.dvd_of_dvd_pow hd))

private lemma exists_prime_mod_three_two :
    ∀ N : ℕ, N % 3 = 2 → ∃ p, p.Prime ∧ p ∣ N ∧ p % 3 = 2 := by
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
    have h1 : N.minFac % 3 = 1 := by omega
    obtain ⟨k, hk⟩ := hqd
    have hk2 : k % 3 = 2 := by
      have : (N.minFac * k) % 3 = 2 := by rw [← hk]; exact hN
      rw [Nat.mul_mod, h1] at this
      omega
    have hklt : k < N := by
      have hk0 : 0 < k := by omega
      calc
        k = 1 * k := (one_mul _).symm
        _ < N.minFac * k := Nat.mul_lt_mul_of_pos_right hq.one_lt hk0
        _ = N := hk.symm
    obtain ⟨p, hp, hpd, hp2⟩ := ih k hklt hk2
    exact ⟨p, hp, hpd.trans (Dvd.intro_left _ hk.symm), hp2⟩

/-- An even-exponent 17-core has no exceptional odd prime in its core shift. -/
theorem core17_even_shift_primes {a e : ℕ} {P : Finset ℕ}
    (hP : ∀ p ∈ P, p.Prime ∧ p ≠ 2)
    (E : (2 ^ a + 1) * (1 + 17 ^ e) * ∏ p ∈ P, (p + 1) =
      2 ^ (a + 1) * 17 ^ e * ∏ p ∈ P, p)
    (heven : e % 2 = 0) :
    ∀ q : ℕ, q.Prime → q ≠ 2 → q ∣ 1 + 17 ^ e → q % 3 = 1 := by
  have hK := prime_dvd_prime_pow (e := e) (by decide : Nat.Prime 17)
  obtain ⟨unique, fromCore⟩ := core_facts hP hK E
  have hD3 : (1 + 17 ^ e) % 3 = 2 := by
    obtain ⟨k, rfl⟩ : ∃ k, e = 2 * k := ⟨e / 2, by omega⟩
    norm_num [pow_mul, Nat.add_mod, Nat.pow_mod]
  have hD4 : (1 + 17 ^ e) % 4 = 2 := by
    norm_num [Nat.add_mod, Nat.pow_mod]
  have h17 : ¬ 17 ∣ 1 + 17 ^ e := by
    intro hd
    have hm := Nat.mod_eq_zero_of_dvd hd
    by_cases he : e = 0 <;> simp [he, Nat.add_mod, Nat.pow_mod] at hm
  have outside {q : ℕ} (hd : q ∣ 1 + 17 ^ e) : q ∉ ({17} : Finset ℕ) := by
    intro hq
    exact h17 (Finset.mem_singleton.mp hq ▸ hd)
  let C := (1 + 17 ^ e) / 2
  have hD : 1 + 17 ^ e = 2 * C := by dsimp [C]; omega
  have hCD : C ∣ 1 + 17 ^ e := by rw [hD]; exact dvd_mul_left C 2
  have hC3 : C % 3 = 1 := by omega
  have hC2 : C % 2 = 1 := by omega
  intro q hq hq2 hqd
  by_contra hbad
  have hq3 : q % 3 = 2 := by
    have hn0 : q % 3 ≠ 0 := by
      intro h
      have : 3 ∣ 1 + 17 ^ e := (Nat.dvd_of_mod_eq_zero h).trans hqd
      omega
    omega
  have hqC : q ∣ C :=
    ((Nat.coprime_primes hq Nat.prime_two).mpr hq2).dvd_of_dvd_mul_left
      (by simpa only [hD] using hqd)
  obtain ⟨d, hd⟩ := hqC
  have hd3 : d % 3 = 2 := by
    have hm : (q * d) % 3 = 1 := by rw [← hd]; exact hC3
    rw [Nat.mul_mod, hq3] at hm
    omega
  obtain ⟨r, hr, hrd, hr3⟩ := exists_prime_mod_three_two _ hd3
  have hdC : d ∣ C := by rw [hd]; exact dvd_mul_left d q
  have hrC : r ∣ C := hrd.trans hdC
  have hr2 : r ≠ 2 := by
    intro heq
    have : 2 ∣ C := heq ▸ hrC
    omega
  have hrD : r ∣ 1 + 17 ^ e := hrC.trans hCD
  have hqP : q ∈ P := fromCore q hq hq2 (outside hqd) hqd
  have hrP : r ∈ P := fromCore r hr hr2 (outside hrD) hrD
  have hqr : q = r := unique 3 (by decide) (by decide) (by decide)
    q hqP r hrP (Nat.dvd_of_mod_eq_zero (by omega)) (Nat.dvd_of_mod_eq_zero (by omega))
  subst r
  have hsquare : q * q ∣ C := by rw [hd]; exact mul_dvd_mul (dvd_refl q) hrd
  exact S_sq hP hK E hq hq2 (outside hqd)
    (((hsquare.trans hCD).mul_left _).mul_right _)

/-- Every odd prime in the core shift of the positive balanced five-core
family is 1 modulo 3. Thus its exceptional-core-shift subcase is empty. -/
theorem five_core_shift_primes {a z e : ℕ} {P : Finset ℕ}
    (ha : 0 < a) (hzset : z ∈ ({7, 11, 17, 19, 31} : Finset ℕ))
    (hP : ∀ p ∈ P, p.Prime ∧ p ≠ 2)
    (E : (2 ^ a + 1) * (1 + z ^ e) * ∏ p ∈ P, (p + 1) =
      2 ^ (a + 1) * z ^ e * ∏ p ∈ P, p) :
    ∀ q : ℕ, q.Prime → q ≠ 2 → q ∣ 1 + z ^ e → q % 3 = 1 := by
  intro q hq hq2 hqd
  by_contra hbad
  obtain ⟨rfl, he4, _⟩ := OMA.SeedSourceBalance.exceptional_core_only17
    ha hzset hP E ⟨q, hq, hq2, hqd, hbad⟩
  exact hbad (core17_even_shift_primes hP E (by omega) q hq hq2 hqd)

end OMA.CoreShiftResidues

#print axioms OMA.CoreShiftResidues.core17_even_shift_primes
#print axioms OMA.CoreShiftResidues.five_core_shift_primes
