# Pinned Lean source snapshots

These snapshots support a reproducible offline import. Run:

```sh
python3 scripts/catalogue/import_lean_sources.py
```

The importer checks the uncompressed SHA-256 recorded in each `*.snapshot.json`, reads data only, and writes deterministic JSONL gzip files with `mtime=0` to `data/imported/`. It does not compile Lean, execute upstream code, or verify new mathematical results. Source dependency versions are independent: these files are not added to the native proof-checking target set.

| Snapshot | Pinned repository commit | Included material |
|---|---|---|
| `lean-eval` | `leanprover/lean-eval@f03b744959aac50ab1dd8ee2d4dd4397df5d4e6f` | 321 generated index entries, their TOML manifests and trusted Lean modules, toolchain and dependency manifest |
| `lean-sorrydb` | `SorryDB/SorryDB@74b3b63f8ba890d675f362924b21ac55db410383` | 5,663 task identifiers, repository commits, locations, toolchains and dates; all goals, source snippets and hashed author emails removed |
| `lean-mathlib1000` | `leanprover-community/mathlib4@02a839bc624a28155c9f37ede1e7945c955633f4` | All 1,199 records from `docs/1000.yaml`, represented as JSON; the importer retains the 950 without recorded proof references |
| `lean-millennium` | `lean-dojo/LeanMillenniumPrizeProblems@603053dc267cf3efe422f438eb78098c0ececd6f` | Seven-entry Lean registry, toolchain, and separately attributed current status evidence |
| `lean-open-problems` | `epoch-research/LeanOpenProblems@6d71225ff2a3793a48d85b46c8c329d6046c473d` | Four dataset manifests (762 memberships), upstream notices, and formal-conjectures library pins |
| `lean-proximity` | `proximity-prize/proximity-prize@f01a44df3cf1e54bb84e554db9d77a2ce921150e` | Four challenge identities, exact protected Lean target modules, toolchain and source README |

## Rights and transformations

Source license texts are retained beside each snapshot. Most sources use Apache-2.0. LeanOpenProblems contains MIT framework code and Apache-2.0 material from Formal Conjectures. Individual contributors' statements and third-party materials retain their original terms.

SorryDB is deliberately imported as metadata only. The central catalogue's license is not assumed to grant permission for every originating repository's goal text. The snapshot retains the original payload hash and source coordinates without those texts. The separate nightly `sorrydb-data` repository is not mirrored because its applicable data license was not established.

For Mathlib's tracker, YAML dates were rendered as ISO text in the JSON snapshot. Original file hashes and the immutable revision are recorded. Its live website reported 956 missing entries when checked; the actual pinned YAML gives 950 under the documented rule (`decl`, `decls` and external proof `url` absent). The immutable source, not the cached page count, controls the import.

The four LeanOpenProblems records represent dataset membership, not 762 new conjectures. Exact declaration-name matches to native records are marked as related only; different revisions and isolated statement rewrites prevent assuming equivalence. The personal-correspondence set has separate provenance and its Formal Conjectures pin is a proving-library dependency, not a claim of source authorship.

## Status evidence checked on 2026-11-28

- The [Lean FRO / Mathlib announcement of 21 November 2026](https://leanprover-community.github.io/blog/posts/riemann-hypothesis/) certifies the statement and proof of the Riemann Hypothesis. This is recorded as externally verified solved status; the import itself did not rebuild that proof.
- [Clay's 11 September 2026 Navier-Stokes announcement](https://www.claymath.org/news/navier-stokes-announcement/) acknowledges an apparently settled result and describes evaluation under the prize rules. It is recorded as claimed-solved, without asserting an award.
- [Clay's current Millennium list](https://www.claymath.org/millennium-problems/) separates these active cases from four unsolved problems and the solved Poincare problem.
- The Millennium Lean registry explicitly marks its Hodge and Yang-Mills interfaces incomplete or invalid. They remain formulation repair tasks and must not be used as accepted research-proof targets.
- [Better Codes program terms](https://better.codes/program-terms) describe discretionary research rewards. Verification or a leaderboard position is not an award decision. The source README requires independent-verifier registration for the four migrated/binary profiles, so source availability is not assumed to mean live ranked submission availability.

Missing formal proofs, benchmark lifecycle states, unresolved academic questions and prize award eligibility remain independent properties.
