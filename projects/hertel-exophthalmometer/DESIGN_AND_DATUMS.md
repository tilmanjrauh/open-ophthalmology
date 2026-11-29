# Design, interfaces and optical datums

V04 is a Hertel-principle development prototype with printed sliding heads, first-surface mirrors, transparent comparison scales and printed fasteners. The owner reports physical prototyping and testing from V2 through V4, with the findings driving the revisions. The geometry and development evidence are published for reproduction and further work; clinical validation and a quantified complete-device accuracy specification have not yet been supplied. See [Testing and validation](TESTING_AND_VALIDATION.md).

This document distinguishes nominal CAD coordinates from measured positions in a finished print. Its source is [hertel_bench_v04.scad](design/cad/hertel_bench_v04.scad), the unchanged [thread library](design/cad/printed_threads.scad), [scale artwork](design/scales/), and the [original optical derivation](design/docs/optics_check.md).

## Coordinate convention

The right-head local contact datum is nominally at Y0. X is the transverse direction and the rail's sliding direction. Y is the cross-rail/anterior direction, toward the front comparison strip. Z is vertical from the printed head base. In the right-head optical model, an ideal point target has coordinates `T = (−d, e)`, where `e` is anterior protrusion from the datum and `d` is lateral distance inward from it.

The mirror coordinate transform uses tangent coordinate `u` and normal coordinate `n`:

```text
x = 20 + (u + n) / sqrt(2)
y = 15 + (u - n) / sqrt(2)
```

At `n = 0`, the reflective plane is `x − y = 5`. The tangent runs along `(1, 1)/sqrt(2)`. The substrate extends in positive `n`; the reflecting face points toward negative `n`. The left head reflects the non-threaded X geometry. The threaded bores are then cut independently so both sides retain right-handed threads.

## Nominal datum table

| Feature | Right-head nominal value |
|---|---|
| Contact datum | Y0; flat interior approximately X−3…3, Z5.5…12; surrounding edges rounded with 2-mm radius |
| Reflective surface | `x − y = 5`; tangent centre X20, Y15 |
| Mirror dimensions | 50 mm tangent length × 35 mm height × 3 mm substrate thickness |
| Mirror bottom/top | Z15 / Z50 |
| Mirror pocket | 51-mm tangent length; normal coordinate −0.4…3.4 |
| Cap post shoulder / inside ceiling | Z49 / Z50.8 |
| Front strip | 42 × 8 mm; nominal X−1…41 and Z19…27 |
| Front marking plane | Y60, to be located physically on the real printed media |
| Front-slot width | Y59.6…60.4, nominally 0.8 mm |
| Front-slot end stops | X−1.2 and X41.2; nominal 0.2-mm end clearance per side |
| Front 0…30 marks | X5…35, at 1-mm spacing |
| Mirror 0…30 marks | Tangent coordinate `sqrt(2) × (e − 15)`; total physical span 42.426407 mm |
| Rail section | 12 mm in Y × 8 mm in Z |
| Guide opening | 12.30 mm in Y × 8.60 mm in Z |
| Guide Y bounds | 38.85…51.15 |
| Guide floor / roof | Z2.0 / Z10.6 |
| Rear-seated rail Y bounds | 38.85…50.85 |
| Vertically clamped rail bottom/top | Z2.0 / Z10.0 |
| Clamp axis | X−4.5, Y45 |

The exported rounded contact's front facet is approximately Y+0.0062 mm because of tessellation. This small digital offset is recorded in the development mechanical report; it is not a traceable physical zero. Locate and measure the actual finished contact reference when assessing the instrument.

The rail has an integrated fixed stop and a removable printed end stop but no calibrated base graduation in the published mesh. `head_basis = 105` controls the CAD assembly preview. It is not a measured base setting or a declared operating-range specification.

## Sliding fit and locking

The V3.5-to-V04 guide setting preserves 0.30-mm per-side vertical allowance and reduces horizontal allowance from 0.30 to 0.15 mm per side. The original rail and clamp interfaces remain compatible. The change responds to reported small horizontal rotation after tightening an off-centre vertical clamp.

The clamp presses the rail onto the guide floor. It does not generate a defined lateral preload against the rear guide wall. The CAD assembly assumes consistent rear-wall seating, so the physical build procedure uses that same reference when tightening. Reduced nominal clearance limits available geometric slack but is not a zero-play specification or a demonstrated improvement in indicated accuracy.

