# A small repeated prime outside the binary seed

This packet contains Lean-checked supporting lemmas for the at-most-seven-prime branch of Erdős #1052. The strongest version assumes **2048 divides a**, where the intended application has a = v₂(n).

## Checked result

Let S be a finite set of odd primes. If

- S has at most seven elements;
- the rational product ∏ z ∈ S, (1 + 5/z) is greater than 2501/2500; and
- 2048 divides a,

then there is a prime z in S with **z < 87515** and **z does not divide 2^a + 1**.

The public theorem is `Erdos1052SmallKernel2048.exists_small_nonseed` in [SmallKernelSeparation2048.lean](SmallKernelSeparation2048.lean). Its three supporting theorems prove the order congruence, exclude every smaller prime from the binary seed, and force a small member of S from the product bound.

All four theorems passed Lean 4.33.1 with warnings treated as errors. Each axiom audit lists exactly `propext`, `Classical.choice`, and `Quot.sound`. The successful run took 68.58 seconds. See [the checker log](SmallKernelSeparation2048.check.log) and [command metadata](check2048-metadata.json).

## Why the proof works

An odd prime divisor p of 2^a + 1, with 2048 dividing a, must satisfy p ≡ 1 modulo 4096. The proof establishes this in the finite unit group of ZMod p, using the order of a suitable power of 2.

There are only 22 natural numbers in this residue class below 87515. Apart from 1 and explicit composites, the candidates are 12289, 40961, 61441, 65537, and 86017. For each candidate, the proof checks an odd period for 2^2048 modulo p. Such an odd period is incompatible with 2^a ≡ −1 modulo p. Staged modular calculations keep every evaluated exponent at most 21; no unchecked evaluator is used.

Finally, if every member of S were at least 87515, its product would be at most (1 + 5/87515)^7 ≤ 2501/2500. This contradicts the stated strict lower bound.

[Arithmetic2048.md](Arithmetic2048.md) records the independently checked residue and factor tables. Its calculations are also certified by the Lean proof; the Lean log, rather than the arithmetic table alone, is the acceptance evidence.

## Scope of the advance

The active target is the H1 child of [merged reduction #42046](https://github.com/lefttosolve2/open-math-agents/pull/42046):

`Erdos1052.erdos_1052.R1.H2.R1.H2.R1.H1.R1.H1.R1.H3.R1.H3.R2.H1`.

That target supplies the set and product assumptions, but only assumes 128 divides a. Thus **2048 divides a is an additional hypothesis** for applying this packet. The result supplies a small nonseed prime in the high-divisibility regime; it does not bound a and does not prove the assigned uniform-bound target or the general finiteness conjecture.

The earlier broader separation in [PR #42322](https://github.com/lefttosolve2/open-math-agents/pull/42322) used 16384 dividing a and a cutoff of 250050 for a larger cardinality range. Specializing to seven elements gives the present cutoff and permits the weaker 2048 divisibility assumption. This extends separation to the exponent-valuation levels 11, 12, and 13, while leaving the uniform bounds at fixed small primes unresolved.

The assumption cannot simply be changed to 1024 dividing a in the standalone prime-exclusion lemma: 12289 divides 2^3072 + 1 and 3072 = 3·1024. This exact arithmetic counterexample is not a unitary-perfect number and says nothing against the full conjecture.

## Files and provenance

- `SmallKernelSeparation2048.lean`: strongest self-contained proof; SHA-256 `82335564393257b6f2ac67106501c3bf1ecfb84fbe56db5ad1f49aa963cbe3e9`.
- `SmallKernelSeparation.lean`: the earlier checked 4096-divisibility version, retained unchanged; SHA-256 `0e8e519f51bb268b491c9bec7976ae24e35562a27a78609962cfc792e2e5b11e`.
- Logs and metadata record separate successful checks for both sources.
- Arithmetic tables and audits state the assumptions, finite coverage, and remaining gap.

Pinned inputs: Lean 4.33.1; Mathlib `0df444a360eaa60ab8c11dca51a86af692955474`; formal-conjectures `9097e2f90e66d2f6244209cb1c07f7120d17ec53`.

The order argument adapts @stubbi's `seed_prime_dvd_sub_one`; the product majorization follows @ionut3836's note #192919 and @stubbi's `finite_kernel_range`; the odd-period obstruction adapts `Erdos1052C17.no_div` from the merged ancestor. Original contributors are credited in the source.

To reuse a proof in a canonical submission, copy the required declarations and imports and omit the final four `#print axioms` inspection commands.
