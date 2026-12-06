# Hertel project licence scope

[V05.2 file-level scope](v0.5.2/LICENSE.md) covers the new source and photographs. The V04 mapping follows.

Copyright 2026 Tilman Julian Rauh, Open Ophthalmology, to the extent copyright subsists in the original material.

This project follows the repository’s existing two-licence policy. It introduces no new standalone software licence. The repository’s `REUSE.toml` supplies file-level notices without changing the frozen CAD, mesh or artwork bytes.

| Files | Licence |
| --- | --- |
| OpenSCAD design and custom thread source in `design/cad/` | CERN-OHL-S-2.0 |
| STL parts and geometry-only 3MF layouts | CERN-OHL-S-2.0 |
| Functional scale SVG/PDF artwork in `design/scales/` | CERN-OHL-S-2.0 |
| Layout plans and scripts used to export, reproduce, check or render the hardware design | CERN-OHL-S-2.0 |
| Original guides, revision history, metadata, test reports, blank measurement forms and rendered illustrations | CC BY-SA 4.0 |
| Explanatory plate PNG/SVG previews | CC BY-SA 4.0 |
| External tools and referenced third-party material | Their respective terms; no external package source, binaries or product artwork are relicensed here |

The scale artwork is part of the dimensional hardware design: its tick spacing and placement form a measurement component. This differs from an explanatory illustration of the instrument. Both licence scopes preserve attribution and the applicable notices.

Full texts: [CERN-OHL-S-2.0](../../LICENSES/CERN-OHL-S-2.0.txt) and [CC BY-SA 4.0](../../LICENSES/CC-BY-SA-4.0.txt). Standalone source archives must include these complete texts and preserve paths or provide equivalent local links.

Attribution for original documentation and illustrations: **Tilman Julian Rauh, Open Ophthalmology**, with the source version and applicable licence, and an indication of changes where relevant. The source for V04 is available under [the hertel-v0.4.0 tag](https://github.com/tilmanjrauh/open-ophthalmology/tree/hertel-v0.4.0/projects/hertel-exophthalmometer).

OpenSCAD, Blender, Python and optional mesh libraries are external tools. They are named for reproducibility, not bundled or relicensed. Product and manufacturer names identify design references or equipment and do not imply endorsement. Printer connection details, OEM machine profiles and G-code are excluded.

The project’s physical development status and clinical-validation status are documented in [TESTING_AND_VALIDATION.md](TESTING_AND_VALIDATION.md). Licensing the source does not add a clinical or conformity claim.
