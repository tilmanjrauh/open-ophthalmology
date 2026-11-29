# V03 printed-thread implementation and digital checks

Date: 28 November 2026. OpenSCAD 2021.01. Scope: authored geometry and exported mesh checks only; no physical print, fit, torque, retention, wear or material qualification.

## Delivered source and freeze

`../../design/cad/printed_threads.scad`

SHA-256: `b1e65407cb5afcf753b13000f93ab8634b815083af650019360dbe3ce907a058`

This is original self-contained OpenSCAD code using built-in geometry and functions. It loads no external thread library or font. There is no top-level manufacturing object. Include it using `use <printed_threads.scad>`.

The main V03 CAD and production package remain the parent agent's responsibility. No main CAD, documentation or production files were edited by the thread-library agent.

## Geometry and API

These are custom printable threads, not ISO M10/M8 replacement specifications.

| Parameter | D10 clamp family | D8 end-stop family |
|---|---:|---:|
| Nominal major diameter | 10 mm | 8 mm |
| Pitch | 2 mm | 2 mm |
| Radial thread depth | 0.75 mm | 0.75 mm |
| Nominal minor diameter | 8.5 mm | 6.5 mm |
| Axial flank angle | 45 degrees | 45 degrees |
| Crest / root flat width | 0.25 / 0.25 mm | 0.25 / 0.25 mm |
| Main-design external thread length checked | 14 mm | 7.6 mm |

The full male body is a closed polyhedron containing its core. There is no detached helical ribbon, coincident internal core surface or separate thread shell. Mesh edges follow the actual helical profile break lines. Additional angular sections capture every intersection with the finite end planes; ends are capped exactly at their specified Z limits. Default angular resolution is 96 segments per turn.

```scad
printed_male_thread(
    d=10, pitch=2, length=8, depth=0.75,
    phase=0, tip_chamfer=undef, segments=96);

printed_female_cutter(
    d=10, pitch=2, length=8, clearance_d=0.50,
    depth=0.75, phase=0, entry_chamfer=0.9,
    entry="both", overcut=0.05, segments=96);
```

The conventional male root is Z=0 and its free tip Z=length. Default male tip chamfer is `depth+0.15` (0.90 mm), with a 45-degree reduction at the +Z end; `tip_chamfer=0` disables it. The main CAD deliberately constructs its own lower-end lead-in for its assembly orientation.

Female `entry` accepts `"both"`, `"root"`, `"tip"` or `"none"`. Female chamfers are 45 degrees, blending from the cutter minor radius into the thread. `overcut` extends both cutter ends while preserving the original global helix phase. Cone facets are staggered half an angular segment relative to the thread, avoiding numerical coincidence of chamfer and crest edges in STL export.

`clearance_d` means **diametral clearance**. It increases every cutter radius by half the supplied value:

| Label | Radial cutter expansion | Nominal radial engagement remaining |
|---|---:|---:|
| 0.35 | 0.175 mm | 0.575 mm |
| 0.50 | 0.250 mm | 0.500 mm |
| 0.65 | 0.325 mm | 0.425 mm |

Those expansions describe radial coordinates, not the shortest normal distance between inclined flanks. The fit candidates are not empirically calibrated printer tolerances.

## Handedness and motion

The crest centre follows `z = pitch*(theta+phase)/360 + k*pitch`. At phase zero it crosses +X at Z equal to an integer number of pitches. All public thread modules are right-handed. A positive rotation `beta` coupled to positive translation `pitch*beta/360` preserves the mating phase. Clockwise rotation viewed from +Z therefore advances the screw toward −Z.

Reflection changes chirality. The main CAD must mirror an unthreaded head and then cut its RH female hole separately. A proper 180-degree rotation used to put a screw's grip on the print bed preserves chirality. The main CAD's phase formula, based on the difference between translated male and female thread origins, is consistent with the library.

## Fit coupons

