v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
T {PMOS   /   Gate sweep} 26 12 0 0 0.63 0.63 {layer=4 font="Nimbus Roman" weight=bold}
T {TTIHP27a     /     IHP SG13CMOS5L     /     LV devices} 28 58 0 0 0.29 0.29 {layer=13}
C {devices/launcher.sym} 782 46 0 0 {name=results descr="Results  (Ctrl + click)"
tclcommand="exec python3 [file join [xschem get current_dirname] view_sweep.py] &"}
L 20 28 98 1020 98 {}
T {Device bias} 28 118 0 0 0.38 0.38 {layer=20 weight=bold}
T {XP     /     VSG, VSD} 308 122 0 0 0.30 0.30 {layer=13}
L 19 532 118 532 565 {}
N 80 320 170 320 {lab=g}
N 80 320 80 280 {lab=g}
N 80 220 80 180 {lab=0}
N 210 400 210 350 {lab=d}
N 210 400 450 400 {lab=d}
N 450 400 450 280 {lab=d}
N 450 220 450 180 {lab=0}
N 210 320 340 320 {lab=b}
N 340 320 340 280 {lab=b}
N 340 220 340 180 {lab=0}
N 210 290 210 180 {lab=0}
N 80 180 210 180 {lab=0}
N 210 180 340 180 {lab=0}
N 340 180 450 180 {lab=0}
N 210 180 210 160 {lab=0}
C {devices/gnd.sym} 210 160 2 1 {name=ref lab=0}
C {devices/vsource.sym} 80 250 0 0 {name=VG value=0}
C {devices/vsource.sym} 450 250 0 0 {name=VD value=0.60}
C {devices/vsource.sym} 340 250 2 1 {name=VB value=0}
C {sg13cmos5l_pr/sg13_lv_pmos.sym} 190 320 0 0 {name=P model=sg13_lv_pmos w=2u l=1u ng=1 m=1 mm_ok=0 spiceprefix=X}
C {devices/lab_pin.sym} 80 320 0 0 {name=gate lab=g}
C {devices/lab_pin.sym} 210 400 0 0 {name=drain lab=d}
C {devices/lab_pin.sym} 340 320 2 0 {name=bulk lab=b}
T {Voltage reference} 28 470 0 0 0.34 0.34 {layer=20 weight=bold}
T {Source at GND     /     Bulk at 0 V} 28 508 0 0 0.30 0.30 {layer=3}
T {VG = -V(g)     /     VD = -V(d)} 28 540 0 0 0.30 0.30 {layer=3}
C {devices/code_shown.sym} 570 152 0 0 {name=Model only_toplevel=true value=".lib cornerMOSlv.lib mos_tt
.temp 27
.option reltol=1e-6 abstol=1e-14"}
C {devices/code_shown.sym} 570 270 0 0 {name=Measurements only_toplevel=true value=".control
save v(g) v(d) v(b) i(VD)
save @n.xp.nsg13_lv_pmos[gm]
dc VG 0 1.20 0.01 VD 0.60 0.75 0.15
let id_mag = -i(VD)
let gm = @n.xp.nsg13_lv_pmos[gm]
let gm_id = gm / id_mag
set wr_singlescale
set numdgt = 13
wrdata gate-pmos.dat v(g) v(d) v(b)
+ id_mag gm gm_id
quit
.endc"}
L 19 28 589 1020 589 {}
T {DC CHARACTERIZATION} 28 607 0 0 0.24 0.24 {layer=13}
T {ngspice     /     gate-pmos.sch} 714 607 0 0 0.24 0.24 {layer=13}
