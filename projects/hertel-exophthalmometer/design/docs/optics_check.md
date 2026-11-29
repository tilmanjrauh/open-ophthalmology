# Independent optics check: Hertel bench concept v0.1

Date: 2026-11-25. Units: millimetres.

**Status: analytical and numerical checks of an ideal geometric model only. No printed device, optical component, phantom measurement, human measurement or clinical performance has been validated.**

## Coordinates and ideal assumptions

The right orbital-rim datum is `(0, 0)`. An ideal point target is `T = (-d, e)`, where `e` is its true anterior protrusion along positive y, and `d` is its lateral distance inward from the datum. The infinitely thin front reflective surface lies on `x - y = c`, with `c = 5`. Its centre is `(20, 15)` and its in-plane tangent is `(1, 1)/sqrt(2)`. The observer is `E = (a, Y)`, in front of the device. We assume exact dimensions, a perfectly flat front-surface mirror, an exactly coplanar scale, one stationary observing eye, and an ideal point target. The third coordinate z does not enter the horizontal-plane calculation.

The model excludes mirror flatness errors, scale thickness and offsets, printer distortion, assembly errors, finite apertures and occlusion, soft-tissue contact, observer uncertainty, and the change in the apparent silhouette of a curved corneal surface. It therefore cannot establish clinical accuracy even if every equation and numerical check passes.

## Nominal mirror geometry and scale spacing

An incoming ray along positive x reflects along positive y. The nominal ray from a target at y = e strikes the mirror at `(e + 5, e)`.

Its signed distance along the mirror tangent from `(20, 15)` is:

`u = sqrt(2) * (e - 15)`.

Thus **1 mm of AP protrusion corresponds to sqrt(2) mm, approximately 1.414214 mm, measured physically along the diagonal mirror scale**. This spacing is correct for the ideal nominal ray, not a correction for an arbitrarily positioned observer.

The full 50-mm tangential mirror length has y extent `15 +/- 25/sqrt(2)`, approximately `-2.678 to 32.678`. A centred 47.5-mm clear tangential aperture has y extent approximately `-1.794 to 31.794`. These are aperture limits for the reflection point. They are not a demonstrated usable measurement range or an accuracy specification.

## Derivation of the apparent reading

Reflection of `T = (-d, e)` in `x - y = c` gives the virtual target:

`T_virtual = (e + c, -d - c)`.

Intersect the line from `E = (a, Y)` to this virtual target with the mirror. If `p` is the y coordinate of that intersection and hence the apparent scale reading, then:

`p = [Y*e + (a-c)*(d+c)] / [Y + d + e + 2*c - a]`.

Define `q = a-c`, the nominal scale value towards which this observer position is aligned. The same formula and its bias can be written:

`p = [Y*e + q*(d+c)] / [Y + d + e + c - q]`

`p - e = (q-e)*(d+e+c) / [Y + d + e + c - q]`.

All examples below have positive denominators and an observer in front of the forward guide. `Y` is measured from the datum, not from the guide.

## A fixed 18-mm alignment marker is exact only at 18 mm

The original forward marker is at `(23, 60)` and corresponds to mirror tick `(23, 18)`. Aligning these horizontally constrains `a = 23`, hence `q = 18` and:

`p - e = (18-e)*(d+e+5) / [Y + d + e - 13]`.

For `d = 25`, `Y = 300`:

| True e | Apparent p | Bias p-e |
|---:|---:|---:|
| 0 | 1.730769 | +1.730769 |
| 10 | 10.993789 | +0.993789 |
| 15 | 15.412844 | +0.412844 |
| 18 | 18.000000 | 0 |
| 20 | 19.698795 | -0.301205 |
| 25 | 23.857567 | -1.142433 |
| 30 | 27.894737 | -2.105263 |

This is systematic compression of the indicated range towards 18 mm. A perfect print and correct scale spacing do not remove it. A one-point zero/calibration at 18 mm would miss the problem. Fixed numerical correction is also inappropriate because the bias depends on both `d` and the observing distance `Y`.

