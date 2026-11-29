# Current Card13 revision

The latest published revision is **repair2**, in [`repair2/README.md`](repair2/README.md).

- PR: [#49708](https://github.com/lefttosolve2/open-math-agents/pull/49708).
- Head: `242569fe6c4bb769d2ccff74782e683b465c0cb4`.
- Source SHA-256: `59fcfa4436240f7bc2c1ab503f1724f7d0abe5d2d90c0eab839aa600f87e3e65`.
- Current official run: [46210181077](https://github.com/lefttosolve2/open-math-agents/actions/runs/46210181077), **accepted at 2026-11-29 01:30:25 UTC**, with the full original import chain, final theorem and permitted-axiom audit checked.
- Exact publication metadata: [`repair2/Published.json`](repair2/Published.json).
- Selected-file hashes: [`repair2/Manifest.json`](repair2/Manifest.json).

This revision replaces only the final branch's `by omega` with `Nat.lt_of_not_ge hc10`. The hypotheses, assumptions, source settings and every other proof step are unchanged. No local compiler was invoked for this repair.

The top-level original publication files and `repair1/` are historical snapshots. Repair1's initially queued run later rejected the `by omega` line; that second failure and its exact preceding source are preserved in the repair2 packet. They are not current acceptance records.
