# Building the Hertel bench prototype · V05.2

The 6 December 2026 photographs document a printed frame with two heads, marked caps, screws and a graduated rail. The front-film slots appear empty. Mirror installation and optical performance cannot be confirmed from these views. **Bench prototype only. Do not use for patient examination or clinical decisions.**

## Choose one plate

| Layout | Printed pieces | Material components | Use |
| --- | ---: | ---: | --- |
| [Complete build](V05_2_complete_build.multimaterial.3mf) | 12 | 17 | Start here for a new frame |
| [Complete build for Snapmaker U1](U1_complete_marked.3mf) | 12 | 17 | Same frame with Orca object settings and two support enforcers |
| [Upgrade from V04](V05_2_upgrade.multimaterial.3mf) | 5 | 10 | Replace both heads, the rail and both caps. Reuse all seven screws |
| [Caps for V05.1](V05_2_caps_only.multimaterial.3mf) | 2 | 6 | Replace only the two caps |

Each file places its parts on one nominal 270 × 270 mm plate. The 12 pieces are two heads, one rail, two caps, four cap screws, two clamp thumbscrews and one end-stop screw. The heads incorporate rounded R12 corner seats and mirror guards. The female printed threads retain a nominal 0.50 mm diametral allowance. Plain caps, snap variants and the thread coupon are optional STL files outside the plate plans.

## Materials and slicing

| Material | Where it goes | Neutral layout slot | U1 tool |
| --- | --- | ---: | ---: |
| Transparent PLA | Rail and cap bodies | 1 | 2 |
| Black PLA | Ticks, numerals, heads and screws | 2 | 4 |
| Golden-yellow PLA | Both 18 mm reference stripes | 3 | 3 |

On the U1, tool 1 is unused. The U1 layout retains the original build geometry, per-object settings, tool assignments and guide support enforcers. Machine, process and filament profiles, including printer macros, have been removed. Select local profiles, check all assignments and slice again. No printer-ready G-code is included.

1. Keep the two rail volumes together. Each marked cap also stays together as one object with three aligned volumes. If importing STLs, load the matching files as parts of one object at their shared origin. Never centre or drop an inlay separately.
2. Place the heads base down, the caps roof down, the rail bottom down and the screws knob down. The U1 build used 0.4 mm nozzles, 0.20 mm layers and a textured PEI sheet. Print by layer.
3. Check that each guide modifier imports as a **support enforcer**. If the slicer treats either as a solid, switch to the neutral layout and configure supports locally. Preview both guide openings, screw bores, film slots, the rail brim and the actual prime tower. The neutral layouts reserve space for the tower.
4. Inspect the sliced lettering, ticks and yellow stripes at high magnification. Check the print for missing or fused strokes, loose strands, burrs and layer misregistration. Avoid changing scale or altering contact surfaces during cleanup.

## External optics

| Insert | Quantity | Nominal dimensions |
| --- | ---: | --- |
| First-surface mirror | 2 | 50 × 35 × 3 mm |
| Transparent front film | 2 | 42 × 8 mm |
| Mirror-scale strip for bench comparison | 2 | 50 × 6 mm |

Use the [V05.1 scale sheet](Skalenblatt_V05_1.pdf) or the four SVGs. V05.2 retains the V05.1 mirror position. **Replace the V04 mirror artwork** when upgrading, because the mirror shifted along its plane. The front artwork is unchanged. Print the sheet at actual size and measure the 100 mm line and 10 × 10 mm square. Record film thickness, coating position and any adhesive offset.

## Assemble and inspect on the bench

1. Face the rail markings with the integral stop on the left. Slide the CAD `right_head` (HOME) against this stop. Fit `left_head` (BASE) with its pointer window facing the scale. Install the end-stop screw. Seat both heads against the same guide wall before gently tightening their clamps.
2. Fit each mirror in its guarded recess. Pair each cap with the head of the same CAD name. The numbers should read upright from the front and zero should be at the inner end. Engage both screws gently. Check that the cap seats on its shoulders and that glass edges stay enclosed. Stop if the glass binds or protrudes.
3. Fit the front films in their slots and the comparison strips in the lower mirror band. Check handedness, visibility and seating on each side. Inspect the frame again after sliding, clamping and repositioning it.

## What the marks mean

**Rail.** The 0–160 mm graduation marks nominal base separation. With HOME against the stop, read the pointer through the BASE window square on. Reading the nearest carriage edge instead would understate the nominal base by 25 mm. The graduations extend beyond the mechanical travel. No working range has been established.

**Caps.** Both run from 0 to 30 mm with labels every 5 mm. Their directions are opposite. The yellow stripe replaces the 18 mm tick. It marks one reference value. Holding that single pair of references aligned at every target distance would bias the ideal reading toward 18 mm.

On the diagonal cap, the nominal pitch is √2 mm per indicated millimetre. The exposed colour face is recessed 0.2 mm. The tangent coordinate for reading `e` is `u = √2 × (e − 17.1) + 1.8` mm. This compensates for the cap offset in horizontal projection. The cap and front film sit at different heights.

For bench testing, compare corresponding ticks near each known target position with the mirror strip. Vary the viewing angle and reseat the frame between trials. Measure base error, optical bias and repeatability against independent references. Glass retention, contact safety, cleaning, calibration and clinical performance remain unverified.

## Check and regenerate the files

Work from this directory with Python 3.10 or newer. The read-only checks use the standard library. Installing `lib3mf` adds an optional independent readback of the three neutral layouts.

```sh
python -B verify_package.py
python -B check_optics.py
```

The first script checks the CAD and STL identities, mesh topology, plate placement, multipart registration, scale geometry, nominal clearances and artwork. It checks the U1 layout by SHA-256. The second tests the ideal planar mirror model. Neither measures a physical device.

The editable entry point is [hertel_bench_v05_2.scad](hertel_bench_v05_2.scad). Keep all four SCAD files together. The [inventory](inventory.json) lists the 20 manufacturing selectors. Assembly views include simulated optical media. With OpenSCAD installed, export to a new directory outside this one.

```sh
python -B export_parts.py --output ../v052-stls
```

The exporter records any retriangulation of the rail face. For a modified design, place the intended STL files in a separate working copy of this directory. Run `python -B build_plates.py --no-previews` there to rebuild the three neutral layouts from their JSON plans. This does not rebuild the U1 layout. To regenerate the scale sheet, run `make_scale_assets.py` in the working copy with ReportLab and the specified DejaVu Sans fonts. Record new checksums and repeat the relevant tests after changes.
