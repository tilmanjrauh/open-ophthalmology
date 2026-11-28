# SPDX-FileCopyrightText: 2026 Tilman Julian Rauh
# SPDX-License-Identifier: CERN-OHL-S-2.0
"""Pack binary STL models in millimetres onto neutral 270 mm square 3MF plates.

Each carrier size occupies a separate row, with the body left of its retainer.
The accompanying manifest maps every model to its position as viewed from above
with the bed origin at the front left. Only translations are used.
"""
import argparse
import hashlib
import json
import math
import re
import struct
import tempfile
import zipfile
from dataclasses import dataclass
from pathlib import Path
from xml.etree import ElementTree as ET
from xml.sax.saxutils import quoteattr


BED = 270.0
MARGIN = 8.0
GAP = 4.0
EPS = 0.00001
CORE = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
RELS = "http://schemas.openxmlformats.org/package/2006/relationships"
TYPE_NS = "http://schemas.openxmlformats.org/package/2006/content-types"
MODEL_REL = "http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"
MODEL_TYPE = "application/vnd.ms-package.3dmanufacturing-3dmodel+xml"
MODEL_PART = "3D/3dmodel.model"
STL_RECORD = struct.Struct("<12fH")
IDENTITY = (1, 0, 0, 0, 1, 0, 0, 0, 1)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


@dataclass
class Mesh:
    path: Path
    stl_hash: str
    mesh_hash: str
    vertices: list
    triangles: list
    lower: tuple
    upper: tuple

    @property
    def size(self):
        return tuple(b-a for a, b in zip(self.lower, self.upper))


def read_mesh(path):
    raw = path.read_bytes()
    require(len(raw) >= 84, f"{path}: STL header missing")
    count, = struct.unpack_from("<I", raw, 80)
    require(count > 0 and len(raw) == 84 + 50 * count, f"{path}: expected binary STL")
    vertices, triangles, indices = [], [], {}
    mesh_digest = hashlib.sha256()
    area = memoryview(raw)
    for offset in range(84, len(raw), 50):
        record = STL_RECORD.unpack_from(area, offset)
        # Normals, header text and vendor attribute bytes do not change printed geometry.
        mesh_digest.update(area[offset+12:offset+48])
        face = []
        for start in (3, 6, 9):
            point = record[start:start+3]
            require(all(map(math.isfinite, point)), f"{path}: non-finite coordinate")
            if point not in indices:
                indices[point] = len(vertices)
                vertices.append(point)
            face.append(indices[point])
        require(len(set(face)) == 3, f"{path}: repeated vertex in facet")
        triangles.append(tuple(face))
    lower = tuple(map(min, zip(*vertices)))
    upper = tuple(map(max, zip(*vertices)))
    require(all(b > a for a, b in zip(lower, upper)), f"{path}: zero-size model")
    return Mesh(path, digest(raw), mesh_digest.hexdigest(), vertices, triangles, lower, upper)


def input_sets(family_dir, carrier_dir):
    families = sorted(family_dir.glob("*.stl"), key=lambda p: p.stem.casefold())
    require(families, f"No family models found in {family_dir}")
    carriers = {}
    for path in sorted(carrier_dir.glob("*.stl")):
        match = re.fullmatch(r"carrier-(\d+(?:[.p]\d+)?)mm-(body|retainer)", path.stem)
        require(match, f"Cannot identify carrier or size from {path.name}")
        diameter = float(match[1].replace("p", "."))
        parts = carriers.setdefault(diameter, {})
        require(match[2] not in parts, f"Duplicate {match[2]} for {diameter} mm")
        parts[match[2]] = read_mesh(path)
    require(carriers, f"No carrier models found in {carrier_dir}")
    for diameter, parts in carriers.items():
        require(set(parts) == {"body", "retainer"}, f"Incomplete carrier pair for {diameter} mm")
    return [read_mesh(p) for p in families], [[parts["body"], parts["retainer"]]
            for _, parts in sorted(carriers.items())]


def row_width(meshes):
    return sum(mesh.size[0] for mesh in meshes) + GAP * (len(meshes)-1)


def pack_plates(families, carrier_rows):
    limit = BED - 2 * MARGIN
    family_rows = []
    for mesh in families:
        if not family_rows or row_width(family_rows[-1] + [mesh]) > limit:
            family_rows.append([])
        family_rows[-1].append(mesh)
    for group, rows in (("occluders", family_rows), ("lens-carriers", carrier_rows)):
        sheets, height = [], 0
        for row in rows:
            h = max(m.size[1] for m in row)
            require(h <= limit and row_width(row) <= limit, f"{group}: row exceeds bed")
            if not sheets or height + GAP + h > limit:
                sheets.append([])
                height = 0
            if sheets[-1]:
                height += GAP
            sheets[-1].append(row)
            height += h
        for number, sheet in enumerate(sheets, 1):
            yield f"{group}-plate-{number:02d}.3mf", sheet


