# Open Ophthalmology

Editable designs and practical evidence for affordable, repairable ophthalmic tools.

Maintained by **Tilman J Rauh** as part of [tilmanjrauh.com](https://tilmanjrauh.com). The aim is to make useful hardware and, in future, software easier to inspect, reproduce, adapt and maintain locally. The canonical source repository is [tilmanjrauh/open-ophthalmology](https://github.com/tilmanjrauh/open-ophthalmology); the first pinhole release is identified by tag `pinhole-v0.1.0`.

## Trial-frame accessory collection

Twenty printable masks and three two-piece carriers use the same 37.9 mm rim and rounded grip as the original pinhole. The collection includes a solid occluder, five slit sizes, single and multiple pinholes, a centering cross, a square grid, field masks and carriers for loose 21, 22 and 25 mm round optics.

[Browse the designs and illustrated guide](projects/trial-frame-accessories/) · [Download the prototype collection](https://github.com/tilmanjrauh/open-ophthalmology/releases/tag/trial-frame-accessories-v0.1.0)

## First project: trial-frame pinhole occluder

A printable disc with a rounded grip, a **37.9 mm outside diameter** and a **nominal 1.25 mm aperture**. It is intended for the 38 mm trial-lens format.

![Dimensioned pinhole design](projects/pinhole-occluder/docs/Pinhole_preview.png)

[Read the build documentation](projects/pinhole-occluder/README.md) · [Download the single-part STL](projects/pinhole-occluder/models/Pinhole_38mm_1p25mm.stl) · [View the editable source](projects/pinhole-occluder/source/make_pinhole.py)

| Evidence | Current status |
| --- | --- |
| Editable design and neutral model exports | Included |
| Digital geometry and original calculated toolpaths | Checked; scope and results included |
| Measurements of printed parts | Not reported |
| Independent reproduction | Not reported |
| Clinical evaluation and regulatory conformity | Not established by this release |

A ten-part print job was initiated on 26 November 2026. This repository does not report its completion or imply physical verification. The first useful contribution is a documented build with actual measurements, including failures.

## Build, inspect, improve

1. Read the [project page](projects/pinhole-occluder/README.md) and [print settings](projects/pinhole-occluder/PRINT_SETTINGS.md).
2. Slice the neutral geometry for your own printer, material and build plate.
3. Record each specimen in the [measurement log](projects/pinhole-occluder/validation/measurement_log.csv).
4. Share a build report or proposed change using this repository's issue templates.

[Contributing](CONTRIBUTING.md) · [Roadmap](ROADMAP.md) · [Changelog](CHANGELOG.md) · [Licence scope](LICENSE.md)

## Open licensing

Original hardware designs, their Python design source and geometric exports are released under **CERN-OHL-S-2.0**. Original documentation and illustrations are released under **CC-BY-SA-4.0**. The [licence map](LICENSE.md) identifies the scope and full texts. Future standalone software will receive an explicit project-specific licence when added.

Open licensing allows people to inspect, modify, make and share the design under the applicable terms. It does not establish that a particular printed object is clinically suitable. Keep physical verification, clinical evidence and regulatory status separate when describing a build.
