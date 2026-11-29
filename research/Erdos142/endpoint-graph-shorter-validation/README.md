# Endpoint-graph shortening: published revision packet

**Target:** `Erdos142.erdos_142.variants.lower.R1.H2.R3.H1.R1.H1.R3.H2`.

**Canonical path:** `proofs/Erdos142.erdos_142.variants.lower.R1.H2.R3.H1.R1.H1.R3.H2.lean`.

This is distinct from both existing locally edited Erdős142 proofs. Their before/after SHA-256 hashes match; they were not modified.

The candidate reuses `SimpleGraph.two_mul_card_edgeFinset` to replace one local dart-equivalence cardinality argument. Everything in `OMA.solution` remains unchanged. Length is **2,784 → 2,634**, saving **150 characters (5.387931%)**. Static lint passed. **Official CI accepted the unchanged complete proof at 2026-11-29T01:27:40.2621468Z.** No local Lean compilation or axiom audit was performed.

Start with `Candidate.lean`, `Candidate.diff`, and `Audit.md`. `ProofChange.diff` contains only the mathematical replacement. `Baseline.lean`, `ParentR3.lean`, and `Pending<number>.lean` are immutable comparison sources. `MathlibSignature.txt` records the exact pinned theorem. `PriorAudit.json`, `SourceGuard.json`, `ReplacementPlan.json`, `LintInvocation.json`, `LintResult.json`, `Lint.log`, and `ProofLength.log` preserve the review evidence.

The candidate preserves the original #40778/#43296 attribution and separately credits @Louis454545's merged #46256. No source, tool or user change outside this folder was modified.

Pinned Lean is 4.33.1 and Mathlib is `0df444a360eaa60ab8c11dca51a86af692955474`.

To reproduce the length comparison from the repository root:

```sh
python3 -I tools/prooflen.py .oma/round31-endpoint/Baseline.lean .oma/round31-endpoint/Candidate.lean
```

The static-lint invocation is recorded verbatim in `LintInvocation.json`; its original absolute repository prefix must be adapted for another checkout. No compiler command was run.

## Local-check result and publication

The authorized bounded local check was **not started**, because both the `DegreeSum` and `Extremal.Turan` compiled modules are absent from every configured LEAN_PATH directory. `CacheCheck.json` is the prerequisite evidence; `LocalCheckStatus.json` records the planned 240-second, single-threaded 2 GiB-limit command and the honest not-started status. No axiom audit ran.

`CountingCheck.lean` contains the exact changed lines and final `exact tt`, with the intended axiom-audit directive, but is uncompiled. It does not replace the complete canonical proof check. `PRDescription.md` and `PRTitle.txt` preserve the submitted text. The coordinator published [PR #52045](https://github.com/lefttosolve2/open-math-agents/pull/52045) at **2026-11-29 01:15:51 UTC**, head `89ee5b2f9f104c5999583bc33274aa0df3e49aa4`, and verified the exact source/body readbacks. The single-file change has 4 additions and 4 deletions. [Official run 46210359152](https://github.com/lefttosolve2/open-math-agents/actions/runs/46210359152), job `141182463460`, **accepted the unchanged head at 2026-11-29T01:27:40.2621468Z**. The complete canonical proof and original imports passed, with axioms restricted to `propext`, `Classical.choice`, and `Quot.sound`. `OfficialAccepted.json` and `OfficialAccepted.log` preserve that evidence. `Published.json` records the acceptance and retains the earlier queued snapshot. Acceptance does not assert a merge.

`PRDescription.md` and `PRDescription-accepted.md` now contain the confirmed acceptance-status public body. Root updated it at **2026-11-29T01:37:37Z** and verified the exact API readback; the unchanged head remained **open and unmerged**. `PRDescription-submitted.md` preserves the original submission body. `FinalHandoff.md` records acceptance, public status, and the historical local limitation.

`PacketFiles.txt` lists the current selected review files. `PacketManifest.json` gives their byte sizes and SHA-256 hashes without self-hashing. The pre-existing `ReviewPacket.zip` remains a historical submission snapshot and was not regenerated. The current list and manifest are authoritative; temporary lint staging is excluded.
