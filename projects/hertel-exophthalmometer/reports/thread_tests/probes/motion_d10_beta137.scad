use <../../../design/cad/printed_threads.scad>
union() { translate([30,0,0]) cube(1); intersection() {
   translate([0,0,2*137/360]) rotate([0,0,137])
    printed_male_thread(d=10,length=8,tip_chamfer=0);
   difference() { cylinder(d=20,h=8,$fn=96);
    printed_female_cutter(d=10,length=8,clearance_d=0.35);
   }
  } }
