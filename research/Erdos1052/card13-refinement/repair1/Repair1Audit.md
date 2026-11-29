# Repair 1 — PR #49708 official diagnostics

## Ready revision

The current canonical source SHA-256 is `6b1812634aa3a110b836a5411157320b92a6b94dde59f3d86df54ffb70d1fef9`. The requested fixes and the parser-preserving section delimiter are complete. Static lint passes, and the extracted H1/H2 text matches the original official verdict exactly.

No Lean compiler, dependency build or cache download, public mutation, or desk action was performed. Official CI must validate the repaired submission.

## Exact changes and reasons

The original rejection is preserved as `OfficialRejected1.json`, from run 46205620491 against PR head `d78edb833d1e625ba431164554b6f9a7563e4790`.

1. Original line 181 supplied `h : L < R` to `core_gap`, which expects `L ≤ R`. The sole mathematical proof-term change is `core_gap h` to `core_gap h.le`. The arithmetic statement, constants, and assumptions are unchanged. The same one-line fix is synchronized into `Card13Bridge.lean`.
2. The canonical final theorem reached the default 200,000-heartbeat limit at original line 506. A scoped `set_option maxHeartbeats 2000000 in` now immediately precedes `theorem main`. The main proof body is otherwise unchanged. No global setting or checker limit was changed.
3. The scoped option is enclosed with `main` in an anonymous `section`/`end`. Both the linter's hypothesis extractor and the site's `lib/steps.ts` extractor stop at `section`, but do not stop at `set_option`. Without the delimiter, they would attach the option text to H2. The anonymous section preserves the namespace and theorem type and adds no assumptions, declarations, or mathematical content.

`Repair1.diff` is the complete unified diff for both scratch Lean files. There are no additional source edits.

## Preserved original

The exact pre-edit canonical and bridge bytes were copied first into the read-only directory `submitted-d78edb833d1e625ba431164554b6f9a7563e4790`. Their original SHA-256 values were asserted before any edit.

| File | Submitted SHA-256 | Repaired SHA-256 |
|---|---|---|
| ReductionR1.lean | b20add9f7be147961dfb4f9dbf618cbe9830c2a4e03652e01988f8082f1a3a12 | 6b1812634aa3a110b836a5411157320b92a6b94dde59f3d86df54ffb70d1fef9 |
| Card13Bridge.lean | d4e96acc52844e2c6f34530bb7a305997c930e79da6aa66f38e1afb7393aa408 | 646fd6f24b556723a1d39c2c68884430cf0058366be64ae75345b5087fd86afc |

Repair1.diff SHA-256: `63fc101cbde5404680ac51fd4a8cbf52904071757c5ca9b57e637ae25f0cb648`.

## Static validation

The unchanged `tools/lint.py` ran in the existing isolated `lint-root`, using the exact canonical reduction path, the same saved merged parent source, and the repository's existing catalog. Final result: exit 0, `ok: true`, no errors, empty stderr, 1.441 seconds.

The extracted hypotheses match `OfficialRejected1.json` byte-for-byte. All target/metadata fields match the original local `canonical-lint.json`: file, type, problem, hypotheses, module, kind, polarity, theorem, imports, target, and needsReduction. The exact command, working directory, linter hash, and source hashes are recorded in `Repair1.metadata.json`.

The first static pass already succeeded syntactically, but a concrete metadata comparison exposed the option-extraction issue. The second pass verified the anonymous-section repair; no optional Lean retry was run. Static success does not establish that the increased heartbeat budget is sufficient. The next official check must resolve that issue and confirm complete kernel/axiom acceptance.

Earlier `canonical-lint.json`, `Validation.md`, `PublicationManifest.json`, and original packet hashes remain historical records for the submitted b20add revision. This audit and `Repair1.metadata.json` identify the current repaired revision.
