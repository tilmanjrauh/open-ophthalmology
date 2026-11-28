# SPDX-FileCopyrightText: 2026 Tilman Julian Rauh
# SPDX-License-Identifier: CERN-OHL-S-2.0
# Source location: https://github.com/tilmanjrauh/open-ophthalmology
"""Generate an empty trial-frame carrier and its removable internal C-ring. Units: mm."""

import argparse
import json
import math
import struct
from collections import Counter
from pathlib import Path


BODY_RADIUS = 18.95
RIM_HEIGHT = 2.40
HANDLE_HALF_WIDTH = 4.50
HANDLE_TIP_CENTER = 26.45
BODY_SECTORS = 1440   # Same samples as pinhole-v0.1.0.
CLIP_FLOOR = 1.44
CLIP_THICKNESS = 0.64
GROOVE_ROOF = 2.16
AXIAL_CLEARANCE = 0.12
GAP_DEGREES = 52.0


def outside_radius(angle):
    """Polar envelope from the released pinhole design."""
    c, s = math.cos(angle), math.sin(angle)
    radius = BODY_RADIUS
    if c > 0:
        if abs(s) > 1e-12:
            t = HANDLE_HALF_WIDTH / abs(s)
            if 16 <= t*c <= HANDLE_TIP_CENTER:
                radius = max(radius, t)
        discriminant = HANDLE_HALF_WIDTH**2 - HANDLE_TIP_CENTER**2*s*s
        if discriminant >= 0:
            t = HANDLE_TIP_CENTER*c + math.sqrt(discriminant)
            if t*c >= HANDLE_TIP_CENTER:
                radius = max(radius, t)
    return radius


def ring_profile_mesh(angles, profiles, closed):
    """Sweep a closed (radius, height) profile around the optical axis."""
    vertices = []
    for angle, profile in zip(angles, profiles):
        for radius, height in profile:
            vertices.append((radius * math.cos(angle), radius * math.sin(angle), height))
    n = len(angles)
    k = len(profiles[0])
    faces = []
    for section in range(n if closed else n - 1):
        following = (section + 1) % n
        for i in range(k):
            after = (i + 1) % k
            a, b = section*k+i, following*k+i
            c, d = following*k+after, section*k+after
            faces.extend(((a,b,c), (a,c,d)))
    if not closed:
        # Retainer cross-section is convex. Seal its two exposed radial ends.
        for i in range(1, k - 1):
            faces.append((0, i, i+1))
            start = (n-1)*k
            faces.append((start, start+i+1, start+i))
    return vertices, faces


def create_pair(diameter, edge):
    r = diameter / 2
    aperture = r - 1.00
    pocket = r + 0.20
    mouth = r + 1.24
    groove = r + 1.84
    clip_outside = r + 1.67
    boss = groove + 0.96
    seat = CLIP_FLOOR - edge - AXIAL_CLEARANCE
    body_angles = [i*math.tau/BODY_SECTORS for i in range(BODY_SECTORS)]
    profiles = []
    for angle in body_angles:
        outer = outside_radius(angle)
        profiles.append([
            (outer-0.16, 0), (outer, 0.16), (outer, 2.24), (outer-0.16, RIM_HEIGHT),
            (16.95, RIM_HEIGHT), (16.75, 2.20), (16.75, 1.16), (16.55, 0.96),
            (boss+0.16, 0.96), (boss, 1.12), (boss, 2.24), (boss-0.16, RIM_HEIGHT),
            (mouth+0.08, RIM_HEIGHT), (mouth, 2.32), (mouth, GROOVE_ROOF),
            (groove, GROOVE_ROOF), (groove, CLIP_FLOOR), (pocket, CLIP_FLOOR),
            (pocket, seat), (aperture, seat), (aperture, 0.12), (aperture+0.12, 0)
        ])
    angles = [math.radians(GAP_DEGREES/2 + (360-GAP_DEGREES)*i/512) for i in range(513)]
    retainer_profile = [
        (clip_outside-0.08, 0), (clip_outside, 0.08), (clip_outside, CLIP_THICKNESS-0.08),
        (clip_outside-0.08, CLIP_THICKNESS), (aperture+0.08, CLIP_THICKNESS),
        (aperture, CLIP_THICKNESS-0.08), (aperture, 0.08), (aperture+0.08, 0)
    ]
    dimensions = dict(
        insert_diameter_mm=diameter, insert_edge_thickness_target_mm=edge,
        body_diameter_mm=2*BODY_RADIUS, body_rim_height_mm=RIM_HEIGHT,
        pocket_diameter_mm=round(2*pocket, 3), clear_opening_mm=round(2*aperture, 3),
        seat_height_mm=round(seat, 3), clip_bottom_installed_mm=CLIP_FLOOR,
        clearance_above_target_insert_mm=AXIAL_CLEARANCE,
        additional_axial_ring_play_mm=round(GROOVE_ROOF-CLIP_FLOOR-CLIP_THICKNESS, 3),
        groove_radius_mm=round(groove, 3), mouth_radius_mm=round(mouth, 3),
        clip_outer_radius_mm=round(clip_outside, 3),
        clip_thickness_mm=CLIP_THICKNESS, clip_gap_degrees=GAP_DEGREES,
        clip_nominal_radial_lip_engagement_mm=round(clip_outside-mouth, 3),
        clip_radial_clearance_in_groove_mm=round(groove-clip_outside, 3)
    )
    return (ring_profile_mesh(body_angles, profiles, True),
            ring_profile_mesh(angles, [retainer_profile]*len(angles), False), dimensions)


def cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def sub(a, b):
    return tuple(x-y for x, y in zip(a,b))


def write_checked_stl(path, mesh, expected_euler):
    vertices, faces = mesh
    # Audit the coordinates with the same float32 precision as the binary STL.
    vec = struct.Struct("<3f")
    vertices = [vec.unpack(vec.pack(*v)) for v in vertices]
    if len(set(vertices)) != len(vertices):
        raise ValueError("Coincident vertices in export")
    edges = Counter()
    parents = list(range(len(vertices)))

    def root(i):
        while parents[i] != i:
            parents[i] = parents[parents[i]]
            i = parents[i]
        return i

    volume = 0.0
    triangles = bytearray()
    for a, b, c in faces:
        av, bv, cv = vertices[a], vertices[b], vertices[c]
        normal = cross(sub(bv,av), sub(cv,av))
        length = math.sqrt(sum(n*n for n in normal))
        if length < 1e-10:
            raise ValueError("Degenerate triangle in export")
        volume += sum(v*n for v,n in zip(av,normal))/6.0
        for i, j in ((a,b),(b,c),(c,a)):
            edges[(i,j)] += 1
            parents[root(i)] = root(j)
        triangles.extend(struct.pack("<12fH", *(n/length for n in normal), *av,*bv,*cv,0))
    if any(count != 1 or edges[(j,i)] != 1 for (i,j),count in edges.items()):
        raise ValueError("Open or inconsistent surface")
    components = len({root(i) for i in range(len(vertices))})
    euler = len(vertices) - len(edges)//2 + len(faces)
    if volume <= 0 or components != 1 or euler != expected_euler:
        raise ValueError("Unexpected mesh topology or orientation")
    path.write_bytes(path.stem.encode("ascii").ljust(80,b" ") + struct.pack("<I",len(faces)) + triangles)
    return dict(file=path.name, facets=len(faces), components=components, euler=euler,
                watertight=True, consistently_oriented=True, nondegenerate=True,
                volume_mm3=round(volume,4),
                bounds_mm=[[round(min(axis),4), round(max(axis),4)] for axis in zip(*vertices)])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path("generated"))
    parser.add_argument("--diameter", type=float, action="append",
                        help="bare round insert diameter in mm (repeatable); defaults to 21, 22 and 25")
    parser.add_argument("--edge-thickness", type=float, default=1.0,
                        help="measured insert thickness over the 1 mm contact annulus, 0.48–1.08 mm")
    options = parser.parse_args()
    diameters = options.diameter or [21.0,22.0,25.0]
    if not 0.48 <= options.edge_thickness <= 1.08 or any(not 18 <= d <= 25.4 for d in diameters):
        parser.error("supported insert OD 18–25.4 mm and thickness 0.48–1.08 mm")
    options.output_dir.mkdir(exist_ok=True, parents=True)
    data = []
    for diameter in diameters:
        body, retainer, dimensions = create_pair(diameter, options.edge_thickness)
        prefix = f"carrier-{diameter:g}mm"
        if options.edge_thickness != 1:
            prefix += f"-edge{options.edge_thickness:g}mm"
        dimensions["body"] = write_checked_stl(options.output_dir / (prefix+"-body.stl"), body, 0)
        dimensions["retainer"] = write_checked_stl(options.output_dir / (prefix+"-retainer.stl"), retainer, 2)
        data.append(dimensions)
    report = dict(units="mm", physical_retention_verified=False, nominal_pair_checks=data)
    (options.output_dir / "carrier_geometry.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")


if __name__ == "__main__":
    main()
