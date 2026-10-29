#!/usr/bin/env python3
"""Exact-binomial sample-size planning for pool-event-v1 material disagreement."""

from __future__ import annotations

import argparse
import json
import math
import sys
from typing import Any


def binomial_tail(n: int, p: float, lower: int) -> float:
    """Return P[X >= lower] for X ~ Binomial(n, p), using a stable recurrence."""
    if lower <= 0:
        return 1.0
    if lower > n:
        return 0.0
    probability = (1.0 - p) ** n
    terms: list[float] = []
    for k in range(n + 1):
        if k >= lower:
            terms.append(probability)
        if k < n:
            probability *= (n - k) / (k + 1) * p / (1.0 - p)
    return math.fsum(terms)


def exact_plan(
    null_rate: float,
    alternative_rate: float,
    alpha: float,
    target_power: float,
    max_n: int = 10_000,
) -> dict[str, Any]:
    if not 0 < null_rate < alternative_rate < 1:
        raise ValueError("Require 0 < null rate < alternative rate < 1.")
    if not 0 < alpha < 1 or not 0 < target_power < 1:
        raise ValueError("alpha and target power must be strictly between 0 and 1.")

    for n in range(1, max_n + 1):
        critical = next(
            (k for k in range(n + 1) if binomial_tail(n, null_rate, k) <= alpha),
            n + 1,
        )
        if critical <= n:
            achieved_power = binomial_tail(n, alternative_rate, critical)
            if achieved_power >= target_power:
                return {
                    "completed_effective_n": n,
                    "reject_if_material_disagreements_at_least": critical,
                    "achieved_alpha": binomial_tail(n, null_rate, critical),
                    "achieved_power": achieved_power,
                }
    raise RuntimeError(f"No plan found through n={max_n}.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--null-rate", type=float, default=0.05)
    parser.add_argument("--alternative-rate", type=float, default=0.10)
    parser.add_argument("--alpha", type=float, default=0.05)
    parser.add_argument("--power", type=float, default=0.80)
    parser.add_argument("--reserve", type=float, default=0.20,
                        help="fraction of enrolled units expected to be non-comparable")
    parser.add_argument("--out", help="optional JSON output path; defaults to stdout")
    args = parser.parse_args()
    if not 0 <= args.reserve < 1:
        parser.error("--reserve must be in [0, 1).")

    try:
        primary = exact_plan(args.null_rate, args.alternative_rate, args.alpha, args.power)
        alternatives = []
        for alternative_rate in (0.10, 0.15, 0.20):
            plan = exact_plan(args.null_rate, alternative_rate, args.alpha, args.power)
            alternatives.append({"alternative_rate": alternative_rate, **plan})
    except (ValueError, RuntimeError) as exc:
        parser.error(str(exc))

    output = {
        "protocol": "pool-event-v1",
        "endpoint": "material_disagreement_rate",
        "materiality_threshold_bps": 100,
        "test": "one-sided exact binomial",
        "null_rate": args.null_rate,
        "alternative_rate": args.alternative_rate,
        "alpha": args.alpha,
        "target_power": args.power,
        "primary_plan": {
            **primary,
            "enrollment_reserve_fraction": args.reserve,
            "enroll_at_least": math.ceil(primary["completed_effective_n"] / (1 - args.reserve)),
        },
        "sensitivity": alternatives,
        "assumptions": [
            "effective independent cases after baseline-eligibility and design-weight losses",
            "no interim efficacy stopping",
            "stratification and clustering may require a larger raw sample",
        ],
    }
    rendered = json.dumps(output, indent=2, sort_keys=True) + "\n"
    if args.out:
        with open(args.out, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(rendered)
    else:
        sys.stdout.write(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
