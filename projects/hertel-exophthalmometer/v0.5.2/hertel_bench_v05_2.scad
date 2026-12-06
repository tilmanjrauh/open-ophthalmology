/*
HERTEL-PRINCIPLE DEVELOPMENT PROTOTYPE V05.2
2026-12-01. Transparent measuring caps with black 0-30 mm graduations and
an independent golden-yellow 18-mm reference. Head, rail, glass protection,
orbital corner and all screw interfaces retain V05.1 geometry.

Millimetres. Default upgrade: two heads, graduated rail, two new three-material
caps (five physical pieces on one plate). Reuse seven V04 screws. Caps-only
and twelve-piece complete-build plates are alternative jobs.

The cap marks are on the front vertical face. Their exposed inlay plane is
n=-1.8: the nominal horizontal projection is compensated to x=e+5. The outer
pocket mouths follow the +Y viewing direction. The coloured 18-mm stripe is
an orientation reference, not a universal alignment for every reading.
Use matching cap/film ticks near the value under investigation and retain the
lower mirror scale as a comparison during bench testing. See the optical note.

2026-12-06: The printed V05.2 frame is documented in photographs.
Physical calibration and clinical validation remain outstanding.
Working 0.50-mm diametral thread allowance and right-handed threads retained.
HOME is examiner-left (CAD right_head), BASE examiner-right (CAD left_head).
Original plain and snap caps remain optional source selectors; the default
manufacturing cap selectors are *_cap_body, *_cap_markings and *_cap_reference.
Assembly selectors include reference optical media and are not print objects.
*/

use <printed_threads.scad>

part = "assembly";
$fn = 64;
eps = 0.03;
thread_segments = 96;

// Optical reflection plane x-y=5 is unchanged; x reflects for the left head.
mirror_length = 50;
mirror_height = 35;
mirror_thickness = 3;
mirror_tangent_shift = 2.1; // equal XY movement, not a normal-plane offset.
mirror_cx = 20+mirror_tangent_shift;
mirror_cy = 15+mirror_tangent_shift;
mirror_bottom = 4; // seated on the base, clear of the contact cut in XY.
mirror_slot_length = 51;
mirror_slot_front = -0.4;
mirror_slot_back = 3.4;
mirror_lower_lip_top = mirror_bottom+3; // 7 mm.
cap_bottom = mirror_bottom+mirror_height-1; // 38 mm.
cap_height = 4;
mirror_ceiling = mirror_bottom+mirror_height+0.8; // 39.8 mm.
mirror_guard_u_outer = 27.1;
mirror_guard_u_inner = 25.5; // retain the successful 51-mm glass opening.
mirror_guard_front = -0.8; // preserves the e=0 incoming ray at y=0.
mirror_guard_back_inner = 3.5; // 0.5-mm gap behind 3-mm glass.
mirror_guard_back_outer = 5.5; // continuous 2-mm wall, tied into pillars.
pillar_u = 18;
pillar_n = 9;
pillar_radius = 5;
head_basis = 105; // Nominal base; HOME is the examiner-view left carriage.

// The 244-mm rail has sufficient material around its Ø8 end-stop thread.
rail_length = 244;
rail_depth = 12;
rail_height = 8;
rail_y = 45;
rail_z = 6.3; // V02 centred reference only, not the clamped rail position.
rail_clearance_y = 0.15; // PER SIDE in front/back Y; provisional reduced play.
rail_clearance_z = 0.30; // PER SIDE vertically; retain the successful Z fit.
guide_x0 = -12.5;
guide_x1 = 46;
guide_length = guide_x1-guide_x0;
guide_rear = rail_y-rail_depth/2-rail_clearance_y; // 38.85
guide_front = rail_y+rail_depth/2+rail_clearance_y; // 51.15
guide_floor = rail_z-rail_height/2-rail_clearance_z; // 2.0, unchanged
guide_roof = rail_z+rail_height/2+rail_clearance_z;  // 10.6, unchanged
guide_top = 13;
locked_rail_bottom = guide_floor;
locked_rail_top = locked_rail_bottom+rail_height; // 10.0

