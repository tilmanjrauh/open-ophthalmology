# Trial-frame occluders and lens carriers

**Prototype v0.1.0 · 20 masks · 3 two-piece lens carriers**

This collection uses the [original pinhole occluder’s](../pinhole-occluder/) rounded grip and 37.9 mm disc for the 38 mm trial-frame format. The rim is 2.40 mm thick, the grip is 9 mm wide and the masks have a 0.96 mm membrane. The carriers use the same external profile with an internal lens seat.

![Eight of the trial-frame accessories, including a solid disc, slit, pinhole array, grid, centering cross and two-piece lens carrier](occluder-gallery.png)

[Download all STLs, plates, editable source and checks](https://github.com/tilmanjrauh/open-ophthalmology/releases/download/trial-frame-accessories-v0.1.0/trial-frame-accessories-v0.1.0.zip) · [Illustrated file guide (PDF)](https://github.com/tilmanjrauh/open-ophthalmology/releases/download/trial-frame-accessories-v0.1.0/occluder-file-guide.pdf) · [Versioned release](https://github.com/tilmanjrauh/open-ophthalmology/releases/tag/trial-frame-accessories-v0.1.0)

## Choose a design

| Accessory | Nominal geometry |
| --- | --- |
| Solid occluder | Fully opaque design. The printed disc needs an opacity check. |
| Stenopaic slits | 0.50, 1.00, 1.25 or 2.00 mm wide × 15 mm long, plus 1.00 × 23 mm. The long axis is perpendicular to the grip. |
| Single pinholes | 0.8, 1.0, 1.5, 2.0 and 3.0 mm. The original [1.25 mm pinhole](https://github.com/tilmanjrauh/open-ophthalmology/releases/tag/pinhole-v0.1.0) is a separate release. |
| Multiple pinholes | Seven 1.25 mm holes or thirteen 1.5 mm holes. Both arrays use 3.5 mm spacing between nearest centres. |
| Two-hole Scheiner disc | Two 1.0 mm holes spaced 3.0 mm centre-to-centre. |
| Cross aperture and centering cross | A 1 mm wide, 5 mm tip-to-tip open cross, and a separate pair of opaque 1.2 mm bars across a 28 mm open field. |
| Square grid | Nine 5 mm square openings with 1.2 mm bars. |
| Field masks | A semicircle, a 6 mm central stop supported by a 1.2 mm bar, and a plain 28 mm open reference ring. |
| Empty lens carriers | Three matched body and retainer pairs for round, unmounted 21, 22 or 25 mm optics. Their clear openings are 19, 20 and 23 mm respectively. |

The solid disc, selected slits and pinholes, cross pattern and 13-hole array have catalogue references. The grid, field masks and other comparison geometries are experimental designs. [Design references](DESIGN_REFERENCES.md)

## Print and check

For a first build, choose one STL and print it flat. To identify parts on a full build, keep the plate map beside the printer while removing them. One neutral 270 × 270 mm layout holds all 20 masks. A second holds the three carrier bodies with their matching clips.

The baseline from the pinhole project is black PLA, a 0.4 mm nozzle, a 0.16 mm first layer and 0.08 mm subsequent layers, with ten concentric top layers and concentric internal solid fill. Slice for the printer and material you actually use. Inspect narrow slits for closure, check opaque regions for light leaks and measure the finished apertures. Digital dimensions and toolpaths cannot establish actual fit or clinical performance.

**For carriers, measure the loose optic before printing.** All supplied bodies target a 1.00 mm edge where the lens rests on its outer 1 mm annulus. The editable design supports 0.48–1.08 mm contact thickness. An assembled 38 mm trial lens fits its own frame directly. Test each printed body and C-ring with a sacrificial blank over a tray. Lens retention, centration and optical performance require physical assessment.

## Edit and rebuild

[Mask dimensions and opening shapes](designs.py) · [Mask generator](make_occluders.py) · [Carrier generator](make_carriers.py) · [Plate generator](make_plates.py)

The mask generator requires Python 3 and NumPy. The carrier and 3MF generators use Python’s standard library. From this folder:

```sh
python -m pip install numpy
python make_occluders.py --output-dir build/family
python make_carriers.py --output-dir build/carrier
python make_plates.py --family-models build/family/models --carrier-models build/carrier --output-dir build/plates
```

To adapt a carrier, pass `--diameter` and `--edge-thickness` in millimetres to the carrier generator. To share measurements, include the file name, version, material, measurement method and frame model in a [build report](https://github.com/tilmanjrauh/open-ophthalmology/issues/new/choose).

Original design sources, STL and 3MF geometry use [CERN-OHL-S-2.0](../../LICENSES/CERN-OHL-S-2.0.txt). Original documentation and illustrations use [CC BY-SA 4.0](../../LICENSES/CC-BY-SA-4.0.txt).
