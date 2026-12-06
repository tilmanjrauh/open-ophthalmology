# Hertel prototype version history

## V05.2 · 6 December 2026

[V05.2](v0.5.2/) retains the guarded mirror position, rounded seats and front rail markings of the V05.1 design. It adds two oppositely numbered mirror caps with a separate 18 mm reference stripe. Four photographs document assembly of the printed frame. Optical and clinical performance remain unverified.

## Earlier prototypes

The V2–V4 development sequence included **physical printing, assembly and testing, with revisions driven by hands-on feedback**. This is the maintainer's current account of the project. Clinical testing has not yet been performed. The version history below records the reported observations and the resulting design decisions; it does not convert qualitative feedback into measured accuracy or durability results. See [Testing and validation](TESTING_AND_VALIDATION.md) and the [machine-readable status](testing_status.json).

Version labels refer to design revisions. Dates in the archived design reports identify documentation/export snapshots and must not be read as a complete dated log of the physical builds.

## Development sequence

| Revision | Physical feedback and development context | Implemented design response |
|---|---|---|
| **V02 — minimal external hardware** | A printed prototype was reported to be generally successful. The rail-end clip was loose. Mirror caps attached well but had difficult overhangs. The head-locking plugs/wedges were candidates for replacement. Contact features were considered too pointed, and the tall front-film supports were fragile. | This prototype established the starting arrangement of two mirror/film heads, a rail, printed retention parts and separately sourced optical media. Its feedback defined the V03 changes. |
| **V03 — printed threads and supported holders** | Subsequent print feedback was positive overall. The existing printed-thread solution was later described as working well. In the thread-fit comparison, the **0.50-mm** labelled allowance was preferred; **0.35 mm** was too tight and **0.65 mm** too loose. | Replaced the rail-end clip with a printed threaded stop and head-locking plugs/wedges with printed clamp screws. Rounded the contact geometry, braced the film supports into the rail-guide body, and revised the snap-cap transition and print orientation. Kept the selected 0.50-mm diametral female allowance. |
| **V3.5 — grip and guide refinements** | The maintainer requested more grip only on the frequently operated head clamps and removal of the short-stemmed fit fixture. The vertical rail fit was reported to be good, while small horizontal movement allowed slight yaw after tightening. The reported displacement was qualitative, without a defined force or measurement location. | Added a recessed coarse grip to the clamp knobs while preserving their functional screw geometry. Removed the short-stemmed fixture. Reduced nominal horizontal clearance from **0.30 to 0.15 mm per side**, retaining **0.30 mm per side vertically**. The head opening became **12.30 × 8.60 mm** around the retained **12 × 8-mm** rail. |
| **V04 — screw-retained mirror caps** | Broken mirror-cap clips were reported on the newest prototype, and the working printed-screw approach was requested for the caps. The maintainer subsequently confirmed physical prototyping and testing through V04. No separate quantified V04 retention, torque or accuracy dataset was supplied with that update. | Made screw-retained caps the default: **two printed screws per cap**, four identical screws in total, with the normal shallow grip and **0.50-mm diametral allowance**. Kept the preceding snap version as a matched optional set of heads and caps. Consolidated the earlier guide, contact and support improvements. Prepared an eight-piece replacement plate for users retaining their V3 rail, clamp screws and end stop. |

The original feedback identifies the two tested thread-coupon rows by their labels. The archived CAD defines them as nominal **D10 and D8 custom threads**. The preference for 0.50 mm is a physical fit observation for that setup; it is not a universal printer-compensation value or a measured clearance. V04 uses the same requested allowance for its custom D6 cap screws.

## Current V04 contents

The supplied upgrade plate contains two revised heads, two screw-retained caps and four cap screws: **eight printed pieces from five part types**. The existing V3 rail, two clamp screws and end-stop screw are reused. A complete default V04 assembly therefore contains **twelve printed pieces** in total.

The optional snap heads and caps form a separate matched alternative and are excluded from the upgrade plate. The retained grippy clamp screw is available as a reference part; the original V3 clamp screws retain compatible functional interfaces. The former short-stemmed fit fixture is absent. The historical D10/D8 thread-fit block remains a reference file and is also excluded from the upgrade plate.

V04 keeps the same optical/film/contact datums and scale artwork. The cap shoulders remain at Z49, the nominal mirror top at Z50 and the cap's internal ceiling at Z50.8. The new screws secure the caps against their posts rather than using the glass as a clamping stop. These are design dimensions; they are not measurements of a particular printed assembly.

## How to interpret older status text

Some preserved authoring records say that a new part had not been physically tested “in this workspace,” or that a report covers digital checks only. Those statements describe the report's original scope and authoring-time knowledge. They are **not the current overall project status**. The current publication status is:

> Physically prototyped and tested through iterative development from V2 to V4. Clinical validation is pending. Quantitative performance claims require a separately documented measurement dataset.

The physical-development statement does not change the recorded CAD results or their source hashes. Conversely, passing mesh and collision checks does not establish a device accuracy specification.

## Source records

Paths below are relative to the Hertel project directory. Historical files are retained as engineering provenance, with the current status above taking precedence for publication wording.

- `reports/PRINT_FEEDBACK.json`: recorded thread-fit preference, grip/fixture request, lateral-fit feedback and snap-failure report.
- `reports/baseline_v03/CHANGES_V03.md`: V02 observations and the V03 engineering responses.
- `reports/baseline_v03_5/CHANGES_V03_5.md`: grip-only and horizontal-guide increments.
- `brief/CHANGES_V04.md`: screw-cap design changes and preserved features.
- `reports/MIRROR_CAP_SCREW_QA.json`: V04 dimensions, current-mesh checks and source preservation.
- `design/stl/EXPORT_RECORD.json`: five new default exports and eight carried-forward reference/alternative meshes.
- `testing_status.json`: current maintainer clarification and the publication-level evidence classification.