// Coarse CUSTOM threads, not ISO M10/M8 replacements.
thread_pitch = 2;
thread_depth = 0.75;
thread_clearance_d = 0.50; // DIAMETRAL; radial clearance 0.25 mm.
end_thread_clearance_d = 0.50;
clamp_d = 10;
clamp_x = -4.5; // Inboard of viewing window, even at maximum knob radius.
clamp_y = rail_y;
clamp_boss_r = 8;
clamp_boss_top = 22;
clamp_thread_z0 = 10.5; // Slightly enters the open guide ceiling.
clamp_thread_length = clamp_boss_top-clamp_thread_z0;
clamp_tip_height = 1;
clamp_thread_shaft_length = 14;
clamp_knob_d = 15;
clamp_knob_h = 4;
clamp_screw_height = clamp_tip_height+clamp_thread_shaft_length+clamp_knob_h;

end_d = 8;
end_x = rail_length/2-6;
end_thread_length = 7.6;
end_knob_d = 16;
end_knob_h = 4;
end_screw_height = end_thread_length+end_knob_h;

// V04 cap fastening: blind custom RH bores in the existing 10-mm pillars.
cap_screw_d = 6;
cap_thread_clearance_d = 0.50; // DIAMETRAL; retained preferred allowance.
cap_thread_length = 8;
cap_thread_z0 = cap_bottom-cap_thread_length; // 30.0; exact blind floor.
cap_thread_entry_chamfer = 0.80; // From female minor radius, top entry only.
cap_clearance_hole_d = 6.50;
cap_screw_shaft_length = 11;
cap_screw_knob_d = 10;
cap_screw_knob_h = 3;
cap_screw_height = cap_screw_shaft_length+cap_screw_knob_h;
cap_screw_seated_tip_z = cap_bottom+cap_height-cap_screw_shaft_length; // 31.


// Retain the working V02 stud/socket footprint, remove its abrupt ledge.
snap_neck_radius = 2.30;
snap_head_radius = 3.00;
snap_lip_radius = 2.65;
snap_cavity_radius = 3.40;
snap_outer_radius = 4.80;
snap_lip_height = 1.00;
snap_taper_height = snap_cavity_radius-snap_lip_radius; // 45 degree taper.
snap_gap_width = 3.20;

front_scale_y = 60;
front_scale_z = 14; // Above the 13-mm guide; optical XY plane unchanged.
front_slot_width = 0.8;
front_post_height = 23; // 5 mm shorter; retains 42 x 8 mm film.
// V05.1 removes the INNER/REAR 90-degree corner shown in the owner photos.
// Original V4 outline is retained elsewhere. The arc joins rear Y-9 at
// X3.503675 to medial X-5 at Y2.997437 and passes datum X0,Y0.
// This radius is a prototype choice; it is not fitted to patient anatomy.
saddle_radius = 12;
saddle_cx = -saddle_radius/sqrt(2);
saddle_cy = -saddle_radius/sqrt(2);
saddle_height = 4;
saddle_edge_radius = 0.8;
shim_thickness = 0.4;

include <rail_scale.scad>
include <cap_scale.scad>

c = sqrt(0.5);
// World positions only: no reflection acts on the threaded cutter or screw.
function pillar_world(side,u,z) =
    [side*(mirror_cx+c*(u+pillar_n)),mirror_cy+c*(u-pillar_n),z];

