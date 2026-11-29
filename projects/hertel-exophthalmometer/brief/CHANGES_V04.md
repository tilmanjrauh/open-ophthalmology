# V04 change record

> Original design-note record. Current publication status: V2–V4 were physically prototyped and tested; clinical validation remains pending. See [Testing and validation](../TESTING_AND_VALIDATION.md). Statements about authoring-time verification below describe that record, not the current overall physical-development status.

## Basis and request

V04 is derived from the latest V3.5 lateral-fit package, whose ZIP SHA-256 is `c8859a29d8491721640c7900b928d69625ff9beeef521a574a2ce27420d7ab79`. The user requested consolidation, screw-retained mirror caps with normal grip and 0.50-mm thread allowance, an optional snap version, and a plate containing only replacement heads, caps and their screws. The user reports that the snap retention broke on the newest prototype; the exact failure site and printed release were not specified.

## Current changes from that baseline

| Feature | V3.5 baseline | V04 default |
|---|---|---|
| Mirror-cap retention | Two snap studs/C sockets per cap | Two printed screws per cap |
| Head posts | Solid post with snap stud | Same shoulder/location with blind RH threaded bore |
| Cap bosses | Split C sockets | Closed bosses with plain clearance holes |
| Cap screw | Absent | Four identical custom D6, pitch 2 mm; normal scalloped knob |
| Cap thread allowance | Not applicable | 0.50 mm diametral |
| Default plate | Complete kit plus thread block | Replacement heads ×2, caps ×2, cap screws ×4 |
| Optional snap system | Default | Four carried-forward matched `*_snap` source/STL parts |

## Retained improvements

- Horizontal guide clearance 0.15 mm per side; vertical clearance 0.30 mm per side. Rail and clamp interfaces remain compatible with V3.
- Rounded contact geometry and supported/braced front-film holders.
- Roof-down cap printing and knob-down screw printing.
- Original D10/D8 functional threads, both with 0.50-mm diametral allowance.
- Grippy clamp screw as a retained reference; the user's existing V3 clamp screws can be reused.
- End-stop geometry and normal grip unchanged.
- Short-stemmed fit fixture remains removed.
- Mirror/film datums, scale artwork, mirror pocket and cap ceiling unchanged.

## Nominal screw-cap dimensions

The support shoulder remains at Z49 and the cap top at Z53. Each post retains a nominal Ø10-mm outer diameter. A blind D6/pitch-2 female cutter extends nominally from Z41 to Z49 with 0.50-mm diametral allowance. The bore entrance is chamfered; minimum nominal radial wall at its mouth is about 1.70 mm. The cap throughhole is Ø6.50 mm.

The screw has an 11-mm shaft and Ø10 × 3-mm knob using the original normal grip. At the intended seated position the tip is Z42, the underside of the knob is Z53, and nominal insertion below the post shoulder is 7 mm. Nominal tip-to-bottom clearance is 1 mm. The female cutter is clipped at its lower end so the modelled blind floor stays at Z41; only its top is overcut to open cleanly through the shoulder. Lead-ins/chamfers reduce full-profile thread overlap below the nominal insertion length. Tightening seats the cap on the post; it must not use the mirror as a stop.

The mirror bottom/top remain Z15/Z50 and the cap ceiling remains Z50.8: 0.8-mm nominal headroom. Actual printed tolerances and mirror dimensions must still be checked.

## Export and verification scope

Five new STL types are exported for this revision. Eight reference/alternative types are carried forward byte-for-byte: four snap parts, rail, clamp screw, end-stop screw and thread-fit block. Source/dependency hashes and individual lineage are in `design/stl/EXPORT_RECORD.json`. Current mesh/layout results and cap-fastener checks are indexed in `reports/README.md`.

V3.5 guide/grip and V3 thread/optical development reports remain historical evidence. They are not represented as physical V04 tests. No new printer profile, sliced job, physical retention test or accuracy validation is claimed by this geometry package.
