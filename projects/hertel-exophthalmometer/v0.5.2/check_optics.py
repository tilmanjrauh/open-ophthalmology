#!/usr/bin/env python3
"""Independent ideal 2-D mirror checks for the Hertel bench concept.

This verifies mathematical consistency only. It does not validate a printed
device, real optical components, anatomy, safety, or clinical performance.
All lengths are millimetres. No third-party dependencies are required.
"""

import json
import math


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def mul(a, scalar):
    return tuple(x * scalar for x in a)


def unit(a):
    length = math.sqrt(dot(a, a))
    return mul(a, 1.0 / length)


def vector_ray_check(e, d, observer_x, observer_y, c=5.0):
    """Reflect source with normal vectors, then intersect a line and plane.

    This implementation does not use the derived scalar reading formula.
    Returns the reflection point and a specular-law residual.
    """
    target = (-d, e)
    observer = (observer_x, observer_y)
    mirror_point = (c, 0.0)
    normal = unit((1.0, -1.0))

    signed_distance = dot(sub(target, mirror_point), normal)
    virtual_target = sub(target, mul(normal, 2.0 * signed_distance))

    line_direction = sub(virtual_target, observer)
    t = dot(sub(mirror_point, observer), normal) / dot(line_direction, normal)
    reflection_point = add(observer, mul(line_direction, t))
    assert 0.0 < t < 1.0, (e, d, observer_x, observer_y, t)

    incoming = unit(sub(reflection_point, target))
    outgoing = unit(sub(observer, reflection_point))
    predicted_outgoing = sub(incoming, mul(normal, 2.0 * dot(incoming, normal)))
    residual = max(abs(a - b) for a, b in zip(predicted_outgoing, outgoing))
    assert abs(reflection_point[0] - reflection_point[1] - c) < 1e-10
    return reflection_point, residual


def scalar_reading(e, d, observer_x, observer_y, c=5.0):
    q = observer_x - c
    return (observer_y * e + q * (d + c)) / (observer_y + d + e + c - q)


def analytic_bias(e, d, q, observer_y, c=5.0):
    return (q - e) * (d + e + c) / (observer_y + d + e + c - q)


def main():
    max_formula_error = 0.0
    max_reflection_error = 0.0
    max_matched_guide_error = 0.0
    max_nearest_tick_error = 0.0
    count = 0

    # Includes endpoints and half-millimetre true positions for nearest-tick tests.
    for step in range(61):
        e = step / 2.0
        for d in range(10, 41):
            for observer_y in range(150, 1001, 50):
                # Check a fixed 18-mm guide, an exactly matching guide, and a
                # nearest-integer guide. Nearest half-way cases round upward.
                nearest_q = math.floor(e + 0.5)
                for guide_name, q in (("fixed18", 18.0), ("exact", e), ("nearest", nearest_q)):
                    observer_x = q + 5.0
                    point, reflection_error = vector_ray_check(e, d, observer_x, observer_y)
                    p = point[1]
                    formula_p = scalar_reading(e, d, observer_x, observer_y)
                    formula_error = abs(p - formula_p)
                    assert formula_error < 1e-10
                    assert abs((p - e) - analytic_bias(e, d, q, observer_y)) < 1e-10
                    assert reflection_error < 1e-10
                    max_formula_error = max(max_formula_error, formula_error)
                    max_reflection_error = max(max_reflection_error, reflection_error)
                    if guide_name == "exact":
                        assert abs(p - e) < 1e-10
                        max_matched_guide_error = max(max_matched_guide_error, abs(p - e))
                    if guide_name == "nearest":
                        factor = (d + e + 5.0) / (observer_y + d + e + 5.0 - q)
                        bound = 0.5 * factor
                        assert abs(p - e) <= bound + 1e-10
                        max_nearest_tick_error = max(max_nearest_tick_error, abs(p - e))
                    count += 1

    sample_rows = []
    for e in (0, 10, 15, 18, 20, 25, 30):
        p = scalar_reading(e, 25, 23, 300)
        sample_rows.append({"true_e_mm": e, "apparent_p_mm": round(p, 6), "bias_mm": round(p-e, 6)})

    print(json.dumps({
        "status": "PASS: ideal mathematical consistency only",
        "configurations_checked": count,
        "ranges": {"e_mm": "0..30, step 0.5", "d_mm": "10..40, step 1", "Y_mm": "150..1000, step 50"},
        "max_scalar_vs_vector_error_mm": max_formula_error,
        "max_specular_direction_residual": max_reflection_error,
        "max_exact_matched_guide_error_mm": max_matched_guide_error,
        "max_nearest_1mm_guide_error_mm_in_this_grid": max_nearest_tick_error,
        "fixed18_example_d25_Y300": sample_rows,
        "limitations": [
            "Point target and perfectly flat first-surface mirror.",
            "No finite-aperture visibility, component tolerance, refraction, diffraction, anatomical contour, visual acuity or usability validation.",
            "An exactly matched guide assumes continuous positioning or a true value exactly on a guide tick.",
            "Not experimental or clinical validation."
        ]
    }, indent=2))


if __name__ == "__main__":
    main()
