"""Render the complete V04 assembly from the supplied manufacturing meshes.

Run: blender -b --python /absolute/path/render_full_assembly.py
Requires Blender 4.x and Pillow in Blender's Python. Geometry is imported from
the published STL files; no smoothing modifiers, remeshing or repairs are used.
Mirrors, transparent film, scale marks and colours are illustrative references.
This rendering neither changes manufacturing geometry nor operates a printer.
"""

from pathlib import Path
import ast
import hashlib
import json
import math
import re
import struct
import tempfile

import bpy
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont

DESIGN = Path(__file__).resolve().parents[1]
CAD = DESIGN / "cad/hertel_bench_v04.scad"
S = 0.01


def scalar(node, env):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.Name):
        return env[node.id]
    if isinstance(node, ast.UnaryOp):
        number = scalar(node.operand, env)
        if isinstance(node.op, ast.USub):
            return -number
        if isinstance(node.op, ast.UAdd):
            return number
    if isinstance(node, ast.BinOp):
        a, b = scalar(node.left, env), scalar(node.right, env)
        for operator, operation in (
            (ast.Add, lambda: a + b),
            (ast.Sub, lambda: a - b),
            (ast.Mult, lambda: a * b),
            (ast.Div, lambda: a / b),
        ):
            if isinstance(node.op, operator):
                return operation()
    if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
            and node.func.id == "sqrt" and len(node.args) == 1):
        return math.sqrt(scalar(node.args[0], env))
    raise ValueError("Unsupported scalar expression")


P = {"PI": math.pi}
for key, expression in re.findall(r"^(\w+)\s*=\s*([^;]+);", CAD.read_text(), re.M):
    try:
        P[key] = scalar(ast.parse(expression, mode="eval").body, P)
    except (ValueError, KeyError, SyntaxError):
        pass
required = [
    "head_basis", "guide_rear", "locked_rail_bottom", "locked_rail_top",
    "rail_depth", "rail_height", "end_x", "end_thread_length",
    "end_screw_height", "thread_pitch", "clamp_x", "clamp_y",
    "clamp_tip_height", "clamp_thread_z0", "clamp_screw_height",
    "cap_bottom", "cap_height", "cap_screw_height", "cap_thread_z0",
    "cap_screw_seated_tip_z", "pillar_u", "pillar_n", "mirror_cx",
    "mirror_cy", "mirror_bottom", "mirror_height", "mirror_length",
    "mirror_thickness", "front_scale_y", "front_scale_z",
]
assert all(name in P for name in required), "Missing source parameters"


def triangles(path):
    data = path.read_bytes()
    if len(data) >= 84:
        count = struct.unpack_from("<I", data, 80)[0]
        if len(data) == 84 + 50 * count:
            return [[struct.unpack_from("<fff", data, 84 + 50 * i + 12 + 12 * j)
                     for j in range(3)] for i in range(count)]
    points = [tuple(map(float, line.split()[1:4]))
              for line in data.decode("ascii").splitlines()
              if line.split() and line.split()[0] == "vertex"]
    return [points[i:i + 3] for i in range(0, len(points), 3)]


def material(name, colour, metallic=0, roughness=0.45, alpha=1):
    result = bpy.data.materials.new(name)
    result.use_nodes = True
    bsdf = result.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*colour, 1)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Alpha"].default_value = alpha
    if alpha < 1:
        bsdf.inputs["Transmission Weight"].default_value = 0.8
        bsdf.inputs["IOR"].default_value = 1.48
    return result


def mesh(name, faces_in, mat, transform=lambda point: point, reverse=False):
    vertices, faces, seen = [], [], {}
    for triangle in faces_in:
        face = []
        for point in triangle:
            transformed = tuple(float(value) * S for value in transform(point))
            if transformed not in seen:
                seen[transformed] = len(vertices)
                vertices.append(transformed)
            face.append(seen[transformed])
        faces.append(list(reversed(face)) if reverse else face)
    data = bpy.data.meshes.new(name)
    data.from_pydata(vertices, [], faces)
    data.update()
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


parts_used = set()


def load(part, mat, transform=lambda point: point, name=None):
    parts_used.add(part)
    return mesh(name or part, triangles(DESIGN / "stl" / (part + ".stl")), mat, transform)


