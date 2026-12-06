/*
Hertel V03 — original, coarse printed threads; millimetres and degrees.

Not an ISO/metric interchangeability specification. No external library.
Defaults: nominal major diameter 10; pitch 2; RADIAL depth 0.75.
Minor diameter = d - 2*depth = 8.50. Each axial flank is 45 degrees;
crest and root flats are (pitch - 2*depth)/2 = 0.25 mm wide.

AXIS / PHASE
Male root is z=0; the free tip is z=length. Print root toward the bed,
preferably fused into a grip by the caller. Its continuous solid includes
the minor-diameter core; there is no separate, touching thread ribbon.
The right-handed crest centre follows z=pitch*(theta+phase)/360 + k*pitch.
At phase=0 it crosses +X at z=k*pitch. A positive rotation beta together
with positive translation pitch*beta/360 preserves mating phase. To turn
a screw advancing toward -Z, rotate it clockwise when viewed from +Z.

FEMALE FIT
clearance_d is DIAMETRAL, not radial: the cutter's radius increases by
clearance_d/2 everywhere. Values 0.35 / 0.50 / 0.65 mean radial offsets
0.175 / 0.250 / 0.325. They are UNTESTED physical fit candidates.
Male and female must share d, pitch, depth, phase and local Z direction.
Reflecting an already threaded solid reverses handedness: re-cut an RH
female hole after mirroring the unthreaded body, or preserve both mates.

GEOMETRY
The finite ends are capped at exact z limits. Additional angular sections
at every end/profile intersection prevent clipped thin or open edges.
The trapezoid is meshed along its actual helical break lines, not sampled
as a staircase. OpenSCAD uses clockwise face winding viewed from outside.
An entry chamfer is a cutter feature, never an unconnected annular ring.
45-degree axial flanks have no horizontal knife-edge undercuts. This is
print-oriented geometry, not proof of support-free printing or strength.
Use vertical axes and qualify the fits with the actual material/profile.

Public modules:
  printed_male_thread(...)
  printed_female_cutter(...)
  printed_thread_fit_male(...)
  printed_thread_fit_nut(...)
  printed_thread_fit_set(...)
  printed_thread_fit_block(...)
  printed_thread_fit_dual_block(...)
  printed_thread_fit_dual_set(...)

This file renders nothing on its own; use <printed_threads.scad>.
*/

function _pt_mod(x,m) = x-m*floor(x/m);
function _pt_sort(a) = len(a)<=1 ? a :
    let(p=a[floor(len(a)/2)])
    concat(_pt_sort([for(x=a) if(x<p) x]),
           [for(x=a) if(x==p) x],
           _pt_sort([for(x=a) if(x>p) x]));
function _pt_unique_sorted(a,tol=1e-8) =
    [for(i=[0:len(a)-1]) if(i==0 || abs(a[i]-a[i-1])>tol) a[i]];
function _pt_offsets(rows,i=0,total=0) = i>=len(rows) ? [] :
    concat([total],_pt_offsets(rows,i+1,total+len(rows[i])));
function _pt_clean_face(q) =
    let(v=[for(i=[0:len(q)-1]) if(i==0 || q[i]!=q[i-1]) q[i]])
    len(v)>1 && v[0]==v[len(v)-1] ? [for(i=[0:len(v)-2]) v[i]] : v;

// Truncated 45-degree axial profile, periodic in the helical coordinate.
function _pt_radius(theta,z,d,pitch,depth,phase) =
    let(c=(pitch-2*depth)/2,
        s=_pt_mod(z-pitch*(theta+phase)/360,pitch),
        a=min(s,pitch-s))
    d/2 - (a<=c/2 ? 0 : a<c/2+depth ? a-c/2 : depth);

// Map a helical boundary to its unique vertex, including z end caps.
// At theta=360 the equivalent theta=0 boundary is four knots later.
function _pt_index(j,k,angles,knots,rows,offsets,first,pitch,z0,z1) =
    let(n=len(angles), jj=j%n, kk=k+4*floor(j/n),
        z=kk<0 ? z0-1 : kk>=len(knots) ? z1+1 :
          knots[kk]+pitch*angles[jj]/360)
    z<=z0+1e-8 ? offsets[jj] :
    z>=z1-1e-8 ? offsets[jj]+len(rows[jj])-1 :
    offsets[jj]+1+kk-first[jj];

