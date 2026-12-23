# The three-point trap

> **Licence change · MITNC-1.0**  This release introduces MITNC-1.0 for the licensable parts of the teaching code, figure and bilingual notes. This change excludes mathematical principles, facts and third-party rights. The AI provenance statement remains in place. [Licence](LICENSE) · [Scope](LICENSE_SCOPE.md)

**Can a liquid-crystal profile be wrong at almost every grid point and still pass at both walls and the midpoint?** · [中文](README.zh-CN.md)

Yes. Add the symmetric disturbance `4x(1−x)(x−½)²` to the computed angle. The three marked points stay exactly where they were. Elsewhere the two curves separate by as much as 0.0625 radians in the continuous perturbation.

![Synthetic liquid-crystal tilt profiles and sampled deviations](profile.svg)

## Try it

Only the Python standard library is required (Python 3.10+ recommended). Run these commands from this directory.

```sh
python profile_check.py
python -m unittest -v
python profile_check.py --ratio 1.5 --intervals 128 --svg recomputed.svg
```

The SVG writer creates a new file and refuses to overwrite an existing one. Try a field ratio between 1.1 and 2.0 and an even number of intervals from 32 through 512.

At the default ratio of 1.5, the comparison covers 129 equally spaced points including both walls. Each angle error is the largest absolute discrepancy with the integral reference over the stated sample. The residual uses a separate finite-difference approximation in the interior.

| Curve | Three points (rad) | All 129 points (rad) | Discrete ODE residual |
|---|---:|---:|---:|
| Shooting solution | 8.5671e−9 | 9.5688e−9 | 0.0031643 |
| Deliberately perturbed | 8.5671e−9 | 0.062492 | 9.4617 |

With an angle tolerance of 1e−7 rad both curves pass the three-point check. Only the first passes the grid check. Symmetry alone misses the disturbance, too. A finite grid can still miss structure between samples.

## Model and two solution paths

Consider the static, one-dimensional Fréedericksz problem with strong anchoring, a single elastic constant and a uniform transverse magnetic field. Let x be position divided by cell thickness, θ the tilt in radians and r = H/Hc the field divided by the threshold field. With a = πr the dimensionless equation is

```text
θ″ + a² sin(θ) cos(θ) = 0,    θ(0) = θ(1) = 0.
```

The zero solution always exists. We select the positive, symmetric branch with a single maximum at x = ½. The [physical model](https://doi.org/10.1016/j.molliq.2018.01.175) follows D. Andrienko, *Introduction to liquid crystals*, near Eq. 14 and Fig. 12.

1. **Shoot from the left wall.** Bisect the initial slope in [0.01a, a] until the slope at the center vanishes. A fourth-order Runge–Kutta march continues to the other wall without reflecting the first half. This leaves the right boundary and symmetry available as independent checks.
2. **Invert an elliptic integral.** Multiplying the equation by θ′ gives θ′² = a²(k² − sin²θ), where k = sin θ(½). On the first half, substitute sin θ = k sin φ. This yields F(φ,k) = ax and F(π/2,k) = a/2. Solve first for k, then for φ at each point, using bisection and composite Simpson quadrature with 512 panels. Reflect the resulting half-profile. Here k is the modulus, following the [NIST definition of F](https://dlmf.nist.gov/19.2#E4). Equivalently sin θ = k sn(ax,k) on this branch, consistent with the [Jacobi identities](https://dlmf.nist.gov/22.6#E1) and [derivatives](https://dlmf.nist.gov/22.13#i).

The [tests](test_profile.py) compare meshes of 32, 64 and 128 intervals at r = 1.5. Halving the step reduces the maximum profile discrepancy by about 16 and the centered second-difference residual by about 4. They also check quadrature refinement, finite values, both ends of the field range and the counterexample.

## Scope and provenance

[Solver](profile_check.py) · [SVG generator](draw.py)

This teaching example was generated from scratch with OpenAI Codex for Bingzhuo Tian. It uses synthetic data and a mathematical model. No course code, handouts or measurements are included. Both methods solve the same idealized equation with floating-point arithmetic. Their agreement checks the implementation within the stated range. Experimental validation of any material is outside this example.

## Maintenance and contributions

The maintainer has limited time and uses AI tools for maintenance and occasional refactoring. Bug reports, fixes, tests, documentation and other useful improvements are welcome through issues and pull requests. The maintainer aims to review contributions and prioritize changes that fit the project and are easy to verify. Synthetic counterexamples, tests and corrections to the derivation are particularly useful. Please distinguish numerical comparisons from physical measurements. There is no fixed review or release schedule, and not every pull request can be merged.
