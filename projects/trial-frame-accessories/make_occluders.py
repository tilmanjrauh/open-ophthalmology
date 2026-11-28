# SPDX-FileCopyrightText: 2026 Tilman Julian Rauh
# SPDX-License-Identifier: CERN-OHL-S-2.0
# Source location: https://github.com/tilmanjrauh/open-ophthalmology
"""Generate the trial-frame aperture family. Python 3 + NumPy; all dimensions in mm."""
import argparse
from collections import Counter, defaultdict
import json
import math
from pathlib import Path
import struct

import numpy as np
from designs import circle, make_catalogue


# These dimensions and the sampled outer profile are taken from pinhole-v0.1.0.
N = 1440
R = 18.95
HEIGHT = 2.40
MEMBRANE = 0.96
CHAMFER = 0.16
HANDLE_END_CENTER = 26.45
HANDLE_HALF_WIDTH = 4.5
ANGLES = np.arange(N) * 2 * math.pi / N
STL_RECORD = np.dtype([("normal", "<f4", (3,)), ("points", "<f4", (3, 3)), ("attribute", "<u2")])


def outer_radius(angle):
    c, s = math.cos(angle), math.sin(angle)
    radius = R
    if c > 0:
        if abs(s) > 1e-12:
            t = HANDLE_HALF_WIDTH / abs(s)
            if 16 <= t * c <= HANDLE_END_CENTER:
                radius = max(radius, t)
        discriminant = HANDLE_HALF_WIDTH**2 - HANDLE_END_CENTER**2 * s * s
        if discriminant >= 0:
            t = HANDLE_END_CENTER * c + math.sqrt(discriminant)
            if t * c >= HANDLE_END_CENTER:
                radius = max(radius, t)
    return radius


def ring(radius, z):
    return np.column_stack((radius * np.cos(ANGLES), radius * np.sin(ANGLES), np.full(N, z)))


def profile_rings():
    outside = np.array([outer_radius(angle) for angle in ANGLES])
    # Order runs up the outside and then down to the recessed field.
    profiles = [(outside - CHAMFER, 0), (outside, CHAMFER),
                (outside, HEIGHT - CHAMFER), (outside - CHAMFER, HEIGHT),
                (16.95, HEIGHT), (16.75, HEIGHT - 0.2),
                (16.75, MEMBRANE + 0.2), (16.55, MEMBRANE)]
    return [ring(r, z) for r, z in profiles]


def same_count_band(first, second):
    next_first = np.roll(first, -1, axis=0)
    next_second = np.roll(second, -1, axis=0)
    return np.concatenate((np.stack((first, next_first, next_second), axis=1),
                           np.stack((first, next_second, second), axis=1)))


def angle_band(first, second):
    """Stitch two nested star-shaped loops with differing vertex counts."""
    def ordered(points):
        angles = np.mod(np.arctan2(points[:, 1], points[:, 0]), 2 * np.pi)
        order = np.argsort(angles)
        return points[order], np.append(angles[order], 2 * np.pi)

    outer, oa = ordered(first)
    inner, ia = ordered(second)
    i = j = 0
    triangles = []
    while i < len(outer) or j < len(inner):
        a = outer[i % len(outer)]
        b = inner[j % len(inner)]
        if i < len(outer) and (j == len(inner) or oa[i + 1] <= ia[j + 1]):
            triangles.append((a, outer[(i + 1) % len(outer)], b))
            i += 1
        else:
            triangles.append((a, inner[(j + 1) % len(inner)], b))
            j += 1
    return np.array(triangles)


def planar_field(windows):
    """Triangulate an octagonal patch with polygon windows by vertical slabs.

    Splitting the shared vertical boundaries at every incident vertex avoids
    T-junctions at vertical window edges and tangencies. The octagon lies
    entirely within the planar recess. The original rim is sewn on separately.
    """
    def snap(point):
        return tuple(round(value, 6) for value in point)

    border = [snap(point) for point in circle(16.25, samples=8)]
    outlines = [border] + [[snap(point) for point in loop] for loop in windows]
    edges = [(p, q) for loop in outlines for p, q in zip(loop, loop[1:] + loop[:1])]
    cuts = sorted({p[0] for p, _ in edges})
    nonvertical = [(min(p, q), max(p, q)) for p, q in edges if p[0] != q[0]]

    def y_at(edge, x):
        (x0, y0), (x1, y1) = edge
        return round(y0 + (y1 - y0) * (x - x0) / (x1 - x0), 6)

    levels = defaultdict(set)
    for p, _ in edges:
        levels[p[0]].add(p[1])
    for x in cuts:
        levels[x].update(y_at(edge, x) for edge in nonvertical if edge[0][0] <= x <= edge[1][0])

    points, point_ids, triangles = [], {}, []

    def index(point):
        if point not in point_ids:
            point_ids[point] = len(points)
            points.append(point)
        return point_ids[point]

    for left, right in zip(cuts, cuts[1:]):
        mid = (left + right) / 2
        crossings = sorted((y_at(edge, mid), edge) for edge in nonvertical if edge[0][0] < mid < edge[1][0])
        if len(crossings) % 2:
            raise ValueError("Open or self-intersecting outline in slab")
        for (_, lo), (_, hi) in zip(crossings[::2], crossings[1::2]):
            left_side = sorted(y for y in levels[left] if y_at(lo, left) <= y <= y_at(hi, left))
            right_side = sorted(y for y in levels[right] if y_at(lo, right) <= y <= y_at(hi, right))
            outline = [(right, y) for y in right_side] + [(left, y) for y in reversed(left_side)]
            centre = (mid, (y_at(lo, mid) + y_at(hi, mid)) / 2)
            c = index(centre)
            ids = [index(p) for p in outline]
            triangles.extend((c, u, v) for u, v in zip(ids, ids[1:] + ids[:1]))
    return np.array(points), np.array(triangles, dtype=int)


