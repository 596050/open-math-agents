# Source audit: the 65537 branch and the kernel floor

## Verified Fermat reduction

[PR #38836](https://github.com/lefttosolve2/open-math-agents/pull/38836) is an open reduction, at head `d6ea54cf241ff62caefce94723f1cc99747796a3`. Its [check-proof run 46178451197](https://github.com/lefttosolve2/open-math-agents/actions/runs/46178451197) completed with conclusion **success**.

[Exact source at that head](https://github.com/lefttosolve2/open-math-agents/blob/d6ea54cf241ff62caefce94723f1cc99747796a3/reductions/Erdos1052.erdos_1052.R1.H2.R1.H2.R1.H1.R1.H1.R1.H2.R1.H1.R1.H2.R1.lean).

The source's `main` proves its two child statements imply the present parent H2. In the branch
$$
a=\operatorname{padicValNat}(2,n),\qquad a\bmod32=16,
$$
the proof establishes `65537 ∈ S` (lines 180–201). First $65537\mid2^a+1$ gives $65537\mid n$. Letting $e=n.\mathrm{factorization}(65537)>0$, the already excluded primes 11, 8681, 17, and 257 rule out $e\equiv1\pmod2$, $2\pmod4$, $4\pmod8$, and $8\pmod{16}$. Thus $16\mid e$, so $65537^2\mid n$, and the definition of S gives membership.

The child H1 explicitly receives `65537 ∈ S`, `16 ∣ n.factorization 65537`, and further residue restrictions on **that prime's exponent**. These are proved consequences of the parent hypotheses together with $a\bmod32=16$, not additional unproved assumptions in the reduction proof. However, the bound requested by child H1 is still open. The other child concerns $64\mid a$; there is no unconditional assertion that 65537 belongs to S in every case of the parent H2.

## Parent quantitative estimates

[PR #24494 source](https://github.com/lefttosolve2/open-math-agents/blob/836a856d065c7015be78cb7fe730e33376464784/reductions/Erdos1052.erdos_1052.R1.H2.R1.H2.R1.H1.R1.H1.R1.H2.R1.H1.R1.lean) contains:

- `prod_recip_25000` (lines 76–103): the smooth reciprocal product is at most $1+1/24999$.
- `sumD_thin25` (105–136): a generic leaf bound $D=25000/468706251$.
- `sumD_s2only` (168–289): a stronger bound requiring **every** kernel prime to be different from 1 modulo 3.
- `masterU_48` (401–419): contradiction only when its complete numerical product is strictly below 2.
- `gap_H2_19423` (2436–2470): the already assumed simple-prime exclusion below 41348. It cannot add a new exclusion merely by being reapplied.

The parent `node_A` through `node_E` contradictions concern the branch with **19423 absent**. They do not directly close this task's branch, which assumes $19423\mid n$.

## New floor and its precise limitation

Write $p=65537$. For $z\in S\setminus\{p\}$, the product budget implies
$$
(1+5/p)(1+5/z)\le5001/5000,
\quad40537z\ge1638550000.
$$
Hence $z\ge40422$; the same floor holds for p itself.

The whole reciprocal budget does **not** become $1/(40422-1)$. With a general floor M and the unchanged bound $Y-1\le1/5000$, the parent argument gives
$$
\prod_{z\in S}\frac z{z-1}-1
\le\frac{M}{25000(M-1)}.
$$
For $M=40422$, this is $20211/505262500\approx0.00004000098958$. The generic leaf bound therefore changes only from $0.00005333831146$ to $0.00005333641210$.

Explicitly reserving the term $u=65537$, whose residue is 2 modulo 3, improves the diagnostic bound to $D\approx0.00004316126737$. The exact formula and fraction are recorded in `QuantitativeAudit.md`; that calculation conservatively gives the remaining smooth terms their general residue weight, so it does not incorrectly assign residue 2 to even powers of 65537.

Even an idealized calculation with only the ten forced simple primes permits at most
$$
D<1-\frac12\prod_{q\in\{3,5,7,19,31,223,607,3967,8191,19423\}}(1+1/q)
=\frac{3403777985}{140740892133313}
\approx0.00002418471230.
$$
The pair ${65537,40427}$ meets the Y budget but its two leaf weights alone exceed this threshold. This is an obstruction to deducing the desired leaf estimate from the bare product budget; it is not a counterexample to the unitary-perfect-number statement.

Separately, retaining the default chain weight $B(19423)=19424/19422$ already raises the forced-chain product to $140737488355328/70366823019441>2$, even before any leaf or other overhead. A complete solution needs additional number-theoretic restrictions or sharper child-chain information. The new floor is a valid formal consequence, but it does not complete H2.

