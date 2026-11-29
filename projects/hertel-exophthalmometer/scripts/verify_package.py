#!/usr/bin/env python3
"""Verify handoff hashes, frozen design STL meshes and geometry-only 3MF layouts.

Requires Python 3.9+ standard library only. Does not write files, repair meshes,
slice, contact services, or operate the printer. An absent MANIFEST.json is
reported explicitly, allowing verification during package preparation.
"""

import argparse
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
from build_layouts import (load_inventory, load_plan_and_sources, require, safe_path, sha256,
                          source_snapshot, verify_layout)


def verify_manifest(root):
    path = root / "MANIFEST.json"
    if not path.exists():
        return {"status": "NOT_PRESENT", "message": "Hash manifest not yet created; no hash-integrity claim.", "checked_files": 0}
    manifest = json.loads(path.read_text(encoding="utf-8"))
    entries = manifest["files"]
    require(isinstance(entries, list) and entries, "Manifest files must be a nonempty list")
    seen = set()
    for entry in entries:
        relative = entry["path"]
        require(relative != "MANIFEST.json" and relative not in seen, "Duplicate/self manifest entry")
        seen.add(relative)
        file = safe_path(root, relative)
        require(file.is_file(), "Manifest file missing: %s" % relative)
        digest = entry["sha256"]
        require(isinstance(digest, str) and len(digest) == 64 and all(c in "0123456789abcdef" for c in digest),
                "Malformed SHA-256 for %s" % relative)
        require(sha256(file) == digest, "Hash mismatch: %s" % relative)
        if "size_bytes" in entry:
            require(file.stat().st_size == entry["size_bytes"], "Size mismatch: %s" % relative)
    actual = set()
    for file in root.rglob("*"):
        if file.is_file() and file.name != "MANIFEST.json" and "__pycache__" not in file.parts and file.suffix != ".pyc":
            actual.add(file.relative_to(root).as_posix())
    unlisted = sorted(actual - seen)
    require(not unlisted, "Unlisted package files: %s" % ", ".join(unlisted))
    return {"status": "PASS", "checked_files": len(entries), "unlisted_files": []}


def verify_export_record(root, parts, plan):
    """Check a complete export record or a mixed new/carried-forward revision.

    Matching hashes establish recorded file identity, not independent proof
    that a particular CAD source generated the mesh.
    """
    record_path = root / "design" / "stl" / "EXPORT_RECORD.json"
    record = json.loads(record_path.read_text(encoding="utf-8"))
    require(record.get("design_version") == plan["design_version"],
            "Export provenance design version differs from plan")
    require(record.get("source_snapshot") == source_snapshot(root, plan),
            "Export provenance source/dependency snapshot differs from current CAD")
    exported = record.get("exports", [])
    carried = record.get("carried_forward", [])
    require(isinstance(exported, list) and isinstance(carried, list), "Invalid export provenance lists")
    rows = exported + carried
    require(len(rows) == len(parts), "Export provenance does not account for the complete inventory")
    ids = [row["part"] for row in rows]
    require(len(set(ids)) == len(ids) and set(ids) == set(parts), "Export provenance part IDs differ from inventory")
    for row in rows:
        path = safe_path(root, parts[row["part"]]["stl"])
        require(row["file"] == path.name and row["sha256"] == sha256(path),
                "Export provenance does not match current STL: %s" % row["part"])
    for row in carried:
        require(row.get("origin_stl_sha256") == row["sha256"],
                "Carried-forward mesh differs from recorded origin: %s" % row["part"])
    return {"status": "PASS: recorded file identities match", "new_exported_stl_types": len(exported),
            "carried_forward_stl_types": len(carried),
            "scope": "Metadata and current file hashes only; CAD-to-mesh provenance is recorded, not independently reconstructed."}


def registered_plan_paths(root):
    """An explicit registry keeps alternative print jobs distinct and bounded."""
    registry_path = root / "plans" / "layout_plans.json"
    if not registry_path.is_file():
        return [root / "plans" / "print_plan.json"]
    registry = json.loads(registry_path.read_text(encoding="utf-8"))
    names = registry.get("plans")
    require(isinstance(names, list) and names and all(isinstance(name, str) for name in names),
            "Layout plan registry must contain a nonempty path list")
    require(len(names) == len(set(names)), "Duplicate plan in layout registry")
    paths = [safe_path(root, name) for name in names]
    require(all(path.is_file() for path in paths), "Registered print plan is missing")
    return paths


