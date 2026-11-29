# Anchor-line shortening: submission handoff

**Official CI accepted the unchanged proof.** Root published [PR #52493](https://github.com/lefttosolve2/open-math-agents/pull/52493) at 2026-11-29T01:28:53Z and verified the exact source, body, head, and one-file diff. Run `46211375738`, job `141185648363`, accepted it at **2026-11-29T01:37:58.5680441Z**, with axioms restricted to `propext`, `Classical.choice`, and `Quot.sound`. No merge is claimed.

| Item | Recorded value |
|---|---|
| Target | `Erdos101.erdos_101.R3.H2.R2.H2.R3.H1` |
| Head | `c699cb2c071b8b42e19c22e18a44e5a5a34461a9` |
| Branch | `oma/shorter-anchor-line-20261129` |
| Tree | `408d78a66ffcdbdfeebd746a9920c8741faa67ee` |
| Proof blob | `abd6fa448af76a11162f741684c74f12bdb90f69` |
| Candidate SHA-256 | `4a9d633e5888f64c0ed50639bae89da135ed775ec20573eb1178e657bfab34f5` |
| Significant characters | 1094 → 914; 180 saved, 16.453382% |
| Exact pending baseline | #50722, 1897 characters |
| Public diff | One file, 14 additions/18 deletions |
| Official workflow | [Run 46211375738](https://github.com/lefttosolve2/open-math-agents/actions/runs/46211375738), accepted at 2026-11-29T01:37:58.5680441Z |

The candidate replaces the image/subset/cardinality chain with the public surjection cardinality lemma. The original geometric witness, target, imports, final theorem, and credits remain unchanged.

Canonical static lint, source guards, and independent mathematical/interface review passed. No local Lean compilation or axiom audit was performed because the exact geometry imports were missing from the existing cache. No build or download was attempted. The later official run validated full canonical elaboration and the allowed axioms. This does not change the historical fact that no local Lean check was run.

`PRDescription-published.md` preserves the exact original submitted body. `PRDescription-draft.md` preserves the earlier draft. Root published the acceptance-status update at **2026-11-29T01:48:41Z** and verified the exact API readback; `PRDescription.md` and `PRDescription-accepted.md` contain that confirmed body. The unchanged head remained **open and unmerged**. `OfficialAccepted.json` and `OfficialAccepted.log` preserve the accepted verdict. `Published.json` records submission identities, readback evidence, the original queued snapshot, and official acceptance. `PacketFiles.txt` and `PacketManifest.json` identify the selected reproduction and audit packet; temporary lint staging remains excluded.

No source or canonical file changed during publication-record preparation. Root owns any later workflow follow-up or public update.
