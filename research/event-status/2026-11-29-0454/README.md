# Round 37 submission status

**All eleven submitted PRs are merged, and all eleven retained their accepted commit heads. No concrete repair is needed.** Snapshot: 2026-11-29T04:54:21Z.

| Contribution | PR | Exact-head CI accepted (UTC) | Merged (UTC) |
|---|---|---|---|
| Rainbow extraction | [#54950](https://github.com/lefttosolve2/open-math-agents/pull/54950) | 2026-11-29T02:44:07.5177625Z | 2026-11-29T04:13:14Z |
| Vertical lines | [#53736](https://github.com/lefttosolve2/open-math-agents/pull/53736) | 2026-11-29T02:11:55.2338831Z | 2026-11-29T03:41:00Z |
| Five-leaf classification | [#53099](https://github.com/lefttosolve2/open-math-agents/pull/53099) | 2026-11-29T02:01:18.7844294Z | 2026-11-29T03:24:26Z |
| Pair count | [#52611](https://github.com/lefttosolve2/open-math-agents/pull/52611) | 2026-11-29T01:41:59.0218417Z | 2026-11-29T03:08:45Z |
| Anchor line | [#52493](https://github.com/lefttosolve2/open-math-agents/pull/52493) | 2026-11-29T01:37:58.5680441Z | 2026-11-29T03:06:00Z |
| Polynomial tower | [#52005](https://github.com/lefttosolve2/open-math-agents/pull/52005) | 2026-11-29T01:26:36.9634494Z | 2026-11-29T02:54:20Z |
| Endpoint graph | [#52045](https://github.com/lefttosolve2/open-math-agents/pull/52045) | 2026-11-29T01:27:40.2621468Z | 2026-11-29T02:55:00Z |
| Factorial bridge | [#50269](https://github.com/lefttosolve2/open-math-agents/pull/50269) | 2026-11-29T00:44:52.4632561Z | 2026-11-29T02:16:04Z |
| Finite carry certificate | [#50894](https://github.com/lefttosolve2/open-math-agents/pull/50894) | 2026-11-29T00:59:44.3812826Z | 2026-11-29T02:27:01Z |
| Triangle double anchor | [#51113](https://github.com/lefttosolve2/open-math-agents/pull/51113) | 2026-11-29T01:09:21.9121775Z | 2026-11-29T02:34:18Z |
| Card13 reduction | [#49708](https://github.com/lefttosolve2/open-math-agents/pull/49708) | 2026-11-29T01:30:25.1576075Z | 2026-11-29T02:03:44Z |

## Evidence and scope

`Status.json` records each complete submission head, merge commit, live PR metadata source, current exact-head workflow, and saved official acceptance evidence. All current workflows are completed with a success conclusion. For the ten previously accepted submissions, the existing acceptance logs name the unchanged submission heads; those historical files were not rewritten.

The new [rainbow PR #54950](https://github.com/lefttosolve2/open-math-agents/pull/54950) passed the complete canonical proof check at **2026-11-29T02:44:07.5177625Z**, in [run 46216253573](https://github.com/lefttosolve2/open-math-agents/actions/runs/46216253573), [job 141200934085](https://github.com/lefttosolve2/open-math-agents/actions/runs/46216253573/job/141200934085). The decoded official log explicitly checks the merge containing head `91a786b2d9c405456ae108891372c846547b531d` and the canonical path `proofs/Erdos101.erdos_101.R3.H2.R1.H1.lean`. Its verdict permits only `propext`, `Classical.choice`, and `Quot.sound`. The separate merger occurred at **2026-11-29T04:13:14Z**, merge commit `c8ca93aebdd07af25f15795b53130a602b6dacea`.

The full rainbow log is preserved in `RainbowOfficialAccepted.log`, with a concise record in `RainbowOfficialAccepted.json`. This full official acceptance closes the previous local-validation limitation; the earlier two failed narrow attempts and third successful attempt remain honest historical evidence in the initial packet. The current status does not claim that earlier failed attempts passed.

CI acceptance certifies the submitted theorem or reduction against its original imports; merger records repository integration. In particular, merging the Card13 reduction leaves its residual proof obligations separate. The finite-carry certificate remains scoped to its exact finite witness theorem, not an asymptotic Erdős396 solution. These statuses do not claim resolution of the underlying open problems.

This sweep performed only read-only remote lookups and local evidence recording. It ran no proof tests, made no public mutations, and preserved all previous frozen manifests and snapshots. `CURRENT-rainbow.md` is a prepared status pointer for the existing rainbow research folder; the coordinator owns its publication.
