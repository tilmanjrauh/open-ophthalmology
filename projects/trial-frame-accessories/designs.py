# SPDX-FileCopyrightText: 2026 Tilman Julian Rauh
# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Editable aperture drawings in millimetres. XY origin is the optical centre."""
import math


def circle(radius, cx=0, cy=0, samples=96):
    return [(cx + radius * math.cos(2 * math.pi * i / samples),
             cy + radius * math.sin(2 * math.pi * i / samples)) for i in range(samples)]


def arc(radius, start, end, steps=48):
    return [(radius * math.cos(start + (end - start) * i / steps),
             radius * math.sin(start + (end - start) * i / steps)) for i in range(steps + 1)]


def rectangle(cx, cy, width, height):
    return [(cx + x * width / 2, cy + y * height / 2)
            for x, y in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]


def make_catalogue():
    models = []

    def add(slug, name, kind, params, description, windows):
        models.append(dict(id=slug, name=name, type=kind, parameters_mm=params,
                           aperture_count=len(windows), description=description,
                           path=f"models/{slug}.stl", windows=windows))

    add("opaque", "Full opaque occluder", "opaque", {},
        "Full disc for monocular occlusion. Check the printed membrane for light leaks.", [])
    for diameter in [0.8, 1.0, 1.5, 2.0, 3.0]:
        add(f"pinhole-{round(100 * diameter):03d}", f"{diameter:.1f} mm pinhole",
            "pinhole", {"diameter": diameter, "underside_radial_relief": 0.16},
            "Single circular aperture with a relieved entrance on the flat underside.",
            [circle(diameter / 2)])
    for width, length, slug in [(0.5, 15, "050"), (1.0, 15, "100"), (1.25, 15, "125"),
                                (2.0, 15, "200"), (1.0, 23, "100x23")]:
        r = width / 2
        offset = (length - width) / 2
        top = [(x, y + offset) for x, y in arc(r, 0, math.pi, 32)]
        bottom = [(x, y - offset) for x, y in arc(r, math.pi, 2 * math.pi, 32)]
        add(f"slit-{slug}", f"{width:g} × {length} mm stenopaic slit", "slit",
            {"width": width, "overall_length": length, "end_radius": r},
            "Straight slit with round ends. Long axis is perpendicular to the grip.",
            [top + bottom])
    arm, half = 2.5, 0.5
    cross = [(half, arm), (-half, arm), (-half, half), (-arm, half),
             (-arm, -half), (-half, -half), (-half, -arm), (half, -arm),
             (half, -half), (arm, -half), (arm, half), (half, half)]
    add("cross-slit-100x5", "Cross-slit aperture", "cross-slit",
        {"arm_width": 1.0, "axis_tip_to_tip": 5.0},
        "One plus-shaped opening with two equal orthogonal slits.", [cross])
    hex_pitch = 3.5
    centers = [(0, 0)] + circle(hex_pitch, samples=6)
    add("multi-7x125", "Seven-hole pinhole disc", "multiple pinhole",
        {"diameter": 1.25, "nearest_centre_spacing": hex_pitch},
        "One central aperture and six equally spaced neighbors on a hexagonal ring.",
        [circle(0.625, x, y) for x, y in centers])
    pitch = 3.5
    centers = [(x * pitch, y * pitch) for x in range(-2, 3) for y in range(-2, 3)
               if abs(x) + abs(y) <= 2]
    add("multi-13x150", "Thirteen-hole pinhole disc", "multiple pinhole",
        {"diameter": 1.5, "orthogonal_pitch": pitch},
        "Thirteen apertures on a square lattice in rows of 1, 3, 5, 3 and 1.",
        [circle(0.75, x, y) for x, y in centers])
    add("scheiner-2x100", "Scheiner two-hole disc", "double pinhole",
        {"diameter": 1.0, "centre_spacing": 3.0},
        "Two apertures aligned with the grip for optical demonstrations.",
        [circle(0.5, x, 0) for x in (-1.5, 1.5)])
    square, rib = 5.0, 1.2
    pitch = square + rib
    add("grid-3x3", "Three-by-three aperture grid", "grid",
        {"square_opening": square, "bar_width": rib, "pitch": pitch},
        "Nine square windows with opaque separating bars. Experimental aperture mask.",
        [rectangle(x * pitch, y * pitch, square, square)
         for x in (-1, 0, 1) for y in (-1, 0, 1)])
    radius, rib = 14.0, 1.2
    a = math.asin(rib / (2 * radius))
    quarter = [(rib / 2, rib / 2)] + arc(radius, a, math.pi / 2 - a)
    quarters = [[(sx * x, sy * y) for x, y in quarter]
                for sx in (-1, 1) for sy in (-1, 1)]
    add("centering-cross", "Opaque centering cross", "reticle",
        {"field_diameter": 2 * radius, "bar_width": rib},
        "Two opaque crossing bars span an open circular field. Four open sectors surround the intersection.",
        quarters)
    add("half-field", "Semicircular aperture", "half field", {"field_diameter": 28.0},
        "One open semicircle on the +Y side. The dividing edge passes through the centre and is parallel to the grip.",
        [arc(radius, 0, math.pi, 144)])
    add("open-reference", "Open reference aperture", "open aperture",
        {"diameter": 28.0}, "Clear circular aperture for bench comparisons. No lens retention features.",
        [circle(14, samples=288)])
    stop = 3.0
    ai = math.asin(rib / (2 * stop))
    upper = arc(radius, a, math.pi - a, 96) + arc(stop, math.pi - ai, ai, 48)
    add("central-stop", "Supported central stop", "central stop",
        {"stop_diameter": 2 * stop, "field_diameter": 2 * radius, "support_width": rib},
        "A central opaque disc and a diametral tie bar obscure the field. The tie bar adds its own obstruction.",
        [upper, [(x, -y) for x, y in upper]])
    return models
