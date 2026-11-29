# Card13 reduction accepted

PR [#49708](https://github.com/lefttosolve2/open-math-agents/pull/49708) at head `242569fe6c4bb769d2ccff74782e683b465c0cb4` passed the complete canonical check in [run 46210181077](https://github.com/lefttosolve2/open-math-agents/actions/runs/46210181077), job 141181923550, at 2026-11-29 01:30:25 UTC. Only propext, Classical.choice and Quot.sound are used.

The substantive result excludes cardinality 14 in the thick 223/991/1783 branch. The two remaining hypotheses ask for uniform exponent bounds for cardinalities 8–10 and 11–13. Those hypotheses remain open.

The acceptance description was published and API-verified at 2026-11-29T01:36:49Z. The PR was open and unmerged at that readback. The current source and both extracted hypotheses are unchanged from the last repair; no additional local compiler run was made.

The exact first and second rejected revisions are preserved in the historical packets. Repair2 replaces only the final arithmetic tactic with Nat.lt_of_not_ge; full official acceptance now validates this revision.
