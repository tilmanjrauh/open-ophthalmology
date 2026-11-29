#!/usr/bin/env python3
"""Export print-oriented inventory selectors using an installed OpenSCAD.

Default output is a fresh working/exported_stl directory. Explicit --output
may target another revision directory, including initial design/stl creation.
Existing derived files require --overwrite. Each export is checked before it
replaces a destination file. No automatic mesh repair, scaling or reorientation
is performed: the CAD selector owns the print orientation.

Requires Python 3.9+ and OpenSCAD with binstl/asciistl export. Optional lib3mf
provides an additional manifold check. No networking, slicing or printer actions.
"""

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
from build_layouts import (check_source_mesh, independent_mesh_check, load_inventory,
                          read_stl, require, safe_path, sha256)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--plan", type=Path, help="Inventory/plan path, relative to --root or absolute")
    parser.add_argument("--openscad", help="Installed executable name or path; no installation is attempted")
    parser.add_argument("--source", type=Path, help="Override CAD source for a working revision")
    parser.add_argument("--output", type=Path, help="Output directory, relative to --root or absolute")
    parser.add_argument("--part", action="append", help="Inventory part ID; repeat to export a subset")
    parser.add_argument("--format", choices=("binary", "ascii"), default="binary")
    parser.add_argument("--overwrite", action="store_true", help="Replace existing derived export files and export record")
    parser.add_argument("--no-lib3mf", action="store_true", help="Use standard-library mesh checks only")
    parser.add_argument("--timeout-seconds", type=int, default=900, help="Per-part OpenSCAD timeout")
    args = parser.parse_args()
    root = args.root.resolve()
    plan, parts = load_inventory(root, args.plan)
    require(args.timeout_seconds > 0, "Timeout must be positive")
    executable = shutil.which(args.openscad or "openscad")
    require(executable is not None, "OpenSCAD not found; use supplied meshes or pass an installed executable path")
    source = args.source if args.source is not None else safe_path(root, plan["source_cad"])
    if not source.is_absolute():
        source = root / source
    source = source.resolve()
    require(source.is_file() and source.suffix.lower() == ".scad", "Source must be an existing .scad file")
    output = args.output if args.output is not None else Path("working/exported_stl")
    if not output.is_absolute():
        output = root / output
    output = output.resolve()
    selected = list(dict.fromkeys(args.part or parts))
    require(selected and all(part in parts for part in selected), "--part must name an inventory part ID")
    destinations = [output / Path(parts[part]["stl"]).name for part in selected]
    require(len(set(destinations)) == len(destinations), "Selected STL basenames collide in output directory")
    record_path = output / "EXPORT_RECORD.json"
    require(args.overwrite or not any(path.exists() for path in destinations + [record_path]),
            "Export output exists; choose a fresh --output or explicit --overwrite")
    output.mkdir(parents=True, exist_ok=True)
    dependencies = [safe_path(root, path) for path in plan.get("source_dependencies", [])]
    source_paths = [source] + dependencies
    def snapshot_now():
        # Delivered records stay portable after extraction on another computer.
        # An explicit external --source remains an absolute working-reference.
        return [{"path": path.relative_to(root).as_posix() if path.is_relative_to(root) else str(path),
                 "sha256": sha256(path)} for path in source_paths]
    snapshot = snapshot_now()
    version_run = subprocess.run([executable, "--version"], capture_output=True, text=True, check=True, timeout=30)
    version = (version_run.stdout + version_run.stderr).strip()
    environment = os.environ.copy()
    if sys.platform.startswith("linux") and not environment.get("DISPLAY"):
        environment.setdefault("QT_QPA_PLATFORM", "offscreen")
    exported = []
    for part_id, destination in zip(selected, destinations):
        part = parts[part_id]
        print("Exporting %s (%s) ..." % (part_id, part["cad_selector"]), flush=True)
        with tempfile.TemporaryDirectory(prefix=".hertel-export-", dir=str(output)) as temporary:
            temporary_file = Path(temporary) / destination.name
            command = [executable, "--hardwarnings", "--export-format",
                       "binstl" if args.format == "binary" else "asciistl",
                       "-o", str(temporary_file), "-D", 'part="%s"' % part["cad_selector"], str(source)]
            run = subprocess.run(command, capture_output=True, text=True, env=environment,
                                 timeout=args.timeout_seconds)
            if run.returncode != 0:
                raise RuntimeError("OpenSCAD failed for %s:\n%s\n%s" % (part_id, run.stdout, run.stderr))
            require(temporary_file.is_file() and temporary_file.stat().st_size > 0,
                    "No nonempty STL generated for %s" % part_id)
            mesh = read_stl(temporary_file)
            stats = check_source_mesh(mesh, part, plan["nominal_build_volume_mm"])
            independent = (independent_mesh_check(mesh) if not args.no_lib3mf else
                           {"status": "NOT_RUN", "reason": "Explicit --no-lib3mf option"})
            require(snapshot == snapshot_now(),
                    "CAD source/dependency changed during export; retry from a stable revision")
            os.replace(temporary_file, destination)
        exported.append({"part": part_id, "cad_selector": part["cad_selector"],
                         "file": destination.name, "sha256": sha256(destination),
                         "size_bytes": destination.stat().st_size, "source_encoding": mesh["source_encoding"],
                         "mesh_checks": stats, "independent_manifold_check": independent,
                         "openscad_output": (run.stdout + run.stderr).strip()})
        print("  PASS: %d triangles; dimensions %s mm" % (stats["triangles"], stats["size_mm"]), flush=True)
    record = {"created_utc": datetime.now(timezone.utc).isoformat(),
              "design_version": plan["design_version"], "openscad_version": version,
              "source_snapshot": snapshot, "complete_inventory_selection": set(selected) == set(parts),
              "exports": exported, "status": "Export and digital mesh checks only; no physical verification.",
              "geometry_transforms": "none; CAD selectors own print orientation",
              "automatic_mesh_repairs": "none", "printer_actions": "none"}
    record_path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print("Export record: " + str(record_path))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print("EXPORT FAILED: %s" % error, file=sys.stderr)
        raise SystemExit(1)
