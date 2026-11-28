# The F55 factor forces the repeated odd prime

## Checked scope

Let `n` be an actual unitary perfect number and assume

```lean
∀ p, p.Prime → p ≠ 2 → p ^ 2 ∣ n → p = z
```

The new structural theorem `fermat55_divisor_forces_kernel` proves

```lean
4179340454199820289 ∣ n → z = 4179340454199820289
```

Consequently, `exclude_fermat55_of_ne` proves

```lean
padicValNat 2 n % 2 ^ 56 ≠ 2 ^ 55
```

whenever `z ≠ 4179340454199820289`. This includes the sole-repeated-odd-prime-three family, with no restriction on the exponent of 3. The exact equivalence-form corollary is `exclude_fermat55_kernel_three`.

This is a necessary residue exclusion. It does **not** bound the exponent of 2 uniformly, solve the assigned H1 statement, or exclude the exceptional kernel `z = 4179340454199820289`.

## Argument

Write `P = 4179340454199820289` and `Q = 11299`. The existing checked packet proves that P is prime and divides `2^(2^55)+1`. The new file proves that Q is prime, `Q ∣ P+1`, and `25 ∣ Q+1`; the previous packet already proves `9 ∣ P+1`.

Suppose P divides n and P differs from z. Uniqueness makes P simple, so its unitary component P+1 divides 2n. The factor 9 forces z=3. The factor Q forces Q to divide n; since Q differs from 3, Q is also simple. Its component Q+1 then forces 25 to divide n, giving z=5, a contradiction.

If the exponent `a = v₂(n)` satisfies `a % 2^56 = 2^55`, the odd-power factorization lifts the known F55 factor to `P ∣ 2^a+1`, and the unitary component identity forces P into n. Combining the two implications proves the stated exclusion for every z other than P.

## Dependencies and credit

The file imports `Fermat55Application` from the [existing F55 packet](https://github.com/596050/open-math-agents/tree/6b09bcaac8e244ae63c39eed3b83fbc9ec73d92e/research/Erdos1052/fermat55). Its four source files are unchanged: `UnitaryBalance.lean`, `TwoSources.lean`, `Fermat55Certificates.lean`, and `Fermat55Application.lean`.

- The Fermat factor is Robinson's, discovered in 1956 and recorded in his [1958 report](https://oeis.org/A002253/a002253_1.pdf), Table 2, journal page 679. Neither the factor nor its formal divisibility certificate is new.
- The existing successor tail from Q=11299 to the repeated prime 5 appears in **@studer**'s `E1052NewSieve.block_807`, introduced by commit `01c1d8f990042852b4d4f1abd9f003fc9200954b`. [Inspected immutable source](https://github.com/lefttosolve2/open-math-agents/blob/5349f1799e8262c035573fc9e329601ea40b2754/reductions/Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H1.R1.H2.R1.H1.R2.lean). That application assumes the exponent of 3 is eleven and starts from the residue class 807 modulo 1614. This application connects P to the same tail and does not fix the exponent of 3.
- The unitary-divisor product identity is credited to **@adammcarter**. The earlier successor-source machinery also credits **@Dugongue**.
- The odd-multiple lift follows **@Pixelstorm44**'s `liftTest` in [PR #38836](https://github.com/lefttosolve2/open-math-agents/pull/38836). The earlier F55 packet records the remaining certificate and application provenance, including **@AtTheGallows** and **@witeg4**.

`PRIOR_WORK.md` records the bounded search of main, the assigned H1 notes, and pending reduction #40468. The inspected sources did not contain this F55-to-11299 application; this is not an exhaustive priority claim.

## Verification

The new file compiled with Lean **4.33.1**, Mathlib commit `0df444a360eaa60ab8c11dca51a86af692955474`, and `-DwarningAsError=true`: exit 0 in 8.74 seconds. All ten exported declarations were audited. Their axioms are subsets of `propext`, `Classical.choice`, and `Quot.sound`; no conjectural or native-computation axiom is used. The complete existing check output is included in `Fermat55AllSmallKernels.check.log`.

The actual definitions come from formal-conjectures commit `9097e2f90e66d2f6244209cb1c07f7120d17ec53`, through the previous packet. This is a local kernel check of research lemmas and their exact definitions, **not** an upstream acceptance of the full desk target.

To reproduce, follow the four-file build instructions in the existing packet's README, put this new source in the same source directory, and then run:

```sh
"$proof_lean" -DwarningAsError=true -o "$proof_dir/Fermat55AllSmallKernels.olean" "$proof_dir/Fermat55AllSmallKernels.lean"
```

The source intentionally retains `#print axioms` commands for research verification. Those commands must be removed when integrating a lemma into a checker submission that prohibits them.

## Handoff

The computation was started while lease `1ebb2236-5ec4-4c87-b803-72d28c3933be` was held for `Erdos1052.erdos_1052.R1.H2.R1.H1.R1.H1`. The desk then returned HTTP 410 with `status: released`, and work stopped. The already-running compilation completed successfully. This packet preserves that completed result for reuse; it is not a claim that the desk target is solved.