module _pt_thread_solid(d,pitch,z0,z1,depth,phase,segments) {
    assert(d>2*depth && depth>0,"Thread diameter must exceed twice radial depth.");
    assert(pitch>2*depth,"45-degree truncated thread needs pitch > 2*depth.");
    assert(z1>z0,"Thread extent must be positive.");
    assert(segments>=24 && segments==floor(segments),"Use an integer segments >= 24.");

    ph=_pt_mod(phase,360);
    flat=(pitch-2*depth)/2;
    pattern=[flat/2,flat/2+depth,pitch-flat/2-depth,pitch-flat/2];
    knots=[for(k=[floor(z0/pitch)-3:ceil(z1/pitch)+2])
           for(t=pattern) k*pitch+t+pitch*ph/360];
    angles=_pt_unique_sorted(_pt_sort(concat(
        [for(i=[0:segments-1]) 360*i/segments],
        [for(z=[z0,z1]) for(k=knots)
         let(a=360*(z-k)/pitch) if(a>1e-8 && a<360-1e-8) a])));
    rows=[for(a=angles) concat([z0],
          [for(k=knots) let(z=k+pitch*a/360)
           if(z>z0+1e-8 && z<z1-1e-8) z],[z1])];
    first=[for(a=angles) len([for(k=knots)
           if(k+pitch*a/360<=z0+1e-8) 1])];
    offsets=_pt_offsets(rows);
    surface_points=[for(j=[0:len(angles)-1]) for(z=rows[j])
        let(a=angles[j],r=_pt_radius(a,z,d,pitch,depth,ph))
        [r*cos(a),r*sin(a),z]];
    bottom_centre=len(surface_points);
    top_centre=bottom_centre+1;
    points=concat(surface_points,[[0,0,z0],[0,0,z1]]);
    quads=[for(j=[0:len(angles)-1]) for(k=[0:len(knots)-2])
        _pt_clean_face([
        _pt_index(j,k,angles,knots,rows,offsets,first,pitch,z0,z1),
        _pt_index(j,k+1,angles,knots,rows,offsets,first,pitch,z0,z1),
        _pt_index(j+1,k+1,angles,knots,rows,offsets,first,pitch,z0,z1),
        _pt_index(j+1,k,angles,knots,rows,offsets,first,pitch,z0,z1)])];
    sides=[for(q=quads) if(len(q)==3) q
           else if(len(q)==4) each [[q[0],q[1],q[2]],[q[0],q[2],q[3]]]];
    caps=[for(j=[0:len(angles)-1]) let(jn=(j+1)%len(angles)) each [
        [bottom_centre,offsets[j],offsets[jn]],
        [top_centre,offsets[jn]+len(rows[jn])-1,offsets[j]+len(rows[j])-1]]];
    polyhedron(points=points,faces=concat(sides,caps),convexity=20);
}

// Finite external thread; root=0, free tip=length. A 45-degree tip chamfer
// reduces the tip below the minor diameter by 0.15 mm at default settings.
// Set tip_chamfer=0 for an exact unchamfered profile/compatibility probe.
module printed_male_thread(d=10,pitch=2,length=8,depth=0.75,
                           phase=0,tip_chamfer=undef,segments=96) {
    tc=is_undef(tip_chamfer) ? depth+0.15 : tip_chamfer;
    assert(length>0,"Thread length must be positive.");
    assert(tc>=0 && tc<min(length,d/2),"Invalid male tip chamfer.");
    if(tc==0)
        _pt_thread_solid(d,pitch,0,length,depth,phase,segments);
    else intersection() {
        _pt_thread_solid(d,pitch,0,length,depth,phase,segments);
        rotate_extrude($fn=segments,convexity=10)
            polygon([[0,0],[d/2,0],[d/2,length-tc],
                     [d/2-tc,length],[0,length]]);
    }
}

