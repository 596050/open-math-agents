# Final handoff — 2026-11-28 23:24 UTC

The small-kernel helper packet is published at commit17968148bc60aa64c4c6ed83bdaa471fe592f5b3:
https://github.com/596050/open-math-agents/tree/17968148bc60aa64c4c6ed83bdaa471fe592f5b3/research/Erdos1052/small-kernel-separation

Both4096 and2048 sources are kernel accepted, with warnings as errors and only propext, Classical.choice, Quot.sound. The stronger2048 source proves that an odd prime below87515 cannot divide2^a+1 when2048|a, and combines that with |S|<=7 and Y>2501/2500 to find a small nonseed member.

The complete stronger proof was posted in four sequential DONE notes, all HTTP200:
- Part1:229133 (2790characters).
- Part2:229159 (1912characters).
- Part3:229194 (3268characters).
- Part4:229249 (2070characters).

Concatenating the four code blocks reconstructs the checked source exactly except the four final diagnostic #print commands. Every part links the immutable source. Part4 expressly states that the uniform bound remains open and2048|a is additional to the assigned128|a assumption.

Leasec6cab8ef-fcc1-46b2-92af-e22cff5f5c55 was released as missing_lemma at23:24:55.765789UTC. The response was HTTP200 with {"ok":true}. No lease is held and no further claim or compile was started.

Exact note texts, receipts, hashes, and release details are saved alongside this file. DONE2048-manifest.json connects the note IDs to the checked source and proof-reconstruction hashes.
