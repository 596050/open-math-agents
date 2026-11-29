# Ordered-pair proof shortening: official acceptance

**Target:** `Erdos101.erdos_101.R3.H1.R1.H2`.  
**Canonical file:** `proofs/Erdos101.erdos_101.R3.H1.R1.H2.lean`.

The candidate reuses @ChristFollower873461's accepted ordered-pair proof from pending #43786 and replaces its manual union-membership argument with the existing `Finset.biUnion_subset` and `Finset.offDiag_mono` lemmas. It preserves the exact import and theorem target, all other pending-proof code, and the original author's credit plus the merged-source credits.

Significant length is **2,531 → 1,053** against main and **1,135 → 1,053** against the shortest exact pending proof, an additional **82 characters (7.22%)** saved. Static lint passes. The exact changed generic inclusion passed one local Lean check with standard axioms only. **The complete geometric candidate has now passed official CI at the unchanged submitted head.** Its original narrower local-check history is preserved.

Start with `Candidate.lean`, `ProofChange.diff`, `Audit.md`, and `SourceGuard.json`. The baseline, parent and all three exact pending source snapshots are immutable and blob-verified. `Pending43786Official.json` is the accepted exact-head official verdict; `Pending43786Status.json` connects it to the PR, run, artifact digest and merger comment.

`PairSubsetCheck.check.json` records the exact pinned command, environment, resource bounds and outcome. `PairSubsetCheck.check.log` contains its axiom audit. The harness is a generic check of only the modified inclusion; it does not substitute for full target compilation. Cached-import evidence is in `CacheCheck.json`. Pinned Lean is 4.33.1; Mathlib is `0df444a360eaa60ab8c11dca51a86af692955474`.

Reproduce the shortening comparison from the repository root with:

```sh
python3 -I tools/prooflen.py .oma/round32-paircount/Pending43786.lean .oma/round32-paircount/Candidate.lean
```

The coordinator submitted [PR #52611](https://github.com/lefttosolve2/open-math-agents/pull/52611) using the exact `PRDescription.md`. `FinalHandoff.md` and `Published.json` record the public revision and full official acceptance. `PRTitle.txt` preserves the prepared title. No lease, desk message or public write was performed by this agent. `PacketFiles.txt` and `PacketManifest.json` list and hash the selected packet, excluding lint staging, the temporary compiled harness output and the full fuzzy search dump (whose hash and complete inspected scope are recorded in `SearchAudit.json`).

Independent source review is clean; see `IndependentAudit.md`. The coordinator's later complete repository guard and prepared branch revision are recorded separately in `Prepublication.json`. The candidate source remains frozen at SHA-256 `663dcc064ea6bedce294d7a41e89fa28c388e6f1043e8bb8f309887cb908f73f`.

The submitted head is `6bff965a41b49a7d51acee5ce4a0912e00986c16`, with the frozen source blob `c09509c39ad3e6832285bfa70f29ed897cf6ef61`. Browser and subsequent API verification confirmed the exact description, head, canonical source blob and single-file change. The PR was created at **2026-11-29 01:32:19 UTC**. [Official run 46211648163](https://github.com/lefttosolve2/open-math-agents/actions/runs/46211648163), job **141186486977**, accepted the full proof at **2026-11-29 01:41:59.0218417 UTC**, with only `propext`, `Classical.choice` and `Quot.sound`. The initial queued snapshot is preserved in `Published-submitted.json`.

`PRDescription-submitted.md` preserves the original confirmed public body. `PRDescription.md` now mirrors the verified public `PRDescription-accepted.md`; the coordinator confirmed the exact API match at **2026-11-29 01:48:43 UTC**, with unchanged source head and the PR open and unmerged. `OfficialAccepted.log` and `OfficialAccepted.json` preserve the exact full-check evidence. No new local Lean invocation was performed for this update.
