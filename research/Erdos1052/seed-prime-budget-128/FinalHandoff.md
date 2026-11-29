# Round 32 closeout

Five self-contained Mathlib theorems were accepted in 16.647 seconds on the first bounded check, with warnings as errors and only the three standard axioms. The exact accepted source is SeedPrimeBudget128.lean, SHA-256 71553c4bb19fc81f6c930196b69f385a46fcd455d758a8ba069c922f410f7398.

They prove the odd seed-prime congruence modulo 256 and minimum 7681 under 128 | a, the finite product budget, 14*P.card≤a+6, and 12*(a+1)<13*T under an explicit exact balance. The product bound is proved internally from distinct prime divisibility. No uniform upper bound on a is claimed.

The full checked source, omitting only final diagnostic #print commands, is posted in DONE parts #252543, #252555, #252565, and #252578. Their concatenation was verified against the accepted file. DEAD END #252625 states the precise missing uniform contribution/Fermat-layer restriction and points to existing pending R1 #50330 instead of duplicating its forcing certificates.

The lease 4fe99687-e1b8-47df-a905-bd9839dde283 was released with reason missing_lemma; HTTP 200 and {"ok":true}. Exact timestamps and response are saved in release-metadata.json and release-response.json.

PublicationManifest.json selects the nine source/log/reproduction/audit/source-map files for the parent to publish. No full-ancestor import was compiled. The independent audit and successful kernel check concern exactly the accepted source hash above.

The checked source and evidence are now published at research commit `4edac1fad4bba7fdccb263265344b7a8e9b21fc5`, folder `research/Erdos1052/seed-prime-budget-128`. Root verified the source byte-for-byte through API readback. `Published.json` records the immutable source link and completed release.
