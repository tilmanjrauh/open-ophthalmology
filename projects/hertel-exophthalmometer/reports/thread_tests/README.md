# Reproducible thread checks

This folder packages the final **19 development probes**, their recorded results and the report. It contains no generated STL files. These are dated V3 digital thread-library records, retained unchanged for V3.5. User-reported physical coupon fit was subsequently added below; print quality and load capacity are not established by these digital records.

- `THREAD_TEST_REPORT.md`: dimensions, API, handedness, coupon interpretation, results and limits.
- `cases.json`: probe inventory, original export format and frozen library hash.
- `probes/`: exact final probe definitions with package-relative library imports.
- `mesh_checks.json`: the recorded passing numerical results from 28 November 2026.
- `check_thread_meshes.py`: exact-coordinate edge, winding, degeneracy, topology and volume checks.
- `run_probes.py`: optional reproduction using an installed OpenSCAD executable.

The library is `../../design/cad/printed_threads.scad`. The complete package can be moved; no original workspace path is required. Python 3, NumPy, SciPy and OpenSCAD are prerequisites. The recorded run used OpenSCAD 2021.01, with 17 binary and two ASCII STL exports as listed in `cases.json`.

From the extracted package root, reproduction is:

```sh
python reports/thread_tests/run_probes.py
```

Use `--openscad` to specify another executable location and `--out` to choose a generated-output folder. The default is `working/thread_probe_run/`. The script renders and checks geometry, writes local logs/results and records the actual library hash. It does not contact a printer. It neither repairs meshes nor changes source CAD. Rendering counts and small numerical details can vary between OpenSCAD versions; the checker evaluates the geometric properties rather than requiring byte-identical exports.

No additional run was performed merely to package these records. The recorded results are the already completed final development checks.

## Subsequent physical feedback — 29 November 2026

The user reports that both thread-fit-block sizes fit best at 0.50 mm diametral allowance; 0.35 mm is a bit too tight and 0.65 mm a bit too loose. Both CAD defaults already equal 0.50 mm, so geometry and exports remain unchanged. See `reports/PRINT_FEEDBACK.json` (package-root path) for the original wording, size interpretation and scope. This qualitative coupon result supplements the original digital checks; it does not establish complete-device validation.