## Proposed forward scale and corresponding-tick alignment

A forward transparent guide at `y = 60` can mark nominal values `q = 0..30` at `x = q + 5`, i.e. `x = 5..35`. Its tick spacing along x is therefore **1 mm**, whereas the diagonal mirror scale has physical spacing **sqrt(2) mm**.

Horizontally align a chosen front tick q with the same mirror tick q. Those two marks have the same x coordinate but different y coordinates; in the ideal model their horizontal alignment constrains `a = q + 5`. If q exactly equals the true reading e, the bias equation gives `p = e` for every allowed d and Y. This removes this specific horizontal parallax term under the stated assumptions.

The alignment strip may sit below the upper corneal target in z. That does not change the horizontal x-y derivation. Matching the horizontal positions of corresponding vertical tick marks, observed with the same eye, still constrains `a = q + 5`; it does not require the corneal target and lower scale to have the same height. It does not, however, prove that both marks and the target will be visible, legible, or easy to align in the actual device. Camera/eye roll, vertical occlusion and practical viewing geometry still require physical checks.

An exactly matching continuous guide is an ideal limit. With a nearest 1-mm guide tick, `abs(q-e) <= 0.5`, so the residual horizontal parallax is bounded by:

`abs(p-e) <= 0.5 * (d+e+5) / [Y + d + e + 5 - q]`.

This is a bound on one modelled parallax component, **not** the total measurement error or a clinical tolerance. It assumes the correct nearest tick is chosen, alignment itself is exact, and all other ideal assumptions hold. The target value is initially unknown, so an actual measurement protocol may require iterative alignment and must be tested for ambiguity and observer error.

## Scale plane and fabrication

The mirror scale must be referenced to the **actual first reflective surface**, or its offset must be explicitly included in the model and calibration. A normal household mirror reflects primarily behind the glass, creating a different geometry with refraction and potentially double images. A raised printed strip or transparent overlay is not automatically coplanar with the reflective surface.

Both the target and observer lie on the `x - y < 5` side. The reflective coating must face that side; the substrate/backing lies on the `x - y > 5` side. Referencing a substrate midplane or rear surface as `x - y = 5` would shift the intended optical datum.

A practical alternative to marking the optical coating is an adjacent nonreflective scale strip whose marking surface is demonstrably coplanar with the mirror coating. Do not assume that placing a strip on the mirror substrate achieves this. If the strip is at a different plane, model its actual coordinates and test it. This note is a geometric requirement, not advice to engrave, scratch or apply untested materials to a precision mirror.

## Useful bench validation before considering people

1. Begin with a sharp point/cross target at independently measured AP positions. Measure its datum distance with an independent instrument, not nominal CAD dimensions alone.
2. Test multiple values over the full intended range, including low and high extremes, and several lateral distances d. Test the industrial comparator on the same phantom as a separate comparator rather than assuming its reading is exact.
3. Place a camera or observing eye at known horizontal positions and distances. First show the fixed-18 compression, then check the corresponding-tick guide. Repeat with deliberate small alignment deviations.
4. Check mirror and guide scale dimensions and planes, aperture visibility and physical occlusion. Use actual mounted mirrors and the intended finished scales.
5. After point-target checks, use a known curved target and representative rim-contact geometry. Its silhouette is a different optical problem from an ideal point and may introduce additional error.
6. Repeat with independent printed assemblies and full repositioning. Record residual errors before changing the design. Any fitted correction must be verified on separate positions/assemblies.

The companion `tests/check_optics.py` independently reflects a point using vector operations, intersects the viewing line with the mirror, checks the specular reflection law, and compares the result with the scalar equations. It tests e = 0..30 in 0.5-mm steps, d = 10..40 in 1-mm steps, and Y = 150..1000 in 50-mm steps, for fixed-18, exactly matched and nearest-tick observer positions. It does not check real-device feasibility.

## Provenance

This note is an original geometric derivation for the specific proposed bench CAD coordinates, not a claim about a published commercial design. No empirical measurements were available for this check.
