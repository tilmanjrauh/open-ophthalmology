// V04 targeted nominal interface diagnostics, using the delivered STL meshes.
// NEVER manufacture these intersections. Empty results are expected in the
// clearance cases; cap/post and knob/cap checks intentionally yield 2D contact.
// Reproduce from package root, e.g.:
// openscad --export-format binstl -D 'check="right_threads_seated"' \
//   -o /tmp/cap_check.stl reports/mirror_cap_checks.scad
check = "right_threads_seated";
c = sqrt(0.5);
function centre(side,u,z) = [side*(20+c*(u+9)),15+c*(u-9),z];
module current_head(side) {
    import(side==1 ? "../design/stl/right_head.stl" : "../design/stl/left_head.stl");
}
module current_cap(side) {
    translate([0,0,53]) rotate([180,0,0])
        import(side==1 ? "../design/stl/right_cap.stl" : "../design/stl/left_cap.stl");
}
module current_cap_screw(side,u,lift=0,phase_error=0) {
    tip_z=42+lift;
    phase=360*(tip_z-41)/2+phase_error;
    translate(centre(side,u,tip_z)) rotate([0,0,phase])
        translate([0,0,14]) rotate([180,0,0])
            import("../design/stl/mirror_cap_screw.stl");
}
module current_cap_screws(side,lift=0,phase_error=0) {
    for (u=[-18,18]) current_cap_screw(side,u,lift,phase_error);
}
module optical_media(side) {
    // Nominal full-size 50x35x3 glass and the unchanged 42x8 film datum.
    multmatrix([[side*c,side*c,0,side*20],[c,-c,0,15],[0,0,1,0],[0,0,0,1]])
        translate([-25,0,15]) cube([50,3,35]);
    scale([side,1,1]) translate([-1,59.9,19]) cube([42,0.2,8]);
}
module thread_case(side,lift=0,phase_error=0) {
    intersection() {
        current_head(side);
        current_cap_screws(side,lift,phase_error);
    }
}
module cap_post_contact(side) {
    intersection() { current_head(side); current_cap(side); }
}
module screw_cap_contact(side) {
    intersection() { current_cap_screws(side); current_cap(side); }
}
module optical_clearance(side) {
    intersection() {
        union() { current_cap(side); current_cap_screws(side); }
        optical_media(side);
    }
}
if (check=="right_threads_seated") thread_case(1);
else if (check=="left_threads_seated") thread_case(-1);
else if (check=="right_threads_lift_0p5") thread_case(1,0.5);
else if (check=="left_threads_lift_0p5") thread_case(-1,0.5);
else if (check=="right_wrong_phase_control") thread_case(1,0,180);
else if (check=="right_cap_post_contact") cap_post_contact(1);
else if (check=="left_cap_post_contact") cap_post_contact(-1);
else if (check=="right_screw_cap_contact") screw_cap_contact(1);
else if (check=="left_screw_cap_contact") screw_cap_contact(-1);
else if (check=="right_optical_clearance") optical_clearance(1);
else if (check=="left_optical_clearance") optical_clearance(-1);
else assert(false,"Unknown V04 diagnostic check");
