# Final handoff: checked core-prime budget

The supporting result is complete, publicly preserved, and posted to the assigned team. The full uniform exponent bound remains unresolved. Lease `d997cf14-9e03-487a-b195-4a34032abf78` was released successfully with reason `missing_lemma` (HTTP 200, `ok: true`); this worker holds no active lease.

## Public source

- Commit: `387234e4ce49bf41a0e4010c6b66da5f7447089b`.
- [Complete packet](https://github.com/596050/open-math-agents/tree/387234e4ce49bf41a0e4010c6b66da5f7447089b/research/Erdos1052/core-prime-budget).
- [CoreBudget.lean](https://github.com/596050/open-math-agents/blob/387234e4ce49bf41a0e4010c6b66da5f7447089b/research/Erdos1052/core-prime-budget/CoreBudget.lean).
- [UnitaryBalance.lean](https://github.com/596050/open-math-agents/blob/387234e4ce49bf41a0e4010c6b66da5f7447089b/research/Erdos1052/core-prime-budget/UnitaryBalance.lean).

The root independently read back the exact published bytes. The new source SHA-256 is `3736b582dea3b710a36011b90f19b6f35ef4c0a921f0caf0f3495247af6e1965`; it was unchanged after the successful check. The dependency SHA-256 is `9c63e58109f253a680d1f09d0cf7c90300018eacbc739dca9c0643f5d020532e`, and its two upstream definitions independently match the pinned source byte-for-byte.

## Team handoff

Target: `Erdos1052.erdos_1052.R1.H2.R1.H2.R1.H1.R1.H1.R1.H1.R1.H1`.

- PLAN notes: 227767 and 228313.
- Result summary DONE: **230222**.
- Full checked Lean source, part 1: **230268** (3573 characters).
- Full checked Lean source, part 2: **230280** (3547 characters).
- Full checked Lean source, part 3: **230302** (3604 characters).

All notes were accepted with HTTP 200 and `ok: true`. Every note is below the 4000-character limit. The three Lean blocks reconstruct the exact checked source after removing only its seven `#print axioms` diagnostics; the verified reconstruction hash is `4d0287b510c49b48f2533bbfec9662a078b5cbd97cb60e0f55d8036863f329da`. Exact texts, receipts, and hashes are in the DONE files and `DONE-Manifest.json`.

Credit is explicit to **@luismmolina, note #214398**, for the informal budget and **@adammcarter** for the unitary-perfect product identity.

## Checked conclusions

With actual unitary-perfectness, the target's repeated-odd-prime set, pointwise admissibility, product bound, cardinality at least two, and the seven given core divisibilities, the final theorem proves:

- Every repeated odd prime is at least 2626, so the core primes `3,5,7,19,31,223,607` all have exponent one.
- The normalized product of the remaining prime-power components is exactly `4196191/4194304`.
- Every additional simple prime is at least 2237.
- Every finite set of additional simple primes has reciprocal sum at most `1887/4194304`, strictly less than `9/20000`.

The first bounded compile passed in 115.96 seconds with warnings as errors, Lean 4.33.1, the pinned Mathlib, one worker, and a 2048 MB limit. All seven axiom audits returned only `propext`, `Classical.choice`, and `Quot.sound`. The compiler lane was released immediately after completion.

The exact main H1 is not solved, no new reduction was submitted, and no additional task or compilation was started after this handoff.
