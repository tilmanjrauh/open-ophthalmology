# Contributing

Independent builds, failed-print reports, measurements, simpler designs, clearer instructions and useful software are welcome. A report of a poorly fitting part or a partly closed aperture helps improve the project just as much as a successful build.

## Report a build

Use the print-report issue template and attach the completed measurement log when possible. Include the source version, printer and nozzle, slicer version, material, profile changes and orientation. Report measured values with units, method and instrument resolution. Distinguish actual results from slicer estimates.

Photographs should show the relevant geometry or defect without patient information or unnecessary personal details. Identify which specimen each measurement concerns. Keep original records; mark corrections with the reason rather than replacing them silently.

## Propose a design change

1. Describe the problem, intended use and proposed improvement in a design-proposal issue.
2. Work on a branch or copy, preserving the editable source and its version.
3. Include updated neutral exports and a short explanation of the changed parameters.
4. Repeat the checks affected by the change and attach results for that exact geometry and process.
5. Submit a pull request with before/after evidence and remaining limitations.

Changes to diagnostic claims or patient-facing use need explicit review of the intended use and supporting evidence. A successful print does not by itself establish clinical performance, and a “research only” label does not substitute for that assessment.

## Rights, dependencies and attribution

Submit only material you have the right to share. Contributions to existing files are made under the applicable licence in [LICENSE.md](LICENSE.md). Record the author, source version and provenance of borrowed material, and preserve its notices. Do not include third-party code, CAD or profiles with incompatible or unknown redistribution terms.

The Python pinhole generator is hardware design source under CERN-OHL-S-2.0. For a new standalone software project, propose an explicit software licence and dependency notices as part of the contribution. No existing EyeRef software is released by this repository.

Prefer accessible formats and tools that can run without paid accounts. Include dependency information and a minimal reproducible example. Keep credentials, printer connection details and patient data out of submitted files. AI-assisted work is welcome when its origin is described and its design and evidence receive the same review as other contributions.
