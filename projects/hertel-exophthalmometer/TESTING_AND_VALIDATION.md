# Testing and validation status

## V05.2

The photographs show a printed and assembled frame. The front-film slots appear empty, and the images do not establish whether either mirror is installed. The builder reported hands-on testing of V2–V4. Those results do not establish how the new scales perform.

The digital checks cover the design and file geometry. Calibration, repeatability, comparison with a reference instrument and clinical validation remain open. **For bench development only. Do not use for patient examinations or clinical decisions.**

[Photographs](v0.5.2/#photographs) · [V05.2 bench checks](v0.5.2/BUILD.md)

## Historical record through V04

**The Hertel project was physically prototyped and tested through V2–V4.** Changes to retention, printed threads, grips, contact geometry, film supports and guide fit were informed by hands-on development feedback. **Clinical testing and validation have not yet been performed.**

This statement reflects the maintainer's explicit clarification supplied for publication. It updates earlier authoring-time wording that described a new revision as not yet physically tested in the CAD-authoring workspace. The available physical evidence is qualitative development feedback. The documentation does not yet contain a structured dataset sufficient to claim a measurement accuracy, repeatability limit, rated retention strength or service life. Lack of such a dataset must not be restated as lack of physical prototyping.

The [machine-readable record](testing_status.json) is the authoritative publication summary. The [version history](VERSION_HISTORY.md) links reported observations to the design responses.

## Evidence matrix

| Evidence | What is established in the available record | What it does not establish | Source |
|---|---|---|---|
| **V2–V4 physical development** | The maintainer confirms physical printing/testing and revisions based on that experience. | A complete run log, replicate count, per-feature quantitative result or clinical performance. | Current maintainer clarification, recorded in `testing_status.json`. |
| **Early printed assembly** | Overall print success was reported, together with loose end retention, cap-overhang difficulty, pointed contacts and fragile film supports. | Measured failure loads, dimensional offsets, injury outcomes or a controlled comparison of materials. | `reports/baseline_v03/CHANGES_V03.md`. |
| **Printed-thread fit comparison** | In the two existing coupon rows, 0.50 mm was preferred over 0.35 and 0.65 mm. The CAD identifies these as the custom D10/D8 rows. | A measured 0.50-mm physical gap, universal fit across materials/printers, or a torque rating. | `reports/PRINT_FEEDBACK.json`. |
| **Guide fit and clamping** | Good vertical fit and small horizontal/yaw movement after tightening were reported, motivating the narrower Y passage. | A calibrated displacement measurement or proof that the revised guide eliminates all movement. | `reports/PRINT_FEEDBACK.json`; design response in `reports/LATERAL_FIT_CHANGE_QA.json`. |
| **Mirror-cap retention** | Broken clips on the newest prototype were reported; printed screws were requested because the existing screw approach worked well. Physical iteration through V04 is confirmed. | An identified fracture mechanism, exact failed printed revision, cycle-life result or cap-retention load. | `reports/PRINT_FEEDBACK.json`; current maintainer clarification. |
| **V04 digital mesh checks** | All 13 supplied STL types passed recorded closedness, orientation and single-shell checks, with no duplicate or degenerate faces. | General proof against every self-intersection, print quality, material strength or physical fit. | `design/cad/mesh_qa.json`; `design/stl/EXPORT_RECORD.json`. |
| **V04 cap-fastener geometry** | Eleven recorded current-mesh cases passed: seated and coupled-motion thread fits on both sides, intended planar contacts, optical-media clearance and a deliberately incorrect-phase positive control. | Printed torque capacity, wear, mirror retention under handling, or user performance. | `reports/MIRROR_CAP_SCREW_QA.json`; `reports/mirror_cap_checks.scad`. |
| **V04 print arrangement** | The eight-piece upgrade 3MF passed recorded geometry/readback checks, with all 28 pairwise reserved-envelope comparisons clear on the nominal planning bed. | A verified slicer profile, actual machine toolpaths or a record of a particular print run. | `reports/LAYOUT_QA.json`; `plans/print_plan.json`. |
| **Ideal optical model** | The archived numerical check compared scalar and vector formulations over 102,114 configurations and found mathematical consistency under its stated ideal assumptions. | Device measurement accuracy, real aperture visibility, curved-cornea performance or clinical validity. | `reports/OPTICAL_MATH_CHECK.json`; `design/docs/optics_check.md`; `design/tests/check_optics.py`. |

The physical observations and the digital checks are complementary records. Neither should be used as a substitute for the other.

## Scope of the physical evidence

The feedback identifies the development problems that drove the revisions, including a useful thread-allowance comparison and the distinction between vertical and horizontal guide fit. The latest clarification confirms that the V2–V4 sequence involved physical testing; the publication therefore describes V04 as part of a physically tested prototype lineage.

The supplied records do not contain a complete, version-by-version test protocol, actual dimensions for each printed component, material/batch history, nozzle and slicer settings for every run, a defined loading method, a repeat count, or raw optical-comparison measurements. In particular, the documented 0.50-mm coupon preference is specific evidence for the original D10/D8 rows. The broader V04 physical-testing statement should be reported as given, without inventing a separate numerical result for its D6 cap threads.

A photograph or build log added later should identify its actual design version and material. The CAD illustrations currently supplied are renders of exported meshes, with illustrative optical media; they are not photographs of the physical test articles.

## Optical questions that remain to be measured

The existing optical derivation is specific to the supplied coordinates and an ideal point target. It documents that using the red 18-mm guide mark as a fixed alignment for every reading produces a modeled compression toward 18 mm. Matching corresponding nearby front-scale and mirror-scale ticks is the intended alignment approach. The 18-mm mark is an orientation aid, not a demonstrated universal alignment or calibration point. The derivation and its examples are in `design/docs/optics_check.md`.

The recorded nearest-tick numerical residual is only one modelled parallax component. It must not be advertised as total device accuracy. Actual coating and marking planes, mirror mounting, scale fabrication, finite visibility, positioning of a curved target and observer variability still need an explicit measurement record.

Physical prototyping also does not establish a clinical acceptance threshold. No such threshold or accuracy specification is assigned in this release.

## Prospective nonclinical characterization

The following is a practical next-stage plan, not a claim that these measurements have already been completed. Define the endpoints and comparison conditions before collecting data, and retain the raw results.

1. **Identify each build.** Record the design/source hash, STL/3MF identifier, printer, nozzle, filament, layer schedule, wall settings, orientation and any compensation or post-processing. Give each assembled device its own identifier. Record mirror dimensions and the actual scale/film construction.
2. **Document fit and retention.** Record rail travel, clamp release/relocking, cap seating, screw travel and mirror clearance. If load, torque, displacement or cycling are measured, record the method and instrument resolution. Distinguish finger-operated observations from instrumented values. Keep both successful and failed trials.
3. **Locate the datums.** Measure the actual rail and guide dimensions, contact reference, mirror-coating plane and scale-marking planes. Check scale pitch over a measured span. A nominal CAD dimension is not an independently measured reference.
4. **Use independently positioned targets.** Begin with a sharp point or cross at known anterior positions and lateral distances. Record the reference instrument and its uncertainty/resolution. Sample the intended operating range and its extremes; do not assess scale behavior at only one point.
5. **Characterize alignment.** Compare the fixed-18 alignment and corresponding-tick method under controlled observer/camera positions and distances. Record visibility or ambiguity as well as numerical readings. Then introduce deliberate, recorded alignment offsets to assess sensitivity.
6. **Test repositioning and observer effects.** Repeat complete removal/repositioning/relocking, rather than only rereading an unchanged setup. Include independent printed assemblies and more than one observer when available. Keep device, observer, session, target and repeat identifiers so sources of variation can be separated.
7. **Introduce representative geometry.** After the point-target stage, use a dimensionally characterized curved target and representative rim-contact arrangement. Record how contact placement and force are controlled. This adds information that the ideal point-target model does not contain.
8. **Compare with an industrial Hertel instrument.** Use the same independently characterized phantom settings and document the comparator's identity and setup. Treat its reading as a comparator observation rather than automatically as exact ground truth. Report bias, spread and any position-dependent trend with the raw paired data. Reserve independent positions or assemblies when evaluating a fitted correction.

For each planned experiment, choose the number of builds, repeats and observers to answer a defined question; no retrospectively invented sample size is supplied here. Record any design change during testing and keep pre-change and post-change results distinguishable.

A later clinical study would require a separate protocol, appropriate institutional review and a defined analysis plan. This repository package does not report such a study or clinical results.

## Handling historical reports

Preserve the engineering reports and their hashes as records of what was checked at that stage. A statement such as “digital checks only” defines a particular report's scope. A statement such as “not physically tested in this workspace” is an authoring-time status, superseded at project level by the maintainer's current clarification.

When preparing a release page, project catalogue or poster, use the current status at the top of this document. Suitable short wording is:

> Physically prototyped and tested through iterative development from V2 to V4. Digital geometry and assembly checks are documented. Clinical validation is pending; no quantified measurement-accuracy specification is claimed.

Do not replace this with either “CAD-only/untested” or “clinically validated.”
