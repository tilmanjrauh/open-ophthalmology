# V04 screw-retained mirror-cap review

29 November 2026. Review of the cap/post fastening and retained interfaces, based on CAD inspection, dimensional reasoning and recorded mesh/interface checks. This review records digital evidence; the current project-level physical-testing status is documented in ../TESTING_AND_VALIDATION.md.

**The proposed stack is internally consistent and supports the next prototype print.** The cap screws use the original shallow scalloped grip. Two screws retain each cap, giving four identical custom right-handed screws in total.

## Geometry and support

| Feature | Nominal value / implication |
|---|---|
| Cap screw | Custom Ø6 thread, 2-mm pitch; 0.50-mm diametral female allowance |
| Shaft / knob | 11-mm shaft; Ø10 × 3-mm knob; 14-mm overall length |
| Pillar | Original Ø10 body and centre locations retained |
| Blind post bore | Z=41 to 49; 8-mm depth; entry at the top |
| Cap seat / roof | Z=49 /53; shoulder supports the cap |
| Seated screw tip | Z=42; 1-mm nominal margin above the blind floor |
| Insertion | 7 mm; approximately 5.4 mm of full-profile overlap after the two 0.8-mm lead-ins |
| Cap clearance hole | Ø6.5; closed boss outer radius 4.8 mm |
| Mirror top / cap ceiling | Z=50 /50.8; unchanged 0.8-mm nominal headroom |

The female thread's nominal major radius is 3.25 mm, leaving 1.75 mm radial post wall. The library measures its entry chamfer from the female minor radius; the 0.8-mm chamfer reaches approximately 3.30 mm at the shoulder, leaving about 1.70 mm nominal wall there.

The knob's lower chamfer leaves a flat bearing radius of 4.4 mm. Around the 3.25-mm clearance-hole radius, this provides 1.15 mm nominal bearing width, entirely within the 4.8-mm cap boss. The boss seats on the pillar shoulder. The geometry therefore routes nominal screw loading through the cap bosses and posts while preserving the mirror headroom.

## Handedness and recorded checks

The UV transform contains a reflection. The new female bores are consequently translated to explicit world-coordinate pillar centres after the head body is mirrored; no reflection acts on the helices. Identical cap screws serve both heads. Their print orientation uses a proper 180° rotation, preserving handedness.

At the seated tip position 42, the required phase is 180° relative to the bore origin 41 for a 2-mm pitch. A 0.5-mm axial withdrawal is coupled to 90° rotation. These relationships are implemented in the source placement functions.

The recorded eleven probes in `MIRROR_CAP_SCREW_QA.json`, reproducible with `mirror_cap_checks.scad`, passed: seated and coupled-motion screw/post cases on both sides have no positive-volume interference; cap/post contact is confined to Z=49 and screw/cap contact to Z=53; nominal glass/film clearance cases are empty. Deliberately incorrect phase produces 25.4223 mm³ interference, confirming that the phase test distinguishes engagement.

The current `../design/cad/mesh_qa.json` contains 13 source meshes, including optional snap variants. All are closed, consistently oriented, single-shell meshes with zero degenerate faces and independent lib3mf PASS results.

## Retained interfaces and printing

The mirror pockets, film supports, contact geometry, tightened Y guide and unchanged Z guide remain in their established positions. The existing rail, clamp screws and end-stop interface are reused. The optional snap heads and snap caps form a separate matched set; they should not be mixed with the screw-retained set.

Heads print on their bases, caps external-roof down with the recess upward, and cap screws knob down with the shaft upright. The 0.50-mm allowance follows the maintainer's preference. The maintainer confirms physical development through V04; a separate quantified Ø6 fit or torque dataset is not supplied by this digital review. No additional fit fixture is required by this design.

Before installing glass, check hand engagement, cap seating on both shoulders and absence of screw bottoming. Then confirm that the assembled cap does not force the mirror upward or flex onto it. Repeat removal/replacement and inspect the printed threads and cap bosses. No torque, retention-strength or clinical-accuracy threshold is established here.

## Visual provenance

`../design/Hertel_V04_Screw_Cap_Detail.png` uses the actual right-head, right-cap and cap-screw STLs, with a nominal mirror reference. The assembled view uses the proper seated phase; exploded separation is illustrative. No mesh smoothing or geometry modifiers are applied.

`../design/cad/render_v04_cap_detail.py` reproduces the view. `../design/Hertel_V04_Screw_Cap_Detail_sources.json` records the CAD/STL hashes, extracted dimensions, render version and image hash. Render intermediates are created in a temporary directory and removed after composition.