## Mirror-cap fastening

Each default cap has two closed bosses and two plain Ø6.5-mm holes. Four identical custom Ø6-mm/pitch-2 screws retain the two caps. They use the original shallow scalloped grip rather than the more aggressive clamp-knob texture. Female diameter allowance is 0.50 mm, as on the existing D10/D8 interfaces.

| Axial feature | Nominal value |
|---|---:|
| Blind cap-thread bore | Z41…49, 8-mm depth |
| Cap lower seating plane / upper bearing plane | Z49 / Z53 |
| Screw shaft / knob height | 11 / 3 mm |
| Seated screw tip | Z42 |
| Insertion below the post shoulder | 7 mm |
| Approximate full-profile overlap after lead-ins | 5.4 mm |
| Screw-tip-to-blind-floor margin | 1 mm |
| Mirror-top-to-cap-ceiling headroom | 0.8 mm |

The 10-mm-diameter post leaves 1.75-mm nominal radial wall beside the female thread's major diameter, and approximately 1.70 mm at the chamfered entrance. The cap screw's lower bearing face provides 1.15-mm nominal width around its clearance hole. These are geometry dimensions, not strength or torque ratings.

The nominal force path seats the cap on the posts while retaining clearance above the glass. The targeted digital checks found intended planar contact at Z49 between cap and post, and at Z53 between screw and cap. See the [cap QA](reports/MIRROR_CAP_SCREW_QA.json) and [review](reports/MIRROR_CAP_REVIEW.md) for methods and scope.

The UV transform reverses handedness, as does reflecting the opposite head body. The implementation therefore places fresh helical cutters in world coordinates after body reflection. A proper rotation reorients each screw for printing. Do not mirror threaded meshes to generate another part.

## Scale pitch and observer alignment

For the ideal nominal ray, a target protrusion `e` corresponds to mirror tangent position:

```text
u = sqrt(2) * (e - 15)
```

Therefore the mirror's physical tick pitch is √2 mm per indicated millimetre, whereas the front comparison strip uses a 1-mm physical pitch. The artwork sizes are 50 × 6 mm and 42 × 8 mm respectively. The front strip has 6-mm margins around its 30-mm active span. The mirror 0-to-30 span is 30√2 mm, approximately 42.426407 mm, centred on its 50-mm width.

The proposed bench alignment matches the same nearby value on the front and mirror scales. The red 18 mark is an orientation aid. The original derivation shows that fixed alignment at 18 systematically compresses other readings toward 18 even with perfect nominal dimensions. A single check at 18 would not detect that modelled error.

These conclusions concern the supplied ideal point-target model. Its calculations do not establish finite-aperture visibility, curved-cornea silhouette behaviour, printing error, observer variability or complete-device accuracy. Physical mechanical development and an analytical optical check are separate evidence categories.

## Interfaces that require measurement in the actual build

**Mirror location.** The nominal 3.8-mm-normal-width pocket around a 3-mm mirror has clearance. It does not by itself establish the exact reflective-plane location. Measure the actual substrate and mounted coating plane, record how it is located, and assess movement after removal/reassembly. Any packing adjustment must preserve the intended optical plane or be included explicitly in the model and bench calibration.

**Mirror-scale marking plane.** A film layer, toner and adhesive can put the marks in front of the reflecting coating. An adjacent scale carrier is also not automatically coplanar. The release does not document a measured universal mounting/adhesive process. Record the realised method and plane offset; do not treat printed artwork alone as proof of coplanarity.

**Front-scale marking plane.** The slot is nominally 0.8 mm wide. A film that has clearance within it can sit at a different Y coordinate or bow unless located deliberately. Measure its position and flatness rather than assuming the face is centred at Y60.

**Base and contact reference.** Record the actual separation and location of the contact references. Rounded edges, print seams, mounting displacement and the contact patch can affect the realised reference. Nominal CAD coordinates and the preview base are not substitutes for measurements.

These recorded interfaces are needed for a reproducible optical assessment. See [Build guide](BUILD_GUIDE.md) for assembly and [Testing and validation](TESTING_AND_VALIDATION.md) for the evidence status and next test stages.
