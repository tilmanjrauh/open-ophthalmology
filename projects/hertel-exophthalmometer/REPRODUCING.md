# Reproducing the source and checks

All dimensions are in millimetres. The CAD design is V04. Its tagged source is [hertel-v0.4.0](https://github.com/tilmanjrauh/open-ophthalmology/tree/hertel-v0.4.0/projects/hertel-exophthalmometer). Source version and physical specimen identity are separate records. The current physical-development statement is in [testing_status.json](testing_status.json).

## Verify a downloaded source package

From this project directory:

```sh
python3 -S scripts/verify_package.py --require-manifest
```

The standard-library verifier checks the project manifest, thirteen source STL types, export provenance, mesh metrics and the two declared alternative layouts. It rejects missing or unexpected source/layout files. It checks file and nominal geometry consistency; it does not run a printer or perform a physical test.

The CAD and all thirteen STLs in this documentation publication are the frozen V04 geometry. The eight-piece upgrade 3MF is also unchanged. The twelve-piece full-build arrangement is new packaging of those same parts, not a new CAD revision. The complete digital reports identify the files used in their checks.

## Tools and dependencies

| Task | Requirement |
|---|---|
| Portable manifest, mesh and layout verification | Python 3.9 or later; standard library |
| Additional independent 3MF checks | Optional `lib3mf`; the recorded checks used 2.5.0 |
| CAD regeneration | OpenSCAD; recorded V04 exports used 2021.01 |
| Scale SVG/PDF regeneration | Python, ReportLab and DejaVu Sans regular/bold fonts |
| Optional older numerical optical/thread probes | Python plus NumPy/SciPy as identified in the supplied scripts |
| CAD illustration reproduction | Blender and Pillow; see the renderer headers and source sidecars |

These are external tools, not bundled dependencies. The recorded versions identify the runs described by the reports; they are not claims that every other version produces byte-identical triangulation. Keep the supplied source and record your environment before changing it.

## Export a part from CAD

Keep `design/cad/hertel_bench_v04.scad` and `printed_threads.scad` together. The manufacturing selectors are:

| Default screw-cap instrument | Optional/reference selectors |
|---|---|
| `right_head`, `left_head`, `right_cap`, `left_cap`, `mirror_cap_screw`, `rail`, `clamp_screw`, `end_stop_screw` | `right_head_snap`, `left_head_snap`, `right_cap_snap`, `left_cap_snap`, `thread_fit_block` |

The `mirror_shim` selector is source-only and requires a measured fit reason. `assembly`, `exploded`, `assembly_snap` and `exploded_snap` contain illustrative optical media; do not slice them as manufacturing parts.

A trial export goes to a separate working directory:

```sh
python3 scripts/reexport_stls.py --part mirror_cap_screw --output working/cap_screw_trial
```

The supplied parts already encode print orientation. The left head's threads are cut independently after reflecting the body; never make it by mirroring a right-head STL. Retain the source-local coordinates and use 3MF placement transforms. Do not globally scale to alter a single fit.

After a deliberate source edit, re-export the affected parts and update provenance, dimensions, QA and manifests together. A new source hash must not silently inherit an old geometry-pass claim. The [pipeline guide](scripts/README.md) describes the exporter and layout builder. Preserve the original release separately.

## Layouts

The [layout-plan registry](plans/layout_plans.json) identifies two alternative jobs. Regenerate the chosen arrangement from its plan:

```sh
python3 scripts/build_layouts.py --plan plans/print_plan.json
python3 scripts/build_layouts.py --plan plans/print_plan_complete.json
```

The first is the eight-piece V3 upgrade; the second is the twelve-piece complete build. They are not two required plates for one instrument. The builder uses the frozen STLs, source-local vertices and translation-only build placements. It does not slice or supply machine parameters.

## Functional scale source

`design/make_scale_assets.py` is the recovered original scale generator from the verified V02 source package. It reproduces the nominal SVG/PDF scale geometry carried into V04. The four SVG outputs were checked against the current distributed SVG files. PDF byte identity is not required: metadata and font/PDF-library versions can affect the container bytes without defining a physical calibration result.

```sh
python3 design/make_scale_assets.py
```

Run regeneration in a working copy. The original script uses `/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf` and the matching bold font; on another operating system, point its `FONT` setting at the equivalent installed fonts. Record that adaptation. The script is supplied unchanged as provenance, and its original V0.1/V01 labels remain intentional. Print artwork at 100%, disable page fitting, and verify the 100-mm line, 10-mm square and scale spans independently.

## Existing engineering checks

The current cap-interface diagnostics are in `reports/mirror_cap_checks.scad`. They include expected empty intersections, intended planar contact and an intentionally wrong-phase positive control. Do not interpret all non-empty output as failure: the expected result is recorded for every case in `reports/MIRROR_CAP_SCREW_QA.json`.

The ideal optical model and older thread probes are preserved for reproduction with their stated limitations. Their numerical results are not physical measurements. Repeating a digital check does not replace the physically informed development history or establish clinical accuracy.
