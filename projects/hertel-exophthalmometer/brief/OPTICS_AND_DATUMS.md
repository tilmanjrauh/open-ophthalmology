# V04 optical and mechanical datums

> Original design-note record. Current publication status: V2–V4 were physically prototyped and tested; clinical validation remains pending. See [Testing and validation](../TESTING_AND_VALIDATION.md). Statements about authoring-time verification below describe that record, not the current overall physical-development status.

V04 retains the V3 optical/contact geometry and vertical rail seating, plus the V3.5 horizontal guide adjustment. The new mirror-cap screws secure covers to the existing post shoulders without changing the mirror ceiling. The ideal derivation and original scale artwork remain under `design/docs/` and `design/scales/`; their V01 names are retained as provenance. They are not a new physical validation of V04.

| Feature | Right-head coordinates / value |
|---|---|
| Contact datum patch | Nominal y=0; flat interior x=−3…3, z≈5.5…12; outer edges rounded |
| Intended reflective surface | x−y=5; tangent centre (20,15) |
| Mirror | 50 mm tangential length × 35 mm high × nominal 3 mm thick |
| Mirror bottom / top | z=15 / z=50 |
| Mirror pocket | 51 mm tangential length, normal coordinate −0.4…3.4 |
| Cap pillar seat / inside ceiling | z=49 / z=50.8 |
| Nominal front strip | 42 × 8 mm; x=−1…41, bottom z=19 |
| Intended front marking plane | y=60; locate the real printed face |
| Slot y extent | 59.6…60.4; unchanged 0.8-mm nominal width |
| End-slot x stops | −1.2 and 41.2; 0.2-mm nominal end clearance per side |
| Front tick span | x=5…35, 1-mm physical pitch |
| Mirror tick pitch | sqrt(2) mm; 30-tick-interval span 42.426407 mm |
| Guide aperture | 12.3 × 8.6 mm; rail 12 × 8 mm |
| Guide Y bounds | 38.85…51.15 mm; centred on Y=45 |
| Rear-seated rail Y bounds | 38.85…50.85 mm; changed from 38.70…50.70 |
| Clamped rail bottom / top | z=2.0 / z=10.0, set by the guide floor |
| Upright clamp axis | x=−4.5, y=45; tallest part stays outside the central viewing corridor |

Reflect the non-threaded x geometry for the left side; its female helix is cut separately to preserve RH handedness.

The retained V3/V3.5 rail clamp used in V04 acts vertically. The new 0.15-mm per-side Y clearance halves the nominal total lateral gap; the unchanged 0.30-mm per-side Z clearance preserves floor/roof coordinates. It does not recreate the V02 wedge's automatic rear-wall seating. During assembly, seat both guides against the same rear wall before tightening; then assess residual yaw and position changes. The CAD assembly assumes rear-wall contact and floor seating, not a guarantee that an actual loose print will take this position.

No new opaque crossbar is introduced through x=4…36 above z=19 between the mirror and front film. The triangular supports stay at the two outer strips. Digital keepout checks can establish only the specified nominal corridor, not visibility from every observer position or target height.

Keep the coating plane and mirror-scale marking plane distinct. Transparent film can move inside a wider slot, and toner/media/adhesive thickness can shift either marking plane. Measure or explicitly model those offsets. No household back-surface mirror substitution is included.

Use the same nearby tick on the front and mirror scales. The existing red 18-mm mark is an orientation aid; fixed alignment at 18 mm retains the analytically documented range-compression error. The original optical test is for an ideal point target and omits finite apertures, actual occlusion and corneal silhouettes.

The rounded contact improves the CAD edge geometry. It does not by itself establish a safe contact surface, tissue deformation behavior, cleanability or clinical measurement accuracy.

The exported rounded-contact mesh has its front facet at approximately y=+0.0062 mm because of the spherical tessellation (about 6 µm behind the nominal plane). This is recorded in the mechanical report. Locate the printed contact datum physically; do not treat a nominal CAD zero or a display-rounded dimension as a traceable zero.