def place(rows):
    width = max(row_width(row) for row in rows)
    height = sum(max(m.size[1] for m in row) for row in rows) + GAP * (len(rows)-1)
    y = (BED-height)/2
    placements = []
    for row_no, row in enumerate(rows, 1):
        h = max(m.size[1] for m in row)
        x = (BED-width)/2
        for col_no, mesh in enumerate(row, 1):
            offsets = [x - mesh.lower[0], y + (h-mesh.size[1])/2 - mesh.lower[1], -mesh.lower[2]]
            placements.append((mesh, row_no, col_no, tuple(round(v, 6) for v in offsets)))
            x += mesh.size[0] + GAP
        y += h + GAP
    return placements


def deterministic_entry(archive, name, content):
    info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
    info.compress_type = zipfile.ZIP_DEFLATED
    info.create_system = 3
    info.external_attr = 0o100644 << 16
    archive.writestr(info, content)


def export_plate(path, placements):
    model = [f'<model xmlns="{CORE}" unit="millimeter" xml:lang="en-US">',
             '<metadata name="Title">Open Ophthalmology trial-frame accessory plate</metadata>',
             '<resources>']
    ids = {}
    for mesh, _, _, _ in placements:
        if mesh.mesh_hash in ids:
            continue
        obj_id = len(ids)+1
        ids[mesh.mesh_hash] = obj_id
        model.append(f'<object id="{obj_id}" type="model" name={quoteattr(mesh.path.stem)}>'
                     '<mesh><vertices>')
        # Nine significant digits round-trip each float32 source vertex.
        model.extend(f'<vertex x="{x:.9g}" y="{y:.9g}" z="{z:.9g}"/>'
                     for x, y, z in mesh.vertices)
        model.append('</vertices><triangles>')
        model.extend(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in mesh.triangles)
        model.append('</triangles></mesh></object>')
    model.append('</resources><build>')
    for mesh, _, _, offset in placements:
        transform = " ".join(map(str, IDENTITY + offset))
        model.append(f'<item objectid="{ids[mesh.mesh_hash]}" transform="{transform}"/>')
    model.append('</build></model>')
    with zipfile.ZipFile(path, "w") as archive:
        deterministic_entry(archive, "[Content_Types].xml", f'<Types xmlns="{TYPE_NS}">'
                            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                            f'<Default Extension="model" ContentType="{MODEL_TYPE}"/></Types>')
        deterministic_entry(archive, "_rels/.rels", f'<Relationships xmlns="{RELS}">'
                            f'<Relationship Id="rel0" Type="{MODEL_REL}" Target="/{MODEL_PART}"/></Relationships>')
        deterministic_entry(archive, MODEL_PART, "\n".join(model).encode("utf-8"))