def field_with_windows(windows, rings):
    xy, indices = planar_field(windows)
    bottom = np.column_stack((xy, np.zeros(len(xy))))
    top = bottom.copy()
    top[:, 2] = MEMBRANE
    directed_edges = [(int(a), int(b)) for tri in indices for a, b in zip(tri, np.roll(tri, -1))]
    counts = Counter((min(a, b), max(a, b)) for a, b in directed_edges)
    borders = [(a, b) for a, b in directed_edges if counts[min(a, b), max(a, b)] == 1]
    # The octagonal patch has inradius 15.013 mm. All catalogue windows fit
    # within radius 14 mm. Reject out-of-range edits before classifying loops.
    if any(math.hypot(x, y) >= 14.95 for loop in windows for x, y in loop):
        raise ValueError("Aperture extends past the supported field envelope")
    outer_ids, window_sides = set(), []
    for a, b in borders:
        if np.linalg.norm(xy[a]) > 15 and np.linalg.norm(xy[b]) > 15:
            outer_ids.update((a, b))
        else:
            window_sides.extend(((bottom[a], bottom[b], top[b]), (bottom[a], top[b], top[a])))
    outer = sorted(outer_ids)
    # Equal-angle spokes at the handle junction keep the concave part of the
    # outer outline from folding back over a sparsely sampled interior loop.
    bottom_ring = ring(16.55, 0)
    pieces = [top[indices], bottom[indices[:, ::-1]], angle_band(rings[-1], top[outer]),
              angle_band(bottom[outer], bottom_ring), same_count_band(bottom_ring, rings[0])]
    if window_sides:
        pieces.append(np.array(window_sides))
    return pieces


def build_model(model, rings):
    pieces = [same_count_band(a, b) for a, b in zip(rings, rings[1:])]
    if model["type"] == "pinhole":
        r = model["parameters_mm"]["diameter"] / 2
        bore = [rings[-1], ring(r, MEMBRANE), ring(r, CHAMFER), ring(r + CHAMFER, 0), rings[0]]
        pieces.extend(same_count_band(a, b) for a, b in zip(bore, bore[1:]))
    else:
        pieces.extend(field_with_windows(model["windows"], rings))
    return np.concatenate(pieces)


def write_stl(path, triangles):
    # Audit normals at the actual float32 STL precision.
    triangles = np.asarray(triangles, dtype='<f4')
    xyz = triangles.astype(float)
    normals = np.cross(xyz[:, 1] - xyz[:, 0], xyz[:, 2] - xyz[:, 0])
    lengths = np.linalg.norm(normals, axis=1)
    if np.any(lengths == 0):
        raise ValueError(f"{path.name}: collapsed triangle at STL precision")
    data = np.zeros(len(triangles), dtype=STL_RECORD)
    data["normal"] = normals / lengths[:, None]
    data["points"] = triangles
    header = f"Open Ophthalmology | {path.stem} | mm".encode("ascii").ljust(80, b" ")
    path.write_bytes(header + struct.pack("<I", len(triangles)) + data.tobytes())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    output = args.output_dir
    (output / "models").mkdir(parents=True, exist_ok=True)
    models = make_catalogue()
    records = [{k: v for k, v in m.items() if k != "windows"} for m in models]
    manifest = dict(units="mm", basis="pinhole-v0.1.0",
                    template_mm=dict(disc_diameter=37.9, rim_thickness=HEIGHT, membrane=MEMBRANE,
                                     grip_width=9.0, overall_length=49.9, outer_chamfer=CHAMFER),
                    models=records)
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
                                          encoding="utf-8")
    rings = profile_rings()
    for model in models:
        path = output / model["path"]
        write_stl(path, build_model(model, rings))
        print(path.name, flush=True)


if __name__ == "__main__":
    main()
