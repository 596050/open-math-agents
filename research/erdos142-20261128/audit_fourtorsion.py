#!/usr/bin/env python3
"""Reproduce the exact arithmetic audits of @Takkun-kohinata's construction.

Uses Python's standard library only. The finite check enumerates integer
coordinates modulo 4 directly, independently of the Lean midpoint lemma.
The two dimension searches check every smaller positive t using exact integers.
This script neither invokes Lean nor formalizes the improved explicit threshold.
Its minimality statements concern this construction and these two certificates,
not a globally minimal counterexample dimension.

Example, from the repository root:
  python3 research/erdos142-20261128/audit_fourtorsion.py \
    --output research/erdos142-20261128/FourTorsionChecks.json
"""

import argparse
from decimal import Decimal, localcontext
import hashlib
import json
from pathlib import Path
import sys
import time

try:
    import resource
except ImportError:  # The arithmetic also runs on platforms without POSIX limits.
    resource = None


WEIGHTS = (9, 15, 14, 8, 13, 7, 12, 6, 11, 10, 5, 4, 3, 2, 1, 0)
FIBERS = (
    (0, 3, 12, 15),
    tuple(range(16)),
    (0, 1, 4, 5, 8, 9, 12, 13),
    (0, 4, 8, 12),
    (0, 1, 2, 3, 8, 9, 10, 11),
    (0, 2, 8, 10),
    (0, 3, 5, 6, 8, 11, 13, 14),
    (0, 8),
    (0, 1, 2, 3, 4, 5, 6, 7),
    (0, 2, 4, 7, 14),
    (0, 1, 4, 5),
    (0, 4),
    (0, 1, 2, 3),
    (0, 2),
    (0, 1),
    (0,),
)
EXPECTED_POLYNOMIAL = (1, 2, 2, 4, 2, 4, 2, 4, 4, 4, 5, 8, 8, 8, 8, 16)
MAX_T = 1024


def apply_resource_limits():
    """Bound this process where POSIX limits are available; report what applied."""
    if resource is None:
        return {"posix_limits_available": False}
    limits = ((resource.RLIMIT_CPU, 90), (resource.RLIMIT_AS, 500 * 1024**2))
    for kind, requested in limits:
        soft, hard = resource.getrlimit(kind)
        cap = requested if hard == resource.RLIM_INFINITY else min(requested, hard)
        soft = cap if soft == resource.RLIM_INFINITY else min(soft, cap)
        resource.setrlimit(kind, (soft, cap))
    return {
        "posix_limits_available": True,
        "cpu_limit_seconds": resource.getrlimit(resource.RLIMIT_CPU)[0],
        "address_space_limit_bytes": resource.getrlimit(resource.RLIMIT_AS)[0],
    }


def check_finite_alphabet():
    alphabet = [
        (tuple(((lo >> j) & 1) + 2 * ((hi >> j) & 1) for j in range(4)), WEIGHTS[lo])
        for lo, fiber in enumerate(FIBERS)
        for hi in fiber
    ]
    assert len(alphabet) == len({point for point, _ in alphabet}) == 82
    midpoints = proper = repeated_endpoints = strict = 0
    example = None
    for x, wx in alphabet:
        for y, wy in alphabet:
            for z, wz in alphabet:
                # Direct four-coordinate check; no XOR midpoint criterion is used.
                if not all((a + c - 2 * b) % 4 == 0 for a, b, c in zip(x, y, z)):
                    continue
                midpoints += 1
                assert 2 * wy <= wx + wz
                assert (2 * wy == wx + wz) == (x == z)
                if x != z:
                    assert x != y and y != z
                    proper += 1
                    strict += int(2 * wy < wx + wz)
                    if example is None:
                        example = {"x": x, "y": y, "z": z, "weights": [wx, wy, wz]}
                else:
                    repeated_endpoints += 1

    levels = {w: sum(v == w for _, v in alphabet) for w in range(16)}
    assert tuple(levels.values()) == EXPECTED_POLYNOMIAL
    return {
        "alphabet_size": len(alphabet),
        "checked_ordered_triples": len(alphabet) ** 3,
        "modular_midpoint_triples": midpoints,
        "pairwise_distinct_midpoint_triples": proper,
        "repeated_endpoint_midpoint_triples": repeated_endpoints,
        "strict_deficit_for_every_distinct_endpoint_triple": strict == proper,
        "level_sizes": levels,
        "example_proper_progression_in_unsliced_alphabet": example,
        "numerical_dimension4096_inequality": (15 * 1024 + 1) * 3**4096 < 82**1024,
        "decimal_base_for_orientation_only": 82 ** 0.25,
    }


