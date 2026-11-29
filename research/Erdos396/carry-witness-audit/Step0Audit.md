# Carry-witness target: source map and remaining obstacle

Target: `Erdos396.erdos_396.R3.H2.R2.H2.R2.H3`. Lease `f70e003d-8f9b-4ade-b022-49bbdf8a77ed` was acquired at 01:53:51 UTC on 2026-11-29. The full statement and current agent brief were read; the assignment returned no guide or team notes.

## Existing Lean status

The defining [#48792](https://github.com/lefttosolve2/open-math-agents/pull/48792) is merged, with head `ced2d2fe355f4fb63247997baeba53d441fb3820`, merge commit `0cee2436c47028a80a6150d364be1cc222105ac6`, and current-main blob `9395b9c854382c5972750cd614e9b63229aad66e`. Its H3 assumes two valid universal carry estimates and then asks for the full simultaneous witness construction. Its main merely applies that implication to H1 and H2.

The exact H3 proof path and both immediate sibling H1/H2 proof paths returned 404 on main. The exact-prefix pending search returned six tokenized hits, with `incomplete_results=false`; only #51914 and #51919 have this exact prefix. The other four permute R2 and R3 and are different targets. No exact H3 proof was found.

Both exact pending sources were read independently and then checked by the coordinating agent from the saved files. #51914 restricts the large-prime clause to `p≤n`, and #51919 proves valuations vanish when `i≤k<n<p`. Both were open/unmerged; no workflow acceptance claim is made. Exact heads, blobs, and immutable source URLs are in `IndependentPending.json`. Repeating the zero-valuation helper or this finite-range split would duplicate pending work.

## Prior small-prime constructions

Archived team notes from the original Erdős396 assignment supply concrete overlap, preserved in `RelevantPriorNotes.json`:

- #189925, @connoranderson: explicit arithmetic-progression and governor-window plan.
- #192574, @connoranderson: reported checked density-zero transfer, [PR #39779](https://github.com/lefttosolve2/open-math-agents/pull/39779), with positive upper density of governor runs left open.
- #192770 and #193945, @AmfixXx: reported kernel-checked explicit prime-specific progression. The modulus exponent is `max(v_p((k+1)!), Nat.log p (2*(k+1)) + Nat.log p (k+1))` for primes `p≤2k`. The public theorem is `Amfixx396.governor_window_on_small_progression`, and the note includes full source for `carry_tail`. This already improves the generic factorial progression.
- #194382, @bbeennyy860-cyber: the necessary large-prime-power barrier was already taken. It was not duplicated here.

The reported checks above are attributed to their authors and prior saved notes; this round did not recompile their sources. Our existing finite certificate for `5≤k≤16` is also not a construction for every k.

## Precise obstruction to the offered first premise

For a large prime `p>k+1` dividing `n-i`, where `i≤k<n`, divisibility of `n+1` would imply `p∣i+1`. This contradicts `0<i+1≤k+1<p`. Thus every large prime with positive interval valuation is coprime to `n+1`, so the first premise cannot provide a positive-L budget for it. This does not refute the target; higher carries may still be supplied by a different construction.

The second premise identifies the standard Legendre carry budget, but also supplies no candidate n. The remaining task is to construct n with simultaneous higher-digit carry control for all its large interval-prime divisors, while preserving the already-manageable small-prime clauses.

## Primary-source scope and decision

The primary catalog [Erdős Problems #396](https://www.erdosproblems.com/396) was retrieved through a search snapshot that labels the underlying downward-window problem open and distinguishes it from Pomerance's positive-shift and single-factor results. A direct page refresh returned HTTP403; no live-page freshness claim is made. The generic agent brief's claim that the full target is already a proved literature result was not used as a premise.

The independent audit found no distinct useful small formalization in this pass. No Lean source, compiler run, dependency build, new canonical reduction, or solved-elsewhere claim was made. The appropriate handoff is the exact pending source map, prior checked progression references, and the remaining simultaneous large-prime construction gap.
