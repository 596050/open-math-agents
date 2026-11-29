# Compact refined carry certificate for Erdős 396

This packet preserves the officially accepted shorter proof of `Erdos396.erdos_396.R1.H2.R3.H2.R1.H1`, the refined carry comparisons for `5 ≤ k ≤ 16`. The pull request remains open; acceptance is the CI verdict, not a merge claim.

**Significant length: 76,289 → 2,843, saving 73,446 characters (96.27%).** The sole exact pending competitor inspected has 31,743 characters. Counts use the repository's unchanged `tools/prooflen.py`.

## Publication

Submitted as [PR #50894](https://github.com/lefttosolve2/open-math-agents/pull/50894) at **00:48:10 UTC on 29 November 2026**.

- Head: `660d5db495c0798a750d5e22ac964efaf9919e8c`
- Tree: `fca37866a86702b1bd5fa18c6369da7496802b70`
- Branch: `oma/shorter-finite-carries-20261129`
- Official check: [run 46208142625](https://github.com/lefttosolve2/open-math-agents/actions/runs/46208142625), job `141175474859`, **accepted at 2026-11-29T00:59:44.3812826Z**. The kernel accepted the proof with axioms restricted to `propext`, `Classical.choice`, and `Quot.sound`.

Root read back the exact source and published description and verified the one-file diff: 76 additions and 728 deletions. `Published.json` records these identities. `PRDescription.md` now matches the accepted-status public description; `PRDescription-published.md` preserves the original submission description unchanged.

The unchanged head was still **open and not merged** when root updated the public description and verified its exact API readback at **2026-11-29T01:16:19Z**. `OfficialAcceptance.json` and `OfficialAcceptedCI.log` preserve the full canonical acceptance evidence. `PRDescription.md` and `PRDescription-accepted.md` contain the confirmed acceptance-status public body; the original body remains in `PRDescription-published.md`.

## What changed

The main proof by @Salofe, merged as #45321, expands a fixed 74-prime certificate into separate cases. The candidate preserves Justin Dehorty's witness `20021368432952099` and all 74 prime/exponent pairs, using the compact certificate credited to @Genbox and accepted in #39134.

The complete private certificate block is copied byte-for-byte. It proves `witness.descFactorial 17 ∣ witness.centralBinom`. A new helper applies Mathlib's factorization monotonicity, descending-factorial product identity, product factorization, and Kummer's theorem to turn that divisibility into the full valuation-sum carry bound. The two target comparisons follow by bounding a partial sum or one summand by the full sum.

Both original imports and the exact target remain unchanged. No sibling proof is imported, and no new witness or result for the open range `k ≥ 17` is claimed.

## Validation

The new conditional bridge **passed** with pinned Lean 4.33.1, one thread, a 2048 MiB cap, and warnings as errors: exit 0 in **2.123 seconds**. The harness copies the exact parent H1 and the new proof bodies, replacing the numerical certificate only with an explicit hypothesis. Both axiom reports contain only `propext`, `Classical.choice`, and `Quot.sound`.

An earlier attempt at the configured 1536 MiB cap returned a memory exception without a proof verdict. Both attempts are preserved; the harness did not change.

The conditional local check did **not** validate the full canonical imports or rerun the copied numerical certificate. The latter also has independent accepted provenance in merged #39134, head `1844875b5e50eec09138ae1260f1566c8f209a4c`, official run `46187851562`. **The subsequent successful official run checked this complete candidate, including the copied certificate, original imports, and final theorem.** The local check's narrower scope and its earlier memory-cap failure remain recorded.

Static canonical lint passed. Source guards confirm the imports, exact parent target, byte-identical copied certificate, witness, 74 entries, and their product. The independent review found no mathematical or interface gap. Eight relevant Mathlib declarations were checked against pinned commit `0df444a360eaa60ab8c11dca51a86af692955474`.

## Frozen identities

| Artifact | Identity |
|---|---|
| Candidate SHA-256 | `49b3fe2ab7d30100f983f20b0fd22e10f41f636606cda917a03d8a2bc50a0531` |
| Candidate Git blob | `5870a744e0450c746b6a68c7e7520cb634fba12b` |
| Candidate UTF-8 bytes | 4,025 |
| Conditional harness SHA-256 | `13bc9fade4cf2fcb82676d183e4ae6f0455124737ed18525b15bced96e022e43` |
| Main proof blob | `8474a07a1ddbd7fbce6c5a47fe233e7b58041afe` |
| Exact parent blob | `cfdac007c81e87abd59ba626b6f745321be2d854` |
| Fresh main base confirmed by root | `460b6c7f87fa16078a6b43db10c5643c6e823a5d` |

## Files

`PacketFiles.txt` selects the publication packet; `PacketManifest.json` supplies its hashes. The packet contains the candidate and diff, immutable main/parent/competitor/reused-certificate snapshots, pending-search metadata, exact lengths and source guards, the independent review, pinned Mathlib signatures, static lint, the conditional harness, and both recorded check attempts. It excludes the temporary lint workspace and unrelated rejected scouts.

`Audit.md` provides the full source and scope audit. `PRDescription.md` is the current, confirmed acceptance-status public description. `prepare_audit.py` regenerates the static guards, diff, lengths, harness, and lint within the original checkout layout; it does not invoke Lean. Recorded validation metadata is preserved when candidate and harness hashes agree.

The `BridgeCheck*-command.json` and result records preserve the exact local command and import paths. Reproduction in another checkout requires adapting those filesystem paths to the pinned toolchain and existing dependencies. No dependencies were built or downloaded locally for this packet. Official acceptance metadata, the official log, and the confirmed acceptance-status description are included in the selected packet; no additional archive was generated.