module uv() {
    multmatrix([[c,c,0,mirror_cx],[c,-c,0,mirror_cy],[0,0,1,0],[0,0,0,1]])
        children();
}
module handed(side=1) {
    if (side==1) children(); else mirror([1,0,0]) children();
}
module prism_x(x0,length,points_yz) {
    multmatrix([[0,0,1,x0],[1,0,0,0],[0,1,0,0],[0,0,0,1]])
        linear_extrude(height=length) polygon(points_yz);
}
module body_outline_2d() {
    // Original V4 footprint: no isolated lug or widened straight rear edge.
    polygon([[-5,-9],[13,-9],[46,24],[46,59],[-5,59]]);
}
module saddle_body_2d() {
    difference() {
        body_outline_2d();
        translate([saddle_cx,saddle_cy]) circle(r=saddle_radius,$fn=192);
    }
}
module softly_extrude(height,r=saddle_edge_radius) {
    // Erode then restore with a sphere: round lips, top and bottom while
    // preserving the nominal plan boundary through the central height.
    translate([0,0,r]) minkowski() {
        linear_extrude(height=height-2*r)
            offset(delta=-r) children();
        sphere(r=r,$fn=24);
    }
}
module base_footprint() {
    softly_extrude(saddle_height) saddle_body_2d();
}
module orbital_cavity_clearance() {
    // Full-height exclusion, not merely a Z gap below the mirror.
    // Mirror, guards and cap also have positive XY clearance independently.
    translate([saddle_cx,saddle_cy,-eps])
        cylinder(r=saddle_radius,h=cap_bottom+cap_height+2*eps,$fn=192);
}
module rail_passage(x0=guide_x0-eps,length=guide_length+2*eps) {
    translate([x0,guide_rear,guide_floor])
        cube([length,rail_depth+2*rail_clearance_y,
              rail_height+2*rail_clearance_z]);
}
module mirror_pocket(z0,z1) {
    uv() translate([-mirror_slot_length/2,mirror_slot_front,z0])
        cube([mirror_slot_length,mirror_slot_back-mirror_slot_front,z1-z0]);
}

// Continuous collars below/above the guide. Y and Z clearances are separate.
// The vertical passage remains 8.6 mm high; its Y bridge span is now 12.3 mm.
module guide_body() {
    translate([guide_x0,36,0]) cube([guide_length,21.2,guide_top]);
    translate([clamp_x,clamp_y,0]) cylinder(r=clamp_boss_r,h=clamp_boss_top);
}
module snap_stud() {
    cylinder(r=snap_neck_radius,h=0.9+eps);
    translate([0,0,0.9]) cylinder(r1=snap_neck_radius,r2=snap_head_radius,h=0.7);
    translate([0,0,1.6]) cylinder(r=snap_head_radius,h=0.2+eps);
    translate([0,0,1.8]) cylinder(r1=snap_head_radius,r2=2.2,h=0.9);
}
module supported_plain_pillars(seat_z) {
    for (u=[-pillar_u,pillar_u]) uv()
        translate([u,pillar_n,0]) cylinder(r=pillar_radius,h=seat_z);
}
module supported_studs(seat_z) {
    for (u=[-pillar_u,pillar_u]) uv() {
        translate([u,pillar_n,0]) cylinder(r=pillar_radius,h=seat_z);
        translate([u,pillar_n,seat_z]) snap_stud();
    }
}

module mirror_edge_guards(seat_z) {
    // Constant-section walls print vertically from the base. Both short
    // glass ends are recessed behind 1.6-mm walls; the 2-mm rear wall joins
    // them and overlaps the existing pillars (pillar footprint starts n4).
    // Front n=-0.8 keeps the e=0 patient ray (y=0) clear of the near guard.
    uv() {
        translate([-mirror_guard_u_outer,mirror_guard_back_inner,0])
            cube([2*mirror_guard_u_outer,
                  mirror_guard_back_outer-mirror_guard_back_inner,seat_z]);
        for (u0=[-mirror_guard_u_outer,mirror_guard_u_inner])
            translate([u0,mirror_guard_front,0])
                cube([mirror_guard_u_outer-mirror_guard_u_inner,
                      mirror_guard_back_outer-mirror_guard_front,seat_z]);
    }
}

// No separate contact block: the concavity cuts the continuous body corner.

