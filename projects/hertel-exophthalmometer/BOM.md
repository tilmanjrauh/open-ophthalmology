# Bill of materials

This is the V04 screw-cap configuration of the Hertel-principle prototype. The project owner reports physical printing, assembly and testing through V2–V4, with that feedback driving the revisions. Clinical validation has not yet been performed. The detailed scope of the evidence is in [Testing and validation](TESTING_AND_VALIDATION.md).

## Printed parts

The complete screw-cap instrument uses **12 printed pieces from eight STL types**. An existing V3 instrument needs **eight replacement pieces from five types** for the V04 upgrade.

| STL in `design/stl/` | Complete new build | V3-to-V04 upgrade | Function |
|---|---:|---:|---|
| `right_head.stl` | 1 | 1 | Sliding mirror/film head with tightened lateral guide and two cap-thread bores |
| `left_head.stl` | 1 | 1 | Opposite head, with independently cut right-handed threads |
| `right_cap.stl` | 1 | 1 | Screw-fastened mirror cover |
| `left_cap.stl` | 1 | 1 | Opposite screw-fastened cover |
| `mirror_cap_screw.stl` | 4 | 4 | Two identical screws per mirror cover; normal shallow scalloped grip |
| `rail.stl` | 1 | Reuse 1 | Common 244-mm rail with an integrated fixed stop at one end |
| `clamp_screw.stl` | 2 | Reuse 2 | Vertical head clamps; supplied reference has the V3.5 grippy knob |
| `end_stop_screw.stl` | 1 | Reuse 1 | Removable stop at the other end of the rail |
| **Total newly printed pieces** | **12** | **8** | |

Original V3 clamp screws and the supplied V3.5 grippy variant have the same functional shaft, thread, pressure-tip and bearing geometry. Existing V3 screws can therefore be retained for the upgrade. The end-stop geometry is unchanged. Choose one alternative job: the [complete-build plate](layouts/V04_complete_build.geometry-only.3mf) contains all 12 pieces, while the [upgrade plate](layouts/V04_mirror_caps_upgrade.geometry-only.3mf) contains only the eight replacement pieces. Do not print both plates for one instrument. See [Printing](PRINTING.md) for preparation.

All screws are project-specific printed threads. They are not interchangeable with standard metal M6, M8 or M10 fasteners. The three thread sizes use a 2-mm pitch and 0.50-mm diametral female allowance in the current CAD.

| Screw type | Nominal thread diameter | Grip | Supplied quantity |
|---|---:|---|---:|
| Mirror-cap screw | 6 mm | Original shallow scalloping, nominal Ø10 × 3-mm knob | 4 |
| Head-clamp screw | 10 mm | Coarse crossed grip, nominal Ø15 × 4-mm knob | 2 |
| End-stop screw | 8 mm | Original shallow scalloping, nominal Ø16 × 4-mm knob | 1 |

Dimensions and current mesh identities are recorded in the [CAD](design/cad/hertel_bench_v04.scad), [export record](design/stl/EXPORT_RECORD.json) and [mesh QA](design/cad/mesh_qa.json).

## Optical and printing materials

| Item | Quantity | Design requirement |
|---|---:|---|
| First-surface mirrors | 2 | Nominal 50-mm tangential length × 35-mm height × 3-mm substrate thickness; reflective coating must face the intended target/observer side |
| Transparent printable film | Enough for two front strips, two mirror-scale strips and control prints | Compatible with the actual printing process; front strips must remain transparent; actual thickness and marking-plane position must be recorded |
| Front comparison scales | 2 finished strips | Nominal 42 × 8 mm; 30-mm span between the 0 and 30 marks |
| Mirror scales | 2 finished strips | Nominal 50 × 6 mm; 42.426407-mm span between the 0 and 30 marks |
| FDM filament | From the chosen slicer's estimate | Exact formulation and qualified production settings are not recorded in this release; see [Printing](PRINTING.md) |

No purchased screws, nuts, threaded inserts or bearings are required by this design. A household back-surface mirror is not the specified first-surface optical component. The mirror-scale mounting method and its offset from the coating plane must be established and recorded for the actual assembly; the artwork alone does not establish that geometry. See [Design and datums](DESIGN_AND_DATUMS.md).

The previous design references were [Edmund Optics #48-450](https://www.edmundoptics.de/p/35-x-50mm-enhanced-aluminum-4-6lambda-mirror/8696/) for the nominal mirror and [Avery Zweckform 3552](https://www.avery-zweckform.com/produkt/overheadfolien-3552) as an example of printable film. These links identify the parts considered during development. This documentation does not make a current availability, price or equivalent-product claim. Confirm the dimensions and process compatibility of any chosen supply.

## Optional and historical parts

| Part or set | Purpose | Default build? |
|---|---|---|
| `right_head_snap.stl`, `left_head_snap.stl`, `right_cap_snap.stl`, `left_cap_snap.stl` | Matched optional snap-cap system retained from the latest V3.5 geometry | No |
| `thread_fit_block.stl` | Existing six-hole D10/D8 comparison block with 0.35/0.50/0.65 labels | No |
| `mirror_shim` CAD selector | Source-only 12 × 3-mm shim, default thickness 0.4 mm, for a measured local fit adjustment | No |

The optional snap heads must be used with the corresponding snap caps. Do not mix the retention systems. A complete snap-configured instrument uses eight printed pieces: two snap heads, two snap caps, the rail, two clamps and the end stop. It does not use the four D6 cap screws.

The D10/D8 fit block is not a D6 cap-thread coupon. The short-stemmed fit fixture from earlier development is removed and is not part of any current build.

## Useful workshop equipment

A slicer and FDM printer, a suitable film printer and cutter, an independent dimensional measuring tool, and a controlled target/fixture are useful for fabrication and checks. These are workshop resources, not incorporated components. Measuring equipment and methods should be described in a build record rather than assumed from nominal CAD dimensions.
