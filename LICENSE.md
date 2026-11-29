# Licence scope and notices

Copyright 2026 Tilman Julian Rauh, to the extent copyright subsists in the original material.

This repository uses two licences. A file's path and the mapping below determine which applies; a software licence is not silently substituted for the design-source licence.

| Material | Licence |
| --- | --- |
| `projects/pinhole-occluder/source/` — original Python design generator and its dependency declaration | [CERN Open Hardware Licence v2 — Strongly Reciprocal](LICENSES/CERN-OHL-S-2.0.txt), SPDX `CERN-OHL-S-2.0` |
| `projects/pinhole-occluder/models/` — original STL and neutral 3MF geometry | CERN-OHL-S-2.0 |
| `projects/hertel-exophthalmometer/` — OpenSCAD designs, custom thread source, STL/3MF geometry, functional scale artwork, layout plans and supporting design/export/check scripts | CERN-OHL-S-2.0 |
| Original Markdown, illustrations, JSON reports/metadata, CSV forms, citation metadata and issue templates | [Creative Commons Attribution-ShareAlike 4.0 International](LICENSES/CC-BY-SA-4.0.txt), SPDX `CC-BY-SA-4.0` |
| `LICENSES/` | Authoritative licence texts; their own notices govern these texts |
| External dependencies and referenced third-party material | Their respective terms; not relicensed or bundled by this repository |

`REUSE.toml` supplies machine-readable file annotations. SPDX notices also appear in the Python design source. The generator is the preferred editable source of the pinhole hardware, so it is included within the hardware licence scope even though its syntax is Python. The dependencies listed in `requirements.txt` are external packages; no third-party package source or binary is distributed here. The Hertel scale SVG/PDF files are functional dimensional markings supplied as hardware-design source. They fall within that project’s hardware scope; explanatory diagrams, rendered illustrations and test reports remain documentation under CC BY-SA 4.0. See the project’s [file-level licence scope](projects/hertel-exophthalmometer/LICENSE.md).

You may redistribute and modify the covered hardware source under CERN-OHL-S-2.0. If you make or convey products or modified source, follow the licence's source-availability, notice and other conditions. Read the full text for the precise definitions and obligations. Attribution for original documentation and illustrations is: **Tilman Julian Rauh, Open Ophthalmology**, together with a link to the source version and the CC BY-SA 4.0 licence, and an indication of changes where applicable.

**Source location:** https://github.com/tilmanjrauh/open-ophthalmology . Each project records its own version and release tag; preserve the exact source URL and version when redistributing or building from a copy.

OEM-derived slicer projects, printer macros, firmware and machine G-code are deliberately not included. The documented settings and original neutral model are provided so each maker can prepare a suitable local slice. Names of referenced products identify dimensional references or equipment, without implying endorsement.

No blanket licence is assigned to future standalone software. Each such project must state its own licence and dependency notices before release. The full licence texts contain their warranty and liability provisions; openness is not a clinical validation or a conformity claim.
