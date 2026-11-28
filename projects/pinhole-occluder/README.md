# Trial-frame pinhole occluder

**Version 0.1.0 · Digital design checked · Physical measurements not reported**

A printable disc with a rounded side grip for the 38 mm trial-lens format. This is the first Open Ophthalmology hardware project. Its nominal geometry is available for inspection, reproduction and adaptation; this release does not establish equivalence to a commercial device.

## Geometry and files

| Parameter | CAD nominal value |
| --- | ---: |
| Outside diameter | 37.9 mm |
| Central aperture | 1.25 mm |
| Rim thickness | 2.40 mm |
| Central membrane thickness | 0.96 mm |
| Grip width | 9.0 mm |
| Overall length including grip | 49.9 mm |

![Dimensioned design preview](docs/Pinhole_preview.png)

- [Single-part STL](models/Pinhole_38mm_1p25mm.stl), in millimetres.
- [Neutral 3MF](models/Pinhole_10x_geometry.3mf), containing ten arranged instances.
- [Editable Python generator](source/make_pinhole.py) and [dependencies](source/requirements.txt).
- [Print settings](PRINT_SETTINGS.md), [provenance](PROVENANCE.md) and [project metadata](project.json).
- [Geometry check](validation/geometry_check.json), [historical toolpath audit](validation/pinhole_concentric_toolpath_audit.json) and [blank measurement log](validation/measurement_log.csv).

The generator is the preferred editable hardware source. STL and neutral 3MF are geometric exports. The ten-part layout was arranged for a 270 mm build plate; rearrange it for your own machine. No OEM slicer profile or ready-to-run machine G-code is included.

## Regenerate the design

Use Python 3 with NumPy and Pillow. From this project directory:

```sh
python -m pip install -r source/requirements.txt
python source/make_pinhole.py --output-dir generated
```

The generator writes a single-part STL, a ten-part layout STL, a neutral ten-part 3MF, a geometry report and a preview image to the chosen directory. Its default output directory is `generated/` within this project. Geometry parameters are near the top of the source. Review the full cross-section and handle construction when changing them; a dimension change requires new checks and does not automatically preserve trial-frame compatibility.

## Print and check

Start with the neutral geometry and a suitable local slicer profile. The [documented initial configuration](PRINT_SETTINGS.md) used black PLA, a 0.4 mm nozzle, 0.08 mm layers and ten concentric top layers. Its time and material figures are estimates, not observed manufacturing results.

After printing and cooling, record each part separately:

1. Measure aperture size in two directions with a method suitable for a 1.25 mm opening. Record units, instrument resolution and uncertainty where known.
2. Measure outside diameter, rim and membrane thickness; inspect roundness, burrs, strings and sharp edges.
3. Check opacity against a defined light source, recording the method and any leakage outside the intended aperture.
4. Check fit in an identified trial frame without forcing the part.
5. Record failed or rejected parts and their reasons, linking photographs and measurements to this version and its print settings.

Define acceptable limits before treating a result as a pass. An independent reproduction on another printer is a useful next step after the initial measurements.

## Evidence and limitations

The mesh was checked for watertightness, orientation and non-degenerate triangles. The original calculated U1 toolpaths retained a central opening under the audit's geometric assumptions. Those paths are not included here and the audit is a historical report, not a guarantee about a newly sliced file or real extrusion. See [validation notes](validation/README.md).

The intended design is a trial-frame pinhole occluder. Physical measurements, clinical performance, cleaning/disinfection compatibility, durability and regulatory conformity have not been established by this release. No ISO compliance, certification or clinical equivalence is claimed. Do not infer a validated cleaning procedure from the use of PLA or from successful printing.

## Licence and references

The original design source and geometry use **CERN-OHL-S-2.0**; original documentation and illustrations use **CC-BY-SA-4.0**. See the [repository licence map](../../LICENSE.md).

The dimensional reference is the [OCULUS 1.25 mm pinhole trial lens](https://www.oculus.de/de/produkt/lochblende-125-mm-tl/). The rim, grip, thicknesses and chamfers are this project's design choices. The referenced manufacturer does not endorse this prototype. Further details are in [PROVENANCE.md](PROVENANCE.md).
