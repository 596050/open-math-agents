# Verification for the two-window-prime reduction

Production submission: [PR #41326](https://github.com/lefttosolve2/open-math-agents/pull/41326), initial head `12880cf1fbf3156236e58158c5472ad29f802798`.

This folder preserves the local evidence for the new argument. It does not replace the project's full-file CI verdict. At publication the full check was still running.

The reduction refines @Pixelstorm44's pending classification reduction #39854: H1 and H2 are unchanged, while H3 only needs to cover exponents divisible by 64. The main proof derives that restriction before using H3. The underlying three uniform bounds remain open.

- `NewProofCheck.lean` checks the new product-budget, Fermat-membership, uniqueness, and residue arguments with minimal Mathlib imports.
- `NewProofCheck.check.log` records the nine permitted-axiom audits under Lean 4.33.1.
- `static-lint.json` is the official static-lint result for the full production file.
- `IndependentAudit.md` records the target, hypothesis, source-attribution, and pending-PR review, including its stated validation limits.

The production source has SHA-256 `a85554c7ad339233c31e62c1e4730b813d3eccde011b5d7d4b5acf32e915cf45`. It is the single file changed in the linked PR.
