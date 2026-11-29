# Rainbow extraction: shorter proof packet

Status: submitted as [PR #54950](https://github.com/lefttosolve2/open-math-agents/pull/54950) at `2026-11-29T02:32:07Z`, open and unmerged at the recorded publication snapshot. Official workflow [46216253573](https://github.com/lefttosolve2/open-math-agents/actions/runs/46216253573) is queued; no official acceptance is claimed. The exact changed finite-set helper passed its bounded local Lean check, while the full canonical geometry file awaits its own official verdict.

Target: `Erdos101.erdos_101.R3.H2.R1.H1`.

`CandidateRainbow.lean` reuses the complete argument from [@Salofe's PR #43025](https://github.com/lefttosolve2/open-math-agents/pull/43025), deletes a duplicate four-point cardinality lemma in favor of the public theorem in the already imported parent, and simplifies the subtype/filter cardinality correspondence. The final solution body otherwise differs from that prior proof only in three calls to the parent theorem.

| Source | Significant characters |
| --- | ---: |
| Current main | 9,799 |
| Pending #44471 | 10,136 |
| Pending #44466 | 10,106 |
| Shortest pending #43025 | 7,765 |
| Candidate | 7,333 |

The candidate saves 2,466 characters (25.1658%) against main and 432 (5.5634%) against the shortest pending proof, using the repository's `tools/prooflen.py` counting rule. Both comparisons exceed 5% and 20 characters.

## Validation

`SourceGuard.json`, `IndependentGuards.json`, and `CandidateRainbow.diff` record the unchanged first import, all imports, theorem target, five other helpers, and solution body apart from the three parent calls. `Lint.json` records a passing static lint result.

The final `GenericClassCardCheck.lean` uses the exact changed proof body with the ambient plane and affine line generalized to an arbitrary type and set. With pinned Lean 4.33.1, cached imports, `-j1 -M2048 -DwarningAsError=true`, and a 240-second hard limit, attempt 3 exited 0 in 8.972 seconds. Its axiom audit contains only `propext`, `Classical.choice`, and `Quot.sound`. `GenericCheck3Command.json`, `GenericCheck3Result.json`, `GenericCheck3.log`, and `GenericCheck3Axioms.json` retain the command, raw outcome, log, and parsed audit.

Two earlier attempts failed on nested finite-set membership simplification; the first also reported unused simp arguments. Both sources, logs, raw results, and minimal repair records are preserved. No linter was disabled. These failures are not acceptance evidence.

The full geometry source has not been compiled locally because its full dependency closure is unavailable. The earlier official acceptance in `PriorAcceptance.json` applies to #43025 at its recorded head, not to this candidate.

## Provenance and files

The candidate preserves @Salofe's source credit and records the immutable reused head `9cdecfa0ce65e124abef6ecb57a2051350b4c393`. `Baseline.lean` preserves the main proof and its @DPS0340 credit. `ParentR1.lean` contains the complete unconditional `four_points` proof used by the candidate.

`Audit.md` gives the detailed scope and source evidence. `PRDescription.md` matches the verified submitted body preserved in `PRDescription-published.md`. `Published.json` and `PublicationVerification.json` record the exact source/body/head readbacks, one-file +223/-278 diff, and queued workflow. `PacketFiles.txt` selects the handoff files; `PacketManifest.json` hashes them. `RootFreshPendingAudit.json` records a full audit of all 208 fuzzy matching PR file lists. The final refresh in `RootFinalPendingRefresh.json` covers 210 complete unique search hits; root rechecked the 13 new or updated changed-file lists and found no additional exact target. The same three competing heads remain. Root submitted canonical commit `91a786b2d9c405456ae108891372c846547b531d`, prepared from final upstream base `c87f72b21ea0a2cecf679826eb7b822b1bcda7e0`, with the frozen candidate unchanged. The branch is `oma/shorter-rainbow-extraction-20261129` in `596050/open-singularity-agents`; maintainer edits are disabled.

Frozen candidate SHA-256: `6c94ec8ce3593c7beacc92eac59b9213a1707e75266cc137d9b433d652569a55`.
