# V04 build and assembly guide

The current default is a screw-retained mirror-cap design. The project owner has physically prototyped and tested the V2–V4 development sequence; the design incorporates observations from those prints. It has not yet been clinically validated. This guide describes fabrication, assembly and bench inspection, while [Testing and validation](TESTING_AND_VALIDATION.md) separates the available evidence from performance work still to be documented.

## 1. Select parts for the build

Use [BOM.md](BOM.md) to select one configuration. A new screw-cap instrument needs the 12 printed pieces in the [complete-build plate](layouts/V04_complete_build.geometry-only.3mf). A V3 upgrade needs only the eight pieces in the [upgrade plate](layouts/V04_mirror_caps_upgrade.geometry-only.3mf): left/right heads, left/right caps and four cap screws. Reuse the existing V3 rail, two clamp screws and end-stop screw. Either original V3 clamp knobs or the V3.5 grippy version can be retained because their functional interfaces match.

The part names `right` and `left` identify the CAD sides. Use the supplied files and assembly view to identify them; do not generate a side by reflecting a threaded STL. Each head holds one mirror and one front comparison strip.

Follow [Printing](PRINTING.md) for scale, orientations and process records. Keep the optional `_snap` parts out of the screw-cap set. The snap option requires its own matched heads and caps.

## 2. Inspect and test the empty mechanism

Before fitting optical media, check the rail passage, film slots, screw entries and cap holes for obstructing print defects. Inspect the contact surfaces and supports for damage. The cap screws are the four identical, smaller screws with the normal shallow grip; do not substitute a clamp or end-stop screw.

Place each cap on its matching empty head. Pass two cap screws through its plain clearance holes and start them by hand in the post bores. Alternate gently between the two until the cap sits flat on both post shoulders. If a screw stops while the cap remains loose, inspect the entry, thread fit and screw length before applying more force.

The nominal fastening stack is an 11-mm shaft through a 4-mm cap, inserting 7 mm below the post shoulder. The screw tip has a 1-mm margin above the blind-hole floor. The nominal cap/thread dimensions and the recorded digital contact checks are in [MIRROR_CAP_SCREW_QA.json](reports/MIRROR_CAP_SCREW_QA.json). These dimensions are assembly targets, not a tightening-torque rating.

For a new build, retract the two head-clamp screws and slide the heads onto the rail from its removable-stop end. For an upgrade, remove the old end-stop screw, exchange the heads, and reuse the same rail and clamps. Install or reinstall the end-stop screw until its knob seats on the rail. The stop is normally left installed during use; it does not need the aggressive clamp-grip texture.

Check free travel with the clamps released. The vertical clamp presses the rail against the guide floor. Seat each head consistently against the same rear guide wall while tightening; the vertical screw does not automatically provide lateral preload. Check release and relocking at several positions, recording residual movement or binding.

## 3. Check mirror seating and cap clearance

The design uses two nominal **50 × 35 × 3-mm first-surface mirrors**. The 50-mm dimension runs along the diagonal mirror seat and the 35-mm dimension is vertical. Before inserting a real mirror, an appropriate full-height dummy can help check seating and cap clearance without exposing the optical surface to handling.

The mirror bottom is nominally Z15 and its top Z50. The cap seats on the posts at Z49 and has an internal ceiling at Z50.8. The resulting nominal 0.8-mm headroom must be checked against the actual mirror, print and any added media. The cap should retain the mirror while seating on the posts, without pressing against or flexing onto the glass.

Orient the first reflective surface toward the target/observer side. In the right-head coordinate system that is the `x − y < 5` side; the substrate extends toward `x − y > 5`. Reflect the non-threaded geometry for the opposite side. A mirror's rear surface or substrate midpoint is not the intended optical reference.

The pocket has 3.8-mm nominal width normal to the mirror around a nominal 3-mm substrate. Consequently, the CAD fit alone does not force the coating into the exact nominal plane. Determine where the actual seated mirror lies, prevent movement that changes that position, and document any measured packing or mounting adjustment. The optional source-only shim is a fitting aid, not an already calibrated mirror-location system. See [Design and datums](DESIGN_AND_DATUMS.md).

Install the caps with finger-operated screws after checking the mirror's location and headroom. Confirm both cap ends are seated and the mirror remains stable. Inspect the post mouths and bosses after assembly; record any deformation or damage.

## 4. Print and check the scales

The supplied [scale PDF](design/scales/Skalenblatt_V01.pdf) and [SVG artwork](design/scales/) retain their original V01 filenames as provenance. Their dimensions remain applicable to the unchanged V04 optical layout. They are nominal project scales, not a calibration certificate or manufacturer-supplied mirror accessory.

Print at **actual size / 100%**, with page fitting disabled. Check the PDF's **100-mm control line** and **10 × 10-mm square** using an independent dimensional instrument. Also check the active scale spans, because a page can distort differently along different directions.

| Scale | Finished artwork size | Physical tick spacing | Span from 0 to 30 |
|---|---:|---:|---:|
| Front comparison strip | 42 × 8 mm | 1 mm | 30 mm |
| Diagonal mirror strip | 50 × 6 mm | √2 mm ≈ 1.414214 mm | 30√2 mm ≈ 42.426407 mm |

The front strip must be transparent. Insert its ends into the two front slots without bowing it. The slots are nominally 0.8 mm wide and provide 0.2-mm clearance at each strip end; this does not establish where a loose printed face lies within the slot. Record the actual marking-plane position.

Ascending and descending variants are supplied so the numbers can remain readable in the handed assemblies. Select orientation by the assembled coordinates: on the right head the front 0 mark belongs at X5 and the 30 mark at X35, with the marking plane at Y60. On the mirror, 0 is at the datum-side Y0 position and 30 toward positive Y. Check corresponding marks after mounting; do not choose an orientation solely by the visual order of an unmounted strip.

The mirror artwork is intended near the lower mirror region, outside the target view. Its marking plane must be located relative to the actual reflective coating. Putting transparent film or adhesive onto a mirror does not automatically make the printed marks coplanar with that coating. The exact mounting method and offsets must be established for the actual prototype and carried into the optical checks. The source package does not supply a measured adhesive thickness or a qualified universal mounting procedure.

## 5. Inspect the assembled geometry on the bench

Check that the optical media remain in position while the heads slide, lock and release. Measure the actual separation of the contact references independently; the rail has no published calibrated base graduation, and the 105-mm CAD assembly setting is a preview value. Record actual base settings with each test.

With a controlled target, check that the target and both scales are visible and that matching tick values can be aligned using one consistent viewpoint. The proposed alignment uses the **same nearby value on both scales**. The red 18 mark is an orientation aid. Holding alignment fixed at 18 across the scale introduces the range-compression error described in the [original optical derivation](design/docs/optics_check.md).

Begin any quantitative assessment with independently measured target positions, the actual mounted scales and mirror planes, and full repositioning between repeats. Printing and successful assembly establish mechanical feasibility; they do not by themselves establish indicated measurement accuracy. Use the [testing plan](TESTING_AND_VALIDATION.md) and retain raw observations, including failures and adjustments.

## Optional snap assembly

The `_snap` heads and caps retain the preceding snap construction. Use those files as a matched alternative and omit the four cap screws. Inspect attachment and removal on the full-height empty heads before adding optical media. The separate short-stemmed fit fixture is no longer supplied. The default screw-cap version follows reported snap breakage during physical development; a detailed failure location or load history was not supplied.
