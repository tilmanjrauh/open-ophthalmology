# Source provenance and publication record

## Maintainer and development

The project was developed by Tilman Julian Rauh through physical prototype iterations from V2 to V4. The maintainer's publication clarification confirms physical testing and feedback-driven revisions; clinical testing has not yet been performed. The available feedback and its limits are documented in [VERSION_HISTORY.md](VERSION_HISTORY.md), [TESTING_AND_VALIDATION.md](TESTING_AND_VALIDATION.md) and [testing_status.json](testing_status.json).

The concept was motivated by the difficulty of replacing a missing clinic instrument and the possibility of making an inspectable, lower-cost design. No verified cost comparison is claimed. This publication does not imply endorsement by a clinic, supplier or commercial instrument manufacturer.

## Frozen geometry

The immediate source is the verified V04 screw-cap handoff. The editable CAD, custom thread dependency, thirteen STLs, functional scale artwork and original eight-piece upgrade layout are preserved byte-for-byte. This publication adds public documentation, a full-build arrangement and repository integration material. It does not alter the hardware geometry.

| Source snapshot | SHA-256 |
|---|---|
| V04 main OpenSCAD source | `aefa4fc7b299b5728d781b11e514062db4cafeb5826daf45632b1cb10e1900c8` |
| Custom printed-thread library | `b1e65407cb5afcf753b13000f93ab8634b815083af650019360dbe3ce907a058` |
| Original eight-piece V04 upgrade 3MF | `8a460a20c985c3606a249d20478053e517335d27fc762054375d2c561c045a1e` |
| Source V04 handoff ZIP | `d5d8e99097d2b081b2d2bb4eed30d5488c2a1f2308c0116c0fe42620245970ac` |
| Preceding V3.5 lateral-fit handoff ZIP | `c8859a29d8491721640c7900b928d69625ff9beeef521a574a2ce27420d7ab79` |
| Recovered V02 source ZIP | `2721798bfb6bd41c43c7058302a4623ebeae7680e11c0724318a63d4d06bf3b1` |

The V04 export record separates five new screw-cap manufacturing types from eight carried-forward types. The four optional snap meshes preserve the preceding head/cap geometry; the other carried types are the rail, grippy clamp screw, end stop and old D10/D8 comparison block. Individual hashes are in [design/stl/EXPORT_RECORD.json](design/stl/EXPORT_RECORD.json) and the project manifest.

The original scale generator, omitted from the earlier V04 handoff, was recovered from the verified V02 package. The scale artwork itself is unchanged. Obsolete V02/V03 fit-fixture manufacturing files are not reintroduced by this publication; the revision history records why the fixture was removed.

## Current status versus historical reports

The engineering records distinguish nominal dimensions, digital tests and physical observations. Some records were written before the authoring environment had the maintainer's later physical-testing update. The publication documentation now states that V2–V4 were physically prototyped and tested. It does not invent a quantitative test dataset, process history or clinical result.

Current status summaries and active guides have been updated. Historical numerical reports retain their scope and source identities, with publication context where needed. A phrase such as “digital checks only” describes a report's method. The dated CAD header's lack of a physical-validation claim is not a statement that the project was never printed or physically tested. `testing_status.json` is the current publication-level summary.

## AI assistance and checking

AI assistance was used for parametric CAD scripting, design iteration support, mesh/layout checks, render scripts and documentation. The maintainer supplied the design requirements and the physical prototype feedback that drove revisions. Source hashes, exported meshes and recorded numerical checks make the digital work inspectable. The supplied images are CAD renders or diagrams, not photographs of tested devices.

No formal independent physical replication, blinded comparison dataset, accuracy specification or clinical-validation result is supplied by this publication. These are documentation limits, not a denial of the maintainer's hands-on development.

## Dependencies and external references

OpenSCAD, Blender, Python, ReportLab, Pillow, DejaVu fonts and optional NumPy/SciPy/lib3mf are external tools. Their source, binaries, OEM printer profiles and machine G-code are not distributed here. Their own terms apply; the project's licences do not relicense dependencies or external product information.

Previous component/background references are retained for identification:

- [Edmund Optics #48-450 mirror reference](https://www.edmundoptics.de/p/35-x-50mm-enhanced-aluminum-4-6lambda-mirror/8696/).
- [Avery Zweckform 3552 printable-film example](https://www.avery-zweckform.com/produkt/overheadfolien-3552).
- [Prusa Research: Modeling with 3D printing in mind](https://help.prusa3d.com/article/modeling-with-3d-printing-in-mind_164135), previously consulted during V03 development.

These identify design references. They do not assert current prices, availability, supplier endorsement or material qualification.

## Repository integration

The 29 November 2026 prototype release contains CAD V04. To identify a build, record [the source tag](https://github.com/tilmanjrauh/open-ophthalmology/tree/hertel-v0.4.0/projects/hertel-exophthalmometer) and the hash of the files used. The [release notes](https://github.com/tilmanjrauh/open-ophthalmology/releases/tag/hertel-v0.4.0) and the source archive's `RELEASE_INFO.json` identify the exact Git commit.

Licensing follows the existing repository policy in [LICENSE.md](LICENSE.md), with file-scoped annotations in the repository's `REUSE.toml` and complete licence texts in `LICENSES/` at repository/archive root.
