# Engineering evidence and current testing status

**Current project status:** physically prototyped and tested through iterative development from V2 to V4; clinical validation pending. Read [TESTING_AND_VALIDATION.md](../TESTING_AND_VALIDATION.md) and [testing_status.json](../testing_status.json) for the authoritative publication summary.

The files here record different kinds of evidence. Digital checks do not become physical measurements, and the absence of a physical result in a CAD report does not mean the project was not physically tested.

| Record | Scope |
|---|---|
| `PRINT_FEEDBACK.json` | Maintainer-reported physical observations and current clarification |
| `RELEASE_STATUS.json` | Current publication-level status pointer and geometry identities |
| `MIRROR_CAP_SCREW_QA.json`, `mirror_cap_checks.scad` | Eleven recorded V04 digital cap/thread/contact/clearance cases |
| `MIRROR_CAP_REVIEW.md` | Source and dimension review, with current publication-status context |
| `LAYOUT_QA.json` | Original eight-piece upgrade layout and readback |
| `COMPLETE_LAYOUT_QA.json` | Separate twelve-piece complete-build layout made from the same frozen parts |
| `../design/cad/mesh_qa.json`, `../design/stl/EXPORT_RECORD.json` | Thirteen source meshes, source hashes and export lineage |
| `OPTICAL_MATH_CHECK.json`, `../design/docs/optics_check.md` | Ideal numerical optical model and its assumptions |
| `PHYSICAL_TEST_LOG_TEMPLATE.md` | Blank record for documenting subsequent builds and measurements |

The older grip/guide reports, `baseline_v03/`, `baseline_v03_5/` and `thread_tests/` retain historical revision/report scopes. Their original “not tested in this workspace” wording is authoring-time context, superseded at project level by the maintainer's physical-testing clarification. Do not publish it as a current claim that V04 is untested.

Digital integrity checks support inspectable source and consistent nominal geometry. Quantified physical accuracy, repeatability, retention strength and service life require a documented measurement dataset; this publication does not assign those specifications.
