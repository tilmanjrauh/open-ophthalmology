# V03 independent mechanical review

**Result: no remaining nominal mechanical interference or assembly blocker was found after the shaft-clearance correction. The reviewed geometry supports fabrication preparation. Printed fit, torque, snap recovery and optical repeatability still require physical assessment.** No printer was controlled and no print was started during this review.

Date: 2026-11-28. The review used V02 source and reports, the reported physical V02 feedback, then the actual V03 source and targeted OpenSCAD/CGAL intersections. It is a geometric and manufacturing-preparation review, not a strength or performance validation.

| Reviewed source | SHA-256 |
|---|---|
| `design/cad/hertel_bench_v03.scad` | `3d7dc5c1c7c925650d7cf3a993196ddd5a5bb96410de78bc16873f0ab9c78889` |
| `design/cad/printed_threads.scad` | `b1e65407cb5afcf753b13000f93ab8634b815083af650019360dbe3ce907a058` |

## Changes justified by the V02 feedback

The working V02 snap footprint is retained while its internal ledge and exported orientation are changed. The loose rail-end clip and removable friction wedges are replaced by printed threads. The film columns now grow from broad webs and a continuous guide collar. The contact lug has rounded edges and retains a defined planar datum.

Two real assembly defects were identified and resolved during V03 review:

1. **End-stop grip placement:** the original 0.08-mm Boolean overlap placed the grip underside below the rail top. The final model starts the grip exactly at shaft z=7.6 and extends the thread inside the grip, preserving the intended stop tip at rail-local z=0.4. The seated stop now has contact only at rail z=8.
2. **Clamp shaft against the gusset:** the first model's thread cut ended at z=22.05 while the adjacent gusset rose higher. Right/left nominal overlaps were 0.15148 and 0.06346 mm³, respectively. The shared thread-cut module now adds a plain 10.7-mm shaft-clearance opening above the boss, starting at z=21.97. Both heads and the fixture receive it. Right and left nominal screw/head intersections are now empty; a phase-correct 1-mm withdrawal also remains clear.

## Mirror caps: orientation and retention

The cap keeps the V02 stud positions, neck radius 2.30, maximum stud radius 3.00, lip radius 2.65 and upper socket radius 3.40 mm. The abrupt cavity enlargement is replaced by a 0.75-mm-high, 45-degree transition beginning 1.00 mm above the cap seat. The exported cap is inverted: its outside roof is on the bed, and the mirror recess opens upward.

The socket taper remains nominally 0.25 mm radially outside the stud's retaining flare. A seated cap touches only the pillar shoulders; 0.24-mm lift remains clear and 0.30-mm lift produces the intended retaining interference. The nominal first contact is approximately 0.25 mm. A 34.75-mm-high mirror still has approximately 0.50 mm of upper-groove overlap at that point.

The cap print mesh spans z=0…4. Every non-bed downward facet larger than 0.001 mm² has a surface inclination of at least 45 degrees to horizontal. Three tiny tessellation slivers, totaling 0.000038 mm², cross that numerical threshold; they do not form a meaningful horizontal ledge. The old unsupported socket shoulder and the mirror-pocket bridging orientation have therefore been removed geometrically. Actual slicing and a cap fit test are still required. The tapered wall can change snap force even though the retained footprint and nominal lift are unchanged.

Mirror geometry remains 50 × 35 × 3 mm, with the lower edge at z15, upper edge at z50, cap seat z49 and ceiling z50.8. Neither the head nor the seated cap intersects the nominal mirror. The retainer seats on the pillars, not the glass; edge packing must still place the reflective plane correctly.

## Rail clamp and thread mating

The clamp axis is x=−4.5,y45 on the right side, with the corresponding mirrored position on the left. The boss radius is 8 mm and knob radius 7.5 mm. Their rightward limits are x3.5 and x3.0, respectively, outside the conservative x4…36 forward viewing region.

Both screws and both female bores are right-handed. The left body is reflected before its right-handed thread is cut, so a mirrored left-handed bore is not accidentally created. Nominal screw/head intersections are empty on both sides. The additional 1-mm lift test applies the corresponding 180-degree rotation and confirms the placement-phase calculation. The coarse thread is a custom printed profile, not an ISO M10/M8 interchangeability claim.

Nominal clamping places the broad 7.5-mm tip at z10. The threaded shaft begins at z11 and the knob underside at z25; the boss top is z22, so the knob has approximately 3 mm of vertical clearance. The 11.5-mm female-bore extent does not imply 11.5 mm of full-profile engagement: the leading tip and entry chamfers reduce it. The fixed 14-mm shaft length, 1-mm tip, boss height, thread start, pitch and placement phase are coupled dimensions.

The top screw seats the 8-mm-high rail on the guide floor at z2, giving a rail top at z10. It does **not** force the rail against a y side wall. The final assembly preview assumes manual rear-wall seating at y38.7. Both centred y39 and rear-seated y38.7 placements pass clearance checks. Manual seating and measured relocking movement remain necessary; the 0.30-mm-per-side guide clearance should not be mistaken for a defined lateral datum.

The plain shaft-clearance cut above the boss is essential. Removing it or shortening it independently reintroduces the observed gusset collision. Changing the female-thread clearance changes this plain opening too, as intended.

## Threaded rail-end stop