// Each support is a broad web rising behind the film. These webs form two
// end collars around the shaft when the common rail_passage is subtracted.
// Material at z>=14 stays outside the open x=4..36 viewing window.
module front_support_blank(x0) {
    prism_x(x0,8,[[36,0],[64,0],[64,front_post_height],
                   [57.2,front_post_height],[36,guide_top]]);
}
module film_slots() {
    // End clearance is 0.2 mm; scale artwork and nominal film size stay 42x8.
    translate([-1.2,front_scale_y-front_slot_width/2,front_scale_z])
        cube([5.3,front_slot_width,front_post_height-front_scale_z+eps]);
    translate([35.9,front_scale_y-front_slot_width/2,front_scale_z])
        cube([5.3,front_slot_width,front_post_height-front_scale_z+eps]);
    // 45-degree lead-in at the two slot mouths, without moving the slot plane.
    for (x0=[-1.2,35.9])
        prism_x(x0,5.3,[[front_scale_y-0.4,front_post_height-0.4],
                        [front_scale_y+0.4,front_post_height-0.4],
                        [front_scale_y+0.8,front_post_height+eps],
                        [front_scale_y-0.8,front_post_height+eps]]);
}
module head_unthreaded(stud_seat=cap_bottom,groove_bottom=mirror_bottom,
                        lip_top=mirror_lower_lip_top,contact=true,snaps=false) {
    difference() {
        union() {
            base_footprint();
            guide_body();
            // Shifted retaining lip remains outside the corner-cut envelope.
            uv() translate([-27,-2,0]) cube([54,7,lip_top]);
            mirror_edge_guards(stud_seat);
            if (snaps) supported_studs(stud_seat);
            else supported_plain_pillars(stud_seat);
            front_support_blank(-4);
            front_support_blank(36);

        }
        rail_passage();
        mirror_pocket(groove_bottom,lip_top+eps);
        if (contact) orbital_cavity_clearance();
        film_slots();
    }
}
module clamp_thread_cut(side=1,clearance_d=thread_clearance_d) {
    translate([side*clamp_x,clamp_y,clamp_thread_z0])
        printed_female_cutter(d=clamp_d,pitch=thread_pitch,
            length=clamp_thread_length,clearance_d=clearance_d,
            depth=thread_depth,entry_chamfer=0.8,entry="both",
            segments=thread_segments);
    // The triangular web locally rises above the threaded boss. Give the
    // protruding shaft a plain clearance exit there instead of letting it
    // cut into that web or accidentally extending the engaged thread.
    translate([side*clamp_x,clamp_y,clamp_boss_top-eps])
        cylinder(d=clamp_d+clearance_d+0.20,
                 h=front_post_height-clamp_boss_top+2*eps);
}
module cap_thread_cut(side=1) {
    for (u=[-pillar_u,pillar_u])
        translate(pillar_world(side,u,cap_thread_z0))
            intersection() {
                printed_female_cutter(d=cap_screw_d,pitch=thread_pitch,
                    length=cap_thread_length,clearance_d=cap_thread_clearance_d,
                    depth=thread_depth,entry_chamfer=cap_thread_entry_chamfer,
                    entry="tip",overcut=eps,segments=thread_segments);
                // Clip only the lower overcut: exact blind depth 30..38,
                // while preserving a small through-cut above the shoulder.
                translate([-cap_screw_d,-cap_screw_d,0])
                    cube([2*cap_screw_d,2*cap_screw_d,cap_thread_length+2*eps]);
            }
}
module head(side=1) {
    // Front-facing reader belongs to the photo-right BASE carriage.
    with_base_reader(side) difference() {
        handed(side) head_unthreaded();
        // Fresh RH bores; neither cutter is inside a reflecting transform.
        clamp_thread_cut(side);
        cap_thread_cut(side);
    }
}
module head_snap(side=1) {
    // Optional snap interfaces retained on the corrected body.
    with_base_reader(side) difference() {
        handed(side) head_unthreaded(snaps=true);
        clamp_thread_cut(side);
    }
}

