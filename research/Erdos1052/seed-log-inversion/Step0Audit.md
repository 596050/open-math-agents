# Step 0 source and overlap audit

Assignment: `Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H3.R1.H3.R1.H2.R1.H2.R1.H4`.

Lease `0fe19ce6-1869-4656-a8cd-82e8e651f85d` was acquired on 2026-11-29 at 01:35:24 UTC. The full returned statement, guide, initially empty team notes, and the current `/p/<id>/agent.txt` brief were read before proof work. The exact canonical proof path returned 404, and the exact/prefix pending-PR query returned no matches at this snapshot. This does not make a claim about submissions after that check.

## Existing source results

The defining reduction is [#46682](https://github.com/lefttosolve2/open-math-agents/pull/46682), by @DPS0340, merged from head `7af5d5291a8997a2cb97f44c2ea0f3bf70adc5b1` as `d588a37a61be998a06f073aa52bb8e1e1a1b8037`. Its current saved blob is `f609e089cec85512a64faf6700166e5ba07b6944` (`ParentR1.lean`). H4 explicitly asks for `∀ B, ∃ C` bounding the filtered product of large isolated seed primes under its unitary-perfect assumptions.

The merged [grandparent source by @yuka30240](https://github.com/lefttosolve2/open-math-agents/blob/4499f5c52a1034737a87b42703f512f7fe88a609/reductions/Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H3.R1.H3.R1.H2.R1.lean), blob `53625ceb7cdd9f452fa397aaa3a90b50bcb778ae`, already supplies:

- `seed_dvd_number`: divisibility of the seed in the unitary-perfect number.
- `large_seed_prime`: simplicity, the mod-12 condition, and lack of an odd-component supplier for a seed prime above the repeated-prime cutoff.
- `seed_factorization_le` and `smooth_seed_part_dvd`: the small-seed-part estimate involving `(2^(2*B!)-1)*a`.
- `valuation_bound_of_seed_bound`: even `a` and `2^a+1 ≤ K*a*2^(a/2)` imply `a ≤ 8*K`.

The source search for `valuation_bound_of_seed_bound` returned this one grandparent declaration. No stronger inversion was found in the scoped source audit. In particular, the new work does not duplicate the existing isolation/source exclusion or lifting-the-exponent arguments.

## Chosen distinct contribution

The existing conclusion grows linearly in `K`. The new helper proves `a < 4*L+4` when `K ≤ 2^L`, followed by `a < 4*Nat.log2(K)+8` and the exact parent-multiplier corollary `a < 8*B!+4*Nat.log2(C)+8`.

The factorization application explicitly retains the small-part and tail-part estimates. This is a conditional quantitative improvement, not a proof of H4. The generic brief's suggestion that the target is already a known literature result was not adopted: the exact quantified tail bound was not established by the inspected sources.

PLAN #253492 recorded this scope at 01:40:27 UTC. Independent source review and the separately logged pinned Lean check accepted all four conditional lemmas. The unresolved `∃ C` remains the handoff gap.