The rail is 244 × 12 × 8 mm, retaining one integral stop. The removable stop has a nominal 8-mm, pitch 2-mm thread at rail x116,y6. Its nominal 8.5-mm female major diameter leaves 1.75 mm of side/end wall; the main rail does not become wider at its insertion end. Both heads can therefore be loaded before the stop screw is fitted.

With the screw fully seated, its tip is at rail-local z0.4, its exposed shaft is 7.6 mm long, and its 16-mm knob starts at z8. The knob is larger than the guide opening and provides the removable stop. Its rail intersection consists only of the intended z8 contact plane; thread surfaces otherwise clear. Entry chamfers and the male lead-in reduce the length of fully formed engaged flanks.

At the 120-mm bench base, the right head reaches global x106 while the stop knob's nominal envelope starts at x108. A direct intersection check is clear. The two heads are also mutually clear at the 90-mm base. These checks cover the proposed 90/105/120-mm settings; they do not define an unrestricted travel range.

## Rounded datum and reinforced film supports

The rounded contact has an approximately 10 × 7-mm footprint and 2-mm edge radius. It overlaps the base by 0.5 mm. Its intended flat patch remains nominally x=−3…3,y=0,z=5.5…12. The actual $fn40 sphere tessellation places the front mesh facet at y=+0.00616455 mm, approximately 6 µm behind that nominal plane; this is recorded as a datum approximation, not silently treated as exact zero. The separate contact mesh bounds are approximately x=−4.99383…4.99383, y=0.00616455…6.99383 and z=3.50616…13.9938. It adds no material in front of y=0. The overall head base still extends behind this patch at lower height; the contact patch is the reference being preserved. Measure the printed datum during zero-setting.

The two broad gussets occupy x=−4…4 and x=36…44, connect the guide to the 28-mm-high film supports, and share the full rail-passage subtraction. The transparent 42 × 8-mm film remains at x=−1…41, nominal y60 and bottom z19. The 0.8-mm slots retain 0.2 mm of end clearance and gain top lead-ins. A direct film/head intersection is empty.

Incoming light paths for the lower scale band and the corresponding forward-view wedge remain clear. The forward keepout check touches only boundary planes at x4 and x36, with no positive-volume obstruction. No opaque bridge has been added across the scale window. The strengthened webs and elevated clamp are therefore compatible with the retained scale coordinates in this nominal geometry.

## Fixture, orientation and first-build limits

The fixture reproduces the actual guide, complete braces and film slots, clamp thread and upper shaft-clearance cut. It retains the low z13 cap seat. Snap testing must use the fixture **empty**; its low mirror groove is for edge/thickness fitting with the cap removed. Full-height mirror retention and tall-pillar behavior must be checked on a full head.

The thread block gauges local fit at three diametral clearances. Its 8-mm bores do not reproduce the complete clamp engagement or rail-stop assembly. Use the actual screws and full fixture/rail as the following check. Global scaling is not an appropriate thread-fit correction.

The manufacturing selectors encode their intended orientation: heads/fixture/rail on their bases, caps with roof down, and screws with grips down. The 12.6-mm guide roof remains a bridge that needs slicer inspection. The geometric cap test does not establish bridging performance for the head or material strength.

There are **eight assembly pieces**: two heads, two caps, one rail, two identical clamp screws and one end-stop screw. One fit fixture and one thread block bring the basic build count to **ten pieces from nine unique STL files**. Optional packing/shims are separate.

## Targeted evidence and reproducibility

`reports/MECHANICAL_CHECKS.json` contains the results. `reports/mechanical_checks.scad` contains selectable diagnostic geometries, for example:

```bash
openscad -D 'check="clamp_left_seated"' -o /tmp/clamp_intersection.stl reports/mechanical_checks.scad
```

Run from the package root. Empty intersections often return OpenSCAD exit code 1 with “Current top level object is empty”; that is an expected clearance result. Contact-only intersection exports can be zero-volume or non-manifold and are not manufacturing meshes. Never slice these diagnostics as parts.

| Check | Result |
|---|---|
| Head/mirror; cap/mirror | Empty |
| Cap seated on head / fixture | Intended shoulder contact only |
| Cap lift 0.24 / 0.30 mm | Clear / intended retention interference |
| Right/left clamp seated; right clamp lifted 1 mm with matching rotation | Empty after clearance fix |
| Stop screw/rail | Contact only at z8, absolute signed volume below 10⁻¹² mm³ |
| Rail centred and rear-seated | Clear |
| Film/head; incoming lower-band light path | Empty |
| Forward lower-band path | Boundary contact only, no volume obstruction |
| Head pair at base 90; head/stop at base 120 | Empty |
| Inverted cap underside orientation | No meaningful non-bed surface beyond 45-degree overhang |

The cases affected by the shaft-clearance correction and the entry-chamfer facet adjustment were rerun after those changes. Other listed geometries were unchanged. These checks support a consistent nominal assembly; the recorded physical V02 feedback is precisely why printed fit and usability must remain a separate physical assessment.

## Layout-only update

The 28 November one-plate update moves all ten build instances onto one U1 bed. CAD and STL bytes are unchanged, so the mechanical checks above retain their scope. The current packing/readback evidence is in LAYOUT_QA.json; no separate preliminary print is required by this updated package.