// Subtract from a body. z=0..length is the intended bore; overcut extends
// BOTH ends without shifting the helix phase. Entry options are "both",
// "root" (z=0), "tip" (z=length), or "none". Chamfer is 45 degrees and
// measured from the cutter minor radius; it blends into the actual helix.
module printed_female_cutter(d=10,pitch=2,length=8,clearance_d=0.50,
                             depth=0.75,phase=0,entry_chamfer=0.9,
                             entry="both",overcut=0.05,segments=96) {
    assert(clearance_d>=0,"clearance_d is a nonnegative DIAMETRAL clearance.");
    assert(length>0 && overcut>=0,"Invalid cutter length or overcut.");
    assert(entry_chamfer>=0 && entry_chamfer<=length/2,
           "Entry chamfer must be between zero and half the bore length.");
    assert(entry=="both" || entry=="root" || entry=="tip" || entry=="none",
           "entry must be both, root, tip, or none.");
    rmin=(d+clearance_d)/2-depth;
    union() {
        _pt_thread_solid(d+clearance_d,pitch,-overcut,length+overcut,
                         depth,phase,segments);
        if(entry_chamfer>0 && (entry=="root" || entry=="both"))
            translate([0,0,-overcut])
                // Stagger cone facets to avoid numerically coincident
                // crest/chamfer edges in finite-precision STL export.
                rotate([0,0,180/segments])
                cylinder(h=entry_chamfer+overcut,
                         r1=rmin+entry_chamfer+overcut,r2=rmin,$fn=segments);
        if(entry_chamfer>0 && (entry=="tip" || entry=="both"))
            translate([0,0,length-entry_chamfer])
                rotate([0,0,180/segments])
                cylinder(h=entry_chamfer+overcut,r1=rmin,
                         r2=rmin+entry_chamfer+overcut,$fn=segments);
    }
}

// One reusable male coupon; grip on bed and thread pointing up.
// The 0.08 mm overlap fuses the thread root into its grip without shifting
// the thread's root coordinate (at grip_h). A shallow top seam is avoided.
module printed_thread_fit_male(d=10,pitch=2,length=8,depth=0.75,
                               phase=0,grip_d=18,grip_h=4,segments=96) {
    assert(grip_d>d+3 && grip_h>0,"Coupon grip is too small.");
    union() {
        cylinder(d=grip_d,h=grip_h+0.08,$fn=6);
        translate([0,0,grip_h])
            printed_male_thread(d,pitch,length,depth,phase,segments=segments);
    }
}

// Independent female coupon. Default three underside identifiers are
// 1 / 2 / 3 blind dimples, for clearances 0.35 / 0.50 / 0.65 respectively.
// No font or embossed fragile lettering is required. id=0 disables marks.
module printed_thread_fit_nut(clearance_d=0.50,d=10,pitch=2,length=8,
                              depth=0.75,phase=0,outer_d=20,id=0,
                              segments=96) {
    assert(outer_d>d+clearance_d+5,"Coupon wall is too thin.");
    assert(id>=0 && id<=3 && id==floor(id),"Coupon id must be 0, 1, 2 or 3.");
    difference() {
        cylinder(d=outer_d,h=length,$fn=6);
        printed_female_cutter(d,pitch,length,clearance_d,depth,phase,
                              segments=segments);
        if(id>0) for(i=[0:id-1])
            translate([6.6,-(id-1)*0.85+i*1.7,-0.02])
                cylinder(d=0.8,h=0.5,$fn=16);
    }
}

// Four separate objects: ONE male and THREE female fit candidates.
// This is a coupon layout, never an assembled printing arrangement.
module printed_thread_fit_set(clearances_d=[0.35,0.50,0.65],
                              d=10,pitch=2,length=8,depth=0.75,
                              spacing=25,segments=96) {
    assert(len(clearances_d)==3,"Fit set expects exactly three clearances.");
    assert(spacing>=23,"Coupon spacing must keep objects separate.");
    printed_thread_fit_male(d,pitch,length,depth,segments=segments);
    for(i=[0:2]) translate([(i+1)*spacing,0,0])
        printed_thread_fit_nut(clearances_d[i],d,pitch,length,depth,
                              id=i+1,segments=segments);
}

// Small recessed CAD glyphs: 0.45 mm strokes, no system font dependency.
function _pt_digit_segments(c) =
    c=="0" ? [0,1,2,3,4,5] : c=="1" ? [1,2] :
    c=="2" ? [0,1,3,4,6] : c=="3" ? [0,1,2,3,6] :
    c=="4" ? [1,2,5,6] : c=="5" ? [0,2,3,5,6] :
    c=="6" ? [0,2,3,4,5,6] : c=="7" ? [0,1,2] :
    c=="8" ? [0,1,2,3,4,5,6] : c=="9" ? [0,1,2,3,5,6] : [];
function _pt_glyph_width(c) = c=="." ? 0.45 : 2;
function _pt_label_offset(s,i=0) = i<=0 ? 0 :
    _pt_label_offset(s,i-1)+_pt_glyph_width(s[i-1])+0.55;
function _pt_clearance_label(c) = let(n=round(c*100))
    str(floor(n/100),".",floor(_pt_mod(n,100)/10),_pt_mod(n,10));