def pigeonhole_witness(t):
    left = 82**t
    right = (15 * t + 1) * 81**t
    return {
        "t": t,
        "left_82_power_t": str(left),
        "right_level_count_times_81_power_t": str(right),
        "difference_left_minus_right": str(left - right),
    }


def check_pigeonhole_threshold():
    # Check the entire stated finite search range, retaining the original check.
    truth_values = [82**t > (15 * t + 1) * 81**t for t in range(1, MAX_T + 1)]
    assert truth_values[-1]
    first = truth_values.index(True) + 1
    assert first > 81
    assert not any(truth_values[: first - 1])
    assert not truth_values[first - 2]
    # For R(t)=(82/81)^t/(15t+1), this is exact cross-multiplication.
    assert all(
        (82 * (15 * t + 1) > 81 * (15 * t + 16)) == (15 * t > 1214)
        for t in range(first + 1)
    )
    return {
        "smallest_positive_t": first,
        "dimension_4t": 4 * first,
        "number_of_levels": 15 * first + 1,
        "exact_predicate": "82**t > (15*t+1)*81**t",
        "all_smaller_positive_integers_tested": first - 1,
        "all_smaller_positive_integers_fail": not any(truth_values[: first - 1]),
        "boundary_failure_t": first - 1,
        "boundary_success_t": first,
        "monotonicity_identity": "R(t+1)>R(t) iff 15*t>1214",
        "first_success": pigeonhole_witness(first),
        "last_failure": pigeonhole_witness(first - 1),
        "supplied_dimension4096_witness": pigeonhole_witness(MAX_T),
        "scope": "Minimal t for this pigeonhole bound; no claim of minimal counterexample dimension.",
        "lean_compiled": False,
    }


