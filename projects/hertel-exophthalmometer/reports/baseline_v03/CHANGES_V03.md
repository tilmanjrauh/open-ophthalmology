# V03 changes from the printed V02

## Basis

Tilman's reported V02 result: the overall print was good; the shaft end clip was loose; mirror caps fitted well but contained difficult overhangs; the head-locking plugs/wedges could be replaced by printed threads; face contacts were too pointed; the tall film-support columns broke easily. No physical measurements, photographs or measured fit offsets were supplied, so V03 does not claim to reverse-engineer those deviations. It provides adjustable, testable geometry and a coupon range.

| Reported issue | Implemented change | What remains to measure |
|---|---|---|
| Loose end clip | Ø8 custom coarse RH threaded stop, 2-mm pitch, 16-mm finger knob, 7.6-mm exposed shaft; 244-mm rail | Hand assembly, looseness after handling, engagement and stopping of both guides |
| Plug/wedge locking | Two identical Ø10 custom coarse RH screws, 2-mm pitch, broad 7.5-mm contact tips, 15-mm knobs; 11.5-mm nominal female boss length | Actual thread fit, clamp force without excessive torque, yaw/base repeatability |
| Cap overhangs | Keep proven C-ring/stud dimensions; replace abrupt 0.75-mm radial step by 0.75-mm axial taper; invert print orientation | Empty snap fit, lip quality, repeat attachment, no pressure on mirror |
| Pointed contact | Rounded 10 × 7 mm lug with 2-mm edge radius, keeping the nominal y=0 datum patch | Actual smoothness, print seam location, fit against a phantom |
| Fragile film columns | 8-mm-wide triangular webs from guide to film, thicker outer slot walls and full rail collars | Slot width after print, film flatness, repeated insertion and stiffness |

## What stays the same

Two 35 × 50 × 3 mm first-surface mirrors; 50-mm diagonal optical length; nominal coating plane x−y=5; mirror bottom z=15; top retainer ceiling z=50.8; front film 42 × 8 mm and nominal y=60 marking plane; front ticks at x=5…35 with 1-mm pitch; mirror ticks at sqrt(2)-mm physical pitch. Snap studs and their cap footprint are retained. There are eight printed assembly pieces and no bought fasteners.

## Two important mechanical distinctions

The vertical clamp seats the shaft on the guide floor at z=2.0, compared with the V02 centred-preview bottom z=2.3. This changes the preview rail position by 0.3 mm; it does not move the mirror or contact geometry within a head. Unlike the former sideways wedge, the screw does not automatically seat the guide against its rear wall. Hold the same rear guide wall against the shaft when tightening, then measure residual yaw and repositioning scatter. The preview assumes that rear-wall seating.

Mirroring a helix changes its handedness. V03 mirrors only the plain left-head body, then subtracts a new RH female thread. The same printed screw therefore serves both heads. The left STL must be used directly.

## Compatibility

Treat V03 as a coordinated replacement set. The 12 × 8 mm rail section and the cap/stud footprint derive from V02, but rail length/end retention, guide body and locking mechanism have changed. Do not assume mixed-version assembly has passed the V03 checks. The two mirrors and correctly sized scale artwork may be reused after inspecting and locating them.

## One-plate packaging update — 28 November 2026

At the user's request, all ten pieces are now on one U1 plate, including the fit fixture and thread block. The source CAD, all nine source STLs, quantities and print orientations are unchanged. The former three-stage print plan is superseded. Default thread clearances remain 0.50 mm diametral, and physical fit checks now follow completion of the combined plate.

## Subsequent physical feedback — 29 November 2026

The user reports that both thread-fit-block sizes fit best at 0.50 mm diametral allowance; 0.35 mm is a bit too tight and 0.65 mm a bit too loose. Both CAD defaults already equal 0.50 mm, so geometry and exports remain unchanged. See `reports/PRINT_FEEDBACK.json` (package-root path) for the original wording, size interpretation and scope. This qualitative coupon result supplements the original digital checks; it does not establish complete-device validation.
