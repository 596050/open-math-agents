#!/usr/bin/env python3
"""Reproduce the finite mod-1995 data and Lean certificate source.

This script uses only Python's standard library and exact integer arithmetic.
It does not compile Lean or prove the rational fiber/master bridge. By default,
WheelLeaf1995.lean and wheel1995-results.json are resolved beside this script.
Run with --check to compare both artifacts without rewriting them; --results
selects an existing results JSON or a different output location. Use --help for
all options.
"""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from math import gcd
from pathlib import Path

MODULUS = 1995
DENOMINATOR = 1 << 20
SCALE = 1_000_000
FLOOR = DENOMINATOR // 32
MULTIPLIERS = (2, 4, 8, 16, 32)
CUTOFF = 14


def ceil_div(a, b):
    assert a >= 0 and b > 0
    return (a + b - 1) // b


def valid(r):
    return gcd(r * (r + 1), MODULUS) == 1


def combine(h, a, b):
    return a + b + ceil_div(a * b, h * SCALE)


def envelope():
    states = [r for r in range(MODULUS) if valid(r)]
    transitions = {
        r: [(m, (m * r - 1) % MODULUS) for m in MULTIPLIERS
            if valid((m * r - 1) % MODULUS)]
        for r in states
    }
    alpha = [DENOMINATOR] * MODULUS
    changes = []
    for _ in range(1000):
        nxt = alpha.copy()
        for r in states:
            nxt[r] = max([FLOOR] + [ceil_div(DENOMINATOR + alpha[t], m)
                                     for m, t in transitions[r]])
        assert all(FLOOR <= x <= y <= DENOMINATOR for x, y in zip(nxt, alpha))
        changes.append(sum(x != y for x, y in zip(nxt, alpha)))
        alpha = nxt
        if changes[-1] == 0:
            break
    else:
        raise RuntimeError("Envelope failed to stabilize")
    checks = 0
    for r in range(MODULUS):
        for m in MULTIPLIERS:
            t = (m * r - 1) % MODULUS
            if valid(t):
                assert m * alpha[r] >= DENOMINATOR + alpha[t]
                checks += 1
    return alpha, changes, checks


def gamma(alpha, h, r, k):
    q = ((1 << k) * r - 1) % MODULUS
    if not valid(q):
        return 0
    delta = DENOMINATOR + alpha[q]
    d = h * DENOMINATOR * (1 << k) - delta
    g = ceil_div(SCALE * h * delta, d)
    assert SCALE * h * delta <= g * d
    return g


def fiber_result(alpha, h):
    tail_d = 3 * (1 << (CUTOFF + 1)) * h - 8
    tail = ceil_div(SCALE * 8 * h, tail_d)
    assert tail == 82
    maxima = -1
    worst = []
    for r in range(MODULUS):
        # Check the single-factor arithmetic for every residue, including
        # those not eligible as an odd-part residue.
        gs = [gamma(alpha, h, r, k) for k in range(1, CUTOFF + 1)]
        if gcd(r, MODULUS) != 1:
            continue
        total = 0
        for g in gs:
            total = combine(h, total, g)
        total = combine(h, total, tail)
        if total > maxima:
            maxima, worst = total, [r]
        elif total == maxima:
            worst.append(r)
    expected = {2100: 1_251_259, 25000: 1_250_691}[h]
    assert maxima == expected
    return {"minimum_u": h, "cutoff": CUTOFF, "tail_numerator": tail,
            "coefficient_numerator": maxima, "coefficient_denominator": SCALE,
            "worst_residues": worst}