module _pt_glyph(c) {
    // Bold connected strokes overlap in area. This avoids both point-only
    // joins and many nearly collinear little holes in the block's top face.
    bars=[[0,3.05,2,0.45],[1.55,1.525,0.45,1.975],
          [1.55,0,0.45,1.975],[0,0,2,0.45],
          [0,0,0.45,1.975],[0,1.525,0.45,1.975],
          [0,1.525,2,0.45]];
    if(c==".") square([0.45,0.45]);
    else if(c=="D") difference() {
        polygon([[0,0],[1.4,0],[2,0.6],[2,2.9],[1.4,3.5],[0,3.5]]);
        polygon([[0.45,0.45],[1.2,0.45],[1.55,0.8],
                 [1.55,2.7],[1.2,3.05],[0.45,3.05]]);
    }
    else for(i=_pt_digit_segments(c)) let(b=bars[i])
        translate([b[0],b[1]]) square([b[2],b[3]]);
}
module _pt_label_2d(s) {
    width=_pt_label_offset(s,len(s))-0.55;
    translate([-width/2,-1.75]) for(i=[0:len(s)-1])
        translate([_pt_label_offset(s,i),0]) _pt_glyph(s[i]);
}

// Three female bores in one connected block. Recessed labels are DIAMETRAL
// clearance values and use the geometric glyphs above. No fonts required.
module printed_thread_fit_block(d=10,clearances_d=[0.35,0.50,0.65],
                                pitch=2,length=8,depth=0.75,spacing=22,
                                labels=true,segments=96) {
    assert(len(clearances_d)==3,"Fit block expects three clearances.");
    assert(spacing>=d+max(clearances_d)+10,"Fit block needs room for labels and walls.");
    difference() {
        translate([-spacing/2-14,-spacing/2,0])
            cube([3*spacing+14,spacing,length]);
        for(i=[0:2]) translate([i*spacing,0,0])
            printed_female_cutter(d,pitch,length,clearances_d[i],depth,
                                  segments=segments);
        if(labels) {
            translate([-spacing/2-7,0,length-0.55])
                linear_extrude(height=0.60)
                    _pt_label_2d(str("D",d));
            for(i=[0:2]) translate([i*spacing,-spacing/2+2.7,length-0.55])
                linear_extrude(height=0.60)
                    _pt_label_2d(_pt_clearance_label(clearances_d[i]));
        }
    }
}

// One connected 80 x 47 x 8 mm block at defaults, with D10 and D8 rows.
// Both rows use the same right-handed phase. Individual bores are 8 mm
// long: this gauges local fit, not the complete end-stop/clamp assembly.
module printed_thread_fit_dual_block(d_values=[10,8],
                                     clearances_d=[0.35,0.50,0.65],
                                     pitch=2,length=8,depth=0.75,
                                     spacing=22,row_spacing=25,
                                     labels=true,segments=96) {
    assert(len(d_values)==2 && len(clearances_d)==3,"Dual block needs two sizes and three fits.");
    assert(spacing>=max(d_values)+max(clearances_d)+10,"Dual block needs room for walls and labels.");
    assert(row_spacing>=spacing,"Dual block rows must not overlap.");
    difference() {
        translate([-spacing/2-14,-spacing/2,0])
            cube([3*spacing+14,row_spacing+spacing,length]);
        for(j=[0:1]) for(i=[0:2]) translate([i*spacing,j*row_spacing,0])
            printed_female_cutter(d_values[j],pitch,length,clearances_d[i],depth,
                                  segments=segments);
        if(labels) for(j=[0:1]) {
            translate([-spacing/2-7,j*row_spacing,length-0.55])
                linear_extrude(height=0.60)
                    _pt_label_2d(str("D",d_values[j]));
            for(i=[0:2]) translate([i*spacing,j*row_spacing-spacing/2+2.7,length-0.55])
                linear_extrude(height=0.60)
                    _pt_label_2d(_pt_clearance_label(clearances_d[i]));
        }
    }
}

// Three separate printable objects: D10/L14 male, D8/L7.6 male, dual block.
// The blocks are never printed with screws occupying the holes.
module printed_thread_fit_dual_set(clearances_d=[0.35,0.50,0.65],segments=96) {
    printed_thread_fit_male(d=10,length=14,segments=segments);
    translate([0,25,0]) printed_thread_fit_male(d=8,length=7.6,segments=segments);
    translate([40,0,0]) printed_thread_fit_dual_block(clearances_d=clearances_d,
                                                   segments=segments);
}