def verify_plan(root, path):
    plan, parts, sources, source_stats = load_plan_and_sources(root, path)
    declared_stls = {safe_path(root, part["stl"]).resolve() for part in parts.values()}
    source_dirs = {file.parent for file in declared_stls}
    actual_stls = {file.resolve() for directory in source_dirs for file in directory.iterdir()
                   if file.is_file() and file.suffix.lower() == ".stl"}
    require(actual_stls == declared_stls,
            "Source STL inventory has extra or missing files: %s" %
            ", ".join(sorted(str(file.relative_to(root)) for file in actual_stls ^ declared_stls)))
    provenance = verify_export_record(root, parts, plan)
    layouts = []
    for plate in plan["plates"]:
        filename = plate["id"] + ".geometry-only.3mf"
        result = verify_layout(root / "layouts" / filename, plate, sources, plan)
        svg = root / "layouts" / (plate["id"] + ".top-view.svg")
        require(svg.is_file(), "Missing labelled top-view SVG: %s" % svg.name)
        layouts.append({"file": filename, "objects": result["object_count"],
                        "build_items": result["build_item_count"], "translations_only": True,
                        "nominal_bed_and_reserved_envelopes_pass": result["placement"]["pass"],
                        "geometry_only_payload": True})
    return {
        "plan": path.relative_to(root).as_posix(),
        "source_stl_count": len(source_stats),
        "source_stl_directory_matches_inventory": True,
        "export_provenance": provenance,
        "all_sources_closed_oriented_single_shell": all(row["topology_pass"] for row in source_stats.values()),
        "source_dimensions_counts_and_volumes_match_frozen_qa": True,
        "assembly_instances": plan["assembly_instances"],
        "test_instances": plan["test_instances"],
        "total_build_instances": sum(row["build_items"] for row in layouts),
        "layouts": layouts,
        "layout_margin_reservation_mm": plan["layout_margin_reservation_mm"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--plan", type=Path, action="append",
                        help="Verify one registered print plan; repeat to select several. Default: all registered alternative jobs.")
    manifest_options = parser.add_mutually_exclusive_group()
    manifest_options.add_argument("--require-manifest", action="store_true", help="Fail if final MANIFEST.json is absent")
    manifest_options.add_argument("--geometry-only", action="store_true",
                                  help="Explicitly skip a stale transfer manifest while checking a deliberate working revision")
    args = parser.parse_args()
    root = args.root.resolve()
    manifest = ({"status": "SKIPPED", "message": "Manifest deliberately not checked (--geometry-only); no transfer-integrity claim.",
                 "checked_files": 0} if args.geometry_only else verify_manifest(root))
    require(not args.require_manifest or manifest["status"] == "PASS", "Final manifest is required")
    registered = registered_plan_paths(root)
    if args.plan:
        selected = [safe_path(root, path.relative_to(root) if path.is_absolute() else path)
                    for path in args.plan]
        require(len(selected) == len(set(selected)), "Duplicate requested print plan")
        require(set(selected) <= set(registered), "Requested plan is not registered in plans/layout_plans.json")
    else:
        selected = registered
    # Enforce the complete explicitly known file inventory, even when one job
    # is selected for geometry verification. Default verification checks both.
    expected_names = set()
    for path in registered:
        plan, _ = load_inventory(root, path)
        for plate in plan["plates"]:
            filename = plate["id"] + ".geometry-only.3mf"
            safe_path(root, "layouts/" + filename)
            require(filename not in expected_names, "Registered plans must have distinct layout filenames")
            expected_names.add(filename)
    require({file.name for file in (root / "layouts").iterdir() if file.is_file() and file.suffix.lower() == ".3mf"} == expected_names,
            "Unexpected or missing 3MF layout file")
    jobs = [verify_plan(root, path) for path in selected]
    layouts = [dict(layout, plan=job["plan"]) for job in jobs for layout in job["layouts"]]
    print(json.dumps({
        "status": ("PASS: hash/geometry checks only" if manifest["status"] == "PASS" else
                   "PASS_GEOMETRY: manifest explicitly skipped" if manifest["status"] == "SKIPPED" else
                   "PASS_GEOMETRY: manifest not present"),
        "manifest": manifest,
        "registered_plans": [path.relative_to(root).as_posix() for path in registered],
        "all_registered_plans_checked": set(selected) == set(registered),
        "known_layout_inventory_pass": True,
        "known_layout_files": sorted(expected_names),
        "plans": jobs,
        "layouts": layouts,
        "total_build_instances_across_selected_alternative_jobs": sum(job["total_build_instances"] for job in jobs),
        "job_selection": "Choose one job for a build. Complete-build and upgrade plates are alternatives, not cumulative requirements.",
        "machine_settings_or_gcode_in_layouts": False,
        "limitations": "This verifier performs file/mesh/layout checks, not physical or clinical tests; physical V2–V4 prototyping is documented in testing_status.json. No general self-intersection proof."
    }, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print("VERIFICATION FAILED: %s" % error, file=sys.stderr)
        raise SystemExit(1)
