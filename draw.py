"""Static, dependency-free SVG for profile_check.py."""

from html import escape


def plot(r, expected, changed):
    n = len(expected) - 1
    error = [abs(a-b) for a, b in zip(changed, expected)]
    ink, blue, orange, grid = "#192e44", "#006a71", "#b33d1e", "#cad8db"
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="920" height="640" '
        'viewBox="0 0 920 640" role="img" aria-labelledby="title description">',
        '<title id="title">Three samples miss a symmetric error</title>',
        f'<desc id="description">At r={r:g}, the perturbed and reference curves '
        'agree to plotting precision at the two boundaries and midpoint. '
        f'The largest sampled deviation is {max(error):.6f} radians.</desc>',
        '<rect width="920" height="640" fill="#fbfaf5"/>',
        '<g font-family="system-ui, sans-serif">',
    ]

    def text(x, y, value, size=15, anchor="start", color=ink, weight=400):
        lines.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" '
                     f'font-size="{size}" font-weight="{weight}" fill="{color}">'
                     f'{escape(str(value))}</text>')

    def path(points, color, width=1, dash="none"):
        coords = " ".join(f"{x:.2f},{y:.2f}" for x, y in points)
        lines.append(f'<polyline fill="none" stroke="{color}" stroke-width="{width}" '
                     f'stroke-dasharray="{dash}" points="{coords}"/>')

    def px(x):
        return 96 + 768*x

    def chart(bottom, height, high, ticks, curves):
        def py(v):
            return bottom - height*v/high

        for y in ticks:
            text(82, py(y)+5, f"{y:g}", anchor="end")
            path([(px(0), py(y)), (px(1), py(y))], grid)
        for x in (0, 0.25, 0.5, 0.75, 1):
            path([(px(x), py(0)), (px(x), py(high))], grid, dash="4 4")
        for series, color, dash in curves:
            path([(px(i/n), py(v)) for i, v in enumerate(series)], color, 3.5, dash)
        for i in (0, n//2, n):
            lines.append(f'<circle cx="{px(i/n)}" cy="{py(curves[-1][0][i]):.2f}" '
                         f'r="6" fill="#fbfaf5" stroke="{ink}" stroke-width="3"/>')

    text(48, 48, "Three samples miss a symmetric error", 29, weight=700)
    text(48, 79, f"Field ratio {r:g}    /    {n+1} grid points    /    Synthetic perturbation", 16)
    text(48, 125, "Tilt angle (rad)", 18, weight=650)
    path([(450, 119), (490, 119)], blue, 4)
    text(500, 125, "Elliptic reference")
    path([(665, 119), (705, 119)], orange, 4, "9 5")
    text(715, 125, "Perturbed RK4")
    chart(348, 190, 1.5, [0, 0.5, 1, 1.5],
          [(expected, blue, "none"), (changed, orange, "9 5")])
    text(48, 402, "Absolute difference (rad)", 18, weight=650)
    text(864, 402, f"Sampled maximum   {max(error):.6f}", 17, "end", orange, 600)
    chart(552, 121, 0.07, [0, 0.02, 0.04, 0.06], [(error, orange, "none")])
    for x in (0, 0.25, 0.5, 0.75, 1):
        text(px(x), 582, f"{x:g}", anchor="middle")
    text(480, 617, "Normalized position across the cell", 17, "middle")
    lines.append("</g></svg>")
    return "\n".join(lines) + "\n"
