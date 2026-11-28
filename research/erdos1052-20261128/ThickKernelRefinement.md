# Modulus 1995 fiber certificates and thick-kernel budgets

## Status and scope

This work develops reusable estimates for the thick 607 branch of the unitary-perfect-number reductions for Erdős 1052. The assigned step is

```text
Erdos1052.erdos_1052.R1.H2.R1.H2.R1.H1.R1.H3.R1.H2
```

All six Lean modules have passed Lean 4.33.1 with warnings treated as errors: the integer residue certificate, generic rational fiber bridge, concrete fiber bounds at both cutoffs, rational edge contractions, cardinality-sensitive smooth-mass budget, and conditional numerical thresholds. Their audited endpoints use only subsets of `propext`, `Classical.choice`, and `Quot.sound`.

**These helpers do not establish the uniform bound on the exponent of 2.** In particular, the bounds `|S| ≤ 17` and `|S| ≤ 4` below are conditional on a new master inequality. They are not yet conclusions about the assigned unitary-perfect-number family. These files are research helpers, not an official accepted solution or reduction.

## Existing work used

The construction uses three existing pieces of work, with their scope kept explicit:

- [PR 41762, by @mattdorman](https://github.com/lefttosolve2/open-math-agents/pull/41762), at commit `46095a20f3136e3252467bbbab04e2032c863f8b`, supplies the residue-dependent alpha method, finite-fiber organization, and the original modulus 105 example. Its solved branch has different hypotheses from the present thick-kernel step.
- [PR 43001, by @DPS0340](https://github.com/lefttosolve2/open-math-agents/pull/43001), at commit `33f86ee134d9c80b37c0e02787228d0581ba61e5`, supplies the exact special-root weights and the comparison bounds 19 and 5. Its source still leaves uniform exponent bounds as hypotheses. The source Git blob audited here is `2b763a12487f18b5cbb4ce25c3530772cfecfe0e`.
- The ancestor `Erdos1052C7` development, by @adammcarter, supplies the path-weight and smooth-number machinery, including `prod_one_add_mul_le`, `smooth_recip`, and `one_sub_sum_mul_prod_le`. The product-scaling proof is reproduced with attribution in the standalone budget module.

The source for the PR 43001 comparison is [pinned here](https://github.com/DPS0340/open-math-agents/blob/33f86ee134d9c80b37c0e02787228d0581ba61e5/reductions/Erdos1052.erdos_1052.R1.H2.R1.H2.R1.H1.R1.H3.R1.H2.R3.lean). No claim of global priority is made for the method or its intermediate inequalities.

## The finite integer certificate

[WheelLeaf1995.lean](WheelLeaf1995.lean) imports only `Std`. It defines a periodic integer numerator `A`, with denominator

$$
B=2^{20}=1048576,
\qquad \alpha(q)=A(q)/B.
$$

A residue is valid when neither it nor its successor is divisible by 3, 5, 7, or 19. The modulus is their product, 1995. There are 255 valid residue states.

The checked table has two basic properties:

$$
32768\le A(r)\le1048576,
$$

and, for each valid successor covered by the finite transition certificate,

$$
B+A(dr-1)\le dA(r),
\qquad d\in\{2,4,8,16,32\}.
$$

The lower alpha bound is therefore `1/32`. Together with `alpha ≤ 1`, it is sufficient for the corresponding numerical transition at every multiplier at least 64.

For each odd-part residue and each exponent from 1 through 14, the file defines a single-factor coefficient by an integer ceiling. It then combines the fourteen factors using an upward-rounded cross term. The remaining tail starts at multiplier 32768 and has numerator 82 in units of one million.

| Minimum odd part `H` | Aggregate numerator | Coefficient `C` |
| --- | ---: | ---: |
| 2100 | 1251259 | 1.251259 |
| 25000 | 1250691 | 1.250691 |

These are exact upper bounds, not estimates obtained by rounding a floating-point computation. The public certificate names are `alpha_bounds`, `step_table`, `gamma2100_table`, `gamma25000_table`, `total2100_table`, `total25000_table`, `tail2100_value`, and `tail25000_value` in namespace `OMA.WheelLeaf1995`.

The alpha bounds and tail values use no axioms. The remaining audited endpoints use only `propext` and `Quot.sound`. No `native_decide`, custom axiom, or unfinished proof is used.

## From integer coefficients to finite rational products

[WheelFiberBridge.lean](WheelFiberBridge.lean) proves the rational argument independently of a particular table. Its `single_integer_factor_le` converts a cross-multiplied integer certificate into the bound on one rational factor. Its `combineNum_spec` justifies the ceiling used for product cross terms. `fiber_fourteen` assembles the fourteen explicit candidates and a factor-four tail.

The concrete [WheelFiber1995.lean](WheelFiber1995.lean) wrapper instantiates those coefficients. For padding the finite product, it uses the function

$$
F(q)=
\begin{cases}
(q+1)/(q-\alpha(q)),&q\text{ has a valid residue},\\
1,&\text{otherwise}.
\end{cases}
$$

The actual leaf weights `beta(q)` must satisfy the displayed pointwise bounds. The checked finite-fiber conclusion is

$$
\prod_{q\in Q}\beta(q)\le1+\frac C u.
$$

Every premise needed by this conclusion is explicit:

- `u ≥ H` and `gcd(u,1995)=1`;
- every member has a representation `q+1=2^k*u` with **`k ≥ 1`**;
- `(q+1) mod 3 = 2` for every member, including the tail;
- nonnegative leaf weights bounded both by `F(q)` and by `(q+1)/(q-1)`.

The positive exponent cannot be dropped: coprimality with the odd modulus does not imply that `u` is odd. The mod-3 condition gives the factor-four spacing needed by the tail. The padded candidate factors must be at least 1 even for composite or ineligible candidates; the definition of `F` handles those cases.

The padded function `F` is for this finite-fiber comparison. A global path weight also has to dominate `1+1/q`, so it needs the separate raw envelope and exceptional-weight construction.

## Checked rational edge contractions

[WheelEdge1995.lean](WheelEdge1995.lean) defines a raw envelope with an explicit crude fallback on invalid residues. It uses `alpha(q)` on valid residues and 1 otherwise in the denominator `(q+1)/(q-alpha)`. This avoids making an unproved claim about how the lookup table behaves on invalid residues.

The theorem `integer_edge` proves the generic implication

$$
p+1=mc,\quad B+A_p\le mA_c
\quad\Longrightarrow\quad
\left(1+\frac1c\right)\frac{p+1}{p-A_p/B}
\le\frac{c+1}{c-A_c/B},
$$

with `B>0`, `c≥2`, `m≥2`, and both numerators at most `B` explicit. The module then proves the global lower and crude upper bounds for `q ≥ 2`, every multiplier at least 64, and the five smaller powers of two. The small-power theorem requires a valid supplier `p`; the child `c` may be invalid. On a valid leaf, the raw envelope agrees with the checked fiber weight.

The number-theoretic argument must still show that a selected edge has one of these multipliers and that the supplier is valid in the small-power case. These structural hypotheses are not consequences of the rational edge lemma alone.

## The full smooth-mass budget

[SmoothKernelBudget.lean](SmoothKernelBudget.lean) proves an estimate that retains every power and mixed product represented by the Euler product. Write

$$
r=|S|,
\qquad D_S=\prod_{z\in S}\frac z{z-1}-1.
$$

If `z ≥ r+3` for every member and the admissibility product satisfies

$$
\prod_{z\in S}\frac{z+1}{z-r-2}\le\frac{2101}{2097},
$$

then the checked theorem `smoothMass_budget` gives

$$
D_S\le D_r:=\frac4{2097(r+3)}.
$$

For each member,

$$
1+\frac{r+3}{z-1}\le\frac{z+1}{z-r-2}.
$$

Scaling the product by `1/(r+3)` proves the result. This controls the full Euler-product excess, not merely the sum of reciprocal primes. Applying the ancestor's `smooth_recip` to a finite set of supported integers after adjoining 1 is the remaining way to transfer this budget to a finite smooth-number reciprocal sum.

The same module proves `core_product_le`: if `H ≥ 1`, `z ≥ 2`, and `z ≥ H`, then

$$
\prod_{z\in S}(1+z^{-2})\le1+\frac{D_S}{H}.
$$

The unitary-perfect-number application must still relate its `K'/K` ratio to that displayed product. This ratio is not silently assumed in the helper.

## Conditional numerical consequences

[ThickKernelThresholds.lean](ThickKernelThresholds.lean) checks the arithmetic with

$$
C=\frac{1251259}{1000000}.
$$

The exact prefixes extracted from PR 43001 include its special-root factors, its exponent-48 seed factor, and its Mersenne tail:

$$
W_{\mathrm{other}}=
\frac{4271382771584219975}{2136331422299832576},
\qquad
W_{\mathrm{simple}}=
\frac{17495583832408965017600}{8748802912128770998143}.
$$

The conditional cardinality master is

$$
M(W,r)=W\frac{1+D_r/2100}{1-CD_r}.
$$

The file proves the required monotonicity and exact strict inequalities at the following boundaries:

| Case | Boundary | `M(W,r)` for orientation | Consequence **if `2 ≤ M(W,card S)` is established** |
| --- | ---: | ---: | --- |
| 8191 is simple | 18 | 1.999996280161734 | `card S ≤ 17` |
| 8191 is not simple | 5 | 1.999997724219367 | `card S ≤ 4` |

The decimals are explanatory. Lean checks exact rationals. The conclusions `card_le_seventeen` and `card_le_four` both require the corresponding master inequality as an explicit hypothesis; the file does not prove that hypothesis for a unitary perfect number.

It also checks the exact `Y4` master values at `2711/2710` and `1047/1046`. With the full adapted master, PR 43001's existing cardinality-and-minimum lemma would then give prospective least-member bounds of 184312 and 16742. Those least-member consequences have only been checked arithmetically here, and are not new completed unitary-perfect-number theorems.

## What the full application still requires

The remaining integration is substantive. A suitable global weight retains the original weights below 2100 and takes the minimum of the old weight and a valid raw alpha envelope above that cutoff. The generic `min_edge` lemma proves that compatible edge inequalities survive this minimum, including cases where parent and child select different branches.

The application must supply the number-theoretic source conditions, all exceptional edges, the comparison for actual kernel leaves, aggregation over their smooth odd parts, and a master inequality parameterized by the new fiber bound. The existing `masterT_mod3` hardcodes its older coefficient, so passing in a new weight alone cannot change that theorem's conclusion.

One exceptional case needs explicit care: 16381 can be a kernel leaf when 8191 belongs to the repeated-prime set. Retaining its old exceptional weight without the new leaf comparison would leave a gap.

The bounds in this document are therefore useful checked components and conditional improvements. They do not close the assigned exponent bound.

## Reproduction

The portable [generate_wheel1995.py](generate_wheel1995.py) uses only Python's standard library. Running `python3 generate_wheel1995.py --check` regenerates the integer certificate and compares it byte for byte with `WheelLeaf1995.lean` and the accompanying [wheel1995-results.json](wheel1995-results.json). Its `--lean` and `--results` options accept alternative paths. The final source has SHA256 `ce71a57e02c1c28fe5aff445df448f5b52b2ba06a5696e08d3f7b3f6e230e91a`.

The Lean checks use the event's pinned formal-conjectures commit `9097e2f90e66d2f6244209cb1c07f7120d17ec53`, Lean 4.33.1, and Mathlib commit `0df444a360eaa60ab8c11dca51a86af692955474`. Check the independent table and generic bridge first, then their concrete wrapper, then the edge module. Use a source search path containing this directory for sibling imports. `SmoothKernelBudget` and `ThickKernelThresholds` are independent of those modules.

The successful local checks use one Lean worker, warnings as errors, and synchronous elaboration. The 2 GB memory cap was sufficient after replacing repeated table evaluation with structural alpha bounds and symbolic ceiling proofs. A separate import file audits theorem axioms; diagnostic commands are not included in the research modules.
