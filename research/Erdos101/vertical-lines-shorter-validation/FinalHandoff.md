# Accepted handoff: vertical-line ancestor reuse

[PR #53736](https://github.com/lefttosolve2/open-math-agents/pull/53736) passed the full official canonical check at the unchanged submission head. The accepted source remains `CandidateParentReuse.lean`.

- Exact target: `Erdos101.erdos_101.R1.H2.R2.H2.R1.H1`.
- Head: `12aa16c941f10dc122c436c446ac05cdb6e80cc0`.
- Frozen SHA-256: `ad106cf8c5039d9e9b6ac72a6a455aeb0952a219a5cb914a9e1f8e2417fbb161`.
- Git blob: `5013ed3731a5d97e368fa0c582bff2c008204540`.
- Significant characters: 1,623; compared main 2,912; shortest exact pending #50290 2,446; credited #50140 2,491.
- Savings against shortest pending: 823 characters, 33.6468%.
- Official acceptance: `2026-11-29T02:11:55.2338831Z`, [run 46214112736, job 141194158453](https://github.com/lefttosolve2/open-math-agents/actions/runs/46214112736/job/141194158453).
- Axioms: only `propext`, `Classical.choice`, and `Quot.sound`.
- PR state at the verified description update, `2026-11-29T02:13:44Z`: open, unmerged.

The saved actual log identifies this head, the canonical path, the 1,623-versus-2,912 comparison, and kernel acceptance. Independent static review and canonical lint also passed. No local Lean process, dependency build, or cache download was run because the geometry/import-chain cache was incomplete; full official CI resolved that verification limitation.

The argument reuses @cristian-frunze's direction/disjointness proof from #50140 and @ubuwaits's already imported `four_points` and `line_through` lemmas. The exact target and retained vector/disjointness/counting code remain unchanged. Prior #50140 acceptance is preserved separately and is not substituted for this candidate's official result.

Root submitted the one-file change at `2026-11-29T02:04:56Z`, branch `oma/shorter-vertical-lines-20261129`, tree `7b66d089ed3a7543e95e21b31b2e7916f89b14b9`; its public diff is 58 additions and 80 deletions. The final submission audit checked all 98 returned PR changed-file lists, finding only #50140/#50290 touching the exact target, with unchanged source/dependency blobs at base `a186f9c4b0e1bf3cbdb236ede9746d2670ca2d1d`.

Current `PRDescription.md` matches `PRDescription-accepted.md`, whose public body was API-verified at `2026-11-29T02:13:44Z`. `PRDescription-published.md` preserves the initial submitted body; `PRDescription-draft.md` preserves the original prepared body. `Published-submitted.json` retains the queued history, and `Published.json` records the accepted state.

`PacketFiles.txt` selects the complete packet. `PacketManifest.json` hashes every selected file except itself. All Lean sources and original body snapshots remain byte-identical; no new compiler or public action was performed during this acceptance update.
