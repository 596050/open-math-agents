# Independent scope and obstruction audit

Target: `Erdos396.erdos_396.R3.H2.R2.H2.R2.H3`.

This bounded pass read the exact parent and the two relevant pending sources. It identified no distinct, useful new helper to formalize. No compiler, public action, new lease, or canonical-source edit was performed. The observations below are mathematical analysis and source review, not a newly checked Lean theorem.

## What the target still asks for

The parent from [PR #48792](https://github.com/lefttosolve2/open-math-agents/pull/48792), saved as `ParentR2.lean`, assumes two universal carry-count inequalities. With

\[
C_p(n)=\#\{1\le j\le\log_p(2n):p^j\le2(n\bmod p^j)\},
\]

the first premise says `p^L ∣ n+1` and `n>0` imply `L ≤ C_p(n)`. The second bounds the Legendre floor sum by `C_p(n)`. The conclusion still requires one simultaneous witness `n>k` for every `k`: the total valuation of `n(n-1)…(n-k)` must fit within `C_p(n)` for every small prime, and each individual valuation must fit for every large prime. Neither assumed estimate supplies such a witness by itself.

The already accepted finite certificate [PR #50894](https://github.com/lefttosolve2/open-math-agents/pull/50894), with Dehorty's witness `20021368432952099`, is restricted to `5 ≤ k ≤ 16`. It provides no all-`k` or asymptotic construction in this audit.

## Exact pending work

The complete saved quoted-title search has six hits; only the following two concern this exact prefix. The other four permute the `R2`/`R3` path and are different targets.

| PR | Reviewed head | Actual scope |
| --- | --- | --- |
| [#51914](https://github.com/lefttosolve2/open-math-agents/pull/51914) | `004428ec43ef68671259c3666c398d618de9530e` | Reduction restricting the large-prime clause to `p ≤ n`; the new residual H2 still requires every `k` to have a simultaneous witness. |
| [#51919](https://github.com/lefttosolve2/open-math-agents/pull/51919) | `3254ee5fd21580d4fe44c8cef314a2675ba76e5b` | Companion proof that `padicValNat p (n-i)=0` for `i≤k<n<p`. |

Both were open and unmerged when inspected. I did not check their official workflow status and make no acceptance claim. Source snapshots are `Pending51914.lean` and `Pending51919.lean`; immutable source URLs and Git blobs are in `IndependentPending.json`.

The proof of #51914 explicitly introduces and discards both carry premises (`intro h1 h2 _ _ k`). Its gain is removing the vacuous primes above `n`. The companion proof correctly uses `0<n-i<p` to exclude divisibility; it does not need a primality hypothesis for this step. Repeating that helper would duplicate pending work.

## Precise limitation of the first carry estimate

Suppose `k<n`, `i≤k`, `p>k+1`, and `p ∣ n-i`. If also `p ∣ n+1`, then, because `i<n`, subtracting the first multiple from the second gives

\[
p\mid (n+1)-(n-i)=i+1.
\]

But `0<i+1≤k+1<p`, a contradiction. Therefore every large prime that actually divides an interval factor is coprime to `n+1`. For those primes, the first carry premise can only be used with `L=0`; it cannot directly provide the positive carry budget demanded by their positive valuations.

This is a limitation of that proposed route, not an impossibility theorem for H3. A different argument may obtain carries at higher digit positions or construct the witness by other means.

## Small-prime construction and overlap

For mathematical orientation, put `m=k+1`, `F=m!`, and `n=2F²-1`. Then `n>k`. For every prime `p≤m`, let `e=v_p(F)≥1`. Since `p^(2e) ∣ n+1` while `v_p(i+1)≤e<2e` for `0≤i≤k`, valuation separation in `n-i=(n+1)-(i+1)` gives

\[
v_p(n-i)=v_p(i+1),\qquad
\sum_{i=0}^{k}v_p(n-i)=v_p(m!)=e.
\]

The first carry premise yields `2e≤C_p(n)`, so this handles the small-prime clause alone. The large-prime clause remains unproved, and this particular formula is not asserted to provide complete witnesses.

The coordinating agent reports that factorial/arithmetic-progression constructions are already an active line of work in earlier event notes and is checking their current source map separately. Accordingly this standard construction is recorded only to explain the remaining difficulty; it is not claimed as new or unreserved formal progress. No new reduction is recommended from this bounded pass.
