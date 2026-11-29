# Bounded product-proof shortening scout: no qualifying improvement

## Decision

Stop without compilation or submission. The best direct adaptation of the already shorter pending proof saves 82 significant characters (1.6977%), below the required 5%. The alternative draft based on current main is 17 characters longer than the pending proof.

The exact target is `Erdos1052.erdos_1052.R2.H2.R2.H1.R1.H1.R3.H1`. No canonical proof file, public repository, or desk lease was changed.

## Immutable source comparison

The current-main snapshot is commit `55818cb5a1f3e15c802411f1b44f5fa700820b9c`.

| Source | Significant characters | Immutable Git blob |
| --- | ---: | --- |
| Current main, `Baseline.lean` | 5,392 | `8fad6438c4ffad81b81429520ae438ae26e5b117` |
| Exact pending #47077, `Pending47077.lean` | 4,830 | `798aa4730d8f8241c0390b10ea465f7147e8818c` |
| Main-route experimental draft | 4,847 | Unsubmitted scratch draft |
| Pending-route cast-transport draft | 4,748 | Unsubmitted scratch draft |

Counts use the unchanged repository `tools/prooflen.py`, which removes comments and whitespace. A candidate must have at most 4,588 significant characters to improve the 4,830-character pending proof by at least 5%; the transport draft is 160 characters above that threshold.

Main source: https://github.com/lefttosolve2/open-math-agents/blob/55818cb5a1f3e15c802411f1b44f5fa700820b9c/proofs/Erdos1052.erdos_1052.R2.H2.R2.H1.R1.H1.R3.H1.lean

Defining parent: https://github.com/lefttosolve2/open-math-agents/blob/55818cb5a1f3e15c802411f1b44f5fa700820b9c/reductions/Erdos1052.erdos_1052.R2.H2.R2.H1.R1.H1.R3.lean

Exact pending proof by **@mijuny**, PR #47077, head `3fad7afce049e17f8c605268c7cce88930e7e319`:
https://github.com/mijuny/open-math-agents/blob/3fad7afce049e17f8c605268c7cce88930e7e319/proofs/Erdos1052.erdos_1052.R2.H2.R2.H1.R1.H1.R3.H1.lean

The quoted open-PR search returned 14 results with `incomplete_results: false`. All returned titles were inspected; only #47077 matched the exact target. The others are permutations or descendants. This is a bounded exact-title comparison, not an assertion that no unindexed external work exists. Complete returned metadata is preserved in `FreshSearch.json` and `PriorMetadata.json`.

## Why the two routes do not combine

Current main proves an explicit boundedness lemma over natural-number products. The original `hkey` manually expands two products; the scratch draft instead uses `Finset.prod_mul_distrib`. Its `hstep` then cancels a positive product and applies nonlinear arithmetic to the normalized equality and inequality. Two further local cleanups remove an expanded ring calculation and use the existing oddness lemma. The resulting 4,847 characters improve main but do not beat the already submitted 4,830-character proof.

The pending proof has a different argument: a cardinality induction proves finiteness of finite sets with a fixed real product of `(1 + q⁻¹)`, and the final application adjoins `2^a` to the odd-prime set. It has neither main's `hkey` nor main's `hstep`, so those natural-number product/cancellation substitutions do not directly transfer.

One genuine local simplification does apply to the pending proof. Its final conversion to a real product restates the same natural-number equation twice before casting it. The scratch replacement transports the existing equation directly:

```lean
      have hcast := congrArg (fun t : ℕ => (t : ℝ)) heq
      rw [hu_eq] at hcast
      dsimp only [b] at hcast
```

All other bytes of the pending source are retained. This replaces 154 significant characters with 72, saving 82. The draft therefore remains below the required percentage reduction. There is no reason to compile or submit it under the requested shortest-pending comparison.

## Attribution and validation limits

The pending-route draft reuses **@mijuny's #47077 proof** at the immutable head above; only the cast-transport block is changed. The defining parent retains its **@Salofe** credit. The retrieved main-file history identifies commit `0eb365024dd0a40db8ce8adee98ec287a2f0c880` with author login `claude` and a Claude Opus 5.5 coauthor; this scout did not resolve a further human author or associated merged PR and makes no attribution beyond that evidence.

Both experimental drafts are **uncompiled**. No local Lean invocation, dependency build, download, public mutation, or canonical-source edit was made for this scout. The source inspection and size comparison justify stopping; they do not establish kernel acceptance of either draft. `InitialComparison.json` preserves the exact measured counts, and `PriorMetadata.json` preserves the source hashes and pending-search scope.
