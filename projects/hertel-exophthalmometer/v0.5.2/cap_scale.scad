/*
V05.2 front-face mirror-cap graduations. Millimetres.

The caps preserve the successful V05.1 physical envelope, glass recess,
screw holes and roof-down manufacturing transform. Clear body, black marks
and golden-yellow 18-mm reference are separate, aligned material volumes.

These are nominal horizontal-projection guides. They do not establish
measurement accuracy or a clinical calibration. The colour18 mark identifies
the existing 18-mm film reference; it is not universal centering for all values.

The visible ink face is n=-1.8, 0.2 mm behind the cap face n=-2. Thus
u(e)=sqrt(2)*(e-mirror_cy)+1.8 puts the visible tick on x=e+5. Using n=-2
instead would misplace that reference. Opposite caps need separately authored
glyph handedness so the labels remain upright in the examiner/front view.
*/

cap_scale_max = 30;
cap_scale_reference = 18;
cap_scale_face_n = -2;
cap_scale_recess = 0.2;
cap_scale_pocket_depth = 0.8;
cap_scale_ink_depth = cap_scale_pocket_depth-cap_scale_recess;
cap_scale_visible_n = cap_scale_face_n+cap_scale_recess;
cap_scale_floor_n = cap_scale_face_n+cap_scale_pocket_depth;
cap_scale_tick_z = 0.2;
cap_scale_minor_length = 0.8;
cap_scale_major_length = 1.2;
cap_scale_minor_width = 0.40;
cap_scale_half_width = 0.50;
cap_scale_decade_width = 0.60;
cap_scale_digit_z = 1.8;
cap_scale_digit_h = 2.0;
cap_scale_digit_w = 1.7;
cap_scale_digit_gap = 0.45;
cap_scale_digit_stroke = 0.40;
cap_scale_reference_width = 0.60;
cap_scale_reference_z = 0.2;
cap_scale_reference_height = 3.6;

function cap_scale_u(e) = sqrt(2)*(e-mirror_cy)-cap_scale_visible_n;
function cap_value_digits(v) = v>=10 ? [floor(v/10),v%10] : [v];

assert(abs((mirror_cx-mirror_cy)-5)<0.00001,
       "Re-derive cap graduation for a changed reflective plane");
assert(cap_scale_digit_z+cap_scale_digit_h<=cap_height-0.2+0.00001,
       "Cap numerals exceed face height");
assert(cap_scale_floor_n<=mirror_slot_front-0.8+0.00001,
       "Cap scale leaves less than the retained 0.8-mm front wall");
assert(cap_scale_reference==18,
       "Update the film reference and documentation with a changed colour line");

