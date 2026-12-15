"""Two independent numerical paths for a dimensionless, static nematic model."""

import argparse
import math
from pathlib import Path


def _inputs(r, n):
    if not math.isfinite(r) or not 1.1 <= r <= 2.0:
        raise ValueError("use a field ratio in [1.1, 2.0]")
    if type(n) is not int or not 32 <= n <= 512 or n % 2:
        raise ValueError("use an even interval count in [32, 512]")
    return math.pi * r


def _bisect(f, lo, hi):
    """Find a zero with negative value on the left, positive on the right."""
    if not f(lo) <= 0 <= f(hi):
        raise ArithmeticError("the chosen branch is not bracketed")
    for _ in range(52):
        mid = (lo + hi) / 2
        if f(mid) < 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def _march(a, n, slope, steps):
    """Classical RK4 for (tilt, derivative) on a uniform mesh."""
    def accel(theta):
        return -0.5 * a * a * math.sin(2 * theta)

    h = 1 / n
    y, v = 0.0, slope
    values = [y]
    for _ in range(steps):
        dy1, dv1 = v, accel(y)
        dy2, dv2 = v + h*dv1/2, accel(y + h*dy1/2)
        dy3, dv3 = v + h*dv2/2, accel(y + h*dy2/2)
        dy4, dv4 = v + h*dv3, accel(y + h*dy3)
        y += h * (dy1 + 2*dy2 + 2*dy3 + dy4) / 6
        v += h * (dv1 + 2*dv2 + 2*dv3 + dv4) / 6
        values.append(y)
    return values, v


def shooting(r, n):
    """Find the nonzero first hump via its horizontal tangent, then march all the way."""
    a = _inputs(r, n)
    slope = _bisect(lambda v: _march(a, n, v, n // 2)[1], 0.01 * a, a)
    return _march(a, n, slope, n)[0]


def elliptic_f(phi, k, panels=512):
    """Composite Simpson rule for the incomplete integral, with modulus k."""
    if type(panels) is not int or panels < 2 or panels % 2:
        raise ValueError("Simpson quadrature needs a positive even number of panels")
    h = phi / panels

    def g(t):
        return 1 / math.sqrt(1 - (k * math.sin(t)) ** 2)

    interior = math.fsum((4 if i % 2 else 2) * g(i*h) for i in range(1, panels))
    return h * (1 + interior + g(phi)) / 3


def reference(r, n, panels=512):
    """Invert the first integral on the left half and reflect the result."""
    a = _inputs(r, n)
    half_pi = math.pi / 2
    k = _bisect(lambda k: elliptic_f(half_pi, k, panels) - a / 2, 0, 0.999)
    half = [0.0]
    for i in range(1, n // 2):
        target = a * i / n
        phi = _bisect(lambda t: elliptic_f(t, k, panels) - target, 0, half_pi)
        half.append(math.asin(k * math.sin(phi)))
    return half + [math.asin(k)] + half[::-1]


def perturb(values, epsilon=4.0):
    """A symmetric distortion that vanishes at both walls and at the center."""
    n = len(values) - 1
    changed = []
    for i, theta in enumerate(values):
        x = i / n
        changed.append(theta + epsilon * x * (1-x) * (x-0.5)**2)
    return changed


def max_error(values, expected, three_only=False):
    if len(values) != len(expected) or len(values) < 3 or len(values) % 2 == 0:
        raise ValueError("compare equal odd-length arrays including both endpoints")
    if not all(math.isfinite(x) for curve in (values, expected) for x in curve):
        raise ValueError("all angles must be finite")
    n = len(values) - 1
    indices = (0, n//2, n) if three_only else range(n+1)
    return max(abs(values[i] - expected[i]) for i in indices)


def residual(r, values):
    """Maximum absolute interior residual with a second-order finite difference."""
    n = len(values) - 1
    a = _inputs(r, n)
    if not all(math.isfinite(x) for x in values):
        raise ValueError("all angles must be finite")
    return max(abs(n*n*(left - 2*y + right) + a*a*math.sin(y)*math.cos(y))
               for left, y, right in zip(values, values[1:], values[2:]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ratio", type=float, default=1.5, help="H/Hc in [1.1, 2.0]")
    parser.add_argument("--intervals", type=int, default=128, help="even number in [32, 512]")
    parser.add_argument("--svg", type=Path, help="write an SVG plot to a new file")
    args = parser.parse_args()
    r, n = args.ratio, args.intervals
    try:
        clean = shooting(r, n)
        expected = reference(r, n)
        changed = perturb(clean)
        print(f"r={r:g}  grid={n+1}  midpoint={clean[n//2]:.8f} rad")
        print("profile       three (rad)    all (rad)      ODE residual")
        for label, values in (("RK4", clean), ("perturbed", changed)):
            local = max_error(values, expected, three_only=True)
            global_error = max_error(values, expected)
            print(f"{label:<12}  {local:.4e}     {global_error:.4e}     {residual(r, values):.4e}")
        if args.svg:
            from draw import plot
            if args.svg.suffix.lower() != ".svg":
                raise ValueError("choose a new file ending in .svg")
            with args.svg.open("x", encoding="utf-8", newline="\n") as output:
                output.write(plot(r, expected, changed))
    except (ArithmeticError, ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