module right_cap_at(seat_z,snaps=false) {
    difference() {
        union() {
            uv() translate([-27,-2,seat_z]) cube([54,7,cap_height]);
            for (u=[-pillar_u,pillar_u]) uv() {
                translate([0,0,seat_z]) linear_extrude(height=cap_height)
                    hull() {
                        translate([u,4]) circle(r=2);
                        translate([u,6]) circle(r=2);
                    }
                translate([u,pillar_n,seat_z]) cylinder(r=snap_outer_radius,h=cap_height);
            }
        }
        mirror_pocket(seat_z-eps,seat_z+(mirror_ceiling-cap_bottom));
        if (snaps) for (u=[-pillar_u,pillar_u]) uv() {
            translate([u,pillar_n,seat_z-eps])
                cylinder(r=snap_lip_radius,h=cap_height+2*eps);
            translate([u,pillar_n,seat_z+snap_lip_height])
                cylinder(r1=snap_lip_radius,r2=snap_cavity_radius,
                    h=snap_taper_height);
            translate([u,pillar_n,seat_z+snap_lip_height+snap_taper_height])
                cylinder(r=snap_cavity_radius,h=cap_height+eps);
            translate([u-snap_gap_width/2,pillar_n,seat_z-eps])
                cube([snap_gap_width,snap_outer_radius+2,cap_height+2*eps]);
        }
        else for (u=[-pillar_u,pillar_u])
            translate(pillar_world(1,u,seat_z-eps))
                cylinder(d=cap_clearance_hole_d,h=cap_height+2*eps);
    }
}
module cap_print(side=1) {
    // Outside roof DOWN, mirror recess UP; closed screw bosses print flat.
    // Cancel tangent motion in PRINT coordinates: existing V04 caps reuse.
    translate([-side*mirror_tangent_shift,mirror_tangent_shift,
               cap_bottom+cap_height]) rotate([180,0,0])
        handed(side) right_cap_at(cap_bottom);
}
module cap_snap_print(side=1) {
    // Preserve the V3.5 roof-down orientation and original socket geometry.
    translate([-side*mirror_tangent_shift,mirror_tangent_shift,
               cap_bottom+cap_height]) rotate([180,0,0])
        handed(side) right_cap_at(cap_bottom,snaps=true);
}

module grip(d,h) {
    // 0.6-mm chamfers at both faces and vertical scallops for finger grip.
    difference() {
        union() {
            cylinder(d1=d-1.2,d2=d,h=0.6);
            translate([0,0,0.6]) cylinder(d=d,h=h-1.2);
            translate([0,0,h-0.6]) cylinder(d1=d,d2=d-1.2,h=0.6);
        }
        for (a=[0:30:330]) rotate([0,0,a])
            translate([d/2+0.35,0,-eps]) cylinder(r=0.8,h=h+2*eps,$fn=20);
    }
}

// V03.5 clamp-only texture: crossed rounded grooves cut INTO the existing
// knob. The shared grip() above remains unchanged for the end-stop screw.
// 18 grooves in each direction; nominal 45-degree course at radius 7.45.
// A 0.70-mm round cutter centred 0.05 mm inside the nominal rim gives a
// maximum 0.75-mm radial depth. Original face/chamfer bands are preserved.
module clamp_knurl_cut_mask(d,h) {
    // Annular mask tapers the recesses out before either flat face/chamfer.
    // No cut exists outside z=0.65..h-0.65. The conservative mask core
    // is 0.05 mm below the cutter root, avoiding tangent coincident faces.
    z0=0.65;
    z1=h-0.65;
    ramp=0.35;
    rotate_extrude($fn=96)
        polygon([[d/2+2,z0],[d/2+2,z1],
                 [d/2+0.10,z1],[d/2-0.80,z1-ramp],
                 [d/2-0.80,z0+ramp],[d/2+0.10,z0]]);
}
module clamp_grip(d,h) {
    groove_count=18;
    groove_radius=0.70;
    groove_centre=d/2-0.05;
    twist_angle=h/groove_centre*180/PI;
    difference() {
        grip(d,h);
        intersection() {
            clamp_knurl_cut_mask(d,h);
            union() for (hand=[-1,1])
                // Offset the two tessellations to avoid micron-sized CGAL slivers.
                rotate([0,0,1.73-hand*twist_angle/2+(hand==1 ? 3.13 : 0)])
                    linear_extrude(height=h,twist=hand*twist_angle,
                                   slices=37,convexity=20)
                        for (a=[0:360/groove_count:360-360/groove_count])
                            rotate(a) translate([groove_centre,0])
                                circle(r=groove_radius,$fn=24);
        }
    }
}

