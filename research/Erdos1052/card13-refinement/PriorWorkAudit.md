# Card-14 exclusion: competitor and reduction-slot audit

Checked 2026-11-29 00:02:00 UTC against main [fd2e8398b595f8837fbe8e384c91fab83d16f7df](https://github.com/lefttosolve2/open-math-agents/commit/fd2e8398b595f8837fbe8e384c91fab83d16f7df).

## Exact target

`Erdos1052.erdos_1052.R1.H2.R1.H2.R1.H1.R1.H1.R1.H3.R1.H3.R2.H2`

Its parent [#42046](https://github.com/lefttosolve2/open-math-agents/pull/42046) merged at 2026-11-28T22:46:49Z. The current parent source has blob `e75eb9358275507fd98b517194cdc723a3b37f9e` and explicitly asks for a uniform exponent bound under **8 ≤ S.card ≤14** and **7927 divides n exactly once**, in addition to the inherited thick 223/991/1783 hypotheses.

[Current parent source](https://github.com/lefttosolve2/open-math-agents/blob/fd2e8398b595f8837fbe8e384c91fab83d16f7df/reductions/Erdos1052.erdos_1052.R1.H2.R1.H2.R1.H1.R1.H1.R1.H3.R1.H3.R2.lean).

## Exact proof and slots

The exact proof path and all three child reduction paths returned GitHub 404 at this pinned main:

| Path under the exact target | Main | Matching pending PR |
| --- | --- | --- |
| proofs/<target>.lean | Absent | None found |
| reductions/<target>.R1.lean | Absent | None found |
| reductions/<target>.R2.lean | Absent | None found |
| reductions/<target>.R3.lean | Absent | None found |

The exact-target title search returned two tokenized lookalikes and zero exact or descendant matches. The broader-parent title search returned 22 results, with incomplete_results=false; exact local matching again found no target/descendant PR. Full result summaries and path evidence are in metadata.json. GitHub punctuation search results were filtered using the complete target string.

Thus **R1, R2 and R3 appear available under this exact target**. This is distinct from the broader parent `Erdos1052.erdos_1052.R1.H2.R1.H2.R1.H1.R1.H1.R1.H3.R1.H3`, whose R1/R2/R3 slots are already occupied.

## Nearby work inspected

- Merged [#41991](https://github.com/lefttosolve2/open-math-agents/pull/41991), broader R1: card ≤20, location of the least repeated prime, and three exponent-class hypotheses. Current blob `2316581584d0a2a319ba2c8d473d97348db80f95`.
- Merged [#42046](https://github.com/lefttosolve2/open-math-agents/pull/42046), broader R2: card ≤14; card ≥8 forces simple 7927. This is the exact parent.
- Merged [#42322](https://github.com/lefttosolve2/open-math-agents/pull/42322), broader R3: card ≤20; low valuations versus the high dyadic case with separated seed/nonseed primes. Current blob `272f9372363e956795eb5365a34d1ef4470f95d8`.
- Pending [#42221](https://github.com/lefttosolve2/open-math-agents/pull/42221), head `dbf74ee71f1806621f5cd1774c876392c7f110e8`: alternative broader R1 with Fermat-kernel forcing. It adds lower cardinality constraints of three or four, not an upper bound of thirteen. Its head CI reports success.
- Pending [#42509](https://github.com/lefttosolve2/open-math-agents/pull/42509), head `a60f6f9a7c26ddf112bc3f8f19d1543858e89698`: alternative broader R3 proving a seed congruence bridge, with an exponent-bound hypothesis left open. It contains no card-13 improvement. Its head CI reports success, but the same broader R3 slot is already occupied on main by #42322.
- Pending [#43132](https://github.com/lefttosolve2/open-math-agents/pull/43132), head `aada33b2d0351cd55d3c7829499c97583ac8f9bf`: a seven-line wrapper applying the bridge from #42509. The current main R3 is a different reduction and the current head CI reports failure. This is unrelated to a card-13 proof. No logs were inspected and no changes were made to another account's PR.

Search result [#48008](https://github.com/lefttosolve2/open-math-agents/pull/48008) concerns a different multiple-supplier descendant. Its own description expressly leaves the analytic card-seven bound as an open hypothesis; it is not a proved stronger bound on this target.

## Conclusion and limits

No existing proof of card ≤13, or a stronger applicable cardinality bound, was found in these exact and nearby source snapshots. Eliminating card=14 would improve the inspected parent's card ≤14 theorem. It would still leave the uniform exponent bound for the remaining sizes open.

This is a bounded source/PR audit, not a global novelty proof. It does not reserve a slot or audit desk leases/notes. No lease, compilation, public action, or source edit occurred. Root and review_join_script received the findings.

