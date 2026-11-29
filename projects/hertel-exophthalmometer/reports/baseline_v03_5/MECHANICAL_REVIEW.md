# V3.5 current mechanical scope

This release contains the initial clamp-knob grip texture and fixture removal, plus the later horizontal guide-fit update requested after the user reported residual yaw when clamped.

Current targeted evidence is in `LATERAL_FIT_CHANGE_QA.json` and `LATERAL_FIT_REVIEW.md`. Both head passages change from 12.60 to 12.30 mm in Y; their Z opening remains 8.60 mm, with floor 2.0 and roof 10.6. Outer envelopes and optical/contact/film/cap/thread features are preserved. The rail itself is unchanged; its rear-seated assembly Y translation changes from 38.70 to38.85.

The smaller nominal gap limits available lateral/yaw movement. It does not add positive lateral seating or preload, and no physical zero-play or measurement-accuracy result is claimed. The next print should be checked for both binding while sliding and residual movement after locking using the same rail, material/process and comfortable clamp force.

`GRIP_CHANGE_QA.json` and `GRIP_REVIEW.md` are retained as dated records of the first V3.5 grip-only increment. Their original source hash and seven-part preservation statements describe that earlier baseline; the clamp mesh itself remains current. Six other meshes, including that clamp, are carried forward unchanged for the present update; only the two heads are newly exported.

`LAYOUT_QA.json` covers the current nine-item plate. Older V3 mechanical reports under `baseline_v03/` and thread-library records remain historical evidence, not newly rerun tests. `mechanical_checks.scad` uses the current 38.85-mm rear-seating coordinate in its relevant optional probes. Do not manufacture diagnostic intersections.

User feedback in `PRINT_FEEDBACK.json` is qualitative and separate from digital geometry checks. The latest physical fit and measurement performance still need assessment on the print.