def check_and_describe(path, placements):
    # Reconstruct each exported mesh, apply the saved transform and test each placed footprint.
    with zipfile.ZipFile(path) as archive:
        require(archive.testzip() is None, f"{path}: invalid ZIP member")
        types = ET.fromstring(archive.read("[Content_Types].xml"))
        rel = ET.fromstring(archive.read("_rels/.rels")).find(f"{{{RELS}}}Relationship")
        require(rel is not None and rel.get("Type") == MODEL_REL, f"{path}: invalid model relationship")
        part = rel.attrib["Target"].lstrip("/")
        require(any(t.get("Extension") == "model" and t.get("ContentType") == MODEL_TYPE for t in types),
                f"{path}: no 3MF model content type")
        root = ET.fromstring(archive.read(part))
    ns = {"m": CORE}
    require(root.tag == f"{{{CORE}}}model" and root.get("unit") == "millimeter", f"{path}: wrong scale")
    items = root.findall("m:build/m:item", ns)
    require(len(items) == len(placements), f"{path}: wrong instance count")
    ids = {o.get("id"): o for o in root.findall("m:resources/m:object", ns)}
    checked = {}
    records = []
    for (mesh, row, column, offset), item in zip(placements, items):
        obj_id = item.attrib["objectid"]
        if obj_id not in checked:
            obj = ids[obj_id]
            points = [tuple(float(v.attrib[k]) for k in "xyz") for v in obj.findall("m:mesh/m:vertices/m:vertex", ns)]
            triangles = [tuple(int(t.attrib[k]) for k in ("v1", "v2", "v3")) for t in obj.findall("m:mesh/m:triangles/m:triangle", ns)]
            require(len(points) == len(mesh.vertices) and triangles == mesh.triangles, f"{path}: altered triangles")
            require(all(struct.pack("<3f", *v) == struct.pack("<3f", *w) for v, w in zip(points, mesh.vertices)),
                    f"{path}: altered vertices")
            checked[obj_id] = mesh.mesh_hash, tuple(map(min, zip(*points))), tuple(map(max, zip(*points)))
        original_hash, lo, hi = checked[obj_id]
        require(original_hash == mesh.mesh_hash, f"{path}: object references wrong geometry")
        transform = tuple(map(float, item.attrib["transform"].split()))
        require(transform == IDENTITY + offset, f"{path}: scaled, rotated or misplaced item")
        lo = tuple(a+b for a, b in zip(lo, transform[9:]))
        hi = tuple(a+b for a, b in zip(hi, transform[9:]))
        require(min(lo[:2]) >= MARGIN-EPS and max(hi[:2]) <= BED-MARGIN+EPS
                and abs(lo[2]) < EPS, f"{path}: {mesh.path.name} outside print area")
        for previous in records:
            p, q = previous["bounds_mm"]
            sep = max(lo[0]-q[0], p[0]-hi[0], lo[1]-q[1], p[1]-hi[1])
            require(sep >= GAP-EPS, f"{path}: {mesh.path.name} violates spacing")
        records.append({"row_from_front": row, "column_from_left": column, "stl": mesh.path.name,
                        "stl_sha256": mesh.stl_hash, "object_id": int(obj_id),
                        "triangles": len(mesh.triangles), "translation_mm": list(offset),
                        "dimensions_mm": [round(b-a, 6) for a, b in zip(lo, hi)],
                        "bounds_mm": [[round(v, 6) for v in b] for b in (lo, hi)]})
    require(set(checked) == set(ids), f"{path}: unused resource")
    return {"file": path.name, "sha256": digest(path.read_bytes()), "items": records}


def save_plate_guide(stage, plates):
    lines = ["# Trial-frame accessory plate map", "",
             "Each 3MF contains one of each part listed for that plate. Read the map from "
             "above with the bed origin at the front left. Place printed parts in labelled "
             "containers before removing the next row. Rearranging the plate changes this map.", ""]
    for plate in plates:
        items = plate["items"]
        columns = max(item["column_from_left"] for item in items)
        lines += [f"## {plate['file']}", "",
                  "| Row from front | " + " | ".join(f"Column {c+1}" for c in range(columns)) + " |",
                  "| " + " | ".join(["---"]*(columns+1)) + " |"]
        for row in range(1, max(item["row_from_front"] for item in items)+1):
            names = {i["column_from_left"]: Path(i["stl"]).stem for i in items if i["row_from_front"] == row}
            cells = [f"`{names[c]}`" if c in names else "" for c in range(1, columns+1)]
            lines.append(f"| {row} | " + " | ".join(cells) + " |")
        lines.append("")
    (stage/"plate-map.md").write_bytes(("\n".join(lines)+"\n").encode("utf-8"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--family-models", required=True, type=Path, help="directory of individual occluder binary STLs")
    parser.add_argument("--carrier-models", required=True, type=Path, help="directory of carrier body and retainer binary STLs")
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args()
    families, carrier_rows = input_sets(args.family_models, args.carrier_models)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    manifest = {"format": "3MF Core", "unit": "millimeter", "build_plate_mm": [BED, BED],
                "minimum_bed_edge_margin_mm": MARGIN, "minimum_between_part_bounding_boxes_mm": GAP,
                "position_key": "Top view. Row 1 is at lower Y (front). Column 1 is at lower X (left).",
                "verification": "Reopened each 3MF. Checked all source float32 vertices and indexed triangles, all translation-only placements, Z=0, bed margins and separation of bounding boxes.",
                "plates": []}
    with tempfile.TemporaryDirectory(dir=args.output_dir) as temp_dir:
        stage = Path(temp_dir)
        for name, rows in pack_plates(families, carrier_rows):
            placements = place(rows)
            path = stage / name
            export_plate(path, placements)
            manifest["plates"].append(check_and_describe(path, placements))
            print(f"{name}: {len(placements)} models, verified", flush=True)
        (stage/"plate-map.json").write_bytes((json.dumps(manifest, indent=2)+"\n").encode("utf-8"))
        save_plate_guide(stage, manifest["plates"])
        for path in sorted(stage.iterdir(), key=lambda p: (p.name == "plate-map.json", p.name)):
            path.replace(args.output_dir / path.name)


if __name__ == "__main__":
    main()
