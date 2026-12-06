/*
V05.1 front-face graduated rail and compensated front BASE reader. Millimetres.
Included by the main Hertel CAD; requires rail_blank() and guide geometry.
The two rail material volumes share coordinates: NEVER centre/drop separately.
All lettering is original vector geometry, with no external font dependency.

MANUFACTURING: the marked rail face is local Y=0, with local X increasing
left-to-right and Z increasing upwards when viewed from local -Y.
ASSEMBLY: rotate the rail 180 degrees about Z, then translate by
[0, guide_rear+rail_depth, locked_rail_bottom]. From examiner/front +Y,
local +X is screen-right. HOME is side +1 at world X=+72; BASE is side -1
at world X=72-B. Both heads remain movable. HOME must touch its fixed stop.
No graduations are cut into the horizontal rail top.
*/

scale_stop_inner_x = -rail_length/2+4; // -118 in the printable rail.
left_home_x = scale_stop_inner_x+guide_x1; // -72 before assembly rotation.
front_home_x = -left_home_x; // +72 after assembly rotation, photo-left HOME.
base_scale_zero_x = left_home_x-guide_x0; // -59.5, HOME's visible inner edge.
base_reader_local_x = -guide_x0; // +12.5 before reflecting the BASE head.
base_scale_max = 160;
scale_pocket_depth = 0.8;
scale_black_depth = 0.6;
scale_recess = scale_pocket_depth-scale_black_depth; // 0.2 into local Y=0.
scale_digit_w = 1.8;
scale_digit_h = 3.2;
scale_digit_stroke = 0.50;
scale_digit_gap = 0.45;
scale_digit_z = 4.2;
scale_tick_start_z = 0.6;
scale_zero_label_offset = 1.4; // Numeral only: keep it clear of the HOME edge.

base_window_width = 17;
base_window_y0 = guide_front-eps; // 51.12, opens into the guide passage.
base_window_y1 = 65; // Clears the complete front foot, not just the wall.
base_window_z0 = 2.2;
base_window_z1 = 9.8;
base_pointer_depth = 0.6;
base_pointer_root_z = guide_floor-0.1;
base_pointer_tip_z = locked_rail_bottom+1.0;
base_label_z = 10.1;
base_label_face_y = 57.2;

assert(abs(base_scale_zero_x-(-59.5))<0.001,
       "Re-derive base scale for changed guide or rail");
assert(scale_black_depth>0 && scale_black_depth<=scale_pocket_depth);
assert(scale_digit_z+scale_digit_h<rail_height,
       "Front numerals must stay below the rail top");
assert(base_window_width>=10+3*scale_digit_w+2*scale_digit_gap,
       "Reader must expose a full adjacent decade label");
assert(base_window_z1<guide_roof,
       "Retain the complete upper guide bridge");
assert(base_window_z0<locked_rail_bottom+scale_tick_start_z &&
       base_window_z1>locked_rail_bottom+scale_digit_z+scale_digit_h,
       "Reader must expose the full front graduation height");

function digit_segments(d) =
 d==0 ? [0,1,2,3,4,5] :
 d==1 ? [1,2] :
 d==2 ? [0,1,6,4,3] :
 d==3 ? [0,1,6,2,3] :
 d==4 ? [5,6,1,2] :
 d==5 ? [0,5,6,2,3] :
 d==6 ? [0,5,6,4,2,3] :
 d==7 ? [0,1,2] :
 d==8 ? [0,1,2,3,4,5,6] : [0,1,2,3,5,6];
function value_digits(v) = v>=100 ? [floor(v/100),floor(v/10)%10,v%10] :
                           v>=10 ? [floor(v/10),v%10] : [v];

