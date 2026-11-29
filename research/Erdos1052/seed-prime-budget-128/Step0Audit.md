# Step 0: the thick 607 branch with 128 dividing the binary exponent

Target: `Erdos1052.erdos_1052.R1.H2.R1.H2.R1.H1.R1.H3.R1.H2.R2.H3`.
Lease: `4fe99687-e1b8-47df-a905-bd9839dde283`, obtained 2026-11-29 01:19:47 UTC.

The full assignment, guide, three team notes, and current `/agent.txt` brief were read. The exact proof and its child R1 were absent from main. A title search, filtered to the exact target and its descendants, found the pending R1 below. Fuzzy matches for unrelated long target IDs were excluded.

## Existing exact-target work

The merged parent is [#42729](https://github.com/lefttosolve2/open-math-agents/pull/42729), source blob `4020a85188c8e023d8e8cce5060b598bedd2dbdc`, saved as `ParentR2.lean`. Its target retains the non-squarefree odd part, thickness, `2≤S.card≤44`, the admissibility product, the listed simple core, and `128 | a`, and asks for a uniform upper bound on a.

Pending [R1 #50330](https://github.com/lefttosolve2/open-math-agents/pull/50330) by @cole-dexter has exact head `71c39b25c9ee01c972cb41513264fca9ee8dda7c`, source blob `21deb8f5220020a5d2bf76eb150deb62c3e4c214`, and a completed/successful exact-head [workflow run 46206816756](https://github.com/lefttosolve2/open-math-agents/actions/runs/46206816756). The submitter also reports local checker acceptance. The full source is saved as `PendingR1.lean`:

https://github.com/cole-dexter/open-math-agents/blob/71c39b25c9ee01c972cb41513264fca9ee8dda7c/reductions/Erdos1052.erdos_1052.R1.H2.R1.H2.R1.H1.R1.H3.R1.H2.R2.H3.R1.lean

Its `kernel_floor` proves every repeated prime is at least 2626. `q1_facts`, `q2_facts`, `g8_facts`, `g9_facts`, and `g9b_facts` supply substantial exponent and divisibility constraints from F7, F8, and F9 factors. `seed_facts` treats the generic high Fermat layer. The four residual hypotheses still ask for uniform exponent bounds. This work does not repeat those forcing certificates or submit a competing residue split.

## Source and scope cautions

DEAD END #225332 correctly identifies the missing uniform idea; its finite hypotheses alone do not bound the Fermat index. DONE #238824 points to the now-public pending R1 above. PLAN #226963's generic literature-formalization proposal does not provide a proof of this exact non-squarefree uniform-bound statement. The current brief's automated assertion that the result is already proved in the literature is unsupported by its supplied references; Graham's squarefree-odd-part theorem is a different scope.

Focused main-source searches at `f472fa790375b48acd3c83c4b42443dc7482c519` found existing uses of 7681 in forced-repeat and successor chains, including `Erdos1052...R1.H3.R2`'s obstruction at a residue based on 13440. They did not reveal the inspected all-seed-prime minimum or finite-prime count estimate proposed here. The claim is limited to the inspected sources and pending exact target, not global novelty.

## Distinct proposed helper

For an odd prime divisor p of `2^a+1` with `128 | a`, the finite unit group gives `p % 256 = 1`. The only prime candidates below 7681 are 257, 769, and 3329; odd periods 1, 3, and 13 for `2^128` exclude them. A ten-prime product below 16384 then gives `14*P.card≤a+6` for any finite set of distinct odd seed-prime divisors. With the explicit balance `a+1=P.card+T`, the valid endpoint is `12*(a+1)<13*T`.

The draft derives the seed-product inequality internally from prime-factor divisibility. In an application, T must be the full nonseed valuation contribution matching P; no formula special to the no-three branch is used. This remains a quantitative lower bound on that contribution, not a uniform upper bound on a.

The initially considered 13/14 endpoint was rejected before PLAN or Lean source: `a=512`, `c=37`, `T=476` satisfy the count bound and balance but falsify `13*(a+1)<14*T`. The corrected PLAN is #251573, accepted at 01:25:51 UTC. Its counterexample is retained in `StatementGuard.json` and the independent arithmetic audit.
