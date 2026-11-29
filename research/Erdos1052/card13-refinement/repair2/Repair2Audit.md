# Repair2: direct order proof at the Card13 branch

## Ready source

The repaired `ReductionR1.lean` SHA-256 is `59fcfa4436240f7bc2c1ab503f1724f7d0abe5d2d90c0eab839aa600f87e3e65`. Its Git blob is `73f0d3320f5585710a012d0bc57920570259d860`.

The only source edit is:

```diff
-  · have h11 : 11 ≤ S.card := by omega
+  · have h11 : 11 ≤ S.card := Nat.lt_of_not_ge hc10
```

No other byte changed. In particular, all theorem statements and proof steps, every scoped heartbeat setting, the anonymous `section` delimiter, H1/H2, and the final theorem signature are unchanged. `Card13Bridge.lean` was not edited. `Repair2.diff` contains the complete one-line patch.

## Concrete diagnostic and justification

Official run [46208225585](https://github.com/lefttosolve2/open-math-agents/actions/runs/46208225585), on PR #49708 head `e8678a2e1f699bda02e3ab20928b034928cb1502`, rejected the preceding revision with deterministic heartbeat exhaustion at line509's `by omega`, at the existing 2,000,000-heartbeat limit. The original verdict is preserved in `OfficialRejected2.json`; the reported `sorryAx` is error-recovery output and is not accepted proof evidence.

The surrounding negative branch supplies `hc10 : ¬ S.card ≤ 10`. Pinned Lean 4.33.1 declares in `Init/Data/Nat/Basic.lean:435`:

```lean
protected theorem lt_of_not_ge : ∀{a b : Nat}, ¬(b ≥ a) → b < a := Nat.gt_of_not_le
```

With `a := S.card` and `b := 10`, the term yields `10 < S.card`. In the same pinned core, `Nat.lt n m` is defined as `Nat.le (Nat.succ n) m`, so this is definitionally the required `11 ≤ S.card`. The direct core theorem avoids the failing context-wide arithmetic tactic. `Repair2CoreEvidence.txt` records both exact source declarations and paths.

## Preserved published source

Before editing, the local source was verified byte-for-byte against the public immutable head `e8678a2e1f699bda02e3ab20928b034928cb1502`, with Git blob `77cc36055e2301672b33e19efce754f7bbe86d1e` and SHA-256 `6b1812634aa3a110b836a5411157320b92a6b94dde59f3d86df54ffb70d1fef9`.

Those exact bytes and the second official rejection were preserved in `submitted-e8678a2e1f699bda02e3ab20928b034928cb1502/`. Earlier repair1 publication files remain historical records and were not overwritten.

## Static validation and exact hypothesis guard

The unchanged repository linter passed: exit 0, `ok: true`, no errors, empty stderr. The final invocation used isolated `repair2-lint-root`, the same saved direct-parent source, and the same full repository catalog path as repair1.

The extracted H1/H2 texts match both original official verdicts byte-for-byte. Every static metadata field matches the prior local `canonical-lint.json` and `Repair1.lint.json`. All target-specific fields also match the second official verdict. The only preexisting local/official classification difference is `kind: step` locally versus `kind: open` in full CI, because isolated local staging contains only the direct parent instead of the entire ancestor chain. This does not change the target or either hypothesis.

An initial static pass also returned `ok: true`. A stricter comparison exposed that existing `kind` difference; rerunning with repair1's full catalog path confirmed it, and comparison against the prior local output established it was preexisting. No source changed between the static passes. `Repair2.lint-first.json`, `Repair2.lint.json`, `Repair2.lint-command.json` and `Repair2.metadata.json` preserve this history.

## Scope and remaining gate

No Lean compiler, dependency build/download, desk action, or public mutation was performed. The repair is supported by the exact core signature and static guards. Root must review and push the same PR, and official CI must validate the repaired full import chain and axiom audit. The seed-helper compiler lane was not used.
