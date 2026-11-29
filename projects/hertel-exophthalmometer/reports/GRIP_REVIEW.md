# V3.5 clamp-grip review — retained earlier increment

**Scope note:** This review records the initial grip-only V3.5 release. The clamp mesh is unchanged in the later lateral-fit update. Statements below about the other seven meshes and unchanged guide parameters describe the earlier baseline; current head changes are documented in `LATERAL_FIT_REVIEW.md`.

Date: 29 November 2026. Scope: the two clamp thumb screws and removal of the shortened fit fixture. This is a targeted independent source/mesh review, not a physical grip test.

**Result: the requested change is confined to recessed texture on the clamp-knob sidewall. No change to the functional screw dimensions or other retained parts was found.** The new pattern is suitable for the next printed comparison; its actual grip, comfort and surface quality remain to be assessed after printing.

## Texture and unchanged functional geometry

The clamp uses 18 rounded helical recesses in each direction, crossing to create a visibly coarse diamond grip. The cutter radius is 0.70 mm, centred at radius 7.45 mm. Its nominal maximum radial depth is 0.75 mm. The new texture is subtracted from the existing knob shape and is restricted to the sidewall, with the original flat faces and chamfer bands preserved. The old shallow scallops remain part of the underlying shape.

The nominal knob dimensions remain **15 mm diameter × 4 mm height**, with **19 mm total screw height**. The custom right-handed Ø10 thread, 2-mm pitch, thread length, lead-ins and broad rail-contact tip are unchanged. Both female-clearance parameters remain 0.50 mm diametral, as preferred in the user's physical V3 coupon feedback.

A full module comparison found only two additions (`clamp_grip` and `clamp_knurl_cut_mask`), removal of `fit_fixture`, and replacement of the grip call inside `clamp_screw_shape`; the other 28 common modules are unchanged. The shared `grip()` module is unchanged and still supplies the end-stop screw. Only the clamp-screw call uses the new `clamp_grip()` module. The active `fit_fixture()` module, its export selector and its STL are absent.

## Independent comparisons

The retained V03 package was the comparison source. Canonical triangle comparison ignores file ordering and face starting vertex, but compares coordinates exactly. It does not use a distance tolerance or repair the meshes.

| Check | Result |
|---|---|
| Clamp STL bounds | Exactly unchanged: X/Y −7.466044903 to +7.466044903 mm; Z 0 to 19 mm |
| Surface wholly above knob, Z > 4.0001 mm | All 10,014 triangle coordinate sets identical |
| Flat print-bed face, Z = 0 mm | All 62 triangle coordinate sets identical |
| Flat shaft-side/bearing face, Z = 4 mm | All 237 triangle coordinate sets identical |
| Existing global CAD parameter values | All unchanged |
| Other existing CAD modules | 28 unchanged; the only changed common module replaces the clamp grip call |
| Thread generation, clamp print transform, end-stop shape/print transform | Source modules unchanged |
| Printed-thread library | Byte-identical |
| Seven other active STL types | Byte-identical, including end-stop screw |
| Knob source construction | Removal only from the original grip; no outward material added |

The final clamp mesh has **36,026 triangles**. Its volume is **1618.713901 mm³**, compared with **1662.300469 mm³** for V03, reflecting material removed from the grip. These are solid CAD volumes, not sliced filament estimates.

The independent comparison establishes unchanged shaft/tip surfaces and bearing faces. Confinement of the remaining change follows the explicit sidewall subtraction mask in the source and the changed-region checks in `GRIP_CHANGE_QA.json`. The source's removal-only construction cannot introduce new positive-volume interference with neighbouring parts. It is not a mechanical strength test.

## Print-oriented assessment

The rendered final mesh shows a continuous textured band with broad visible diamond crests tied into the solid knob core. No separate decorative posts or floating texture pieces are added. The intended printing orientation remains knob down and shaft up, matching V03.

The nominal 45-degree description applies to the helical groove course around the rim. It is not a claim that every groove surface or fade meets a 45-degree overhang rule. In particular, each 0.35-mm axial fade closes a nominal 0.85-mm radial mask span. These short recessed ceilings should be inspected in the normal sliced preview; their finish and support-free behaviour have not been printed here. The change does not by itself justify automatically reducing the user's successful layer height or changing the established material/process.

The end-stop screw is deliberately unchanged. The six-bore thread-fit block is also unchanged. The removed shortened head fixture is not needed for assembly. Current plate quantity/placement evidence belongs to `LAYOUT_QA.json`.

## Visual evidence

`../design/Hertel_V03_5_Grip_Comparison.png` compares the actual V03 and final V3.5 clamp STLs using identical orthographic camera, lighting, scale and illustrative colour. The view is intentionally a knob close-up, so the unchanged shaft is cropped. No mesh smoothing, bevel modifier, subdivision or image-generation substitution is used.

## Fingerprints

- V03 clamp STL SHA-256: `e6fcab97b0530c2b395bcf04a5415dc68ee35c707761dbbe9f5d4443f8579714`
- V3.5 clamp STL SHA-256: `6ebb808cfabe5308876d5315a5c6e44afdd3ac13e07659368a9324f13b97e2a7`
- Unchanged end-stop STL SHA-256: `3c476dc1124c6cd2cb68534313027b7c3eb41a770b21df15406f9781e5bcf72a`

No printer actions or additional optical/thread-motion test campaigns were performed for this review.