def box(name, origin, size, mat, transform=lambda point: point, reverse=False):
    x, y, z = origin
    dx, dy, dz = size
    vertices = [(x + i * dx, y + j * dy, z + k * dz)
                for i, j, k in [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0),
                                (0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]]
    quads = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
             (3, 7, 6, 2), (0, 4, 7, 3), (1, 2, 6, 5)]
    faces = []
    for a, b, c, d in quads:
        faces.extend([[vertices[a], vertices[b], vertices[c]],
                      [vertices[a], vertices[c], vertices[d]]])
    return mesh(name, faces, mat, transform, reverse)


def rotate_xy(x, y, degrees):
    angle = math.radians(degrees)
    return (x * math.cos(angle) - y * math.sin(angle),
            x * math.sin(angle) + y * math.cos(angle))


bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
body = material("Printed heads, illustrative teal", (0.028, 0.23, 0.29))
fasteners = material("Printed caps and screws, illustrative amber", (0.88, 0.40, 0.09))
rail_material = material("Printed rail, illustrative slate", (0.12, 0.16, 0.19))
mirror_material = material("Illustrative nominal first-surface mirror", (0.63, 0.76, 0.82),
                           metallic=0.65, roughness=0.22)
film_material = material("Illustrative transparent film", (0.85, 0.94, 0.98),
                         roughness=0.15, alpha=0.24)
ink = material("Illustrative scale markings", (0.015, 0.025, 0.03), roughness=0.8)

load("rail", rail_material,
     lambda p: (p[0], p[1] + P["guide_rear"], p[2] + P["locked_rail_bottom"]))


def end_transform(point):
    x, y, z = point[0], -point[1], P["end_screw_height"] - point[2]
    tip = P["rail_height"] - P["end_thread_length"]
    x, y = rotate_xy(x, y, 360 * tip / P["thread_pitch"])
    return (P["end_x"] + x, P["guide_rear"] + P["rail_depth"] / 2 + y,
            P["locked_rail_bottom"] + tip + z)


load("end_stop_screw", fasteners, end_transform)
for side in (1, -1):
    side_name = "right" if side == 1 else "left"
    base = side * P["head_basis"] / 2
    load(side_name + "_head", body,
         lambda p, base=base: (base + p[0], p[1], p[2]))
    load(side_name + "_cap", fasteners,
         lambda p, base=base: (base + p[0], -p[1], P["cap_bottom"] + P["cap_height"] - p[2]))

    def clamp_transform(point, side=side, base=base):
        x, y, z = point[0], -point[1], P["clamp_screw_height"] - point[2]
        tip = P["locked_rail_top"]
        phase = 360 * (tip + P["clamp_tip_height"] - P["clamp_thread_z0"]) / P["thread_pitch"]
        x, y = rotate_xy(x, y, phase)
        return (base + side * P["clamp_x"] + x, P["clamp_y"] + y, tip + z)

    load("clamp_screw", fasteners, clamp_transform, side_name + " clamp")

    def optical_transform(point, side=side, base=base):
        u, n, z = point
        c = math.sqrt(0.5)
        return (base + side * (P["mirror_cx"] + c * (u + n)),
                P["mirror_cy"] + c * (u - n), z)

    for u in (-P["pillar_u"], P["pillar_u"]):
        centre = optical_transform((u, P["pillar_n"], P["cap_screw_seated_tip_z"]))

        def cap_screw_transform(point, centre=centre):
            x, y, z = point[0], -point[1], P["cap_screw_height"] - point[2]
            phase = 360 * (P["cap_screw_seated_tip_z"] - P["cap_thread_z0"]) / P["thread_pitch"]
            x, y = rotate_xy(x, y, phase)
            return (centre[0] + x, centre[1] + y, centre[2] + z)

        load("mirror_cap_screw", fasteners, cap_screw_transform,
             side_name + " cap screw " + str(u))

    box("Illustrative mirror " + side_name,
        (-P["mirror_length"] / 2, 0, P["mirror_bottom"]),
        (P["mirror_length"], P["mirror_thickness"], P["mirror_height"]),
        mirror_material, optical_transform, reverse=(side == 1))

    def front_transform(point, side=side, base=base):
        return (base + side * point[0], point[1], point[2])

    box("Illustrative front film " + side_name,
        (-1, P["front_scale_y"] - 0.1, P["front_scale_z"]), (42, 0.2, 8),
        film_material, front_transform, reverse=(side == -1))
    for value in range(31):
        u = (value - 15) * math.sqrt(2)
        height = 2.7 if value % 5 == 0 else 1.6
        box("Illustrative mirror tick", (u - 0.055, -0.04, 24.55 - height),
            (0.11, 0.04, height), ink, optical_transform, reverse=(side == 1))
        box("Illustrative front tick", (5 + value - 0.055, P["front_scale_y"] + 0.1, 26.55 - height),
            (0.11, 0.04, height), ink, front_transform, reverse=(side == -1))

