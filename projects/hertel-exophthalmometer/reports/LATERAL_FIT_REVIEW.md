# V3.5 lateral-guide review

Date: 29 November 2026. Scope: the horizontal-only guide change in the two mirror/film heads. The preceding grip-only V3.5 release is the comparison baseline.

**Result:** the new meshes implement the intended Y-wall adjustment while preserving vertical fit and the other head features. The selected clearance is a reasonable empirical next iteration from the user's reported play; it does not establish zero play or improved measurement accuracy before a physical comparison.

## Dimensions and mechanism

X is travel along the shaft and base adjustment. Y is front/back across the rail. Z is vertical.

| Dimension | Before | Updated |
|---|---:|---:|
| Horizontal clearance per side, nominal | 0.30 mm | 0.15 mm |
| Total nominal horizontal clearance | 0.60 mm | 0.30 mm |
| Horizontal opening around the 12-mm rail | 12.60 mm | 12.30 mm |
| Vertical clearance parameter per side | 0.30 mm | 0.30 mm |
| Vertical opening around the 8-mm rail | 8.60 mm | 8.60 mm |
| Guide floor / roof, Z | 2.00 / 10.60 mm | Unchanged |
| Guide rear / front, Y | 38.70 / 51.30 mm | 38.85 / 51.15 mm |

The V3/V3.5 screw presses vertically. It does not reproduce the V2 wedge's lateral seating action. The smaller Y gap reduces the geometric freedom for lateral motion and yaw, but positive clearance remains. Clamping friction, printed flatness and surface finish also affect observed movement. No measured printed gap or defined load/displacement test was supplied by the user.

The new independent parameters prevent future horizontal tuning from inadvertently changing the successful vertical fit. The actual rail, grippy screws, end stop, caps and thread block remain unchanged. The screw-thread allowance remains 0.50 mm diametral and is a separate setting from the rail-guide clearance.

## Direct geometry evidence

The independent comparison confirmed that moving only the eight vertices on the two inner Y planes reproduces every one of the 10,986 triangles of each new head exactly. No other vertex coordinate or triangulation changes. Every Z coordinate, outer bound, thread surface, mirror/cap seat, film support and contact feature is preserved. Head mesh volume increases by approximately 150.9277 mm³, consistent with the two added wall strips at exported precision.

All six other manufacturing STL types and the thread library match the preceding V3.5 files byte-for-byte. The exported heads are closed, oriented, single-shell solids with zero duplicate or degenerate triangles and passing lib3mf checks.

Separate nominal CAD interface checks recorded in `LATERAL_FIT_CHANGE_QA.json` show empty head/rail and head/clamp intersections on both sides. Clamp/rail contact is the intended planar 7.5-mm-diameter tip at Z=10, with zero positive intersection volume.

An optional Boolean subtraction of imported STL solids encountered a CGAL assertion and produced an invalid fallback shape. That output was discarded and is **not** counted as a passed check. The exact triangle remapping, source wall construction and volume comparison provide the confinement evidence; they do not rely on that unusable calculation. No retry or mesh repair was used to hide it.

## Assembly coordinates and illustration

Manual rear seating moves the unchanged rail's assembly Y translation from 38.70 to 38.85 mm. Floor seating remains Z=2. The optical/contact features themselves do not move within either head. The renderer and current optional rear-seated probes use the new translation.

`design/Hertel_V03_5_Lateral_Fit.png` is a dimensioned schematic of the nominal Y–Z channel section. It shows the rail centred in Y and resting on the floor in Z. In actual rear-seated use, the total Y gap lies at the opposite wall. The housing outline is schematic; the stated openings and gaps are to scale. The graphic was visually inspected.

## Practical next check

Using the same printed rail and successful material/process, check both revised heads for smooth sliding at several working positions. Tighten with the same comfortable finger force and compare gentle alternating front/back loading at a consistent point on the film holder. Record residual translation/yaw, binding, damage, observation method and process settings. Avoid judging the fit only at one position or by using more torque. No arbitrary displacement or clinical acceptance threshold is assigned here.
