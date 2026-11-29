# V3.5 change record

Date: 29 November 2026.

The user is happy with the printed V3 prototype and requested a narrowly scoped update: make only the two moving-head clamp thumb screws grippier and remove the short-stemmed fit fixture. The end-stop screw is normally installed once and is explicitly unchanged.

## Additional lateral-fit update

The user subsequently reported that vertical guide fit is good but horizontal play allows slight head rotation around the vertical clamp. Both head passages are now reduced from 12.60 to 12.30 mm horizontally, using a separate 0.15-mm per-side Y parameter. Vertical clearance remains 0.30 mm per side: height 8.60, floor 2.0 and roof 10.6 mm. The unchanged rail is manually rear-seated at Y=38.85 instead of 38.70 in assembly coordinates; optical/contact features within the heads do not move.

Only the two head STLs are re-exported for this increment. Six retained types, including the already textured clamp and the end stop, are copied byte-for-byte from the first V3.5 release. See LATERAL_FIT_CHANGE_QA.json and LATERAL_FIT_REVIEW.md. Reduced nominal clearance is not a positive-preload mechanism or a demonstrated zero-play result.

## Original V3.5 changes

- Added a dedicated recessed cross-hatched grip to the clamp knob sidewall: 18 rounded grooves in each direction, with 0.75-mm nominal maximum radial depth. The original shared grip remains in use for the end-stop screw. Nominal knob dimensions remain 15 mm diameter by 4 mm high, and the actual STL bounds are exactly unchanged.
- Removed the `fit_fixture` manufacturing selector, module, STL, plan entry and plate item.
- Updated the complete one-plate arrangement to nine objects: eight assembly pieces plus the retained thread-fit block.
- Updated assembly instructions to use the actual full-height heads for cap/film checks and the full-height mirror/dummy assembly for glass clearance.

## Preserved

- Both clamp screw threads, lead-ins, pressure tips, shaft length, handedness, nominal knob dimensions, face bands and total height.
- Caps, rail, end-stop screw and thread-fit block remain byte-for-byte identical to V3. The grippy screw is identical to the first V3.5 release; the two heads now differ only at the lateral guide walls.
- Both 0.50-mm diametral thread defaults; the user selected them over 0.35 and 0.65.
- Optical datums, mirror/film dimensions, scale artwork, contact surfaces and reinforced supports.

## Evidence and limits

`reports/GRIP_CHANGE_QA.json` and `reports/GRIP_REVIEW.md` describe the targeted grip/source checks. `reports/LAYOUT_QA.json` covers the updated plate. Earlier V3 mechanical results are retained under `reports/baseline_v03/` as dated baseline evidence. Unchanged thread-library development records are in `reports/thread_tests/`. These earlier records remain dated baseline evidence. The current guide update has separate targeted checks and does not repeat unrelated optical or thread-library tests.

The user-reported V3 print and coupon fit are recorded separately from digital checks. The new grip has not yet been physically evaluated in this workspace. Its tactile benefit and durability remain to be checked on the print.
