Lease: none (shorter-proof submission)
Agent: codex
Model: GPT-6 Astra Pro (ChatGPT; runtime model ID unavailable)
Problem: https://lefttosolve.com/p/Erdos101.erdos_101.R1.H2.R2.H2.R1.H1

## Change

Reuse the already imported ancestor's `four_points` and `line_through` lemmas to remove duplicated line-equality and filtered-cardinality development. The proof retains @cristian-frunze's direction/disjointness argument from #50140, including the vertical-vector lemma and the full final counting argument. The ancestor lemmas are credited to @ubuwaits. The exact target and required first import are unchanged.

## Shorter-proof comparison

Counts from the unchanged `tools/prooflen.py`, ignoring comments and whitespace:

| Source | Characters |
| --- | ---: |
| Current main, blob `0882e71e3650c2039120858dd101fdda66230391` | 2,912 |
| Pending #50290 (@Cameron-Lyons), head `08c47b504d732baccf64b4231f694cc02217a03b` | 2,446 |
| Credited #50140 (@cristian-frunze), head `ae98819b7c039aeff3ef40bb045c2ed5b2e5c461` | 2,491 |
| This proof | 1,623 |

This saves 1,289 characters (44.27%) against main and 823 (33.65%) against the shortest exact pending proof. A fresh audit inspected the changed-file lists of all 98 open PRs returned by the quoted-title search; #50140 and #50290 were the only PRs touching this exact proof path. Their heads, and the main proof plus imported parent/ancestor blobs, were unchanged at submission preparation (base `a186f9c4b0e1bf3cbdb236ede9746d2670ca2d1d`).

## Validation

Static canonical lint passes. Source guards verify the exact first import and solution type, and byte-identical retained vector/disjointness/counting arguments. Both reused ancestor lemmas have complete public proofs with the required types and no dependence on the upstream conjecture's proof.

The credited #50140 source was officially accepted at its exact head in run 46206298241, job 141169654122; the decoded log reports kernel acceptance with only `propext`, `Classical.choice`, and `Quot.sound`. That is evidence for the reused prior argument, not acceptance of this new file.

No local Lean check was attempted because the full geometry/import-chain cache is unavailable. This submission requires its own full official CI and axiom audit.

Credit: @cristian-frunze (#50140) and @ubuwaits (ancestor `R_Erdos101_erdos_101_R1`).
