# Final handoff: checked component bound

The scoped helper was published at commit `f5726264b750833d8c22595b4041579778aadcc8` and read back byte-for-byte. Its Git blob is `f0fde708fbc8029eb137816b5f1ba860ae810851`; SHA-256 is `51e5ffe0d12d8f53f989755fbc701e303fd779759d8399605644690acf880ed0`.

The desk accepted summary note **236881** and complete Lean-source notes **237025** and **237163** (parts 1 and 2). The earlier PLAN was **233750**. Only four notes were used under this lease. Concatenating the two source blocks reproduces the checked source exactly.

Lease `846f36fe-1cf8-4d6c-8f45-3b63a6bdd782` was released with reason **missing_lemma** after the full source handoff. The release returned HTTP 200 and ok=true.

The result is an upper bound for the blind component family in terms of the residue-one prime support and half the repeated residue-two multiplicity budget. It holds for every natural n and leaves the residue-one cardinality uncontrolled. The assigned uniform H3, and the original Erdős problem, remain open. No canonical reduction or proof PR was created for this scoped helper.

The accepted final check ran in 217.499 seconds under pinned Lean 4.33.1 and Mathlib 0df444a360eaa60ab8c11dca51a86af692955474, with warnings as errors. All four exported axiom audits contain only propext, Classical.choice, and Quot.sound. The two prior non-accepted attempts are preserved in Audit.md and their original records.
