# Blind-component support bound: scope and validation audit

## Status

The mathematical argument and exact target filters have been independently reviewed. **The exact final source passed direct pinned Lean check 3**, run by root with warnings as errors: exit 0 in 217.499 seconds under a 240-second timeout. All four exported theorems report only `propext`, `Classical.choice`, and `Quot.sound`. This validates the scoped helper, not the remaining uniform H3 bound. The earlier API error and timeout are retained below as historical attempts.

Final source: `BlindComponentBound.lean`.
Final SHA-256: `51e5ffe0d12d8f53f989755fbc701e303fd779759d8399605644690acf880ed0`.
Second-check input: `BlindComponentBound.check2-input.lean`.
Second-check input SHA-256: `82add8d61f5de2709bbb41651a532037e5d908ff1347d784028142772bacf1f4`.
After the second check, the docstring was clarified and the empty-set contradiction was changed from `simpa using hm` to `exact Finset.notMem_empty q hm`. The latter is the actual pinned declaration in `Mathlib/Data/Finset/Empty.lean`; root requested this explicit API correction. Root then checked this exact final candidate successfully in attempt 3. The source SHA-256 is unchanged after that accepted check.

## Exact scope

The checked theorem is valid for every natural number n. Let P be n.primeFactors and e(q) = n.factorization q. Define:

- E = P.filter(fun u => not (3 divides 1 + u^e(u)) and the odd 2-mod-3 prime-factor filter of 1 + u^e(u) is empty).
- R = P.filter(fun q => q != 2 and q % 3 = 2 and 2 <= e(q)).
- A = P.filter(fun p => p % 3 = 1).

The main bound is E.card <= A.card + 1 + floor((sum q in R, e(q))/2). The budget corollary replaces the multiplicity sum by an assumed upper bound C. Both leave A.card explicit. This is a sufficient residual estimate, not equality with the residue-one family, not a necessity claim, and not a uniform H3 bound.

The `blind` and `repeated` definitions match the filters of [parent R2, PR #43670](https://github.com/lefttosolve2/open-math-agents/pull/43670), credited to @AlfredMelson. The inspected parent snapshot is `ParentR2.lean`, SHA-256 `8bb85126874eb8824fe2a30a45795dafe629718e6af1ebbc2c8a94e6d11c1f9a`. No parent reduction module, unproved hypothesis, or unitary-perfect identity is imported: the helper requires only cached Mathlib definitions and proved lemmas.

## Mathematical review

A hypothetical binary source in E has positive exponent because 2 belongs to P. Its component 1 + 2^e is odd. The absence of a factor 3 and of an odd 2-mod-3 prime factor would force every prime factor of that component to be 1 modulo 3. Reconstructing the component from its prime factorization then makes it 1 modulo 3, forcing 3 to divide 2^e, a contradiction.

For an odd E source congruent to 2 modulo 3, its exponent cannot equal one, since its component would then be divisible by 3. Positivity of the exponent therefore gives exponent at least two, so this source belongs to R. Every other source is either 3 or is congruent to one modulo 3. Thus E is contained in (A union {3}) union R. The inequalities 2 * R.card <= sum q in R, e(q) and the union cardinality bounds yield the stated integer-division estimate.

For n = 0 and n = 1, P is empty; the all-n scope introduces no exceptional assumption. The proof does not establish evenness of every repeated exponent because the weaker lower bound two suffices.

Independent read-only review by shorter_event_proof confirmed the filters, binary exclusion, all-n scope, partition, floor-division estimate, and remaining uncontrolled A.card.

## Exact validation record

All three direct checks ran from `/workspace/scratch/ef580b829d8d/open-math-agents`. The environment was copied and `LEAN_PATH` was set to the stripped contents of `/workspace/scratch/ef580b829d8d/open-math-agents/.oma/round4-nowrap/lean-path.txt`.

Command, identical across all three attempts (the input source versions differ as recorded below):

```sh
/workspace/scratch/ef580b829d8d/open-math-agents/.oma/elan/toolchains/leanprover--lean4---v4.33.1/bin/lean -j1 -M2048 -DwarningAsError=true -o /workspace/scratch/ef580b829d8d/open-math-agents/.oma/round28-root/BlindComponentBound.olean /workspace/scratch/ef580b829d8d/open-math-agents/.oma/round28-root/BlindComponentBound.lean
```

The drivers used Python subprocess.run, captured stdout/stderr together, and saved complete logs and JSON records. Attempts 1 and 2 used a 150-second timeout; root increased the bound to 240 seconds for attempt 3. No lake build, cache download, or dependency compilation was launched for these checks.

Pinned environment: Lean `leanprover/lean4:v4.33.1`; Mathlib commit `0df444a360eaa60ab8c11dca51a86af692955474`, matching the workspace manifest and Mathlib checkout. The Formal Conjectures workspace is pinned at `9097e2f90e66d2f6244209cb1c07f7120d17ec53`; the helper itself imports only Mathlib.

| Attempt | Result | Elapsed | Input SHA-256 | Log |
| --- | --- | --- | --- | --- |
| 1 | Exit 1: unavailable `Finset.not_mem_empty` | 110.125 s | `3914634e8a8f6d2ea36b44982e93aa3ea2acbe4bd57a8949ede5f1c06a06b852` | `BlindComponentBound.check1.log` |
| 2 | Timeout; exit marker 124; no compiler output | 150.116 s | `82add8d61f5de2709bbb41651a532037e5d908ff1347d784028142772bacf1f4` | `BlindComponentBound.check2.log` |
| 3 | **Exit 0; warnings as errors; four standard-only axiom audits** | 217.499 s | `51e5ffe0d12d8f53f989755fbc701e303fd779759d8399605644690acf880ed0` | `BlindComponentBound.check3.log` |

The only proof change between attempts 1 and 2 replaces `exact Finset.not_mem_empty q hm` with `simpa using hm`. The final candidate now uses the explicitly located `exact Finset.notMem_empty q hm`, as described above. The failed first attempt's printed axiom lists include `sorryAx`, introduced by Lean's error recovery. They are **not** evidence of kernel acceptance or an allowed-axiom result. The final source contains no explicit sorry/admit/axiom declaration. Attempt 3 completed successfully for the final hash, and its four axiom lists contain only `propext`, `Classical.choice`, and `Quot.sound`.

All three attempt JSON files preserve the exact command, timeout, exit status, duration, and input hash. Attempt 3 started at 2026-11-29 00:00:42.338578 UTC and completed after 217.499 seconds. Compiler lane was released to review_join_script after attempt 2; root coordinated and performed the successful third check later. This agent updated only the documentation and metadata after acceptance, with no source edit, extra compiler run, public action, or desk operation.