module thread_with_lower_leadin(d,length,lead=0.8) {
    // Assembly thread goes +Z but is inserted from its -Z end. Chamfer
    // that lower end too. Finite shape remains RH after print reorientation.
    intersection() {
        printed_male_thread(d=d,pitch=thread_pitch,length=length,
            depth=thread_depth,tip_chamfer=0,segments=thread_segments);
        union() {
            cylinder(r1=d/2-lead,r2=d/2,h=lead);
            translate([0,0,lead-eps]) cylinder(d=d,h=length-lead+eps);
        }
    }
}
module mirror_cap_screw_shape() {
    // Tip is local Z=0; the normal-grip underside seats at local Z=11.
    union() {
        thread_with_lower_leadin(cap_screw_d,cap_screw_shaft_length+0.08);
        translate([0,0,cap_screw_shaft_length])
            grip(cap_screw_knob_d,cap_screw_knob_h);
    }
}
module mirror_cap_screw_print() {
    // Knob DOWN, shaft UP. This is a proper rotation, not a reflection.
    translate([0,0,cap_screw_height]) rotate([180,0,0])
        mirror_cap_screw_shape();
}
module mirror_cap_screw_placed(side=1,u=pillar_u,lift=0) {
    tip_z=cap_screw_seated_tip_z+lift;
    phase_angle=360*(tip_z-cap_thread_z0)/thread_pitch;
    translate(pillar_world(side,u,tip_z)) rotate([0,0,phase_angle])
        mirror_cap_screw_shape();
}

module clamp_screw_shape() {
    // Assembly-local tip at z=0, broad 7.5-mm diameter face, knob at top.
    union() {
        cylinder(r1=3.75,r2=clamp_d/2-thread_depth,
                 h=clamp_tip_height+0.08);
        translate([0,0,clamp_tip_height])
            thread_with_lower_leadin(clamp_d,clamp_thread_shaft_length+0.08);
        translate([0,0,clamp_tip_height+clamp_thread_shaft_length])
            clamp_grip(clamp_knob_d,clamp_knob_h);
    }
}
module clamp_screw_print() {
    translate([0,0,clamp_screw_height]) rotate([180,0,0]) clamp_screw_shape();
}
module end_stop_screw_shape() {
    union() {
        thread_with_lower_leadin(end_d,end_thread_length+0.08);
        translate([0,0,end_thread_length]) grip(end_knob_d,end_knob_h);
    }
}
module end_stop_screw_print() {
    translate([0,0,end_screw_height]) rotate([180,0,0]) end_stop_screw_shape();
}
module rail_blank() {
    difference() {
        union() {
            translate([-rail_length/2,0,0]) cube([rail_length,rail_depth,rail_height]);
            translate([-rail_length/2,-2,0]) cube([4,rail_depth+4,14]);
        }
        translate([end_x,rail_depth/2,0])
            printed_female_cutter(d=end_d,pitch=thread_pitch,
                length=rail_height,clearance_d=end_thread_clearance_d,
                depth=thread_depth,entry_chamfer=0.75,entry="both",
                segments=thread_segments);
    }
}