def lean_source(alpha):
    entries = [(r, a) for r, a in enumerate(alpha) if a != DENOMINATOR]

    def lookup(xs, indent):
        pad = " " * indent
        if len(xs) == 1:
            r, a = xs[0]
            return f"{pad}if r = {r} then {a} else {DENOMINATOR}"
        mid = len(xs) // 2
        return (f"{pad}if r < {xs[mid][0]} then\n" + lookup(xs[:mid], indent + 2)
                + f"\n{pad}else\n" + lookup(xs[mid:], indent + 2))

    chunks = [entries[i:i + 8] for i in range(0, len(entries), 8)]
    table = "\n\n".join(f"private def alphaLookupBlock{i} (r : Nat) : Nat :=\n" + lookup(xs, 2)
                         for i, xs in enumerate(chunks))

    def dispatch(indices, indent):
        pad = " " * indent
        if len(indices) == 1:
            return f"{pad}alphaLookupBlock{indices[0]} r"
        mid = len(indices) // 2
        cut = chunks[indices[mid]][0][0]
        return (f"{pad}if r < {cut} then\n" + dispatch(indices[:mid], indent + 2)
                + f"\n{pad}else\n" + dispatch(indices[mid:], indent + 2))

    table += "\n\nprivate def alphaLookup (r : Nat) : Nat :=\n" + dispatch(list(range(len(chunks))), 2)
    structural = ""
    for i in range(len(chunks)):
        structural += (f"private theorem alphaLookupBlock{i}_bounds (r : Nat) :\n"
                       f"    32768 ≤ alphaLookupBlock{i} r ∧ alphaLookupBlock{i} r ≤ 1048576 := by\n"
                       f"  unfold alphaLookupBlock{i}\n  repeat' split\n  all_goals decide\n\n")

    def dispatch_proof(indices, indent):
        pad = " " * indent
        if len(indices) == 1:
            return f"{pad}exact alphaLookupBlock{indices[0]}_bounds r\n"
        mid = len(indices) // 2
        left = dispatch_proof(indices[:mid], indent + 2)
        right = dispatch_proof(indices[mid:], indent + 2)
        return (f"{pad}split\n{pad}· " + left[indent + 2:]
                + f"{pad}· " + right[indent + 2:])

    structural += ("private theorem alphaLookup_bounds (r : Nat) :\n"
                   "    32768 ≤ alphaLookup r ∧ alphaLookup r ≤ 1048576 := by\n"
                   "  unfold alphaLookup\n"
                   + dispatch_proof(list(range(len(chunks))), 2) + "\n")
    structural += ("theorem alpha_bounds : ∀ r : Fin 1995,\n"
                   "    32768 ≤ alphaNum r.val ∧ alphaNum r.val ≤ 1048576 :=\n"
                   "  fun r => alphaLookup_bounds (r.val % 1995)\n\n")
    header = '''import Std

/-!
# Integer certificates for a mod-1995 leaf envelope

These finite arithmetic certificates refine the mod-105 construction in
@mattdorman's PR41762, pinned at commit
46095a20f3136e3252467bbbab04e2032c863f8b:
https://github.com/lefttosolve2/open-math-agents/pull/41762

The alpha denominator is 2^20, its floor is 1/32, and the explicit fiber
cutoff is14. Coefficients are rounded upward in units10^-6. The table is
generated by descending rounded iteration from alpha=1 and is checked here
through its finite bounds and transition inequalities.

The declarations certify integer tables. Applying them to rational products,
or to a unitary-perfect-number balance, requires a separate mathematical
bridge. No Erdős1052 endpoint is asserted in this module.
-/

namespace OMA.WheelLeaf1995

/-- Neither the residue nor its successor has a factor3,5,7, or19. -/
def validResidue (n : Nat) : Bool :=
  let r := n % 1995
  (r % 3 != 0) && (r % 5 != 0) && (r % 7 != 0) && (r % 19 != 0) &&
    ((r + 1) % 3 != 0) && ((r + 1) % 5 != 0) &&
    ((r + 1) % 7 != 0) && ((r + 1) % 19 != 0)

/-- The odd-part residue has no factor3,5,7, or19. -/
def unitResidue (n : Nat) : Bool :=
  let r := n % 1995
  (r % 3 != 0) && (r % 5 != 0) && (r % 7 != 0) && (r % 19 != 0)

'''
    body = '''

/-- Periodic numerator of alpha, with denominator1048576. -/
def alphaNum (n : Nat) : Nat := alphaLookup (n % 1995)

/-- Upward-rounded excess coefficient for one explicit leaf. -/
def gammaNum (H r k : Nat) : Nat :=
  let q := (2 ^ k * (r % 1995) + 1994) % 1995
  if validResidue q then
    let delta := 1048576 + alphaNum q
    let d := H * 1048576 * 2 ^ k - delta
    (1000000 * H * delta + d - 1) / d
  else 0

/-- Upward-rounded product cross term, with coefficients in units10^-6. -/
def combineNum (H a b : Nat) : Nat :=
  a + b + (a * b + H * 1000000 - 1) / (H * 1000000)

/-- Combine the explicit exponents1 through k. -/
def partialGammaNum (H r : Nat) : Nat → Nat
  | 0 => 0
  | k + 1 => combineNum H (partialGammaNum H r k) (gammaNum H r (k + 1))

/-- Rounded factor-four tail starting at multiplier32768. -/
def tailNum (H : Nat) : Nat :=
  let d := 3 * 32768 * H - 8
  (1000000 * 8 * H + d - 1) / d

/-- The fourteen explicit factors together with the geometric tail. -/
def totalGammaNum (H r : Nat) : Nat :=
  combineNum H (partialGammaNum H r 14) (tailNum H)

set_option maxRecDepth 100000 in
set_option maxHeartbeats 0 in
theorem alpha_bounds : ∀ r : Fin 1995,
    32768 ≤ alphaNum r.val ∧ alphaNum r.val ≤ 1048576 := by
  decide +kernel

set_option maxRecDepth 100000 in
set_option maxHeartbeats 0 in
theorem step_table : ∀ (r : Fin 1995) (e : Fin 5),
    validResidue ((2 * 2 ^ e.val * r.val + 1994) % 1995) = true →
    1048576 + alphaNum ((2 * 2 ^ e.val * r.val + 1994) % 1995) ≤
      2 * 2 ^ e.val * alphaNum r.val := by
  decide +kernel

set_option maxRecDepth 100000 in
set_option maxHeartbeats 0 in
theorem gamma2100_table : ∀ (r : Fin 1995) (k : Fin 14),
    let q := (2 ^ (k.val + 1) * r.val + 1994) % 1995
    validResidue q = true →
    1000000 * 2100 * (1048576 + alphaNum q) ≤
      gammaNum 2100 r.val (k.val + 1) *
        (2100 * 1048576 * 2 ^ (k.val + 1) - (1048576 + alphaNum q)) := by
  decide +kernel

set_option maxRecDepth 100000 in
set_option maxHeartbeats 0 in
theorem gamma25000_table : ∀ (r : Fin 1995) (k : Fin 14),
    let q := (2 ^ (k.val + 1) * r.val + 1994) % 1995
    validResidue q = true →
    1000000 * 25000 * (1048576 + alphaNum q) ≤
      gammaNum 25000 r.val (k.val + 1) *
        (25000 * 1048576 * 2 ^ (k.val + 1) - (1048576 + alphaNum q)) := by
  decide +kernel

set_option maxRecDepth 100000 in
set_option maxHeartbeats 0 in
theorem total2100_table : ∀ r : Fin 1995,
    unitResidue r.val = true → totalGammaNum 2100 r.val ≤ 1251259 := by
  decide +kernel

set_option maxRecDepth 100000 in
set_option maxHeartbeats 0 in
theorem total25000_table : ∀ r : Fin 1995,
    unitResidue r.val = true → totalGammaNum 25000 r.val ≤ 1250691 := by
  decide +kernel

theorem tail2100_value : tailNum 2100 = 82 := by decide +kernel
theorem tail25000_value : tailNum 25000 = 82 := by decide +kernel

end OMA.WheelLeaf1995
'''
    # Check disjoint blocks of133 residues separately. This bounds kernel
    # reduction memory; blocks_cover assembles the original full statements.
    body = body.split("set_option maxRecDepth", 1)[0]
    cover = '''private theorem range_reflect {P : Nat → Prop} [DecidablePred P] {n : Nat}
    (h : (List.range n).all (fun i => decide (P i)) = true) :
    ∀ i : Fin n, P i.val := by
  intro i
  exact of_decide_eq_true ((List.all_eq_true.mp h) i.val (List.mem_range.mpr i.isLt))

private theorem blocks_cover (P : Nat → Prop)
'''
    for j in range(15):
        cover += f"    (h{j} : ∀ i : Fin 133, P ({133*j} + i.val))\n"
    cover += "    : ∀ r : Fin 1995, P r.val := by\n  intro r\n"
    for j in range(14):
        offset = 133 * j
        cover += f"  by_cases hc{j} : r.val < {offset+133}\n"
        cover += f"  · have he : {offset} + (r.val - {offset}) = r.val := by omega\n"
        cover += f"    simpa only [he] using h{j} ⟨r.val - {offset}, by omega⟩\n"
    cover += "  have he : 1862 + (r.val - 1862) = r.val := by omega\n"
    cover += "  simpa only [he] using h14 ⟨r.val - 1862, by omega⟩\n\n"

    def alpha_prop(r):
        return f"32768 ≤ alphaNum {r} ∧ alphaNum {r} ≤ 1048576"

    def step_prop(r):
        q = f"((2 * 2 ^ e.val * {r} + 1994) % 1995)"
        return (f"∀ e : Fin 5, validResidue {q} = true →\n"
                f"    1048576 + alphaNum {q} ≤ 2 * 2 ^ e.val * alphaNum {r}")

    def gamma_prop(h):
        def prop(r):
            q = f"(2 ^ (k.val + 1) * {r} + 1994) % 1995"
            return (f"∀ k : Fin 14, let q := {q}\n"
                    f"    validResidue q = true →\n"
                    f"    1000000 * {h} * (1048576 + alphaNum q) ≤\n"
                    f"      gammaNum {h} {r} (k.val + 1) *\n"
                    f"        ({h} * 1048576 * 2 ^ (k.val + 1) - (1048576 + alphaNum q))")
        return prop

    def total_prop(h, bound):
        return lambda r: f"unitResidue {r} = true → totalGammaNum {h} {r} ≤ {bound}"

    certificates = ""
    predicates = [("step_table", step_prop),
                  ("total2100_table", total_prop(2100, 1251259)),
                  ("total25000_table", total_prop(25000, 1250691))]
    for name, prop in predicates:
        for j in range(15):
            certificates += "set_option maxRecDepth 100000 in\nset_option maxHeartbeats 0 in\n"
            certificates += (f"private theorem {name}_{j}_check :\n"
                             f"    (List.range 133).all (fun i => decide ({prop(f'({133*j} + i)')})) = true := by\n"
                             "  decide +kernel\n\n")
            certificates += (f"private theorem {name}_{j} : ∀ i : Fin 133,\n"
                             f"    {prop(f'({133*j} + i.val)')} :=\n"
                             f"  range_reflect {name}_{j}_check\n\n")
        certificates += f"theorem {name} : ∀ r : Fin 1995,\n    {prop('r.val')} :=\n"
        certificates += f"  blocks_cover (fun r => {prop('r')})\n"
        certificates += "    " + " ".join(f"{name}_{j}" for j in range(15)) + "\n\n"
    certificates += '''private theorem le_ceil_mul (x : Nat) {d : Nat} (hd : 0 < d) :
    x ≤ ((x + d - 1) / d) * d := by
  have hm := Nat.mod_lt (x + d - 1) hd
  have he := Nat.mod_add_div (x + d - 1) d
  rw [Nat.mul_comm d] at he
  omega

'''
    for h in (2100, 25000):
        certificates += (f"theorem gamma{h}_table : ∀ r : Fin 1995,\n    {gamma_prop(h)('r.val')} := by\n"
                         "  intro r k\n  dsimp only\n  intro hv\n"
                         "  have hr : r.val % 1995 = r.val := Nat.mod_eq_of_lt r.isLt\n"
                         "  rw [gammaNum, hr, if_pos hv]\n"
                         "  have ha := (alphaLookup_bounds\n"
                         "    (((2 ^ (k.val + 1) * r.val + 1994) % 1995) % 1995)).2\n"
                         "  change alphaNum ((2 ^ (k.val + 1) * r.val + 1994) % 1995) ≤ 1048576 at ha\n"
                         "  have hpow : 2 ≤ 2 ^ (k.val + 1) := by\n"
                         "    have h := Nat.one_le_two_pow (n := k.val)\n"
                         "    rw [Nat.pow_succ]\n    omega\n"
                         "  exact le_ceil_mul _ (by omega)\n\n")
    certificates += "theorem tail2100_value : tailNum 2100 = 82 := by decide +kernel\n"
    certificates += "theorem tail25000_value : tailNum 25000 = 82 := by decide +kernel\n\n"
    certificates += "end OMA.WheelLeaf1995\n"
    return header + table + body + structural + cover + certificates