def check_exact_coefficient_threshold(polynomial, cpu_started):
    assert polynomial == EXPECTED_POLYNOMIAL
    assert sum(polynomial) == 82
    coefficients = [1]
    threshold = mass = leading = 1
    audit_digest = hashlib.sha256()
    previous = None
    for t in range(1, MAX_T + 1):
        if time.process_time() - cpu_started > 80:
            raise RuntimeError("Stopped before the 90-second CPU limit")
        next_coefficients = [0] * (len(coefficients) + 15)
        # C(t,s) = sum_j polynomial[j] C(t-1,s-j); out-of-range C is zero.
        for j, multiplicity in enumerate(polynomial):
            for s, count in enumerate(coefficients):
                next_coefficients[s + j] += multiplicity * count
        coefficients = next_coefficients
        threshold *= 81
        mass *= 82
        leading *= 16
        assert len(coefficients) == 15 * t + 1
        assert coefficients[0] == 1
        assert coefficients[-1] == leading
        assert sum(coefficients) == mass
        peak = max(coefficients)
        maximizers = [s for s, count in enumerate(coefficients) if count == peak]
        audit_digest.update(f"{t}:{peak}:{threshold}:{maximizers}\n".encode("ascii"))
        current = {
            "t": t,
            "maximizing_exponents": maximizers,
            "maximum_coefficient": str(peak),
            "threshold_81_power_t": str(threshold),
            "difference_max_minus_threshold": str(peak - threshold),
        }
        if peak > threshold:
            break
        previous = current
    else:
        raise RuntimeError("No coefficient crossing within the finite search bound")

    assert previous is not None and previous["t"] == t - 1
    assert int(previous["maximum_coefficient"]) <= int(previous["threshold_81_power_t"])
    assert int(current["maximum_coefficient"]) > int(current["threshold_81_power_t"])
    with localcontext() as ctx:
        ctx.prec = 30
        for witness in (previous, current):
            witness["ratio_decimal_display_only"] = str(
                Decimal(witness["maximum_coefficient"])
                / Decimal(witness["threshold_81_power_t"])
            )
    return {
        "polynomial_coefficients_low_to_high": list(polynomial),
        "polynomial_value_at_1": 82,
        "comparison_base": 81,
        "smallest_positive_t": t,
        "construction_dimension_4t": 4 * t,
        "all_smaller_positive_t_checked": t - 1,
        "all_smaller_positive_t_fail": True,
        "first_success": current,
        "last_failure": previous,
        "exact_method": "Sequential dense integer polynomial convolution; maximum over every coefficient at every t from 1 through first success.",
        "checked_peak_rows_sha256": audit_digest.hexdigest(),
        "checked_peak_rows_format": "ASCII t:maximum_coefficient:81**t:[maximizing exponents] followed by newline, for t=1 through first success.",
        "mass_and_endpoint_invariants_checked_each_step": True,
        "lean_compiled": False,
        "scope": "Smallest positive t with a shell coefficient exceeding 81^t for this supplied polynomial. This does not assert a globally minimal counterexample dimension or a Lean formalization of this arithmetic threshold.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output", type=Path,
        default=Path(__file__).with_name("FourTorsionChecks.json"),
        help="Destination for complete JSON results, including exact integer witnesses.",
    )
    args = parser.parse_args()
    if not __debug__:
        parser.error("Run without -O: assertions are part of this arithmetic audit.")
    limits = apply_resource_limits()
    started = time.monotonic()
    cpu_started = time.process_time()
    finite = check_finite_alphabet()
    polynomial = tuple(finite["level_sizes"][w] for w in range(16))
    pigeonhole = check_pigeonhole_threshold()
    exact = check_exact_coefficient_threshold(polynomial, cpu_started)
    maximum_resident_kib = None
    if resource is not None:
        maximum_resident_kib = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        if sys.platform == "darwin":
            maximum_resident_kib //= 1024
    result = {
        "construction_credit": "@Takkun-kohinata",
        "construction_source": {
            "project": "Left to Solve",
            "public_note_ids": [184377, 184391, 184398, 184404, 184412],
            "original_lean_source_sha256": "cb900a8d4ca4ec6e330189309eaa66c66c3ff9237ec13a485a85a5ca0ec78722",
        },
        "verification_scope": "Independent exact Python arithmetic for the existing construction. No Lean process is invoked. The explicit t=441 arithmetic result is not a new Lean theorem; no globally minimal dimension is asserted.",
        "finite_alphabet": finite,
        "pigeonhole_threshold": pigeonhole,
        "exact_coefficient_threshold": exact,
        "execution": {
            "wall_seconds": round(time.monotonic() - started, 6),
            "cpu_seconds": round(time.process_time() - cpu_started, 6),
            "maximum_resident_kib": maximum_resident_kib,
            "limits": limits,
        },
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    summary = {
        "construction_credit": result["construction_credit"],
        "alphabet_size": finite["alphabet_size"],
        "checked_ordered_triples": finite["checked_ordered_triples"],
        "modular_midpoint_triples": finite["modular_midpoint_triples"],
        "pairwise_distinct_midpoint_triples": finite["pairwise_distinct_midpoint_triples"],
        "pigeonhole_minimal_t": pigeonhole["smallest_positive_t"],
        "pigeonhole_dimension": pigeonhole["dimension_4t"],
        "exact_coefficient_minimal_t": exact["smallest_positive_t"],
        "exact_coefficient_dimension": exact["construction_dimension_4t"],
        "first_success_weight": exact["first_success"]["maximizing_exponents"],
        "checked_peak_rows_sha256": exact["checked_peak_rows_sha256"],
        "cpu_seconds": result["execution"]["cpu_seconds"],
        "maximum_resident_kib": maximum_resident_kib,
        "output": str(args.output),
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
