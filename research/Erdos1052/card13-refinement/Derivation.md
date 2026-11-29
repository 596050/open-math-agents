# Derivation and source comparison: excluding cardinality14

## Scope and current validation

The proposed new result is `Erdos1052Card13.card_le_thirteen`: under a subset of the actual H2 assumptions of merged [PR42046](https://github.com/lefttosolve2/open-math-agents/pull/42046), the repeated odd-prime set S has at most13 members. The canonical reduction retains every original assumption and leaves two uniform exponent-bound questions open, for cardinalities8–10 and11–13.

Current canonical SHA256:
`b20add9f7be147961dfb4f9dbf618cbe9830c2a4e03652e01988f8082f1a3a12`.

Official static lint passes (`canonical-lint.json`). Independent mathematical review covers the arithmetic, actual-target bridge, and H1/H2/main case split; `IndependentAudit.md` records the reviewed revision and the sole subsequent numeral-coprimality repair.

The first 150-second arithmetic attempt timed out without output. A later run finished in 207.86 seconds with one unsolved numeral coprimality side-condition (`Odd 19` after `norm_num`). That run audited `core_gap`, `member_floor`, and `final_weight` with only the permitted axioms; the affected `nineteen_supplier` was not accepted. The side-condition was replaced by `(by decide : Nat.Coprime 2 19)` in all synchronized sources. The repaired arithmetic run was externally killed (exit -9 after 36.64 seconds) without diagnostics; its cause is not established.

Root independently checked the exact replacement in `CoprimeCertificate.lean`, importing only `Init.Data.Nat.Coprime`. Pinned Lean 4.33.1 accepted it in 3.569 seconds, exit 0, with warnings treated as errors, and its axiom audit is empty. `CoprimeCertificate.log` and `.json` preserve the result and exact command. This certifies the missing side-condition only. The entire repaired arithmetic file and the complete original ancestor import remain unverified locally. Official CI must establish full kernel acceptance and audit the final theorem.

## 1. A stronger gap from the forced simple core

Let
C={3,5,7,19,31,223,991,1783,7927}.

The parent setup7/facts machinery identifies P as the simple odd primes. The first eight members of C are below the parent's2100 lower bound for repeated primes, so their stated divisibility into n puts them in P. For7927, the actual H2 explicitly supplies both7927|n and not7927²|n; the proof uses both to establish7927∈P.

The exact products are

- product(p+1 over C)=386188542298030080;
- product(p over C)=193171615906768485;
- product((p+1)/p over C)=536870912/268542979.

For any q∈P outside C, the already proved S_abund applied to C union{q} gives

(q+1)*386188542298030080 ≤ 2*q*193171615906768485.

Consequently107523*q≥268435456, and q≥2497. This is the new `gap2497` step. No primality claim about2497 is needed.

## 2. The repeated-prime floor at the excluded cardinality

Assume |S|≥14. Every admissibility factor is at least1 because z≥|S|+3. Hence each factor is at most the whole product and therefore at most2101/2097. Clearing the positive denominator gives

4z≥2101|S|+6299.

For |S|≥14 this implies z≥8929; the formal bridge needs only the weaker z≥7927 statement `min7927_card14`.

This stronger floor is essential in the new source-of19 classification. The old2100 floor would not exclude a repeated prime between2100 and2496. The code explicitly uses hN7, not hNb, when proving a factor r<2497 lies outside the repeated set.

## 3. Improving the simple supplier of19

The parent's existing argument gives a simple supplier p with19|(p+1), p≥34959, and19² not dividing p+1. For an odd prime r dividing p+1:

- if r is repeated and r<2497, the preceding member floor is a contradiction;
- otherwise facts.S1 puts r in P;
- the new core gap implies r is in C or at least2497;
- uniqueness of simple suppliers excludes core factors3,5,7,31,223,991: each would force p to be5,19,223,991,1783,7927 respectively, contradicting p≥34959;
- core7927 is already above2497.

Thus r=19, r=1783, or r≥2497.

Write p+1=38*2^e*m with m odd. If m=1 and p<94885, the lower bound34959 leaves only e=10 or11:

-38911=167*233;
-77823=3*25941.

Both contradict primality. If m is not1, choose an odd prime factor r and write p+1=38*r*b with b≥1. The r=19 case violates the square restriction. For r=1783, the upper bound forces b=1 and p=67753=7*9679. Finally r≥2497 gives p≥38*2497-1=94885.

This is the complete `nineteen_supplier` argument; the factorization helpers are copied and credited from the merged Erdos1052C9 source.

## 4. The exact weight certificate

The full path estimate continues to use the merged masterU theorem. Its hypotheses, binary-factor allowance, repeated-component allowance, and other prime-chain weights are unchanged.

| Quantity | Parent #42046 | New cardinality14 argument |
|---|---:|---:|
| Admissibility divisor d |18|17|
| Source-of19 floor |73453|94885|
| Final factor in the19 weight |73454/73452|94886/94884|
| Resulting core gap used for low factors |1899-classification|2497 outside the nine-prime core|

The d=17 budget is valid because17≤|S|+3 when |S|≥14. It simplifies to D=1400/9351921. The final exact masterU total becomes

694736508789341801124692856873680896 /
347369025471577397554265129620931175,

which is approximately1.999995560474. Its positive gap below2 is exactly

1542153812993983837402368181454 /
347369025471577397554265129620931175.

The contradiction therefore excludes every |S|≥14 under the helper's hypotheses. In particular it removes the cardinality14 endpoint of the current8–14 assignment.

## 5. Canonical reduction and exact source changes

`ReductionR1.lean` uses only the merged original parent import. H1 is the original H2 premise list with the additional condition |S|≤10; H2 is the same premise list with11≤|S| and |S|≤13. Main derives |S|≤13, splits at10, and combines the two assumed uniform bounds with max. Neither remaining bound is asserted proved.

`NodeCard14.diff` records the exact adaptation of `refined_node_pair_in`. Besides the new core gap and supplier argument, only the d17 budget and associated19-chain weights change. The unused old hgap parameter/local/call argument were removed. Both inherited2,000,000-heartbeat scopes were retained for the long proofs. All diagnostic commands are omitted from the canonical reduction; its only definitions are H1 and H2.

## Sources and reuse

- `BaselineR2.lean`: merged #42046, source blob `e75eb9358275507fd98b517194cdc723a3b37f9e`, credited to @CBaquero; that source credits notes196428,196332,197542.
- `AncestorC16.lean`: current merged ancestor source blob `45693c5e2406ee85567c60885f15dfabfb05308c`; masterU at1382 and C9 factorization helpers at660/671.
- `Arithmetic14.json`: independently computed exact rational certificate.
- `IndependentAudit.md`: separate read-only arithmetic, supplier, bridge and canonical-statement review.
- A fresh scoped prior-work audit at main `fd2e8398b595f8837fbe8e384c91fab83d16f7df` found no exact proof, no occupied child R1/R2/R3 slot, and no nearby cardinality13 result. Parent #42322 concerns dyadic separation; #42509/#43132 concern a seed-congruence bridge.

PLAN234270 reserves this specific cardinality-endpoint attack. No uniform bound on a or n is claimed.

