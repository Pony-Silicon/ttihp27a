v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
E {}
T {SG13CMOS5L    /    HV MOS    /    gm/Id} -600 -445 0 0 0.65 0.65 {layer=4}
T {TT    27 C     |     W = 2 um     L = 0.60um     |     VDS,n = VSD,p = 1.65 V} -600 -392 0 0 0.33 0.33 {layer=7}
T {NMOS} -560 -300 0 0 0.37 0.37 {layer=4}
T {PMOS} -80 -300 0 0 0.37 0.37 {layer=4}
C {devices/vsource.sym} -540 -50 0 0 {name=VG value=0.8}
C {devices/gnd.sym} -540 60 0 0 {name=gnd1 lab=GND}
N -540 -20 -540 60 {lab=GND}
N -540 -140 -540 -80 {lab=G}
N -540 -140 -420 -140 {lab=G}
C {devices/lab_pin.sym} -540 -140 0 0 {name=lab2 lab=G}
C {sg13cmos5l_pr/sg13_hv_nmos.sym} -400 -140 0 0 {name=n600 l=0.60u w=2u ng=1 m=1 mm_ok=1 model=sg13_hv_nmos spiceprefix=X}
N -380 -110 -380 60 {lab=GND}
C {devices/gnd.sym} -380 60 0 0 {name=gnd3 lab=GND}
N -380 -140 -370 -140 {lab=GND}
N -370 -140 -370 -90 {lab=GND}
N -380 -90 -370 -90 {lab=GND}
N -380 -240 -380 -170 {lab=DN}
N -380 -240 -190 -240 {lab=DN}
C {devices/lab_pin.sym} -380 -240 0 0 {name=lab4 lab=DN}
C {devices/vsource.sym} -190 -140 0 0 {name=Vn600 value=1.65}
N -190 -240 -190 -170 {lab=DN}
N -190 -110 -190 60 {lab=GND}
C {devices/gnd.sym} -190 60 0 0 {name=gnd5 lab=GND}
C {devices/vsource.sym} -60 -50 0 0 {name=VS value=3.3}
N -60 -20 -60 60 {lab=GND}
C {devices/gnd.sym} -60 60 0 0 {name=gnd6 lab=GND}
N -60 -240 -60 -80 {lab=VDD}
C {devices/lab_pin.sym} -60 -240 0 0 {name=lab7 lab=VDD}
C {sg13cmos5l_pr/sg13_hv_pmos.sym} 180 -140 0 0 {name=p600 l=0.60u w=2u ng=1 m=1 mm_ok=1 model=sg13_hv_pmos spiceprefix=X}
N 200 -240 200 -170 {lab=VDD}
N -60 -240 200 -240 {lab=VDD}
N 200 -240 390 -240 {lab=VDD}
N 200 -140 210 -140 {lab=VDD}
N 210 -190 210 -140 {lab=VDD}
N 200 -190 210 -190 {lab=VDD}
C {devices/vcvs.sym} 80 -50 0 0 {name=EP value=-1}
N 80 -140 80 -80 {lab=GP}
N 80 -140 160 -140 {lab=GP}
C {devices/lab_pin.sym} 80 -140 0 0 {name=lab8 lab=GP}
N 80 -20 80 20 {lab=VDD}
C {devices/lab_pin.sym} 80 20 0 1 {name=lab9 lab=VDD}
N 10 -70 40 -70 {lab=G}
C {devices/lab_pin.sym} 10 -70 0 0 {name=lab10 lab=G}
N 20 -30 40 -30 {lab=GND}
N 20 -30 20 60 {lab=GND}
C {devices/gnd.sym} 20 60 0 0 {name=gnd11 lab=GND}
C {devices/vsource.sym} 390 -140 0 0 {name=Vp600 value=1.65}
N 390 -240 390 -170 {lab=VDD}
N 390 -110 390 20 {lab=DP}
N 200 20 390 20 {lab=DP}
N 200 -110 200 20 {lab=DP}
C {devices/lab_pin.sym} 200 20 0 0 {name=lab12 lab=DP}
T {VSG,p = VGS,n = V(G)     |     EP shifts GP down from VDD} -560 115 0 0 0.33 0.33 {layer=4}
B 2 -580 175 440 570 {flags=graph
y1=0
y2=35
ypos1=0
ypos2=2
divy=7
subdivy=1
unity=1
x1=0
x2=3.3
divx=6
subdivx=1
dataset=-1
unitx=1
logx=0
logy=0
color="4 7"
node="gmid_n
gmid_p"}
C {devices/launcher.sym} -550 635 0 0 {name=load_waves descr="Load gm/Id   (Ctrl + click)" tclcommand="xschem raw_read $netlist_dir/tb_mos_hv.raw dc"}
C {devices/code_shown.sym} 520 -375 0 0 {name=MODELS only_toplevel=false value="
.lib cornerMOShv.lib mos_tt
.temp 27
.options reltol=1e-6 abstol=1e-14
+ vntol=1e-7 itl1=500 itl2=200
"}
C {devices/code_shown.sym} 520 -165 0 0 {name=ANALYSIS only_toplevel=false value="
.control
save all
save @n.xn600.nsg13_hv_nmos[gm]
save @n.xn600.nsg13_hv_nmos[gds]
save @n.xn600.nsg13_hv_nmos[vth]
save @n.xn600.nsg13_hv_nmos[vdss]
save @n.xp600.nsg13_hv_pmos[gm]
save @n.xp600.nsg13_hv_pmos[gds]
save @n.xp600.nsg13_hv_pmos[vth]
save @n.xp600.nsg13_hv_pmos[vdss]
dc VG 0 3.3 0.002
let id_n=abs(i(vn600))
let gm_n=abs(@n.xn600.nsg13_hv_nmos[gm])
let gds_n=abs(@n.xn600.nsg13_hv_nmos[gds])
let vth_n=abs(@n.xn600.nsg13_hv_nmos[vth])
let vdss_n=abs(@n.xn600.nsg13_hv_nmos[vdss])
let gmid_n=gm_n/(id_n+1e-30)
let id_p=abs(i(vp600))
let gm_p=abs(@n.xp600.nsg13_hv_pmos[gm])
let gds_p=abs(@n.xp600.nsg13_hv_pmos[gds])
let vth_p=abs(@n.xp600.nsg13_hv_pmos[vth])
let vdss_p=abs(@n.xp600.nsg13_hv_pmos[vdss])
let gmid_p=gm_p/(id_p+1e-30)
write tb_mos_hv.raw all
.endc
"}
