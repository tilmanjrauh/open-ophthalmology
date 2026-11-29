# Printing and fabrication

V2–V4 were physically prototyped and tested by the project owner, and the resulting observations informed the current design. The published package contains the geometry and reported development findings. It does not yet contain a fully documented, transferable material/process qualification or clinical validation. See [Testing and validation](TESTING_AND_VALIDATION.md).

## Choose the required set

**Existing V3 instrument:** open [V04_mirror_caps_upgrade.geometry-only.3mf](layouts/V04_mirror_caps_upgrade.geometry-only.3mf). It contains eight objects: both sliding heads, both screw-retained caps and four identical cap screws. Reuse the rail, both existing head clamps and the end stop. The supplied arrangement is intended for one by-layer job on the project's nominal 270 × 270-mm U1 planning bed.

**Complete new build:** open [V04_complete_build.geometry-only.3mf](layouts/V04_complete_build.geometry-only.3mf). This alternative plate contains all 12 pieces listed in [BOM.md](BOM.md): the eight head/cap pieces plus one rail, two clamp screws and one end-stop screw. Choose this plate or the upgrade plate according to the build; do not print both for one instrument. The complete-build arrangement uses the same frozen V04 source meshes. If arranging the individual files differently, preserve their authored orientations and verify the actual machine's available area. The rail is 244 mm long; it has not been split into shorter sections in the supplied design.

**Optional snap build:** use the four `_snap` files as a matched set in place of the default heads/caps, omit the four cap screws, and include the rail, two clamps and end stop. Keep this alternative separate from the default screw-cap layout.

The source inventory contains 13 unique STL types because it includes these optional parts and references. Do not interpret every file in the STL directory as a required part for one instrument. The obsolete short-stemmed fit fixture is absent.

## Geometry files and scale

Both alternative 3MF files record geometry in millimetres and retain separate build items. Neither contains a verified U1 material profile or G-code. Import at **100% scale** and apply the actual printer, nozzle, plate and material configuration in the local slicer. Check any generated brim, support, prime structure and machine keep-out before exporting the job.

STL does not carry the same explicit unit metadata; interpret the individual STLs as millimetres. Do not globally scale the model to adjust a thread or guide. In an edited working copy, change the relevant CAD parameter, document the reason, regenerate the affected parts and retain the original reference files.

The 3MF builder preserves source-local mesh vertices and applies build translations. This preserves the small thread-root triangles without baking large plate offsets into binary-STL coordinates. Current digital checks and their scope are recorded in [LAYOUT_QA.json](reports/LAYOUT_QA.json) and the [export record](design/stl/EXPORT_RECORD.json).

## Keep the supplied orientations

| Part | Bed orientation | Toolpath features to inspect |
|---|---|---|
| Default and snap heads | Broad base down | Rail-passage bridge, film slots, upright clamp bore; default heads also have upright blind cap bores |
| Default and snap caps | External roof down; mirror recess up | Recess boundary, post seating faces, plain screw holes or snap socket details |
| All printed screws | Knob down; shaft up | First-layer knob face, shaft connection, thread starts and crests |
| Rail | Long flat lower face down | Straight guide surfaces, integrated end stop and upright stop-thread bore |
| Optional thread-fit block | Flat underside down; bores up | Labels and the six thread entries |

The exported left head already has its own right-handed bores. **Do not mirror the right STL to create it.** Do not mirror screws, flip caps again, or apply automatic mesh smoothing that changes the thread or grip. The manufacturing selectors in [hertel_bench_v04.scad](design/cad/hertel_bench_v04.scad) already encode print orientation. The `assembly`, `exploded` and corresponding snap previews include illustrative optical media; use the manufacturing selectors or supplied STLs for printing, not those combined previews.

No support is intended inside functional threads, film slots or mirror seats. Inspect the actual slice rather than assuming every printer/material combination handles a feature identically. Keep any process-specific local support away from the mating surfaces. Print the supplied multi-object arrangement by layer.

## Process information that is known and missing

| Field | Published status |
|---|---|
| Development printer | Snapmaker U1 project |
| Reported physical history | V2–V4 printed and physically tested; feedback informed design revisions |
| D10/D8 fit comparison | 0.35-mm allowance reported too tight, 0.50 best, 0.65 too loose |
| Current female allowance | 0.50 mm diametral for the D10 clamp, D8 stop and D6 cap threads |
| Exact material formulation/brand | Not supplied in the available build record |
| Nozzle diameter, layer schedule, walls, infill and cooling | No complete qualified parameter set supplied in this release |
| Material drying/conditioning, repeat count and printer calibration record | Not supplied |
| Reusable machine profile or G-code | Not included in the geometry package |

For the project owner's next print, the established successful process is the starting point. For a new builder, record the actual selected configuration and evaluate its result rather than treating an unrecorded setup as a validated preset. A carbon-fibre-reinforced PLA formulation was considered during concept development; the available record does not establish it as the tested material or the best material for this design.

The knob texture does not require a blanket reduction in layer height. The development preference was for stable printing rather than introducing very fine layers automatically. Select the schedule by the actual feature/toolpath requirements and retain the configuration with the physical result.

## Fits to preserve

The current guide opening is **12.30 mm horizontally × 8.60 mm vertically** around the **12 × 8-mm rail**. This is 0.15-mm clearance per side in Y and 0.30 mm per side in Z. The reduced Y allowance came from reported horizontal play after clamping; the good vertical fit was retained. These are nominal CAD allowances, not measured printed gaps or a zero-play specification.

All screw allowances are **diametral**: 0.50 mm means the female thread geometry is enlarged by 0.50 mm in diameter, equivalent to a nominal 0.25-mm radial offset. The three sizes share the custom 2-mm pitch but have different shafts, knobs and functions. They are not standard metric fastener replacements.

The existing fit block records D10/D8 comparisons. The user's latest statement establishes physical V2–V4 development, but no separate quantitative D6 fit series or torque rating is supplied. Keep any new D6 observations with the specific printer/process and do not reinterpret the old coupon as a D6 test.

## Post-print checks and record

Check that cap holes, blind-thread entrances, film slots and the rail passage are open. Start screws by hand on empty holders, seat the cap against both posts and check that neither screw bottoms while the cap is loose. Confirm free sliding with the head clamps released, then consistent locking and release. Complete the optical-media installation steps in [Build guide](BUILD_GUIDE.md).

Record the actual material/process, printed version/file identifiers, any dimensional adjustments, repeat cycles and observations. A failure report should identify the affected part and location rather than inferring a cause from the design version alone. The [physical test log](reports/PHYSICAL_TEST_LOG_TEMPLATE.md) can be adapted for each build; the public testing-status document takes precedence over old authoring-time status text retained as historical evidence.
