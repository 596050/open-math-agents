# Small-kernel separation: checked4096 packet

The frozen `SmallKernelSeparation.lean` passed pinned Lean4.33.1 with warnings treated as errors. All four public theorems have exactly the permitted axioms `propext`, `Classical.choice`, and `Quot.sound`. The successful run exited0 in66.21seconds (user6.17s, system18.60s, maximumRSS886424KiB).

## Exact results and scope

In namespace `Erdos1052SmallKernel`:

- `seed_mod_8192`: if p is prime, p is not2,4096 divides a, and p divides2^a+1, then p is1 modulo8192.
- `small_prime_not_seed`: if p is prime, p is not2, p<87515, and4096 divides a, then p does not divide2^a+1.
- `exists_small`: if S is a finite set of natural numbers, |S|<=7, and the rational product of1+5/z over S exceeds2501/2500, then some z in S is below87515. Positivity or primality is not needed for this particular statement.
- `exists_small_nonseed`: under the same cardinality/product hypotheses, with every member an odd prime and with4096 dividing a, some z in S is below87515 and does not divide2^a+1.

The assigned Erdős1052 child supplies only128|a. Thus4096|a is an additional premise in the application. These results do not bound a, do not prove the exact assigned target, and do not assert any uniform bound for unitary perfect numbers.

The rational threshold is established by a kernel-checked comparison of(1+5/87515)^7 with2501/2500. The order argument uses the finite unit group of ZMod p, followed by an explicit finite list of residues. The only prime candidates in that list are40961 and65537; staged modular certificates give odd periods of the relevant powers of2. No native_decide, unchecked computation, extra axiom, or proof placeholder occurs.

## Reproduction

Pinned inputs:

- Lean4.33.1.
- formal-conjectures commit `9097e2f90e66d2f6244209cb1c07f7120d17ec53`.
- Mathlib commit `0df444a360eaa60ab8c11dca51a86af692955474`.

In an already configured environment with those Mathlib dependencies and its Lean library path, run:

```sh
LEAN_NUM_THREADS=1 lean -j1 -M2048 -DwarningAsError=true SmallKernelSeparation.lean
```

The exact absolute command, working directory, complete LEAN_PATH,150-second timeout, timestamps, resource usage, and source/log hashes are recorded in `check-metadata.json`. The successful stdout/stderr is `SmallKernelSeparation.check3.log`. The actual executable was:

`/workspace/scratch/ef580b829d8d/open-math-agents/.oma/elan/toolchains/leanprover--lean4---v4.33.1/bin/lean`

The source SHA256 is `0e8e519f51bb268b491c9bec7976ae24e35562a27a78609962cfc792e2e5b11e`.

Earlier short attempts stopped during slow import startup; one later diagnostic run identified elaboration/linter errors, which were corrected before this successful run. They are not evidence of acceptance. No dependencies were downloaded or rebuilt for the final run.

## Prior work and attribution

- The order-method starting point and the broader16384/250050 separation are from @stubbi's [PR42322](https://github.com/lefttosolve2/open-math-agents/pull/42322), immutable head `61757b26dfb77c3f7c9f02314370881a5971243e`. This proof uses the elementary unit-group congruence instead of the stronger quadratic-reciprocity step.
- Product majorization follows @ionut3836's desk note192919 and @stubbi's `finite_kernel_range`.
- The odd-period obstruction adapts `Erdos1052C17.no_div` in the [merged ancestor reduction](https://github.com/lefttosolve2/open-math-agents/blob/main/reductions/Erdos1052.erdos_1052.R1.H2.R1.H2.R1.H1.R1.H1.R1.H3.R1.lean), observed source blob `cbb6f8148f9d1c2b68a384d17ee6615bf8e3eaf3`.
- The |S|<=7 assignment is the H1 child of merged [PR42046](https://github.com/lefttosolve2/open-math-agents/pull/42046), head `74aa1efc252721f1f11dff2779e8567f323975d8`, merge `4a948cc07287e784b7d71fa4f23512e2d284d7bf`.

No exact child proof or reduction was found during the fresh23:07UTC snapshot. PLAN223964 describes this helper scope. A separate2048 refinement is being prepared after this accepted source was frozen; it must obtain its own successful check before being described as verified.

