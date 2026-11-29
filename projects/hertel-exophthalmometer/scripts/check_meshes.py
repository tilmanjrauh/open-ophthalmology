#!/usr/bin/env python3
"""Check all STL files declared by an inventory or completed print plan.

Standard-library checks cover finite coordinates, print-oriented bounds, closed
oriented edges, one connected shell, duplicate/degenerate faces and positive
signed volume. Optional lib3mf adds an independent validity/manifold check.
No repairs, scaling or rotations are applied. This is not physical validation.
Use --write-reference explicitly to freeze the checked source snapshot.
"""

import argparse
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
from build_layouts import (check_source_mesh, independent_mesh_check, load_inventory,
                          read_stl, require, safe_path, sha256, source_snapshot)


def inspect_sources(root, plan, parts, independent=True):
    snapshot = source_snapshot(root, plan)
    rows = []
    for part in parts.values():
        path = safe_path(root, part["stl"])
        before = sha256(path)
        mesh = read_stl(path)
        stats = check_source_mesh(mesh, part, plan["nominal_build_volume_mm"])
        lib_check = (independent_mesh_check(mesh) if independent else
                     {"status": "NOT_RUN", "reason": "Explicit --no-lib3mf option"})
        require(sha256(path) == before, "STL changed during checking: %s" % path.name)
        rows.append(dict(stats, id=part["id"], file=path.name, path=part["stl"],
                         sha256=before, source_encoding=mesh["source_encoding"],
                         volume_mm3=stats["signed_volume_mm3"],
                         closed_edges=stats["boundary_or_nonmanifold_edges"] == 0,
                         independent_manifold_check=lib_check))
    require(source_snapshot(root, plan) == snapshot, "CAD source changed during mesh checking")
    return {
        "design_version": plan["design_version"],
        "reference_status": "Checked source snapshot; becomes frozen reference only when explicitly written.",
        "scope": "Digital mesh checks only; no physical fit, thread engagement, strength, calibration or clinical validation.",
        "source_cad": snapshot[0], "source_dependencies": snapshot[1:],
        "method": "Exact vertex deduplication; edge incidence/winding/connectivity, bounds, faces and signed volume. No mesh repair or geometry transforms.",
        "source_stl_count": len(rows), "results": rows,
        "limitations": ["Mesh checks do not prove absence of every geometric self-intersection.",
                        "Solid volume is not sliced filament consumption.",
                        "A source hash associates this snapshot with the CAD files; inspect export records when establishing which CAD produced a mesh."]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--plan", type=Path, help="Inventory/plan path, relative to --root or absolute")
    parser.add_argument("--no-lib3mf", action="store_true", help="Use standard-library checks only")
    parser.add_argument("--write-reference", action="store_true", help="Write plan's declared source_mesh_qa file")
    parser.add_argument("--overwrite", action="store_true", help="Replace an existing derived mesh-reference file")
    args = parser.parse_args()
    root = args.root.resolve()
    plan, parts = load_inventory(root, args.plan)
    destination = safe_path(root, plan["source_mesh_qa"])
    if args.write_reference:
        require(args.overwrite or not destination.exists(), "Reference exists; use a working revision or explicit --overwrite")
    report = inspect_sources(root, plan, parts, independent=not args.no_lib3mf)
    if args.write_reference:
        report["reference_status"] = "Frozen after source mesh checks; CAD/dependency and STL hashes recorded."
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "PASS: digital source mesh checks only",
                      "source_stl_count": len(report["results"]),
                      "reference_written": plan["source_mesh_qa"] if args.write_reference else None,
                      "parts": [{"id": row["id"], "size_mm": row["size_mm"],
                                 "triangles": row["triangles"], "signed_volume_mm3": row["signed_volume_mm3"],
                                 "lib3mf": row["independent_manifold_check"]["status"]}
                                for row in report["results"]]}, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print("MESH CHECK FAILED: %s" % error, file=sys.stderr)
        raise SystemExit(1)
