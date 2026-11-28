# Verification records

| File | Scope |
| --- | --- |
| `geometry_check.json` | Digital nominal geometry and mesh checks for the included model. |
| `source_reproduction_check.json` | Regeneration check comparing the released source's output with the included STL, neutral 3MF entries and geometry report. |
| `pinhole_concentric_toolpath_audit.json` | Historical clearance audit of the original calculated Snapmaker U1 machine file, identified by SHA-256. That file is not included. |
| `measurement_log.csv` | Empty recording form for ten specimens. Blank fields and `not_measured` entries are not results. |

The generator checks edge incidence for watertightness, directed-edge consistency, Euler characteristic and triangle area. Its constructed surface has one component and one central aperture. These checks do not measure a printed part or establish optical/clinical performance.

The historical toolpath report calculated the minimum clear diameter under an idealized extrusion-path model. Material flow, nozzle geometry, dimensional calibration, first-layer effects and post-processing can change the real aperture. A newly sliced machine file requires its own review. The presence of the report does not make the absent machine file a public release asset.

To add physical evidence, retain the source version and manufacturing settings, define the measurement method and acceptance criteria, and record individual specimens, including rejects. Do not copy nominal CAD dimensions into measurement fields. No physical measurements, independent reproductions, clinical evaluations or regulatory conformity are established by these files.
