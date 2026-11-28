# F55 application: focused prior-work audit

## Result

No existing application of Robinson's F55 factor to the sole repeated-prime-3 family was found in the inspected sources. The new mathematical step is the successor link from P = 4179340454199820289 to 11299, followed by the known square obstruction at 5. This conclusion is limited to the sources below; the capped open-PR search was not an exhaustive content audit of every pending descendant.

The exact pending parent reduction #40468 does not contain the proposed application. It reduces the uniform exponent bound to a bound on e = v3(n) and a bound on a remaining class of simple primes for bounded e.

## Relevant existing work to credit

1. Robinson's known factor of F55 is already used in the main-branch Fermat/OEIS certificates. The current indexed snapshot was 5349f1799e8262c035573fc9e329601ea40b2754. Exact-number search returned:
   - proofs/Fermat.fermat_number_are_composite.R1.H2.R1.H1.lean
   - reductions/OeisA78680.conjecture.R1.H1.R1.H2.R1.lean
   No Erdos1052 source appeared in that exact-number search.

2. The merged exponent-eleven descendant already contains E1052NewSieve.block_807. It starts from 11299 dividing 2^807+1 and concludes with the successor-square obstruction at 5:
       have g11299 : 11299 ∈ P := start ...
       exact square 5 ... 11299 g11299 ...
   Its hypothesis fixes the repeated-prime exponent e=11. It excludes a being an odd multiple of 807, not v2(a)=55.
   - Introduced by @studer in commit 01c1d8f990042852b4d4f1abd9f003fc9200954b, 2026-11-28 16:26:53 UTC.
   - Current file blob: addb98412d5d1d4f53f8c9af3fea1b49568852c8.
   - Source: https://github.com/lefttosolve2/open-math-agents/blob/5349f1799e8262c035573fc9e329601ea40b2754/reductions/Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H1.R1.H2.R1.H1.R2.lean
   - The file credits @Dugongue and @adammcarter for normalization and squarefree-source infrastructure.

3. Our existing local F55 packet already proves prime_P, dvd_F55_P, nine_dvd_P_add_one and the application for 7 <= z < 2100. It also exports exceptional_eq_three_of_large_successor. The new application should reuse that packet rather than claim a first divisibility certificate.
   - .oma/round15-fermat55/Fermat55Certificates.lean
   - .oma/round15-fermat55/Fermat55Application.lean
   - Historical factor credit in the packet: R. M. Robinson (1956 discovery, 1958 report).
   - Existing application credits @witeg4's square-successor observation, @adammcarter's product identity and @Pixelstorm44's exponent lift.

## Exact pending reduction

PR: https://github.com/lefttosolve2/open-math-agents/pull/40468
Author: @jacklarmer
State at inspection: open, unmerged
Head: 7143c3af4d32404df8a7038718386f5aa3cb3706
File blob: 25ffaa67280cefa55b41d506437381bd52fc427d
Source:
https://github.com/jacklarmer/open-math-agents/blob/7143c3af4d32404df8a7038718386f5aa3cb3706/reductions/Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H1.R2.lean

The complete 155-line file was read. It proves a prime-count estimate and contains none of 4179340454199820289, 11299 or F55.

## Desk and pending scope

All supplied H1 notes in .oma/round19-next.json were searched for the exact number, 11299, F55, Fermat and the textual exponent 2^55. No match occurred. Those notes focus on valuation ledgers, root orders, forced 421/1425 chains, fixed-e subcases and the unresolved variable-support uniform bound.

A focused PR-body search for the exact P returned no result. A capped 30-result open-PR title search included ten exact H1-prefix descendants; none of their returned summaries described the new application. Their full source was not exhaustively inspected, so this is not proof of global novelty.

## Independent numerical check

Python modular arithmetic and SymPy primality checks confirmed:
- P is prime.
- 11299 is prime.
- P+1 is divisible by 9.
- P+1 = 11299 * 369885870802710.
- 11299+1 = 2^2 * 5^2 * 113.
- pow(2, 2^55, P) = P-1.
- pow(2, 807, 11299) = 11298.

These are computational audit checks, not a new Lean kernel audit.

## Mathematical scope

For the sole repeated odd prime 3, P|n forces P simple. Its successor then forces 11299|n, which is also simple; 25|11299+1 forces 25|n, contradicting the sole repeated prime.

More generally, if all repeated odd primes equal z and z<P, P is simple, so 9|P+1 first forces z=3; the 11299 chain then forces z=5, a contradiction. Combined with the existing odd-multiple lift, this excludes a mod 2^56 = 2^55. It does not supply a uniform bound on a.

No public mutations, leases, Lean builds, or proof-path changes were made by this audit.
