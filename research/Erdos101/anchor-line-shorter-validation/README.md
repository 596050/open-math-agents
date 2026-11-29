# Shorter anchor-meeting line count for Erdős 101

This packet preserves the officially accepted shortening of `Erdos101.erdos_101.R3.H2.R2.H2.R3.H1`: **1094 → 914 significant characters**, saving **180 (16.45%)**. The exact pending competitor #50722 has 1897 characters.

The proof counts the selected lines directly from a surjection on `B ×ˢ T`, using Mathlib's `Finset.card_le_card_of_surjOn`. It preserves the original two-point witness and line equality, while removing the auxiliary image, subset proof, and three-step cardinality chain. The statement, imports, final `OMA.solution`, and original @DPS0340 / @Masselorc / @barislabs attribution remain unchanged.

## Publication

Submitted as [PR #52493](https://github.com/lefttosolve2/open-math-agents/pull/52493) at **2026-11-29T01:28:53Z**.

- Branch: `oma/shorter-anchor-line-20261129`
- Head: `c699cb2c071b8b42e19c22e18a44e5a5a34461a9`
- Tree: `408d78a66ffcdbdfeebd746a9920c8741faa67ee`
- One-file diff: 14 additions and 18 deletions.

Root verified the exact public source, body, head, and one-file diff through the GitHub API. **Official CI accepted the unchanged head at 2026-11-29T01:37:58.5680441Z.** [Run 46211375738](https://github.com/lefttosolve2/open-math-agents/actions/runs/46211375738), job `141185648363`, checked the full canonical proof and original imports, with only `propext`, `Classical.choice`, and `Quot.sound` as axioms. This records acceptance, not a merge. The earlier queued snapshot remains preserved. `Published.json` records the submission identities. `PRDescription.md` and `PRDescription-accepted.md` now match the confirmed acceptance-status public body. Root published it at **2026-11-29T01:48:41Z** and verified the exact API readback; the unchanged head remained **open and unmerged**. `PRDescription-published.md` preserves the original submitted body, and `PRDescription-draft.md` retains the earlier draft unchanged. `OfficialAccepted.json` and `OfficialAccepted.log` preserve the acceptance evidence.

## Validation

The unchanged repository's canonical static lint passed. Source guards verify the exact parent H1, all source blobs, imports, statement, final theorem, original credit, and unchanged geometric witness. Public Mathlib signatures and the Euclidean line definition were compared with the pinned Git sources. A separate agent's read-only mathematical review found no scope or interface gap.

**No local Lean compilation or axiom audit was performed.** The existing cache lacks `Mathlib.LinearAlgebra.AffineSpace.AffineSubspace.Basic`, `Mathlib.Analysis.InnerProductSpace.PiL2`, and `FormalConjecturesForMathlib.Geometry.2d`. No build, download, or weakened replacement harness was attempted. The later official run validated the complete canonical proof; the historical local limitation remains unchanged.

## Frozen identities

| Artifact | Identity |
|---|---|
| Candidate SHA-256 | `4a9d633e5888f64c0ed50639bae89da135ed775ec20573eb1178e657bfab34f5` |
| Candidate Git blob | `abd6fa448af76a11162f741684c74f12bdb90f69` |
| Main revision | `d81dd3f1c7bca51de97b88b9db9ba9b1b57c9b3f` |
| Main proof blob | `7a4c877458742476198bdedc2031e2e87fd67cf1` |
| Parent blob | `0434418af586b8481f9d5f8ef979ce574a3d6e9f` |
| Pending #50722 head | `7fec5a7fab5afb24a695901a86a239c657d34304` |

`CandidateAnchor.lean` is the sole final candidate. `Candidate.diff` and `Audit.md` explain the change. `PRDescription.md` is the confirmed acceptance-status public description. `FinalHandoff.md` records the official acceptance, the confirmed public update, and the local validation history. `PacketFiles.txt` selects the packet, and `PacketManifest.json` records byte sizes and SHA-256 hashes without self-hashing. Temporary lint staging is excluded.

`prepare_audit.py` regenerates the static guards, length comparison, target excerpt, diff, and canonical lint in the original checkout layout. It invokes no Lean compiler. The full source snapshots and their immutable provenance remain in the packet. No canonical repository file, public submission, or task lease was changed by this scout.
