import Fermat55Application

/-!
# F55 forces the exceptional repeated odd prime

The known F55 factor is Robinson's (discovered 1956; recorded in his 1958
report). Its checked primality and Fermat-divisibility certificates are reused
from the preceding F55 packet. The successor tail 11299 -> 5^2 is already used
by @studer in `E1052NewSieve.block_807`, merged commit
01c1d8f990042852b4d4f1abd9f003fc9200954b. Here the F55 prime supplies a new
forcing source for that tail, excluding class 55 without fixing the exponent
of 3. This does not claim to subsume every case of the earlier 807 exclusion.

The actual unitary-divisor product proof is credited to @adammcarter.
The odd-multiple exponent lift follows @Pixelstorm44's liftTest in PR #38836.
This file supplies a necessary residue exclusion; it does not prove a uniform
bound on the 2-adic valuation or solve the sole-kernel-three target.
-/

namespace Erdos1052Fermat55AllSmallKernels

open Erdos1052TwoSources Erdos1052Fermat55

theorem prime_11299 : Nat.Prime 11299 := by norm_num

theorem divisor_11299 : 11299 ∣ 4179340454199820289 + 1 := by norm_num

theorem square_five_dvd_successor : 5 ^ 2 ∣ 11299 + 1 := by norm_num

/-- A square contributed by a simple odd prime's successor must belong to
the designated repeated odd prime. -/
theorem simple_successor_square_forces_kernel {n z p c : ℕ}
    (hn : Erdos1052.IsUnitaryPerfect n)
    (hunique : ∀ r, r.Prime → r ≠ 2 → r ^ 2 ∣ n → r = z)
    (hp : p.Prime) (hpn : p ∣ n) (hps : ¬ p ^ 2 ∣ n)
    (hc : c.Prime) (hc2 : c ≠ 2) (hcs : c ^ 2 ∣ p + 1) : c = z := by
  have hpos := hp.factorization_pos_of_dvd hn.2.ne' hpn
  have hlt : ¬ 2 ≤ n.factorization p := fun he =>
    hps ((hp.pow_dvd_iff_le_factorization hn.2.ne').mpr he)
  have he : n.factorization p = 1 := by omega
  have hsuc : p + 1 ∣ 2 * n := by
    simpa [he, Nat.add_comm] using component_dvd_two_mul hn hp hpn
  have hcop : c.Coprime 2 := hc.coprime_iff_not_dvd.mpr
    (fun h => hc2 ((Nat.prime_dvd_prime_iff_eq hc Nat.prime_two).mp h))
  exact hunique c hc hc2 ((hcop.pow_left 2).dvd_of_dvd_mul_left (hcs.trans hsuc))

/-- If the F55 prime divides an actual unitary perfect number with at most
one designated repeated odd prime, it must itself be that repeated prime. -/
theorem fermat55_divisor_forces_kernel {n z : ℕ}
    (hn : Erdos1052.IsUnitaryPerfect n)
    (hunique : ∀ p, p.Prime → p ≠ 2 → p ^ 2 ∣ n → p = z)
    (hPn : 4179340454199820289 ∣ n) : z = 4179340454199820289 := by
  by_contra hz
  have hPs : ¬ 4179340454199820289 ^ 2 ∣ n := fun h =>
    hz (hunique _ prime_P (by decide) h).symm
  have h3 : 3 = z := simple_successor_square_forces_kernel hn hunique
    prime_P hPn hPs (by decide) (by decide) nine_dvd_P_add_one
  have hRn : 11299 ∣ n := odd_prime_dvd_of_simple_successor hn
    prime_P hPn hPs prime_11299 (by decide) divisor_11299
  have hRs : ¬ 11299 ^ 2 ∣ n := by
    intro h
    have := hunique _ prime_11299 (by decide) h
    omega
  have h5 : 5 = z := simple_successor_square_forces_kernel hn hunique
    prime_11299 hRn hRs (by decide) (by decide) square_five_dvd_successor
  omega

private theorem lift_odd_multiple {b d e q : ℕ}
    (hr : e % (2 * d) = d) (hq : q ∣ b ^ d + 1) : q ∣ b ^ e + 1 := by
  have he : e = d * (2 * (e / (2 * d)) + 1) := by
    have hh := Nat.div_add_mod e (2 * d)
    rw [hr] at hh
    nlinarith only [hh]
  have ht := Odd.nat_add_dvd_pow_add_pow (b ^ d) 1
    (n := 2 * (e / (2 * d)) + 1) ⟨_, rfl⟩
  rw [one_pow, ← pow_mul, ← he] at ht
  exact hq.trans ht

/-- The class-55 exponent residue forces the known F55 prime into n. -/
theorem fermat55_dvd_of_factorization_residue {n : ℕ}
    (hn : Erdos1052.IsUnitaryPerfect n)
    (hres : n.factorization 2 % 2 ^ 56 = 2 ^ 55) :
    4179340454199820289 ∣ n := by
  have hpos : 1 ≤ n.factorization 2 := by
    have hm := Nat.mod_le (n.factorization 2) (2 ^ 56)
    rw [hres] at hm
    exact le_trans (by norm_num : 1 ≤ (2 : ℕ) ^ 55) hm
  have h2n : 2 ∣ n := (Nat.prime_two.dvd_iff_one_le_factorization hn.2.ne').mpr hpos
  have hres' : n.factorization 2 % (2 * 2 ^ 55) = 2 ^ 55 := by
    norm_num at hres ⊢
    exact hres
  apply odd_prime_dvd_of_component hn Nat.prime_two h2n prime_P (by decide)
  simpa only [Nat.add_comm] using
    lift_odd_multiple (b := 2) (d := 2 ^ 55) (e := n.factorization 2)
      (q := 4179340454199820289) hres' dvd_F55_P

theorem factorization_exclude_fermat55_of_ne {n z : ℕ}
    (hn : Erdos1052.IsUnitaryPerfect n)
    (hunique : ∀ p, p.Prime → p ≠ 2 → p ^ 2 ∣ n → p = z)
    (hz : z ≠ 4179340454199820289) :
    n.factorization 2 % 2 ^ 56 ≠ 2 ^ 55 := by
  intro hres
  exact hz (fermat55_divisor_forces_kernel hn hunique
    (fermat55_dvd_of_factorization_residue hn hres))

theorem exclude_fermat55_of_ne {n z : ℕ}
    (hn : Erdos1052.IsUnitaryPerfect n)
    (hunique : ∀ p, p.Prime → p ≠ 2 → p ^ 2 ∣ n → p = z)
    (hz : z ≠ 4179340454199820289) :
    padicValNat 2 n % 2 ^ 56 ≠ 2 ^ 55 := by
  simpa only [Nat.factorization_def n Nat.prime_two] using
    factorization_exclude_fermat55_of_ne hn hunique hz

/-- In particular, every designated repeated odd prime below P is covered. -/
theorem exclude_fermat55_of_lt {n z : ℕ}
    (hn : Erdos1052.IsUnitaryPerfect n)
    (hunique : ∀ p, p.Prime ∧ p ≠ 2 ∧ p ^ 2 ∣ n ↔ p = z)
    (hz : z < 4179340454199820289) :
    padicValNat 2 n % 2 ^ 56 ≠ 2 ^ 55 :=
  exclude_fermat55_of_ne hn
    (fun p hp hp2 hps => (hunique p).mp ⟨hp, hp2, hps⟩) (ne_of_lt hz)

/-- Exact sole-kernel-three corollary. No additional restriction on v3(n)
is required for this residue exclusion. -/
theorem exclude_fermat55_kernel_three {n : ℕ}
    (hn : Erdos1052.IsUnitaryPerfect n)
    (hunique : ∀ p, p.Prime ∧ p ≠ 2 ∧ p ^ 2 ∣ n ↔ p = 3) :
    padicValNat 2 n % 2 ^ 56 ≠ 2 ^ 55 :=
  exclude_fermat55_of_lt hn hunique (by decide)

#print axioms prime_11299
#print axioms divisor_11299
#print axioms square_five_dvd_successor
#print axioms simple_successor_square_forces_kernel
#print axioms fermat55_divisor_forces_kernel
#print axioms fermat55_dvd_of_factorization_residue
#print axioms factorization_exclude_fermat55_of_ne
#print axioms exclude_fermat55_of_ne
#print axioms exclude_fermat55_of_lt
#print axioms exclude_fermat55_kernel_three

end Erdos1052Fermat55AllSmallKernels
