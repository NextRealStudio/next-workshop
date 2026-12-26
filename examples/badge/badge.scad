// Magnetic badge, Next Everything Inc. All dimensions in millimetres.
// Export one part at a time. "assembly" is a positioning reference only.
part = "assembly"; // [base,cover,magnet,assembly]
length = 88;
width = 38;
corner = 4;
inset = 6;
base_z = 4;
cover_z = 1.6;
hole_d = 3.4;
magnet = [10,3,2];
offset = 20;
gap = 0.25;
pocket = [magnet.x+2*gap, magnet.y+2*gap, magnet.z+gap];
eps = 0.1;
$fn = 64;

assert(base_z-pocket.z >= 1.5 && gap > 0);
assert(2*offset > pocket.x && offset+pocket.x/2 < length/2-inset-hole_d/2);
assert(width/2-inset-hole_d/2 > pocket.y/2 && inset>=corner);
assert(part=="base" || part=="cover" || part=="magnet" || part=="assembly");

module plate(h) {
    difference() {
        hull() for (i=[-1,1], j=[-1,1])
            translate([i*(length/2-corner),j*(width/2-corner),0])
                cylinder(h=h,r=corner);
        for (i=[-1,1], j=[-1,1])
            translate([i*(length/2-inset),j*(width/2-inset),-eps])
                cylinder(h=h+2*eps,d=hole_d);
    }
}
module base() {
    difference() {
        plate(base_z);
        for (x=[-offset,offset])
            translate([x-pocket.x/2,-pocket.y/2,base_z-pocket.z])
                cube([pocket.x,pocket.y,pocket.z+eps]);
    }
}
module slug() {
    translate([-magnet.x/2,-magnet.y/2,0]) cube(magnet);
}
if (part=="base") base();
if (part=="cover") plate(cover_z);
if (part=="magnet") slug();
if (part=="assembly") {
    color("#2b3fb3") base();
    for (x=[-offset,offset])
        color("#babdc4") translate([x,0,base_z-magnet.z]) slug();
    color("#b3c1ff",0.48) translate([0,0,base_z]) plate(cover_z);
}