module line_2d(a,b,width) {
    hull() {
        translate(a) circle(d=width,$fn=16);
        translate(b) circle(d=width,$fn=16);
    }
}
module rail_digit_2d(d) {
    r=scale_digit_stroke/2;
    w=scale_digit_w; h=scale_digit_h;
    segments=[[[r,h-r],[w-r,h-r]],
              [[w-r,h/2],[w-r,h-r]],
              [[w-r,r],[w-r,h/2]],
              [[r,r],[w-r,r]],
              [[r,r],[r,h/2]],
              [[r,h/2],[r,h-r]],
              [[r,h/2],[w-r,h/2]]];
    for (s=digit_segments(d))
        line_2d(segments[s][0],segments[s][1],scale_digit_stroke);
}
module rail_number_2d(value) {
    digits=value_digits(value);
    width=len(digits)*scale_digit_w+(len(digits)-1)*scale_digit_gap;
    // This 2D plane represents rail-local X and Z, not its horizontal top.
    // No mirror or in-plane 180-degree rotation: upright from local -Y.
    offset_x=value==0 ? scale_zero_label_offset : 0;
    for (i=[0:len(digits)-1])
        translate([offset_x-width/2+i*(scale_digit_w+scale_digit_gap),scale_digit_z])
            rail_digit_2d(digits[i]);
}
module rail_scale_2d() {
    for (v=[0:base_scale_max]) {
        major=(v%10==0);
        half=(v%5==0);
        tick_length=major ? 2.8 : half ? 2.0 : 1.4;
        tick_width=major ? 0.65 : half ? 0.55 : 0.45;
        translate([base_scale_zero_x+v-tick_width/2,scale_tick_start_z])
            square([tick_width,tick_length]);
        if (major) translate([base_scale_zero_x+v,0]) rail_number_2d(v);
    }
}
module rail_scale_pockets() {
    // Rotation maps the 2D second axis to +Z and extrusion to -Y.
    // The cutter therefore occupies local Y=-eps...0.8.
    translate([0,scale_pocket_depth,0]) rotate([90,0,0])
        linear_extrude(height=scale_pocket_depth+eps) rail_scale_2d();
}
module rail_body() {
    difference() {
        rail_blank();
        rail_scale_pockets();
    }
}
module rail_markings() {
    // Separate closed islands at Y=0.2...0.8. The 0.2-mm recess keeps the
    // inlays below the running face; retain the body's coordinates on import.
    translate([0,scale_pocket_depth,0]) rotate([90,0,0])
        linear_extrude(height=scale_black_depth) rail_scale_2d();
}
module rail() { rail_body(); }
module rail_material_preview() {
    color([0.80,0.90,0.94,0.55]) rail_body();
    color([0.015,0.015,0.015]) rail_markings();
}

module base_reader_window_cut() {
    // Front vertical aperture. The roof at Z10.6...13 remains continuous.
    translate([base_reader_local_x-base_window_width/2,
               base_window_y0,base_window_z0])
        cube([base_window_width,base_window_y1-base_window_y0,
              base_window_z1-base_window_z0]);
}
module base_reader_pointer() {
    // Small floor-supported index next to the inner guide wall. Its root
    // overlaps the floor; no free-floating column or separate insert.
    // Inner Y=51.15 is 0.50 mm from the visible black rail face at Y50.65.
    translate([0,guide_front+base_pointer_depth,0]) rotate([90,0,0])
        linear_extrude(height=base_pointer_depth)
            polygon([[base_reader_local_x-0.7,base_pointer_root_z],
                     [base_reader_local_x+0.7,base_pointer_root_z],
                     [base_reader_local_x,base_pointer_tip_z]]);
}

module base_label_2d() {
    // Original B A S E stroke capitals, 2.6 mm high, 0.50 mm stroke.
    w=1.8; h=2.6; r=0.25; advance=2.5;
    for (i=[0:3]) translate([i*advance,0]) {
        if (i==0) {
            line_2d([r,r],[r,h-r],2*r);
            for (yy=[r,h/2,h-r]) line_2d([r,yy],[w-r-0.3,yy],2*r);
            for (yc=[h/4,3*h/4]) {
                line_2d([w-r-0.3,yc-(h/4-r)],[w-r,yc],2*r);
                line_2d([w-r,yc],[w-r-0.3,yc+(h/4-r)],2*r);
            }
        }
        if (i==1) {
            line_2d([r,r],[w/2,h-r],2*r);
            line_2d([w/2,h-r],[w-r,r],2*r);
            line_2d([0.5,1.04],[w-0.5,1.04],2*r);
        }
        if (i==2) {
            for (yy=[r,h/2,h-r]) line_2d([r,yy],[w-r,yy],2*r);
            line_2d([r,h/2],[r,h-r],2*r);
            line_2d([w-r,r],[w-r,h/2],2*r);
        }
        if (i==3) {
            line_2d([r,r],[r,h-r],2*r);
            for (yy=[r,h/2,h-r]) line_2d([r,yy],[w-r,yy],2*r);
        }
    }
}
module base_reader_label_cut() {
    // Authored in unreflected head X/Z coordinates; handed(-1) makes its
    // +X advance read screen-right for the examiner at assembled +Y.
    translate([base_reader_local_x-(3*2.5+1.8)/2,
               base_label_face_y+eps,base_label_z])
        rotate([90,0,0]) linear_extrude(height=0.4+eps) base_label_2d();
}
module with_base_reader(side=1) {
    // Children have already been handed by the main head module. Reflect
    // only these nonthreaded reader features; never reflect children again.
    if (side==-1) union() {
        difference() {
            children();
            handed(side) base_reader_window_cut();
            handed(side) base_reader_label_cut();
        }
        handed(side) base_reader_pointer();
    } else children();
}
