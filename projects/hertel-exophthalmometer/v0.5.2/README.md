# Hertel-style exophthalmometer V05.2

[Download the prototype](https://github.com/tilmanjrauh/open-ophthalmology/releases/tag/hertel-v0.5.2) · [Build guide](BUILD.md) · [Testing status](#testing-status) · [V04 archive](https://github.com/tilmanjrauh/open-ophthalmology/releases/tag/hertel-v0.4.0)

The two mirror housings now have rounded seats at the outer corners and guards around the mirror recesses. The base scale faces the examiner. Each screw-retained cap carries a second scale with black graduations and a gold mark at 18 mm.

![Printed V05.2 frame on a wooden table with two black housings, marked caps and a graduated rail](hertel-v052-assembly.webp)

## Choose a build

| Starting point | File |
| --- | --- |
| New frame, 12 pieces on one plate | [Neutral 3MF](V05_2_complete_build.multimaterial.3mf) or [Snapmaker U1 layout](U1_complete_marked.3mf) |
| V04 frame | [Replace both heads, both caps and the rail](V05_2_upgrade.multimaterial.3mf). Reuse the seven screws and update the mirror artwork. |
| V05.1 frame | [Replace the two caps](V05_2_caps_only.multimaterial.3mf) |
| Adapt the design | [OpenSCAD entry point](hertel_bench_v05_2.scad) and [STL inventory](inventory.json) |

Choose a local printer profile and slice the layout before printing. Mirrors and transparent film are separate components. See the [build guide](BUILD.md) for dimensions, colour assignments, assembly, scale interpretation and checks.

## Photographs

The two heads slide on the rail. In the front view, the left head rests against the stop and the right head has the window for reading the base scale. The cap markings run in opposite directions. The gold stripe identifies the 18 mm reference on each nominal 0–30 mm scale. It should not be used as a fixed alignment point for all readings.

| Left head at the stop | Right head | Base scale and pointer |
| --- | --- | --- |
| [![Mirror cap numbered from 30 to 0 above the left head](hertel-v052-fixed.webp)](hertel-v052-fixed.webp) | [![Opposite cap numbered from 0 to 30 above the sliding head](hertel-v052-slider.webp)](hertel-v052-slider.webp) | [![Close view of the window and pointer below the clamp screw](hertel-v052-base.webp)](hertel-v052-base.webp) |

[Open the full assembly photograph](hertel-v052-assembly.webp). Photographs by Tilman Julian Rauh, 6 December 2026.

## Testing status

The photographs show a printed and assembled frame. The front-film slots appear empty, and the images do not establish whether either mirror is installed. The builder reported hands-on testing of V2–V4. Those results do not establish how the new scales perform.

The digital checks cover the design and file geometry. Calibration, repeatability, comparison with a reference instrument and clinical validation remain open. **For bench development only. Do not use for patient examinations or clinical decisions.**

## Source and reuse

The design files come from the V05.2 measuring-cap build. Preparation for publication included AI assistance with documentation, removing printer-specific profiles, adapting the scripts to this directory and running the digital checks. The [export record](EXPORT_RECORD.json) and [inventory](inventory.json) identify the meshes.

Tilman Julian Rauh, Open Ophthalmology, 6 December 2026. Cite the [tagged source](https://github.com/tilmanjrauh/open-ophthalmology/tree/hertel-v0.5.2/projects/hertel-exophthalmometer/v0.5.2) as `hertel-v0.5.2`. [Citation metadata](CITATION.cff) · [Licence scope](LICENSE.md) · [SHA-256 checksums](SHA256SUMS.txt)
