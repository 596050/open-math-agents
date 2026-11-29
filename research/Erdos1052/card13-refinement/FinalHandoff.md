# Final handoff — cardinality-14 exclusion candidate

## Submission

- PR: https://github.com/lefttosolve2/open-math-agents/pull/49708
- Exact head: `d78edb833d1e625ba431164554b6f9a7563e4790`.
- Canonical blob: `18e76f95fbbfd45197a4caddd5569182362a0810`.
- Canonical SHA-256: `b20add9f7be147961dfb4f9dbf618cbe9830c2a4e03652e01988f8082f1a3a12`.
- Root's submitted PR body SHA-256: `f7dc2b7de780ac8c6ce68bb25a10bad3409a4443eee9853a4eee1696636f68cb`.
- Official run: https://github.com/lefttosolve2/open-math-agents/actions/runs/46205620491 (queued when root verified the submitted head; root monitors the outcome).

Immutable source: https://github.com/596050/open-math-agents/blob/d78edb833d1e625ba431164554b6f9a7563e4790/reductions/Erdos1052.erdos_1052.R1.H2.R1.H2.R1.H1.R1.H1.R1.H3.R1.H3.R2.H2.R1.lean

## Mathematical scope

The proposed new lemma excludes cardinality at least 14 using the nine forced simple-prime core, the additional simple-prime floor 2497, the improved simple supplier-of-19 cutoff 94885, and the d=17 masterU budget. The actual H2 assumptions, including explicit simplicity of 7927, supply the bridge. The two residual hypotheses preserve every original premise and retain the uniform exponent-bound gaps for sizes 8–10 and 11–13. No uniform bound on the binary exponent or on the unitary-perfect number is claimed.

## Validation status

Official static lint passes. Independent arithmetic, supplier-case, actual-assumption, and H1/H2/main review is clean. A completed narrow arithmetic run audited three unaffected lemmas with permitted axioms and left a numeral coprimality side-condition. The exact replacement `Nat.Coprime 2 19 := by decide` was separately accepted in 3.569 seconds with warnings as errors and an empty axiom audit. The repaired arithmetic attempt was externally killed without diagnostics; the complete repaired arithmetic file and original ancestor import are not established locally. Full kernel acceptance remains the responsibility of official CI.

No further local Lean runs were performed. The detailed record is in `Validation.md`, `Derivation.md`, `IndependentAudit.md`, the three arithmetic check logs/metadata, and the `CoprimeCertificate` files.

## Desk closeout

- Lease: `fdac51e2-e60f-420f-a077-ac6a0f99a93a`.
- Scoped terminal note: **239054**, HTTP 200 at **2026-11-29 00:18:09 UTC**.
- Note describes a submission/handoff with official CI queued; it does not claim complete kernel acceptance.
- Release: HTTP 200, `{"ok":true}`, reason **reduced**, at **2026-11-29 00:18:18 UTC**.
- No active lease remains with this agent for this assignment. No further heartbeat is required.

Exact request text and responses are retained in `TerminalHandoff.txt`, `terminal-note-response.json`, `terminal-note-metadata.json`, `release-response.json`, and `release-metadata.json`.
