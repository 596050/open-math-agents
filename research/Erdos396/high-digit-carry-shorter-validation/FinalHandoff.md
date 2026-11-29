# Submitted high-digit carry shortening

[PR #63341](https://github.com/lefttosolve2/open-math-agents/pull/63341) was created at **2026-11-29T05:01:44Z**. The frozen candidate is at head `e6a37b7a47cb30dccbe0f13dd4d5e1754eb4e3fb`, source blob `99bcaad1445eee38db6d4d0168dfcfb027034b37`, SHA-256 `b97890c80d285d4e6e2205f6f7b6dd3ca656c6778b9a0ac26d90bd72744090ff`. The saved API readbacks verify the exact public source and body and a single-file +14/−40 change.

The exact target is `Erdos396.erdos_396.R1.H2.R2.H2.R1.H2.R1.H1`. The argument obtains the carry inequality directly from a quotient bound and retains the original filter-cardinality conclusion. It credits @DPS0340/#49570 and @dogaozden/#57765. Significant characters are **1,465 on main, 564 in the shortest pending proof, and 466 here**: 98 characters or 17.3759% saved against the shortest pending source.

The complete unchanged theorem was kernel-checked against the exact copied H1 with narrow cached imports. The one check exited 0 in 18.933844 seconds using pinned Lean 4.33.1, warnings as errors, and only `propext`, `Classical.choice`, and `Quot.sound`. Independent static review and source guards are included. The original ancestor import chain was not built locally.

**Official CI is not yet observed in the publication snapshot.** The initial workflow list was empty; this packet makes no queued or accepted claim. The coordinator should track the full canonical check at this exact head. No additional local test was run for packaging.

`Published.json` and `PublicationVerification.json` contain the publication evidence; `FinalSourceGuard.json` records the final unchanged main/parent/competitor sources. `PRDescription-draft.md` preserves the original draft, and `PRDescription-published.md` preserves the exact public body. `PacketFiles.txt` and `Manifest.json` select and hash the complete source-and-validation packet.
