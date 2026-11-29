#!/usr/bin/env python3
"""Build geometry-only core 3MF/SVG arrangements using standard-library Python.

Only translations are applied. No printer settings, supports, brim geometry,
tool mappings or G-code are generated. lib3mf is optional and used solely for
independent readback QA when installed. No network or printer actions occur.
"""

import argparse
from collections import Counter, defaultdict
from datetime import date
import hashlib
import html
import json
import math
from pathlib import Path
import re
import struct
import sys
import xml.etree.ElementTree as ET
import zipfile

sys.dont_write_bytecode = True

CORE = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
RELS = "http://schemas.openxmlformats.org/package/2006/relationships"
TYPES = "http://schemas.openxmlformats.org/package/2006/content-types"
MODEL_REL = "http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"
MODEL_TYPE = "application/vnd.ms-package.3dmanufacturing-3dmodel+xml"
REL_TYPE = "application/vnd.openxmlformats-package.relationships+xml"
XML_LANG = "{http://www.w3.org/XML/1998/namespace}lang"
MODEL_PATH = "3D/3dmodel.model"
PAYLOAD_NAMES = {"[Content_Types].xml", "_rels/.rels", MODEL_PATH}
DESCRIPTION = (
    "GEOMETRY ONLY. Hertel optical bench development geometry, not clinically validated. "
    "Translations only; millimetres. No printer profile, process settings, tool "
    "mapping, support/brim geometry, slicing or G-code. Verify local slicer and U1 setup."
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def safe_path(root, relative):
    relative = Path(relative)
    require(not relative.is_absolute() and ".." not in relative.parts,
            "Unsafe relative path: %s" % relative)
    candidate = root / relative
    require(not candidate.is_symlink(), "Symlink not accepted: %s" % relative)
    require(candidate.resolve().is_relative_to(root.resolve()),
            "Path escapes package: %s" % relative)
    return candidate


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_stl(path):
    """Read binary STL (including 'solid' headers) or ordinary ASCII STL.

    Exact equal vertex coordinates are deduplicated; no tolerance-based repair
    or welding is performed. Source normals and binary colour attributes are
    not used to modify geometry.
    """
    data = path.read_bytes()
    raw_faces = []
    binary_count = struct.unpack_from("<I", data, 80)[0] if len(data) >= 84 else -1
    if binary_count >= 0 and len(data) == 84 + 50 * binary_count:
        for index in range(binary_count):
            record = struct.unpack_from("<12fH", data, 84 + 50 * index)
            raw_faces.append(tuple(tuple(record[3 + 3 * k:6 + 3 * k]) for k in range(3)))
        encoding = "binary"
    else:
        text = data.decode("ascii")
        points = []
        facet_count = 0
        for line in text.splitlines():
            fields = line.strip().split()
            if fields and fields[0].lower() == "facet":
                facet_count += 1
            if fields and fields[0].lower() == "vertex":
                require(len(fields) == 4, "Malformed STL vertex: %s" % path.name)
                points.append(tuple(float(value) for value in fields[1:]))
        require(len(points) % 3 == 0 and len(points) == 3 * facet_count,
                "ASCII STL facet/vertex count mismatch: %s" % path.name)
        raw_faces = [tuple(points[i:i + 3]) for i in range(0, len(points), 3)]
        encoding = "ascii"
    require(raw_faces, "Empty STL: %s" % path.name)
    vertices, triangles, lookup = [], [], {}
    for face in raw_faces:
        indices = []
        for point in face:
            require(all(math.isfinite(value) for value in point), "Non-finite STL coordinate")
            if point not in lookup:
                lookup[point] = len(vertices)
                vertices.append(point)
            indices.append(lookup[point])
        triangles.append(tuple(indices))
    return {"vertices": vertices, "triangles": triangles, "source_encoding": encoding}


def bounds(vertices):
    lo = [min(vertex[axis] for vertex in vertices) for axis in range(3)]
    hi = [max(vertex[axis] for vertex in vertices) for axis in range(3)]
    return lo, hi


def mesh_stats(mesh):
    vertices, triangles = mesh["vertices"], mesh["triangles"]
    require(vertices and triangles, "Empty mesh")
    lo, hi = bounds(vertices)
    edges = defaultdict(list)
    degenerate = 0
    duplicate = 0
    seen = set()
    ref = tuple(sum(point[axis] for point in vertices) / len(vertices) for axis in range(3))
    volume_terms = []
    for face_index, face in enumerate(triangles):
        require(len(face) == 3 and all(0 <= i < len(vertices) for i in face), "Invalid triangle index")
        face_key = tuple(sorted(face))
        duplicate += face_key in seen
        seen.add(face_key)
        a, b, c = (vertices[i] for i in face)
        ab = tuple(b[k] - a[k] for k in range(3))
        ac = tuple(c[k] - a[k] for k in range(3))
        cross = (ab[1] * ac[2] - ab[2] * ac[1],
                 ab[2] * ac[0] - ab[0] * ac[2],
                 ab[0] * ac[1] - ab[1] * ac[0])
        degenerate += len(set(face)) < 3 or sum(v * v for v in cross) <= 1e-20
        ar, br, cr = (tuple(point[k] - ref[k] for k in range(3)) for point in (a, b, c))
        volume_terms.append((ar[0] * (br[1] * cr[2] - br[2] * cr[1])
                             - ar[1] * (br[0] * cr[2] - br[2] * cr[0])
                             + ar[2] * (br[0] * cr[1] - br[1] * cr[0])) / 6.0)
        for i, j in ((face[0], face[1]), (face[1], face[2]), (face[2], face[0])):
            edges[tuple(sorted((i, j)))].append((face_index, 1 if i < j else -1))
    adjacency = [[] for _ in triangles]
    bad_edge_count = 0
    bad_orientation_count = 0
    for uses in edges.values():
        bad_edge_count += len(uses) != 2
        bad_orientation_count += len(uses) == 2 and uses[0][1] == uses[1][1]
        for first, _ in uses:
            adjacency[first].extend(second for second, _ in uses if second != first)
    remaining = set(range(len(triangles)))
    components = 0
    while remaining:
        components += 1
        stack = [remaining.pop()]
        while stack:
            for neighbour in adjacency[stack.pop()]:
                if neighbour in remaining:
                    remaining.remove(neighbour)
                    stack.append(neighbour)
    volume = math.fsum(volume_terms)
    return {
        "vertices": len(vertices), "triangles": len(triangles),
        "min_xyz_mm": lo, "max_xyz_mm": hi,
        "size_mm": [hi[i] - lo[i] for i in range(3)],
        "signed_volume_mm3": volume,
        "boundary_or_nonmanifold_edges": bad_edge_count,
        "inconsistent_oriented_edges": bad_orientation_count,
        "connected_shells": components, "degenerate_faces": degenerate,
        "duplicate_faces": duplicate,
        "topology_pass": (bad_edge_count == 0 and bad_orientation_count == 0
                          and components == 1 and degenerate == 0 and duplicate == 0 and volume > 0),
    }


def load_inventory(root, plan_path=None):
    """Read inventory before plate placements exist, or a completed print plan."""
    path = Path(plan_path) if plan_path is not None else root / "plans/print_plan.json"
    if not path.is_absolute():
        path = root / path
    plan = json.loads(path.read_text(encoding="utf-8"))
    require(plan["units"] == "millimeter", "Plan must use millimeters")
    bed = plan["nominal_build_volume_mm"]
    require(len(bed) == 3 and all(math.isfinite(v) and v > 0 for v in bed), "Invalid nominal build volume")
    require(math.isfinite(plan["layout_margin_reservation_mm"]) and plan["layout_margin_reservation_mm"] >= 0,
            "Invalid layout margin")
    require(isinstance(plan["design_version"], str) and plan["design_version"], "Missing design version")
    safe_path(root, plan["source_cad"])
    safe_path(root, plan["source_mesh_qa"])
    parts = {part["id"]: part for part in plan["parts"]}
    require(parts and len(parts) == len(plan["parts"]), "Empty inventory or duplicate part IDs")
    paths = set()
    for part_id, part in parts.items():
        require(re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", part_id), "Invalid part ID")
        require(re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", part["cad_selector"]), "Invalid CAD selector")
        require(part["cad_selector"] not in {"assembly", "exploded"}, "Assembly previews are not print parts")
        path = safe_path(root, part["stl"])
        require(path.suffix.lower() == ".stl" and part["stl"] not in paths, "Invalid/duplicate STL path")
        paths.add(part["stl"])
        quantity = part["quantity_total"]
        # Zero keeps optional or already-owned source geometry in the checked
        # inventory without adding it to this replacement-parts print job.
        require(isinstance(quantity, int) and not isinstance(quantity, bool) and quantity >= 0, "Invalid part quantity")
        require(isinstance(part["assembly_part"], bool), "assembly_part must be true or false")
    return plan, parts


def source_snapshot(root, plan):
    paths = [plan["source_cad"]] + list(plan.get("source_dependencies", []))
    require(len(paths) == len(set(paths)), "Duplicate CAD source dependency")
    return [{"path": path, "sha256": sha256(safe_path(root, path))} for path in paths]


def check_source_mesh(mesh, part, bed):
    """No mesh repair, scaling, reflection, reorientation, or tolerance welding."""
    stats = mesh_stats(mesh)
    require(stats["topology_pass"], "Source topology failed for %s: %s" % (part["id"], stats))
    require(all(stats["size_mm"][axis] <= bed[axis] + 1e-5 for axis in range(3)),
            "Print-oriented source exceeds nominal build volume: %s" % part["id"])
    if "expected_size_mm" in part:
        tolerance = part.get("dimension_tolerance_mm", 0.02)
        require(tolerance >= 0 and math.isfinite(tolerance), "Invalid dimension tolerance")
        require(len(part["expected_size_mm"]) == 3 and
                all(abs(a-b) <= tolerance for a, b in zip(stats["size_mm"], part["expected_size_mm"])),
                "Source dimensions differ from explicit inventory expectations: %s" % part["id"])
    return stats


def independent_mesh_check(mesh):
    """Optional independent manifold check on untouched mesh topology."""
    try:
        import lib3mf
    except ImportError:
        return {"status": "NOT_RUN", "reason": "Optional lib3mf module is not installed."}
    wrapper = lib3mf.get_wrapper()
    model = wrapper.CreateModel()
    obj = model.AddMeshObject()
    vertices = []
    for values in mesh["vertices"]:
        vertex = lib3mf.Position()
        for index, value in enumerate(values):
            vertex.Coordinates[index] = value
        vertices.append(vertex)
    triangles = []
    for values in mesh["triangles"]:
        triangle = lib3mf.Triangle()
        for index, value in enumerate(values):
            triangle.Indices[index] = value
        triangles.append(triangle)
    obj.SetGeometry(vertices, triangles)
    require(obj.IsValid(), "Independent lib3mf mesh validity failed")
    require(obj.IsManifoldAndOriented(), "Independent lib3mf manifold/orientation check failed")
    return {"status": "PASS", "library_version": list(wrapper.GetLibraryVersion()),
            "is_valid": True, "is_manifold_and_oriented": True,
            "vertex_count": obj.GetVertexCount(), "triangle_count": obj.GetTriangleCount()}


def load_plan_and_sources(root, plan_path=None):
    plan, parts = load_inventory(root, plan_path)
    frozen_path = safe_path(root, plan["source_mesh_qa"])
    frozen = json.loads(frozen_path.read_text(encoding="utf-8"))
    require(frozen["design_version"] == plan["design_version"], "Mesh reference design version differs from plan")
    frozen_sources = [frozen["source_cad"]] + frozen.get("source_dependencies", [])
    frozen_hashes = [{"path": item["path"], "sha256": item["sha256"]} for item in frozen_sources]
    require(source_snapshot(root, plan) == frozen_hashes,
            "CAD source/dependency changed after mesh reference was frozen")
    frozen = {row.get("path", row["file"]): row for row in frozen["results"]}
    source_meshes, source_stats = {}, {}
    for part_id, part in parts.items():
        path = safe_path(root, part["stl"])
        mesh = read_stl(path)
        stats = check_source_mesh(mesh, part, plan["nominal_build_volume_mm"])
        reference = frozen[part["stl"]] if part["stl"] in frozen else frozen[path.name]
        require(sha256(path) == reference["sha256"], "Source STL changed after mesh reference was frozen: %s" % part_id)
        require(stats["triangles"] == reference["triangles"], "Source triangle count changed: %s" % part_id)
        require(all(abs(a-b) < 1e-5 for a, b in zip(stats["size_mm"], reference["size_mm"])),
                "Source dimensions changed: %s" % part_id)
        require(abs(stats["signed_volume_mm3"] - reference["volume_mm3"]) < 0.01,
                "Source solid volume changed: %s" % part_id)
        source_meshes[part_id] = mesh
        source_stats[part_id] = dict(stats, source_path=part["stl"], sha256=sha256(path))
    counts = Counter()
    names = set()
    plate_names = set()
    for plate in plan["plates"]:
        require(re.fullmatch(r"[A-Za-z0-9_-]+", plate["id"]), "Unsafe plate ID")
        require(plate["id"] not in plate_names, "Duplicate plate ID")
        plate_names.add(plate["id"])
        require(plate["sequence_mode"] == "by_layer", "Plan must not imply sequential clearance checked")
        for item in plate["items"]:
            require(item["part"] in parts, "Unknown planned part")
            require(item["instance_id"] not in names, "Duplicate instance ID")
            names.add(item["instance_id"])
            require(item.get("rotation_deg_z", 0) == 0, "Only translations supported")
            require(item["z_min_mm"] == 0, "Every object must start at z=0")
            require(len(item["min_xy_mm"]) == 2 and all(math.isfinite(v) for v in item["min_xy_mm"]),
                    "Invalid planned XY placement")
            counts[item["part"]] += 1
    require(dict(counts) == plan["expected_instances"], "Instance totals disagree with plan")
    require(all(isinstance(value, int) and not isinstance(value, bool) and value > 0
                for value in plan["expected_instances"].values()),
            "Expected instances must include only positive plate quantities")
    require(all(counts[key] == part["quantity_total"] for key, part in parts.items()), "Part quantities mismatch")
    assembly_count = sum(counts[key] for key, part in parts.items() if part["assembly_part"])
    require(assembly_count == plan["assembly_instances"], "Assembly instance total disagrees with plan")
    require(sum(counts.values()) - assembly_count == plan["test_instances"], "Test instance total disagrees with plan")
    return plan, parts, source_meshes, source_stats


def translated_items(plate, sources):
    results = []
    for item in plate["items"]:
        source = sources[item["part"]]
        lo, _ = bounds(source["vertices"])
        translation = (item["min_xy_mm"][0] - lo[0], item["min_xy_mm"][1] - lo[1], -lo[2])
        mesh = {"vertices": [tuple(p[k] + translation[k] for k in range(3)) for p in source["vertices"]],
                "triangles": source["triangles"]}
        # Keep local source coordinates for the 3MF mesh. Baking large bed
        # offsets into float32 vertices can collapse tiny thread-root faces.
        # The translated copy is used only for double-precision placement QA.
        results.append(dict(item, source_mesh=source, mesh=mesh, translation_mm=list(translation)))
    return results


def placement_qa(items, bed=(270, 270, 270), margin=5):
    objects = []
    for item in items:
        lo, hi = bounds(item["mesh"]["vertices"])
        envelope = [lo[0]-margin, lo[1]-margin, hi[0]+margin, hi[1]+margin]
        require(abs(lo[2]) < 1e-7, "Object not on z=0: %s" % item["instance_id"])
        require(lo[2] >= -1e-7 and hi[2] <= bed[2], "Object exceeds nominal height")
        require(envelope[0] >= 0 and envelope[1] >= 0 and envelope[2] <= bed[0] and envelope[3] <= bed[1],
                "%g-mm reserved envelope exceeds nominal bed: %s" % (margin, item["instance_id"]))
        objects.append({"instance_id": item["instance_id"], "part": item["part"],
                        "min_xyz_mm": lo, "max_xyz_mm": hi,
                        "size_mm": [hi[k]-lo[k] for k in range(3)],
                        "translation_mm": item.get("translation_mm"),
                        "reserved_xy_envelope_mm": envelope})
    pair_checks = 0
    for i, first in enumerate(objects):
        a = first["reserved_xy_envelope_mm"]
        for second in objects[i+1:]:
            b = second["reserved_xy_envelope_mm"]
            overlap = min(a[2], b[2]) > max(a[0], b[0]) and min(a[3], b[3]) > max(a[1], b[1])
            require(not overlap, "Reserved XY envelopes overlap: %s / %s" % (first["instance_id"], second["instance_id"]))
            pair_checks += 1
    return {"pass": True, "objects": objects, "pairwise_reserved_envelope_checks": pair_checks,
            "method": "Conservative XY bounding boxes expanded by %g mm on each side; no overlaps." % margin,
            "nominal_build_volume_mm": list(bed),
            "scope": "Nominal build volume only; actual keep-outs, toolhead clearance, generated supports/brims and profile remain unverified."}


def xml_bytes(element):
    ET.indent(element, space="  ")
    return ET.tostring(element, encoding="utf-8", xml_declaration=True)


def write_3mf(path, plate, items, plan=None):
    ET.register_namespace("", CORE)
    model = ET.Element("{%s}model" % CORE, {"unit": "millimeter", XML_LANG: "en-US"})
    version = (plan or {}).get("design_version", "Hertel bench geometry")
    for name, value in (("Title", version + ": " + plate["title"] + " - GEOMETRY ONLY"),
                        ("Application", "Hertel portable geometry layout helper"),
                        ("Description", DESCRIPTION)):
        ET.SubElement(model, "{%s}metadata" % CORE, {"name": name}).text = value
    resources = ET.SubElement(model, "{%s}resources" % CORE)
    build = ET.SubElement(model, "{%s}build" % CORE)
    for object_id, item in enumerate(items, 1):
        obj = ET.SubElement(resources, "{%s}object" % CORE,
                            {"id": str(object_id), "type": "model", "name": item["instance_id"]})
        mesh = ET.SubElement(obj, "{%s}mesh" % CORE)
        vertices = ET.SubElement(mesh, "{%s}vertices" % CORE)
        for point in item["source_mesh"]["vertices"]:
            ET.SubElement(vertices, "{%s}vertex" % CORE,
                          {axis: format(value, ".15g") for axis, value in zip("xyz", point)})
        triangles = ET.SubElement(mesh, "{%s}triangles" % CORE)
        for face in item["source_mesh"]["triangles"]:
            ET.SubElement(triangles, "{%s}triangle" % CORE,
                          {"v%d" % (index+1): str(value) for index, value in enumerate(face)})
        transform = [1, 0, 0, 0, 1, 0, 0, 0, 1] + item["translation_mm"]
        ET.SubElement(build, "{%s}item" % CORE,
                      {"objectid": str(object_id),
                       "transform": " ".join(format(value, ".15g") for value in transform)})
    model_xml = xml_bytes(model)
    ET.register_namespace("", TYPES)
    types = ET.Element("{%s}Types" % TYPES)
    ET.SubElement(types, "{%s}Default" % TYPES, {"Extension": "rels", "ContentType": REL_TYPE})
    ET.SubElement(types, "{%s}Default" % TYPES, {"Extension": "model", "ContentType": MODEL_TYPE})
    types_xml = xml_bytes(types)
    ET.register_namespace("", RELS)
    rels = ET.Element("{%s}Relationships" % RELS)
    ET.SubElement(rels, "{%s}Relationship" % RELS,
                  {"Target": "/" + MODEL_PATH, "Id": "rel0", "Type": MODEL_REL})
    files = {"[Content_Types].xml": types_xml, "_rels/.rels": xml_bytes(rels), MODEL_PATH: model_xml}
    package_date = date.fromisoformat((plan or {}).get("handoff_date", "2026-11-28"))
    zip_date = (max(1980, package_date.year), package_date.month, package_date.day, 0, 0, 0)
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, data in files.items():
            info = zipfile.ZipInfo(name, date_time=zip_date)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)


def read_3mf_core(path):
    """Strictly read this handoff's minimal geometry-only 3MF subset."""
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        require(len(names) == 3 and set(names) == PAYLOAD_NAMES,
                "Unexpected files/settings in geometry-only 3MF: %s" % path.name)
        require(archive.testzip() is None, "Corrupt ZIP entry")
        types = ET.fromstring(archive.read("[Content_Types].xml"))
        require(types.tag == "{%s}Types" % TYPES, "Wrong OPC content-types namespace")
        declared = {e.attrib.get("Extension"): e.attrib.get("ContentType") for e in types}
        require(declared == {"rels": REL_TYPE, "model": MODEL_TYPE}, "Wrong OPC content types")
        rels = ET.fromstring(archive.read("_rels/.rels"))
        require(rels.tag == "{%s}Relationships" % RELS and len(rels) == 1, "Wrong OPC relationship")
        rel = rels[0]
        require(rel.attrib == {"Target": "/" + MODEL_PATH, "Id": "rel0", "Type": MODEL_REL},
                "Wrong model relationship")
        root = ET.fromstring(archive.read(MODEL_PATH))
    require(root.tag == "{%s}model" % CORE and root.attrib.get("unit") == "millimeter", "Wrong core model/unit")
    require(set(root.attrib) == {"unit", XML_LANG}, "Unexpected model extension/settings")
    metadata_nodes = root.findall("{%s}metadata" % CORE)
    metadata = {node.attrib.get("name"): node.text for node in metadata_nodes}
    require(len(metadata_nodes) == 3 and set(metadata) == {"Title", "Application", "Description"},
            "Unexpected model metadata/settings")
    require(metadata.get("Description") == DESCRIPTION, "Missing/changed geometry-only declaration")
    allowed_attributes = {"model": {"unit", XML_LANG}, "metadata": {"name"}, "resources": set(),
                          "object": {"id", "type", "name"}, "mesh": set(), "vertices": set(),
                          "vertex": {"x", "y", "z"}, "triangles": set(),
                          "triangle": {"v1", "v2", "v3"}, "build": set(), "item": {"objectid", "transform"}}
    for node in root.iter():
        local_name = node.tag.split("}", 1)[-1]
        require(node.tag.startswith("{%s}" % CORE) and local_name in allowed_attributes,
                "Unsupported extension in geometry-only 3MF")
        require(set(node.attrib) == allowed_attributes[local_name],
                "Unexpected attributes or settings on %s" % local_name)
    resources = root.find("{%s}resources" % CORE)
    build = root.find("{%s}build" % CORE)
    require(resources is not None and build is not None, "Missing model resources/build")
    objects = []
    for obj in resources:
        require(obj.tag == "{%s}object" % CORE and obj.attrib.get("type") == "model", "Non-mesh resource")
        require(set(obj.attrib) == {"id", "type", "name"}, "Unexpected object property or tool mapping")
        mesh = obj.find("{%s}mesh" % CORE)
        require(mesh is not None and len(obj) == 1, "Object must contain only one mesh")
        vertices = [tuple(float(v.attrib[axis]) for axis in "xyz") for v in mesh.find("{%s}vertices" % CORE)]
        triangles = [tuple(int(t.attrib[key]) for key in ("v1", "v2", "v3")) for t in mesh.find("{%s}triangles" % CORE)]
        require(all(all(math.isfinite(v) for v in point) for point in vertices), "Non-finite 3MF coordinate")
        objects.append({"id": int(obj.attrib["id"]), "instance_id": obj.attrib["name"],
                        "mesh": {"vertices": vertices, "triangles": triangles}})
    object_ids = [obj["id"] for obj in objects]
    require(all(value > 0 for value in object_ids) and len(set(object_ids)) == len(object_ids),
            "Object IDs must be unique and positive")
    build_ids, translations = [], []
    for item in build:
        require(item.tag == "{%s}item" % CORE and set(item.attrib) == {"objectid", "transform"},
                "Unexpected build settings")
        transform = [float(value) for value in item.attrib["transform"].split()]
        require(len(transform) == 12 and all(math.isfinite(value) for value in transform),
                "Invalid build transform")
        require(transform[:9] == [1, 0, 0, 0, 1, 0, 0, 0, 1],
                "Build transform contains scaling, rotation, shear or reflection")
        build_ids.append(int(item.attrib["objectid"]))
        translations.append(transform[9:])
    require(build_ids == object_ids, "Build/object references not one-to-one")
    for obj, translation in zip(objects, translations):
        obj["translation_mm"] = translation
    return {"objects": objects, "build_ids": build_ids, "metadata": metadata, "units": "millimeter"}


def verify_layout(path, plate, sources, plan):
    parsed = read_3mf_core(path)
    expected = translated_items(plate, sources)
    require(len(parsed["objects"]) == len(expected), "Wrong 3MF object count")
    checked = []
    for actual, planned in zip(parsed["objects"], expected):
        require(actual["instance_id"] == planned["instance_id"], "3MF instance/order mismatch")
        am, pm = actual["mesh"], planned["source_mesh"]
        require(am["triangles"] == pm["triangles"], "Topology changed during layout")
        require(len(am["vertices"]) == len(pm["vertices"]), "Vertex count changed during layout")
        error = max(abs(a-b) for ap, pp in zip(am["vertices"], pm["vertices"]) for a, b in zip(ap, pp))
        require(error < 1e-7, "Local source vertices changed: %s" % actual["instance_id"])
        translation = actual["translation_mm"]
        require(max(abs(a-b) for a, b in zip(translation, planned["translation_mm"])) < 1e-7,
                "Build translation differs from plan: %s" % actual["instance_id"])
        stats = mesh_stats(am)
        require(stats["topology_pass"], "3MF mesh topology failed")
        world_mesh = {"vertices": [tuple(p[k] + translation[k] for k in range(3)) for p in am["vertices"]],
                      "triangles": am["triangles"]}
        checked.append(dict(planned, mesh=world_mesh))
    placement = placement_qa(checked, plan["nominal_build_volume_mm"], plan["layout_margin_reservation_mm"])
    return {"file": path.name, "object_count": len(parsed["objects"]),
            "build_item_count": len(parsed["build_ids"]), "core_subset_verified": True,
            "translations_only_verified": True, "local_source_vertices_preserved": True,
            "placement_encoding": "Identity linear matrix plus build-item translation; source vertices remain local.",
            "settings_or_gcode_present": False,
            "placement": placement, "sha256": sha256(path)}


def lib3mf_readback(path, expected, plan=None):
    try:
        import lib3mf
    except ImportError:
        return {"status": "NOT_RUN", "reason": "Optional lib3mf module is not installed."}
    wrapper = lib3mf.get_wrapper()
    model = wrapper.CreateModel()
    reader = model.QueryReader("3mf")
    reader.SetStrictModeActive(True)
    reader.ReadFromFile(str(path))
    require(model.GetUnit() == lib3mf.ModelUnit.MilliMeter, "lib3mf readback unit mismatch")
    warnings = [reader.GetWarning(i) for i in range(reader.GetWarningCount())]
    require(not warnings, "lib3mf warnings: %r" % warnings)
    all_objects = model.GetObjects()
    mesh_objects = model.GetMeshObjects()
    build = model.GetBuildItems()
    require(all_objects.Count() == mesh_objects.Count() == build.Count() == len(expected), "lib3mf count mismatch")
    results, actual_meshes = [], {}
    expected_by_name = {item["instance_id"]: item for item in expected}
    while mesh_objects.MoveNext():
        obj = mesh_objects.GetCurrentMeshObject()
        name = obj.GetName()
        require(name in expected_by_name, "lib3mf unknown object")
        require(obj.IsValid() and obj.IsManifoldAndOriented(), "lib3mf mesh invalid/nonmanifold: %s" % name)
        vertices = [tuple(float(v) for v in point.Coordinates) for point in obj.GetVertices()]
        triangles = [tuple(int(v) for v in face.Indices) for face in obj.GetTriangleIndices()]
        actual_meshes[name] = {"vertices": vertices, "triangles": triangles}
        stats = mesh_stats(actual_meshes[name])
        require(stats["topology_pass"], "lib3mf readback topology check failed")
        expected_mesh = expected_by_name[name]["source_mesh"]
        require(triangles == expected_mesh["triangles"], "lib3mf local triangle indices changed")
        require(len(vertices) == len(expected_mesh["vertices"]), "lib3mf local vertex count changed")
        vertex_error = max(abs(a-b) for ap, pp in zip(vertices, expected_mesh["vertices"])
                           for a, b in zip(ap, pp))
        require(vertex_error < 1e-5, "lib3mf local source vertex mismatch")
        expected_stats = mesh_stats(expected_mesh)
        require(stats["triangles"] == expected_stats["triangles"], "lib3mf triangle count mismatch")
        volume_tolerance = max(0.05, 2e-6 * expected_stats["signed_volume_mm3"])
        require(abs(stats["signed_volume_mm3"] - expected_stats["signed_volume_mm3"]) < volume_tolerance,
                "lib3mf solid volume mismatch")
        results.append({"instance_id": name, "is_valid": True, "is_manifold_and_oriented": True,
                        "triangles": stats["triangles"], "solid_volume_mm3": stats["signed_volume_mm3"],
                        "degenerate_faces": stats["degenerate_faces"],
                        "maximum_local_vertex_error_mm": vertex_error})
    build_results, world_items = [], []
    while build.MoveNext():
        item = build.GetCurrent()
        name = item.GetObjectResource().GetName()
        require(name in expected_by_name, "lib3mf unknown build item")
        transform = [float(value) for row in item.GetObjectTransform().Fields for value in row]
        require(transform[:9] == [1, 0, 0, 0, 1, 0, 0, 0, 1],
                "lib3mf build transform is not translation-only")
        translation_error = max(abs(a-b) for a, b in zip(transform[9:], expected_by_name[name]["translation_mm"]))
        require(translation_error < 1e-4, "lib3mf build translation differs from plan")
        local_mesh = actual_meshes[name]
        world_mesh = {"vertices": [tuple(p[k] + transform[9+k] for k in range(3)) for p in local_mesh["vertices"]],
                      "triangles": local_mesh["triangles"]}
        world_items.append(dict(expected_by_name[name], mesh=world_mesh, translation_mm=transform[9:]))
        build_results.append({"instance_id": name, "translation_mm": transform[9:],
                              "maximum_translation_error_mm": translation_error})
    require(len(build_results) == len(expected) and len({item["instance_id"] for item in build_results}) == len(expected),
            "lib3mf build instances are not one-to-one")
    return {"status": "PASS", "library_version": list(wrapper.GetLibraryVersion()),
            "strict_reader": True, "warnings": warnings, "object_count": len(results),
            "build_item_count": build.Count(), "objects": results, "build_translations": build_results,
            "placement": placement_qa(world_items,
                                       (plan or {}).get("nominal_build_volume_mm", [270,270,270]),
                                       (plan or {}).get("layout_margin_reservation_mm", 5))}


def write_svg(path, plate, items, plan=None):
    # Bounding rectangles, not claimed exact silhouettes or generated brims.
    bed_x, bed_y = (plan or {}).get("nominal_build_volume_mm", [270,270,270])[:2]
    margin = (plan or {}).get("layout_margin_reservation_mm", 5)
    scale, left, top = min(580/bed_x, 580/bed_y), 62, 92
    extent_x, extent_y = bed_x * scale, bed_y * scale
    width, height = 720, max(900, 776 + 23 * len(items))
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">' % (width,height,width,height),
           '<rect width="%d" height="%d" fill="#ffffff"/>' % (width,height),
           '<g font-family="sans-serif" fill="#20313d">',
           '<text x="30" y="30" font-size="21" font-weight="bold">%s</text>' % html.escape(plate["id"]),
           '<text x="30" y="52" font-size="13">%s</text>' % html.escape(plate["title"]),
           '<text x="30" y="73" font-size="11">TOP VIEW · millimetres · geometry only · no machine settings</text>',
           '<rect x="%s" y="%s" width="%s" height="%s" fill="#f5f7f8" stroke="#607483"/>' % (left, top, extent_x, extent_y)]
    for value in range(0, int(bed_x)+1, 30):
        x = left + value * scale
        svg.append('<path d="M %.3f %.3f V %.3f" fill="none" stroke="#dbe2e6" stroke-width="0.8"/>' % (x,top,top+extent_y))
        svg.append('<text x="%.3f" y="%.3f" text-anchor="middle" font-size="10">%d</text>' % (x,top+extent_y+18,value))
    for value in range(0, int(bed_y)+1, 30):
        y = top + (bed_y-value) * scale
        svg.append('<path d="M %.3f %.3f H %.3f" fill="none" stroke="#dbe2e6" stroke-width="0.8"/>' % (left,y,left+extent_x))
        svg.append('<text x="%.3f" y="%.3f" text-anchor="end" font-size="10">%d</text>' % (left-9,y+3,value))
    colors = ["#087f8c", "#b45b24", "#7255a5", "#3d8258", "#9d405b"]
    for index, item in enumerate(items, 1):
        lo, hi = bounds(item["mesh"]["vertices"])
        x, y = left + lo[0]*scale, top + (bed_y-hi[1])*scale
        w, h = (hi[0]-lo[0])*scale, (hi[1]-lo[1])*scale
        pad = margin*scale
        color = colors[(index-1) % len(colors)]
        svg.append('<rect x="%.4f" y="%.4f" width="%.4f" height="%.4f" fill="none" stroke="%s" stroke-width="1" stroke-dasharray="4 3"/>' % (x-pad,y-pad,w+2*pad,h+2*pad,color))
        svg.append('<rect x="%.4f" y="%.4f" width="%.4f" height="%.4f" fill="%s" fill-opacity="0.2" stroke="%s"/>' % (x,y,w,h,color,color))
        svg.append('<text x="%.4f" y="%.4f" text-anchor="middle" font-size="12" font-weight="bold">%d</text>' % (x+w/2,y+h/2+4,index))
        legend_y = 738 + (index-1)*23
        label = item.get("display_name", item["part"])
        svg.append('<text x="30" y="%d" font-size="12">%d. %s · XY min %.2f, %.2f · Z height %.2f</text>' % (legend_y,index,html.escape(label),lo[0],lo[1],hi[2]-lo[2]))
    svg += ['<text x="30" y="708" font-size="11">Solid boxes: part XY extents. Dashed: %g-mm reservation on every side.</text>' % margin,
            '<text x="30" y="724" font-size="11">No supports/brims generated. Verify local keep-outs and by-layer slicing.</text>',
            '<text x="30" y="%d" font-size="10">Nominal bed: %g × %g mm. This diagram is not a dimensionally calibrated printout.</text>' % (height-18,bed_x,bed_y),
            '</g></svg>']
    path.write_text("\n".join(svg) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--plan", type=Path, help="Inventory/print plan path, relative to --root or absolute")
    parser.add_argument("--no-lib3mf", action="store_true", help="Skip optional independent lib3mf readback")
    args = parser.parse_args()
    root = args.root.resolve()
    plan, parts, sources, source_stats = load_plan_and_sources(root, args.plan)
    output = root / "layouts"
    report_path = safe_path(root, plan.get("layout_qa_report", "reports/LAYOUT_QA.json"))
    require(report_path.suffix.lower() == ".json", "Layout QA report must be a JSON path")
    output.mkdir(exist_ok=True)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    plates = []
    for plate in plan["plates"]:
        items = translated_items(plate, sources)
        placement_qa(items, plan["nominal_build_volume_mm"], plan["layout_margin_reservation_mm"])
        file = output / (plate["id"] + ".geometry-only.3mf")
        write_3mf(file, plate, items, plan)
        write_svg(output / (plate["id"] + ".top-view.svg"), plate, items, plan)
        result = verify_layout(file, plate, sources, plan)
        result["lib3mf_readback"] = ({"status": "NOT_RUN", "reason": "Skipped by explicit --no-lib3mf option"}
                                     if args.no_lib3mf else lib3mf_readback(file, items, plan))
        plates.append(result)
    report = {
        "status": "PASS: geometry preparation checks only",
        "scope": "This report records digital layout generation, not a print run, calibration or clinical study. Physical V2–V4 prototyping is documented in testing_status.json.",
        "format_reference": "https://github.com/3MFConsortium/spec_core/blob/master/3MF%20Core%20Specification.md",
        "format": "Minimal standard 3MF core OPC package; geometry only; millimeter units",
        "source_stl_count": len(source_stats), "assembly_instances": plan["assembly_instances"], "test_instances": plan["test_instances"],
        "total_build_instances": sum(len(plate["items"]) for plate in plan["plates"]),
        "source_meshes": source_stats, "plates": plates,
        "limitations": ["Topology checks do not prove absence of all geometric self-intersections.",
                        "Solid mesh volume is not sliced filament consumption.",
                        "%g-mm reservations are conservative XY envelopes, not actual brim/support geometry." % plan["layout_margin_reservation_mm"],
                        "Actual machine keep-outs, tool mappings, materials, temperatures and toolpaths are intentionally absent."]}
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "plates": [{"file": p["file"], "objects": p["object_count"],
                                                            "lib3mf": p["lib3mf_readback"]["status"]} for p in plates],
                      "source_stl_count": len(source_stats), "total_build_instances": report["total_build_instances"]}, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, ET.ParseError, zipfile.BadZipFile) as error:
        print("ERROR: %s" % error, file=sys.stderr)
        raise SystemExit(1)
