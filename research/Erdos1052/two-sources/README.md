# A checked F36 exclusion for unitary perfect numbers

This contribution proves that a unitary perfect number n with at most one repeated odd prime satisfies

```lean
padicValNat 2 n % 2 ^ 37 ≠ 2 ^ 36
```

It therefore excludes every odd multiple of 2^36 as the exponent of 2 in n. The result needs no size bound on the repeated odd prime. It does **not** give the uniform exponent bound requested by the complete H4 target.

## Exact assumptions and exported theorems

`Fermat36Application.lean` exports two theorems in namespace `Erdos1052TwoSources`:

- `fermat36_exclusion` assumes the actual upstream definition `Erdos1052.IsUnitaryPerfect n` and pairwise uniqueness of odd primes whose squares divide n. It includes the case where no odd prime repeats.
- `fermat36_exclusion_of_unique_repeated` assumes unitary perfection and exactly the kernel hypothesis used in H4:

  ```lean
  ∀ p, p.Prime ∧ p ≠ 2 ∧ p ^ 2 ∣ n ↔ p = z
  ```

Both conclude the displayed residue exclusion. The other hypotheses of H4, including `7 ≤ z < 2100`, are unnecessary for this consequence.

## Attribution and proof structure

The structural obstruction and F36 application were proposed by **@AtTheGallows**, team note #196312. We reuse the author's later kernel-checked numerical certificates and balance-level theorem from [Collision.lean at commit 7b32763cb12a8b97f9e31b4250a6747cefae456b](https://github.com/AtTheGallows/open-math-agents/blob/7b32763cb12a8b97f9e31b4250a6747cefae456b/research/erdos1052/Collision.lean), published in note #197115. The prime factors of F36 are historically due to Seelhoff (1886) and Gostin–McLaughlin (1981).

The unitary-divisor product identity and its prerequisites are credited to **@adammcarter**, accepted reduction `Erdos1052.erdos_1052.R1`. `UnitaryBalance.lean` contains those proved bodies and the exact unitary-perfect definitions from pinned formal-conjectures commit `9097e2f90e66d2f6244209cb1c07f7120d17ec53`.

The new wrappers supply the author's balance premise from actual unitary perfection. They also supply positivity and translate the exact H4 kernel hypothesis, so their final statements have no separate balance or source-uniqueness assumption.

`TwoSources.lean` is an optional independent structural verification for actual unitary perfect numbers, including the general linked-prime obstruction. It is not an import dependency of the F36 application. The separate experimental lifting files are not part of the deliverable.

## Minimal source packet

Place these three files together, preserving their filenames:

1. `UnitaryBalance.lean` — exact definitions and the proved product identity.
2. `Collision.lean` — the unmodified credited source from @AtTheGallows.
3. `Fermat36Application.lean` — the two actual-UPN wrappers.

The source audit is in `StructuralAudit.md`; the independent integer residues are recorded in `F36Certificates.json`. Those Python residues are supplemental checks; the final theorem uses the Lean certificates inside `Collision.lean`.

## Reproduction and axiom audit

Checked with Lean **4.33.1**, Mathlib commit **0df444a360eaa60ab8c11dca51a86af692955474**. From a project using that toolchain and Mathlib version, set the directory containing the three files and run:

```sh
proof_dir=/absolute/path/to/source-packet
proof_lean=$(lake env which lean)
proof_dependencies=$(lake env printenv LEAN_PATH)
export LEAN_PATH="$proof_dir:$proof_dependencies"
cd "$proof_dir"
"$proof_lean" -DwarningAsError=true -o "$proof_dir/UnitaryBalance.olean" "$proof_dir/UnitaryBalance.lean"
"$proof_lean" -DwarningAsError=true -o "$proof_dir/Collision.olean" "$proof_dir/Collision.lean"
"$proof_lean" -DwarningAsError=true -o "$proof_dir/Fermat36Application.olean" "$proof_dir/Fermat36Application.lean"
```

The base product identity and both application theorems include `#print axioms` commands. A separate audit of the imported author module checked `UnitaryCollision.no_shared_successors` and `UnitaryCollision.exclude_fermat36`. All report only:

```text
[propext, Classical.choice, Quot.sound]
```

The application compiles with warnings treated as errors. The accompanying check logs preserve the results. No conjectural theorem is used to obtain the unitary balance or the valuation exclusion.
