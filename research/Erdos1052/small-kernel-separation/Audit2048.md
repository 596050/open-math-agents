# Stronger2048 separation: verification audit

`SmallKernelSeparation2048.lean` is a separate, self-contained refinement. The previously accepted4096 source was preserved unchanged.

## Verified statements

Namespace `Erdos1052SmallKernel2048` contains four exported theorems:

1. `seed_mod_4096`: for an odd prime p, if2048 divides a and p divides2^a+1, then p is1 modulo4096.
2. `small_prime_not_seed`: for an odd prime p below87515, if2048 divides a, then p does not divide2^a+1.
3. `exists_small`: for a finite set S of natural numbers with at most seven members, the rational inequality
   `2501/2500 < product(z in S)(1+5/z)`
   implies that some member is below87515.
4. `exists_small_nonseed`: combining the preceding cardinality/product assumptions with primality and oddness of every member and the additional premise2048|a gives a member below87515 that does not divide2^a+1.

The assigned uniform-bound problem assumes128|a. The new2048|a condition is additional and remains explicit in the formal theorem. The packet gives no uniform bound on a or n.

## Finite certificate

The unit-group proof forces every prime seed into the residue class1 modulo4096. Below87515 this leaves22 natural candidates. All are eliminated by a displayed proper divisor except12289,40961,61441,65537,86017. For these five values the power2^2048 has odd periods3,5,5,1,21 respectively. Hence it cannot produce-1 at a multiple exponent.

The generic `period_from_stages` proof checks the steps2^16,2^128,2^2048 modulo each candidate before checking the odd period. Every concrete exponent evaluated in these certificates is at most21. The exact residue and composite-divisor tables are in `Arithmetic2048.json` and `Arithmetic2048.md`, independently calculated before the Lean check.

The lower threshold1024 does not suffice for the standalone prime-exclusion statement: the arithmetic audit gives prime12289 and a=3072 with2^a congruent to-1 modulo12289. This counterexample is recorded as arithmetic context, not as an additional exported Lean theorem.

## Kernel check and reproduction

The only run of the stronger file exited0 in68.58seconds, with warnings treated as errors. Every exported theorem has exactly `propext`, `Classical.choice`, and `Quot.sound`; the log contains no warnings or errors.

- Source: `SmallKernelSeparation2048.lean`.
- Successful log: `SmallKernelSeparation2048.check.log`.
- Exact absolute command, complete LEAN_PATH, working directory, timestamps, timeout, and resource usage: `check2048-metadata.json`.
- Source SHA256: `82335564393257b6f2ac67106501c3bf1ecfb84fbe56db5ad1f49aa963cbe3e9`.
- Log SHA256: `1397b207351e04a5258e1177613910296b2443f297d950a1f72d654e91bcfb33`.
- User CPU7.67s, system CPU19.32s, maximumRSS961352KiB;150-second timeout.

Use an already configured matching Mathlib environment:

```sh
LEAN_NUM_THREADS=1 lean -j1 -M2048 -DwarningAsError=true SmallKernelSeparation2048.lean
```

Pinned versions are Lean4.33.1, formal-conjectures commit `9097e2f90e66d2f6244209cb1c07f7120d17ec53`, and Mathlib commit `0df444a360eaa60ab8c11dca51a86af692955474`. No dependency download or build was required.

## Credit and novelty

The general seed-order/separation method is due to @stubbi in [PR42322](https://github.com/lefttosolve2/open-math-agents/pull/42322), head `61757b26dfb77c3f7c9f02314370881a5971243e`. Product majorization follows @ionut3836's note192919 and @stubbi's `finite_kernel_range`. The odd-period obstruction adapts the merged `Erdos1052C17.no_div` ancestor; the source reference and observed blob are in `Audit.md`.

That earlier parent separation used16384|a and a small-member cutoff250050 in a branch with at most20 members. The merged seven-member child permits cutoff87515; the present checked finite certificates extend separation down to2048|a. This places dyadic valuations11,12,13 in the separated regime, while leaving the uniform-bound task unresolved.

PLAN223964 announced the initial helper and PLAN228294 announced the2048 refinement. Four prepared DONE note chunks preserve every source line except the four final diagnostic `#print axioms` commands. They have not been posted at the time of this audit.

