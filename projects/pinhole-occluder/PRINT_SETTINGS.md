# Initial manufacturing settings

These settings document the original ten-part job initiated on 26 November 2026. They are a baseline for reproduction, not a universal printer profile. The repository does not report completion or measured output from that job.

| Item | Initial setting |
| --- | --- |
| Printer | Snapmaker U1 |
| Material | Black PLA |
| Nozzle / selected head | 0.4 mm / head 4 (zero-based tool 3) |
| Build surface | Textured PEI |
| Orientation | Flat, aperture axis vertical |
| Layer height / first layer | 0.08 mm / 0.16 mm |
| Top solid layers / pattern | 10 / concentric |
| Internal solid fill | Concentric |
| Bottom solid layers / pattern | 1 / monotonic |
| Infill / walls | 100% / 4 |
| Supports / brim / ironing | None |
| Outer wall speed | 25 mm/s |
| Nozzle / bed setpoint | 220 °C / 65 °C |
| Pre-print options | Automatic bed levelling and extrusion-flow calibration enabled |
| Estimated time, ten parts | 3 h 33 min 54 s |
| Estimated material, ten parts | 20.38 g |

The 0.96 mm membrane consists of the first layer and ten subsequent 0.08 mm layers. Internal solid fill was also set to concentric so the ten layers above the first membrane layer follow that pattern. Walls, gap fill and joining segments remain distinct slicer features; not every line is a circle.

Use material- and machine-appropriate temperatures and calibration. Review plate dimensions, tool selection, orientation, first-layer settings and the central opening in your own preview. The neutral 3MF contains ten instances arranged on a 270 mm plate. Start with one part or rearrange the instances if needed for your equipment.

Report the exact slicer version and deviations when sharing a reproduction. Do not treat the historical U1 aperture audit as verification of your slice. Record actual print time, material consumption, rejects and cost assumptions separately from estimates.

OEM-derived slicer profiles and machine G-code are omitted from the public package. The original design and these manually documented settings are provided so users can prepare their own local machine files.