module cap_stroke_2d(a,b,width=cap_scale_digit_stroke) {
    hull() {
        translate(a) circle(d=width,$fn=16);
        translate(b) circle(d=width,$fn=16);
    }
}
module cap_digit_2d(d) {
    r=cap_scale_digit_stroke/2;
    w=cap_scale_digit_w; h=cap_scale_digit_h;
    segments=[[[r,h-r],[w-r,h-r]],
              [[w-r,h/2],[w-r,h-r]],
              [[w-r,r],[w-r,h/2]],
              [[r,r],[w-r,r]],
              [[r,r],[r,h/2]],
              [[r,h/2],[r,h-r]],
              [[r,h/2],[w-r,h/2]]];
    // Same original connected seven-segment construction as the rail.
    for (s=digit_segments(d)) cap_stroke_2d(segments[s][0],segments[s][1]);
}
module cap_number_2d(value,side) {
    digits=cap_value_digits(value);
    width=len(digits)*cap_scale_digit_w+(len(digits)-1)*cap_scale_digit_gap;
    // Whole label, including glyph order, is mirrored before body handing
    // only for side+1. Both printed labels then read from examiner +Y.
    scale([-side,1]) for (i=[0:len(digits)-1])
        translate([-width/2+i*(cap_scale_digit_w+cap_scale_digit_gap),0])
            cap_digit_2d(digits[i]);
}
module cap_black_2d(side) {
    for (v=[0:cap_scale_max]) {
        major=(v%5==0);
        width=(v%10==0) ? cap_scale_decade_width :
              major ? cap_scale_half_width : cap_scale_minor_width;
        length=major ? cap_scale_major_length : cap_scale_minor_length;
        if (v!=cap_scale_reference)
            translate([cap_scale_u(v)-width/2,cap_scale_tick_z])
                square([width,length]);
        if (major) translate([cap_scale_u(v),cap_scale_digit_z])
            cap_number_2d(v,side);
    }
}
module cap_gold_2d() {
    translate([cap_scale_u(cap_scale_reference)-cap_scale_reference_width/2,
               cap_scale_reference_z])
        square([cap_scale_reference_width,cap_scale_reference_height]);
}
module cap_profile_2d(side,material) {
    if (material=="black") cap_black_2d(side);
    else if (material=="gold") cap_gold_2d();
    else assert(false,"Unknown cap marking material");
}
module cap_base_uv() {
    // Exact successful screw-cap primitives, evaluated before the 45-degree
    // frame transform. This avoids near-coincident Boolean slivers.
    difference() {
        union() {
            translate([-27,-2,cap_bottom]) cube([54,7,cap_height]);
            for (u=[-pillar_u,pillar_u]) {
                translate([0,0,cap_bottom]) linear_extrude(height=cap_height)
                    hull() {
                        translate([u,4]) circle(r=2);
                        translate([u,6]) circle(r=2);
                    }
                translate([u,pillar_n,cap_bottom])
                    cylinder(r=snap_outer_radius,h=cap_height);
            }
        }
        translate([-mirror_slot_length/2,mirror_slot_front,cap_bottom-eps])
            cube([mirror_slot_length,mirror_slot_back-mirror_slot_front,
                  mirror_ceiling-cap_bottom+eps]);
        for (u=[-pillar_u,pillar_u])
            translate([u,pillar_n,cap_bottom-eps])
                cylinder(d=cap_clearance_hole_d,h=cap_height+2*eps);
    }
}
module cap_mark_volume_uv(side,material="black",depth=cap_scale_ink_depth) {
    // 2D coordinates are u and z. Extrusion points toward decreasing n.
    multmatrix([[1,0,0,0],
                [0,0,-1,cap_scale_floor_n],
                [0,1,0,cap_bottom],
                [0,0,0,1]])
        linear_extrude(height=depth) cap_profile_2d(side,material);
}
module cap_mark_mouth_uv(side,material="black") {
    // A +Y sightline moves toward +u as n decreases. At outer n=-2,
    // the air mouth shifts +0.2 u from the ink face. The shallow shear
    // preserves glyph gaps and exposes the full ink at the examiner view.
    multmatrix([[1,0,1,0],
                [0,0,-1,cap_scale_visible_n],
                [0,1,0,cap_bottom],
                [0,0,0,1]])
        linear_extrude(height=cap_scale_recess+eps)
            cap_profile_2d(side,material);
}
module marked_cap_body_uv(side=1) {
    difference() {
        cap_base_uv();
        // Straight inner pocket overlaps the sheared air mouth by eps.
        cap_mark_volume_uv(side,"black",cap_scale_ink_depth+eps);
        cap_mark_volume_uv(side,"gold",cap_scale_ink_depth+eps);
        cap_mark_mouth_uv(side,"black");
        cap_mark_mouth_uv(side,"gold");
    }
}
module marked_cap_body_at(side=1) {
    uv() render(convexity=10) marked_cap_body_uv(side);
}
module marked_cap_black_at(side=1) {
    uv() cap_mark_volume_uv(side,"black");
}
module marked_cap_gold_at(side=1) {
    uv() cap_mark_volume_uv(side,"gold");
}
module marked_cap_print_transform(side) {
    // Exactly the previous cap print transform: roof down, recess up.
    translate([-side*mirror_tangent_shift,mirror_tangent_shift,
               cap_bottom+cap_height]) rotate([180,0,0])
        handed(side) children();
}
module marked_cap_body_print(side=1) {
    marked_cap_print_transform(side) marked_cap_body_at(side);
}
module marked_cap_black_print(side=1) {
    marked_cap_print_transform(side) marked_cap_black_at(side);
}
module marked_cap_gold_print(side=1) {
    marked_cap_print_transform(side) marked_cap_gold_at(side);
}
module marked_cap_print_preview(side=1) {
    color([0.85,0.93,0.97,0.6]) marked_cap_body_print(side);
    color([0.01,0.01,0.01]) marked_cap_black_print(side);
    color([0.95,0.68,0.08]) marked_cap_gold_print(side);
}
module marked_cap_assembly_preview(side=1) {
    color([0.85,0.93,0.97,0.6]) handed(side) marked_cap_body_at(side);
    color([0.01,0.01,0.01]) handed(side) marked_cap_black_at(side);
    color([0.95,0.68,0.08]) handed(side) marked_cap_gold_at(side);
}
