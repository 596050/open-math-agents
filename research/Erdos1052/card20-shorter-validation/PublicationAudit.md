# Card20 shortening: submission and local validation

The shortening is submitted as [PR #48694](https://github.com/lefttosolve2/open-math-agents/pull/48694), head `fda00e4f0bcfdd514d51ba8870a9209b5b5b4881`. The canonical file is the existing proof of `Erdos1052.erdos_1052.R1.H2.R1.H2.R1.H1.R1.H1.R1.H3.R1.H2.R3.H3`; exactly one file changed.

## Result and scope

The exact target still proves that the repeated-prime set has at most 20 elements under the same rational product hypotheses. It does not prove the full Erdős #1052 conjecture or the remaining uniform exponent bound.

The file has 828 significant characters, down from 2,347: 1,519 saved, or 64.720920%. The repository's unchanged prooflen.py measured both. At the final exact-target search the sole pending alternative was #44112, with 3,067 significant characters.

The original proof is @futurum-dev's merged #43865. Its credit remains in the source. The new proof reuses the already imported public ancestor theorem Erdos1052C7.prod_one_add_mul_le instead of developing two local induction lemmas.

If |S| is at least 21, the existing denominator bound gives P = product(1+24/z) <= 2101/2097. The ancestor scaling theorem with c=5/24 gives product(1+5/z) <= 1+(5/24)(P-1) <= 12587/12582 < 2501/2500. The final strict gap is 41/15727500.

## Checked source

- Source SHA-256: `87c29f153a566179daa259dc40af20cef5d6b6acd0fb33ecf744411d7998e8fa`.
- Published proof Git blob: `58be83995407367648643bd72942444289e9232a`.
- PR base: `228acc69541c18d6824ed3d3c6aafece2c34fdce`.
- Baseline proof blob: `92f16d687e6bc20584b7f7e742b61d315eb703c2`.
- Direct parent blob: `2a14625982d3ca926eda9d86b3a3cb522e8646a9`.
- Intermediate ancestor blob: `cbb6f8148f9d1c2b68a384d17ee6615bf8e3eaf3`.
- Scaling-lemma ancestor blob: `45693c5e2406ee85567c60885f15dfabfb05308c`.

The GitHub source was read back byte-for-byte after publication. PR metadata and its one-file list also match the intended head, body, and proof blob.

## Validation and remaining official check

The narrow-import MinimalCheck.lean passed with pinned Lean 4.33.1, Mathlib `0df444a360eaa60ab8c11dca51a86af692955474`, `-j1 -M2048 -DwarningAsError=true`, in 77.94 seconds. It includes the verbatim target H3, two verbatim proved ancestor helper bodies, and the unchanged candidate theorem body. SourceGuard.json records those identities.

All three printed axiom audits contain only propext, Classical.choice, and Quot.sound. Static lint passed under the exact canonical path. The independent review checked the assumptions, positivity, algebra, source credit, and transitive availability of the public helper.

The complete original ancestor import was not built locally. Official run [46203868923](https://github.com/lefttosolve2/open-math-agents/actions/runs/46203868923), job 141161937982, completed successfully: at 00:17 UTC on November 29, 2026 the checker reported kernel acceptance with only propext, Classical.choice, and Quot.sound. It independently confirmed 828 significant characters against 2,347 on main. The complete original ancestor import is therefore accepted by official CI. OfficialAcceptedCI.log preserves the job log, and PRDescription-accepted.md records the updated, read-back-verified public description.

To reproduce the narrow check in a checkout with the pinned Mathlib dependency, run `lake env lean -j1 -M2048 -DwarningAsError=true MinimalCheck.lean`. The exact local invocation and cached import path are in Validation.json and CheckResult.json. No dependency build or download was used for this check.