floor = material("Neutral background", (0.92, 0.94, 0.95), roughness=0.85)
bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 0, -0.005))
bpy.context.object.data.materials.append(floor)
target = Vector((0, 0.29, 0.24))


def light(name, location, energy, size):
    data = bpy.data.lights.new(name, "AREA")
    data.energy, data.shape, data.size = energy, "DISK", size
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = (target - obj.location).to_track_quat("-Z", "Y").to_euler()


light("Key", (0, 1.5, 4.8), 420, 4)
light("Fill", (-3, 2, 2.4), 170, 3)
light("Rim", (1, -2, 3), 230, 2.5)
camera = bpy.data.cameras.new("Camera")
camera_obj = bpy.data.objects.new("Camera", camera)
bpy.context.collection.objects.link(camera_obj)
camera_obj.location = (2.0, 4.2, 3.0)
camera_obj.rotation_euler = (target - camera_obj.location).to_track_quat("-Z", "Y").to_euler()
camera.type, camera.ortho_scale = "ORTHO", 3.10
scene = bpy.context.scene
scene.camera = camera_obj
scene.render.engine = "CYCLES"
scene.cycles.samples = 64
# Keep the renderer portable to Blender builds without OpenImageDenoise.
scene.cycles.use_denoising = False
scene.render.threads_mode, scene.render.threads = "FIXED", 4
scene.world.color = (0.30, 0.30, 0.30)
scene.view_settings.view_transform = "AgX"
scene.render.resolution_x, scene.render.resolution_y = 2100, 1120
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"

font_candidates = [Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
                   Path("C:/Windows/Fonts/arial.ttf")]
base_font = next((path for path in font_candidates if path.exists()), None)


def font(size, bold=False):
    if base_font:
        bold_name = "DejaVuSans-Bold.ttf" if base_font.name.startswith("DejaVu") else "arialbd.ttf"
        candidate = base_font.with_name(bold_name)
        return ImageFont.truetype(str(candidate if bold and candidate.exists() else base_font), size)
    return ImageFont.load_default(size=size)


with tempfile.TemporaryDirectory(prefix="hertel_v04_full_") as directory:
    temporary_image = Path(directory) / "full.png"
    scene.render.filepath = str(temporary_image)
    bpy.ops.render.render(write_still=True)
    image = Image.new("RGB", (2220, 1410), "white")
    draw = ImageDraw.Draw(image)
    dark, muted = (27, 45, 56), (78, 97, 109)
    draw.rectangle((60, 32, 320, 40), fill=(23, 117, 129))
    draw.text((60, 56), "Hertel V04", font=font(54, True), fill=dark)
    draw.text((62, 122), "Complete screw-cap assembly · 12 printed pieces · CAD render", font=font(31), fill=muted)
    image.paste(Image.open(temporary_image).convert("RGB"), (60, 181))
    draw.rectangle((60, 181, 2159, 1300), outline=(215, 223, 227), width=2)
    draw.text((60, 1325), "Printed parts use the published STL meshes. Optical media, scale marks and colours are illustrative.",
              font=font(28), fill=muted)
    out = DESIGN / "Hertel_V04_Full_Assembly.png"
    image.save(out)

input_paths = [CAD, DESIGN / "cad/printed_threads.scad"] + [DESIGN / "stl" / (name + ".stl") for name in sorted(parts_used)]
metadata = {
    "renderer": "Blender " + bpy.app.version_string,
    "script": "cad/render_full_assembly.py",
    "source_sha256": {str(path.relative_to(DESIGN)): hashlib.sha256(path.read_bytes()).hexdigest()
                      for path in input_paths},
    "CAD_scalar_parameters_used": {name: P[name] for name in required},
    "printed_part_instances": 12,
    "printed_part_types": sorted(parts_used),
    "transforms": "Manufacturing-orientation inverses followed by proper phase rotations and translations; no printed mesh is reflected.",
    "geometry_modifiers": "None. Exact-coordinate vertex indexing only; no remeshing, repair or dimensional smoothing.",
    "scope": "Actual printed-part meshes with illustrative nominal mirrors, transparent films and scale marks. Marking offsets are rendering references, not a qualified mounting method or calibration result.",
    "image": out.name,
    "image_sha256": hashlib.sha256(out.read_bytes()).hexdigest(),
}
(DESIGN / "Hertel_V04_Full_Assembly_sources.json").write_text(json.dumps(metadata, indent=2) + "\n")
print("Saved", out)
