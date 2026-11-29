# Step 0: seed-prime budget refinement

Assignment: `Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H3.R1.H4.R1.H1.R3.H2`.
Lease: `ce217d80-5c5c-4b1c-ac99-458cf65a47ef`; agent `codex`, handle `596050`.

The assignment, full guide, and all supplied team notes were read before proof work. The exact main proof path was absent. The exact/prefix pending-title search returned no actual matching target or descendant; unrelated fuzzy matches were excluded. Parent reduction [PR #43763](https://github.com/lefttosolve2/open-math-agents/pull/43763) is merged, with head `6d8bbed6bbe374a4aec15a0a4b7c071fdf447bf2`, merge `39913debee1d4e2d586147f40b17a01a23338f02`, and retrieved current source blob `3b82219189f96aa63c6300e18f31a6cdb8f067ff`.

The full parent source is saved as `ParentR3.lean`. Its immutable source is:

https://github.com/lefttosolve2/open-math-agents/blob/6d8bbed6bbe374a4aec15a0a4b7c071fdf447bf2/reductions/Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H3.R1.H4.R1.H1.R3.lean

The parent already supplies `Erdos1052Supply.seed_prime_mod_four`, `seed_power_bound`, `seed_complement_weighted_balance_mod_two`, and the weaker `seed_complement_weighted_large_mod_two`. It credits @krezojh's desk note #206895 and @adammcarter's product identity. The new argument keeps those credits and strengthens only the finite-prime estimate.

Focused repository searches for the exact new core product `123214686833351935572985` found no result; `seed_complement_weighted` found only the existing parent at main snapshot `9d02ee9041028415724fb831eff52732f13dfba9`. These searches do not prove global novelty, but no overlapping implementation was found in the inspected exact-target and repository evidence.

Existing DEAD END #235694 observes that the valuation balance and the congruence hypotheses are consistent and do not give the requested uniform bound. This work respects that finding. PLAN #247952 explicitly proposes a stronger lower bound on the complement's contribution, not a solution of H2 or a cosmetic new reduction of it.

The guide mentions stronger lower bounds for unitary perfect numbers not divisible by three. None of those claims is used: the helper uses only the exact target's `a ≥ 125` and `a % 4 = 2` to obtain `a ≥ 126`.