`printed_thread_fit_dual_block()` generates one connected **80 × 47 × 8 mm** block. It contains D10 and D8 rows, each with three through-bores at 0.35, 0.50 and 0.65 mm diametral clearance. Their local centres are X=0,22,44, with D10 at Y=0 and D8 at Y=25. Body bounds are X=−25…55, Y=−11…36, Z=0…8.

Recessed geometric labels read D10/D8 and 0.35/0.50/0.65. They use connected polygonal digits and a polygonal D, with 0.45 mm nominal strokes and 0.55 mm recesses. There is no `text()` or installed-font dependency. Their physical legibility remains a slicer/print check.

The V03 package can use its actual clamp and end-stop screws as the mating male coupons. **No extra male coupons are required by the proposed package.** Optional standalone helpers exist for isolated development: `printed_thread_fit_male`, `printed_thread_fit_nut`, `printed_thread_fit_set`, `printed_thread_fit_block`, and `printed_thread_fit_dual_set`. The helper set modules render separate printable pieces; they never print a screw occupying a threaded hole.

The block has 8 mm bores. It checks local thread fit; the actual head and rail must still establish full engagement, seat position, clamp travel and usable retention.

## Verification performed

This folder retains the final probe definitions, recorded numerical results and checker, without development STL files. `cases.json` records the source paths, original export formats and frozen library hash. `run_probes.py` can reproduce the checks into `working/thread_probe_run/`; see `README.md`. `check_thread_meshes.py` reads STL directly, deduplicates exact coordinates and checks edge incidence, winding, zero-area triangles, connected components, Euler characteristic and signed volume. The recorded numerical results are in `mesh_checks.json`.

Nineteen exported checks passed. The primary cases use binary STL. The final source passed rendering without OpenSCAD warnings/errors in the checked cases.

| Check | Result |
|---|---|
| D10, length 14, raw finite thread | One closed component; Euler 2; correct 10 × 10 × 14 mm bounds |
| D8, length 7.6, phase 37 degrees | One closed component; Euler 2; noninteger finite end and nonzero phase valid |
| D8 female cutter, length 7.6 and phase 37 | One closed component; entry chamfers and overcut valid |
| Dual-size fit block | One component; Euler −10, consistent with six through-holes; 32,020 triangles |
| D10 and D8, all three clearances | Zero material interference at matching phase |
| D10 and D8, 67- and 137-degree rotation with matching axial advance | Zero material interference at the tightest 0.35 mm diametral clearance |
| Deliberately incorrect 180-degree rotation without axial advance | Positive interference: about 19.58 mm³ for D10 and 15.49 mm³ for D8 |
| Standalone male/core/grip union and female nut subtraction | Closed, connected solids |

Boolean compatibility tests include a separate 1 mm³ anchor cube to make a genuinely empty intersection exportable. Passing tests contain only that exact cube, with no thread-interference component. The intentional wrong-phase cases demonstrate that the nominal clearance has not erased the thread engagement.

All checked final meshes had **zero boundary/nonmanifold edges, zero inconsistent edges and zero degenerate triangles**. No automatic mesh repair or face deletion was used.

The raw D10 lower-flank facets were 45.014–45.165 degrees to the XY build plane; D8 facets were 45.032–45.240 degrees. The small difference from the 45-degree axial profile comes from the helix and planar facet approximation. The truncated profile has no thin horizontal knife-edge ridge. These measurements support the chosen vertical-axis print geometry; they do not prove support-free production or material strength.

## Remaining physical work

Select a fit using the actual material, nozzle and process. Check hand engagement, release, repeated operation, seating and loaded drift on the real heads and rail. Preserve the diameter/radius distinction when adjusting fits. Full assemblies must be checked after any clearance change; digital thread compatibility alone does not establish safe clamp force or resistance to creep.

## Primary implementation reference

OpenSCAD's own language manual documents `polyhedron()` winding and closed geometry. The implementation follows its clockwise-from-outside convention:

https://files.openscad.org/documentation/manual/The_OpenSCAD_Language.html

All fit values, coupon dimensions and manufacturing conclusions above are original engineering choices or measurements from these digital tests, not performance specifications attributed to that manual.