module mirror_preview() {
    uv() translate([-mirror_length/2,0,mirror_bottom])
        cube([mirror_length,mirror_thickness,mirror_height]);
}
module clamp_screw_placed(side=1,lift=0) {
    tip_z=locked_rail_top+lift;
    phase_angle=360*(tip_z+clamp_tip_height-clamp_thread_z0)/thread_pitch;
    translate([side*clamp_x,clamp_y,tip_z]) rotate([0,0,phase_angle])
        clamp_screw_shape();
}
module end_stop_placed(lift=0) {
    tip_z=rail_height-end_thread_length+lift;
    phase_angle=360*tip_z/thread_pitch;
    translate([end_x,rail_depth/2,tip_z]) rotate([0,0,phase_angle])
        end_stop_screw_shape();
}
module side_assembly(side=1,explode=0,snaps=false) {
    color([0.10,0.33,0.39])
        if (snaps) head_snap(side); else head(side);
    translate([0,0,explode])
        if (snaps) color([0.92,0.58,0.19])
            handed(side) right_cap_at(cap_bottom,snaps=true);
        else marked_cap_assembly_preview(side);
    if (!snaps) color([0.92,0.58,0.19])
        for (u=[-pillar_u,pillar_u]) mirror_cap_screw_placed(side,u,explode);
    color([0.70,0.83,0.9,0.40]) handed(side) mirror_preview();
    color([0.92,0.58,0.19]) clamp_screw_placed(side,explode);
    color([0.85,0.95,1,0.3]) handed(side)
        translate([-1,front_scale_y-0.1,front_scale_z]) cube([42,0.2,8]);
}
module assembly(explode=0,snaps=false) {
    // Top clamp seats rail on the floor. Preview also assumes manual rear-
    // wall seating; the vertical screw does NOT automatically provide the
    // V02 wedge's sideways seating. Measure yaw/Y play after tightening.
    translate([0,guide_rear+rail_depth,locked_rail_bottom])
        rotate([0,0,180]) rail_material_preview();
    color([0.92,0.58,0.19])
        translate([0,guide_rear+rail_depth,locked_rail_bottom])
            rotate([0,0,180]) end_stop_placed(explode);
    translate([front_home_x,0,0]) side_assembly(1,explode,snaps);
    translate([front_home_x-head_basis,0,0]) side_assembly(-1,explode,snaps);
}

// Standalone bodies have min Z=0; all cap/rail inlays retain their body coordinates.
if (part=="right_cap_body") marked_cap_body_print(1);
else if (part=="right_cap_markings") marked_cap_black_print(1);
else if (part=="right_cap_reference") marked_cap_gold_print(1);
else if (part=="left_cap_body") marked_cap_body_print(-1);
else if (part=="left_cap_markings") marked_cap_black_print(-1);
else if (part=="left_cap_reference") marked_cap_gold_print(-1);
else if (part=="right_cap_colored") marked_cap_print_preview(1);
else if (part=="left_cap_colored") marked_cap_print_preview(-1);
else if (part=="right_head") head(1);
else if (part=="left_head") head(-1);
else if (part=="right_cap") cap_print(1);
else if (part=="left_cap") cap_print(-1);
else if (part=="mirror_cap_screw") mirror_cap_screw_print();
else if (part=="right_head_snap") head_snap(1);
else if (part=="left_head_snap") head_snap(-1);
else if (part=="right_cap_snap") cap_snap_print(1);
else if (part=="left_cap_snap") cap_snap_print(-1);
else if (part=="rail") rail_body();
else if (part=="rail_body") rail_body();
else if (part=="rail_markings") rail_markings();
else if (part=="rail_colored") rail_material_preview();
else if (part=="rail_blank_check") rail_blank();
else if (part=="clamp_screw") clamp_screw_print();
else if (part=="end_stop_screw") end_stop_screw_print();
else if (part=="thread_fit_block") printed_thread_fit_dual_block();
else if (part=="mirror_shim") cube([12,3,shim_thickness]);
else if (part=="assembly") assembly();
else if (part=="exploded") assembly(16);
else if (part=="assembly_snap") assembly(snaps=true);
else if (part=="exploded_snap") assembly(16,snaps=true);
else assert(false,"Unknown part selector");
