# Portable geometry pipeline — V04 mirror-cap upgrade

Two alternative single-plate files are supplied: `layouts/V04_complete_build.geometry-only.3mf` contains all **twelve assembly pieces** for a new instrument; `layouts/V04_mirror_caps_upgrade.geometry-only.3mf` contains **eight replacement pieces** when reusing the V3 rail, two clamp screws and end stop. Each 3MF supplies geometry and placement; select the actual U1 profile and slice the chosen job locally.

## Two alternative one-plate jobs

`plans/layout_plans.json` explicitly registers the two supplied jobs:

| Plan | Layout | Assembly pieces |
|---|---|---:|
| `plans/print_plan.json` | `layouts/V04_mirror_caps_upgrade.geometry-only.3mf` | 8; reuse rail, clamps and end stop |
| `plans/print_plan_complete.json` | `layouts/V04_complete_build.geometry-only.3mf` | 12; complete new build |

Choose one job for an instrument. Neither plate contains a coupon, fit fixture or optional snap set. Both use the same frozen V04 source meshes. The upgrade 3MF is retained byte-for-byte. The complete-build plan sets `layout_qa_report` to `reports/COMPLETE_LAYOUT_QA.json`, so its generation leaves the earlier upgrade report in place.

The default verifier checks **both registered alternatives**, reports their counts separately and rejects extra or missing 3MFs. `--plan plans/print_plan_complete.json` selects one job for geometry checks while still enforcing the registered two-file layout inventory. This selection is not a claim that the unselected job was rechecked.

To regenerate only the complete-build arrangement, then check both jobs:

```sh
python3 scripts/build_layouts.py --plan plans/print_plan_complete.json
python3 scripts/verify_package.py --geometry-only
```

## Source inventory and default print quantities

The checked source inventory contains **13 unique STL types**. Five types supply the requested upgrade plate. Four optional snap types preserve the latest V3.5 head/cap geometry, and four reference types preserve the rail, grippy clamp screw, end-stop screw and D10/D8 thread-fit block. Optional and reference types have `quantity_total: 0` in this upgrade plan. They remain checked source files but generate no default plate objects.

| Source role | Unique types | Default plate pieces |
| --- | ---: | ---: |
| New screw-cap heads, caps and cap screw | 5 | 8 |
| Optional matched snap heads and caps | 4 | 0 |
| Existing rail, clamp, end-stop and thread block | 4 | 0 |
| **Total** | **13** | **8** |

The short-stem fit fixture remains removed. The thread-fit block is a reference from the previous D10/D8 fitting exercise; it is not a new D6 cap-screw coupon. `mirror_shim` remains a source-only selector for measured-fit use.

`design/stl/EXPORT_RECORD.json` distinguishes five new exports from eight meshes copied byte-for-byte from the latest V3.5 release. The four snap meshes only receive `_snap` filenames. Their matched heads and caps must be used together. The main CAD is `design/cad/hertel_bench_v04.scad`; its declared dependency is the unchanged `printed_threads.scad`. Current source and STL identities are frozen in `design/cad/mesh_qa.json`.

The revised guides retain **0.15 mm Y clearance per side** and **0.30 mm Z clearance per side**, giving a nominal **12.30 × 8.60-mm opening** around the unchanged 12 × 8-mm rail. The new cap screws use the normal shallow scalloped grip and **0.50-mm diametral female thread allowance**. That allowance follows the user's earlier D10/D8 coupon preference; each new build should check D6 fit with its actual material and process. Physical development and testing through V2–V4 are documented in `../TESTING_AND_VALIDATION.md`.

## Verify the delivered package

From the extracted package directory:

```sh
python3 scripts/verify_package.py --require-manifest
```

This read-only check validates the complete manifest, exact source STL inventory, frozen CAD/dependency/STL hashes, export-record source identity, closed single-shell source meshes, quantities, minimal core 3MF payload, local mesh preservation, translation-only placements and nominal bed reservations. Extra STL types, unregistered 3MF layouts, or embedded machine settings are rejected. Both registered alternative jobs are verified by default. The zero-quantity references must still match their recorded hashes.

The transfer manifest describes the delivered files exactly. Preserve an unchanged extracted copy when developing a revision; new geometry needs a newly reviewed reference and manifest.

## Inspect or deliberately regenerate geometry

Python 3.9 or newer is required. The layout builder and portable verifier use the standard library. If installed, lib3mf supplies independent source-mesh checks and strict 3MF readback. OpenSCAD is needed only for re-exporting.

```sh
python3 scripts/check_meshes.py
```

The checker accepts binary or ASCII STL and checks finite coordinates, closed oriented edges, one shell, positive volume, duplicate/degenerate faces, the nominal build envelope and declared dimensions. It does not repair, weld approximately, simplify, resize or reorient geometry.

A one-part trial writes to a separate working directory:

```sh
python3 scripts/reexport_stls.py --part mirror_cap_screw --output working/cap_screw_trial
```

For a deliberate complete rebuild of an edited working copy:

```sh
python3 scripts/reexport_stls.py --output design/stl --overwrite
python3 scripts/check_meshes.py --write-reference --overwrite
python3 scripts/build_layouts.py
python3 scripts/build_layouts.py --plan plans/print_plan_complete.json
python3 scripts/verify_package.py --geometry-only
```

Without `--part`, the exporter includes all 13 source types, including zero-quantity references. A complete re-export replaces the mixed provenance record with a new full export record; it does not change the default eight-piece plate. `--part` may be repeated for a working subset. The exporter checks each output before accepting it and aborts if source files change during export. Binary STL is the default. Existing derived files require explicit `--overwrite`.

`--geometry-only` explicitly skips a stale transfer manifest for a working revision and makes no transfer-integrity claim. It cannot be combined with `--require-manifest`. Use the complete manifest check for the final transferred package.

## One-plate import and orientation

Choose `layouts/V04_complete_build.geometry-only.3mf` for a new instrument, or `layouts/V04_mirror_caps_upgrade.geometry-only.3mf` when reusing the rail, clamps and end stop. Import the selected layout at 100% scale as one arrangement and use by-layer printing. Each head rests on its authored base. Both caps are already roof-down with the mirror recess facing up. Each cap screw is already knob-down with its shaft upright. Do not reflect the left head or any screw; each side has correctly handed threaded bores in its own source mesh.

The builder preserves source-local coordinates and applies only standard 3MF build-item translations. Baking bed offsets into float32 mesh vertices can collapse small thread-root faces; this pipeline avoids that operation. It checks source geometry, translations and resulting world-space bounds separately.

The top-view SVG uses conservative XY bounding rectangles, numbered objects and dashed 5-mm reservations. It does not depict the exact silhouettes or generated brim/support geometry. Its PNG is a rendered copy. After changing the plan, regenerate and visually inspect the PNG, for example:

```sh
inkscape layouts/V04_mirror_caps_upgrade.top-view.svg --export-type=png --export-filename=layouts/V04_mirror_caps_upgrade.top-view.png
```

Each arrangement reserves space around its own eight or twelve pieces on the nominal 270 × 270-mm bed. Actual machine keep-outs, brims, supports, tool mapping, seam placement and process settings remain local slicer checks. Geometry verification does not establish physical fit, tightening strength, residual play or measurement accuracy.

See `design/cad/mesh_qa.json` for current source metrics, `reports/LAYOUT_QA.json` for plate placement and strict readback, and `reports/MIRROR_CAP_SCREW_QA.json` plus `reports/MIRROR_CAP_REVIEW.md` for the cap design checks. Earlier grip, lateral-fit and thread reports retain their historical scope.
