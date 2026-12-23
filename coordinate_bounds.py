import argparse
import re
from fractions import Fraction

UNITS = {"mm": Fraction(1), "in": Fraction("25.4")}


def decimal(value):
    if not isinstance(value, str) or not re.fullmatch(r"[+-]?[0-9]{1,30}(\.[0-9]{1,30})?", value):
        raise ValueError("expected a plain decimal with at most 30 digits on each side")
    return Fraction(value)


def bounds(a, step_a, unit_a, b, step_b, unit_b, tolerance):
    if len(a) != 3 or len(b) != 3:
        raise ValueError("each point must have exactly three coordinates")
    sa, sb, tol = map(decimal, (step_a, step_b, tolerance))
    if min(sa, sb, tol) < 0:
        raise ValueError("steps and tolerance must be nonnegative")
    ua, ub = UNITS[unit_a], UNITS[unit_b]
    radius = (sa * ua + sb * ub) / 2
    deltas = [abs(decimal(x) * ua - decimal(y) * ub) for x, y in zip(a, b)]
    low = sum(max(0, d - radius) ** 2 for d in deltas)
    high = sum((d + radius) ** 2 for d in deltas)
    verdict = "outside" if low > tol**2 else "within" if high <= tol**2 else "inconclusive"
    return verdict, low, high


def main():
    parser = argparse.ArgumentParser(description="Bound displacement between matched rounded 3D points.")
    for name in ("a", "b"):
        parser.add_argument(f"--{name}", required=True, help="x,y,z (use = for negatives)")
        parser.add_argument(f"--{name}-unit", required=True, choices=UNITS)
        parser.add_argument(f"--{name}-step", required=True)
    parser.add_argument("--tolerance-mm", required=True)
    args = parser.parse_args()
    try:
        verdict, low, high = bounds(args.a.split(","), args.a_step, args.a_unit,
                                    args.b.split(","), args.b_step, args.b_unit,
                                    args.tolerance_mm)
    except ValueError as error:
        parser.error(str(error))
    print(f"{verdict}; squared displacement in mm^2: [{low}, {high}]")
    return {"within": 0, "outside": 1, "inconclusive": 3}[verdict]


if __name__ == "__main__":
    raise SystemExit(main())
