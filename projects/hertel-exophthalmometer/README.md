# Hertel-style exophthalmometer

## Current prototype · V05.2

[Download V05.2](https://github.com/tilmanjrauh/open-ophthalmology/releases/tag/hertel-v0.5.2) · [Source and photographs](v0.5.2/) · [Build guide](v0.5.2/BUILD.md)

![Printed frame with graduated mirror caps and an examiner-facing rail](v0.5.2/hertel-v052-assembly.webp)

The V05.2 bench prototype has two graduated mirror caps and an examiner-facing rail scale. Photographs document the printed frame. Optical accuracy and clinical performance remain unverified. For bench development only.

## Earlier prototype · V04

The rest of this page and the unversioned build files below describe V04. The [V04 release](https://github.com/tilmanjrauh/open-ophthalmology/releases/tag/hertel-v0.4.0) preserves its original files and manifest. Use the [V05.2 directory](v0.5.2/) for the new design.

An open, FDM-printable exophthalmometer prototype built around two first-surface mirrors, printed scales and a sliding rail. The design aims to make the instrument inexpensive to reproduce, inspect and revise with minimal purchased hardware.

**Development status: physically prototyped and tested through V2–V4, with the observed results driving the revisions. Clinical testing and validation have not yet been performed.** The available physical record is qualitative development feedback; this release assigns no quantified measurement-accuracy, repeatability or service-life specification. See [Testing and validation](TESTING_AND_VALIDATION.md).

![V04 assembled instrument, rendered from the supplied meshes; optical media are illustrative](design/Hertel_V04_Full_Assembly.png)

### V04 files

[Download the V04 prototype release](https://github.com/tilmanjrauh/open-ophthalmology/releases/tag/hertel-v0.4.0) for the editable source, both print layouts, the scale sheet and file checksums.

| Your starting point | Files and instructions |
|---|---|
| Building a complete instrument | [Complete V04 plate: 12 printed pieces](layouts/V04_complete_build.geometry-only.3mf), [bill of materials](BOM.md), then [build guide](BUILD_GUIDE.md) |
| Upgrading an existing V3 instrument | [V04 upgrade plate: 8 replacement pieces](layouts/V04_mirror_caps_upgrade.geometry-only.3mf); reuse the rail, two head-clamp screws and end-stop screw |
| Editing the design | [OpenSCAD source](design/cad/hertel_bench_v04.scad), its [custom thread library](design/cad/printed_threads.scad), and [reproduction instructions](REPRODUCING.md) |
| Understanding the development evidence | [Version history](VERSION_HISTORY.md), [testing status](TESTING_AND_VALIDATION.md), and [machine-readable record](testing_status.json) |

Each 3MF is a separate, single-plate arrangement for the nominal 270 × 270-mm U1 planning bed. Choose the one that matches your build. The files contain geometry in millimetres and authored print orientations; apply your actual printer/material profile locally. They contain no machine-specific G-code. Read [Printing](PRINTING.md) before slicing.

### What V04 contains

- Two sliding mirror/film heads with a **12.30 × 8.60-mm guide** around the retained **12 × 8-mm rail**. Horizontal clearance is 0.15 mm per side; vertical clearance is 0.30 mm per side.
- **Two printed screws per mirror cap**, with the original shallow scalloped grip and 0.50-mm diametral female allowance. The cap screws are custom Ø6-mm threads with a 2-mm pitch.
- The earlier rounded contacts, braced film supports, printed head clamps and threaded end stop.
- A grippy clamp-screw variant whose functional interfaces remain compatible with the original V3 clamps.
- The preceding snap system as an optional matched set of heads and caps. These alternatives and the old D10/D8 comparison block are not on either default plate. The obsolete short-stemmed fixture is removed.

The complete screw-cap instrument has **12 printed pieces**. The purchased optical components are two nominal **50 × 35 × 3-mm first-surface mirrors** and suitable printable film/scale material. No bought screws, nuts or threaded inserts are required. The exact material/process used in all development prints has not been documented as a transferable production preset. The [BOM](BOM.md) gives quantities, dimensions and the previous component references.

![V04 screw-cap assembly and exploded detail, rendered from the supplied meshes](design/Hertel_V04_Screw_Cap_Detail.png)

### Build and check

1. Select the full-build or upgrade plate and read the orientation/process guidance in [PRINTING.md](PRINTING.md).
2. Assemble and check the printed mechanisms before fitting the mirrors. Caps seat against their posts, with nominal clearance above the glass. Follow [BUILD_GUIDE.md](BUILD_GUIDE.md).
3. Print the [scale artwork](design/scales/Skalenblatt_V01.pdf) at actual size and check its control dimensions. Its V01 filename records the artwork's origin; the same nominal scale geometry is used in V04.
4. Locate and record the actual contact, mirror-coating and marking planes. Check the base setting independently. The supplied rail has no calibrated base graduation. See [DESIGN_AND_DATUMS.md](DESIGN_AND_DATUMS.md).
5. Record your own build and observations in the [physical log](reports/PHYSICAL_TEST_LOG_TEMPLATE.md). The [testing guide](TESTING_AND_VALIDATION.md) describes the next nonclinical characterization work.

The red 18-mm scale mark is an orientation aid. The project's ideal optical derivation shows that using it as a fixed alignment for every reading compresses results toward 18 mm. Corresponding nearby front and mirror ticks are the intended alignment approach. The analytical model is not a measured accuracy specification; actual scale mounting, visibility, target geometry and observer effects remain part of characterization.

### Documentation and source map

| Area | Contents |
|---|---|
| [BOM.md](BOM.md), [BUILD_GUIDE.md](BUILD_GUIDE.md), [PRINTING.md](PRINTING.md) | Parts, assembly and manufacturing guidance |
| [DESIGN_AND_DATUMS.md](DESIGN_AND_DATUMS.md) | Nominal geometry, scale construction and optical assumptions |
| [VERSION_HISTORY.md](VERSION_HISTORY.md), [TESTING_AND_VALIDATION.md](TESTING_AND_VALIDATION.md) | Physical development, digital evidence and outstanding validation |
| [REPRODUCING.md](REPRODUCING.md), [scripts/](scripts/) | Portable file/mesh/layout checks and regeneration |
| [design/cad/](design/cad/), [design/stl/](design/stl/) | Editable source, thread library and thirteen current/optional/reference STL types |
| [layouts/](layouts/), [plans/](plans/) | Two alternative single-plate jobs and their inventories |
| [reports/](reports/) | Current digital checks, physical-feedback record and labelled historical evidence |
| [PROVENANCE.md](PROVENANCE.md), [LICENSE.md](LICENSE.md), [V04 citation](https://github.com/tilmanjrauh/open-ophthalmology/blob/hertel-v0.4.0/projects/hertel-exophthalmometer/CITATION.cff) | Source history, AI assistance, licensing and citation |

### Scope and contributions

This is a development and research prototype. Physical prototype testing is established by the maintainer's development record; clinical validation is pending. It is suitable for sharing the design and investigating fabrication, mechanics and measurement behavior, without representing a validated clinical instrument or a demonstrated substitute for a commercial instrument.

For a build report, include the project/design version, actual process, part or specimen identifier, observation method and both successes and failures. Do not include patient identifiers or printer credentials. Use the repository's [contribution guide](../../CONTRIBUTING.md) and [issue forms](https://github.com/tilmanjrauh/open-ophthalmology/issues/new/choose).

Hardware design source, geometry and functional scales follow **CERN-OHL-S-2.0**. Original documentation and explanatory illustrations follow **CC BY-SA 4.0**. See the [project licence scope](LICENSE.md). Maintained by Tilman Julian Rauh as part of [Open Ophthalmology](https://github.com/tilmanjrauh/open-ophthalmology).