def main():
    nearby = Path(__file__).resolve().parent
    parser = ArgumentParser(
        description="Reproduce the modulus-1995 integer tables and Lean source using exact arithmetic.",
        epilog="Checking compares both files byte for byte and never invokes Lean.",
    )
    parser.add_argument(
        "--check", action="store_true",
        help="verify existing Lean and JSON artifacts without rewriting them",
    )
    parser.add_argument(
        "--lean", type=Path, default=nearby / "WheelLeaf1995.lean", metavar="PATH",
        help="Lean source to verify or write (default: WheelLeaf1995.lean beside this script)",
    )
    parser.add_argument(
        "--results", type=Path, default=nearby / "wheel1995-results.json", metavar="PATH",
        help="results JSON to verify or write (default: wheel1995-results.json beside this script)",
    )
    args = parser.parse_args()
    alpha, changes, checks = envelope()
    fibers = [fiber_result(alpha, h) for h in (2100, 25000)]
    source = lean_source(alpha)
    report = {
        "modulus": MODULUS, "alpha_denominator": DENOMINATOR,
        "alpha_floor_numerator": FLOOR, "multipliers": MULTIPLIERS,
        "coefficient_scale": SCALE, "cutoff": CUTOFF,
        "valid_states": sum(valid(r) for r in range(MODULUS)),
        "unit_residues": sum(gcd(r, MODULUS) == 1 for r in range(MODULUS)),
        "changed_per_iteration": changes, "checked_transitions": checks,
        "table_sha256_le32": sha256(b"".join(a.to_bytes(4, "little") for a in alpha)).hexdigest(),
        "nondefault_entries": sum(a != DENOMINATOR for a in alpha),
        "distinct_values": len(Counter(alpha)), "fibers": fibers,
        "lean_source_sha256": sha256(source.encode()).hexdigest(),
        "proof_scope": "Finite integer certificates only; no rational fiber or master bridge.",
    }
    artifacts = {
        args.lean.expanduser(): source,
        args.results.expanduser(): json.dumps(report, indent=2) + "\n",
    }
    for path, content in artifacts.items():
        expected = content.encode("utf-8")
        if args.check:
            try:
                actual = path.read_bytes()
            except OSError as error:
                parser.exit(1, f"Could not read artifact {path}: {error}\n")
            if actual != expected:
                parser.exit(1, f"Artifact mismatch: {path}\n")
        else:
            path.write_bytes(expected)
    print(json.dumps({"checked_existing_artifacts": args.check, "valid_states": report["valid_states"],
                      "transitions": checks, "coefficients": [x["coefficient_numerator"] for x in fibers],
                      "lean_sha256": report["lean_source_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
