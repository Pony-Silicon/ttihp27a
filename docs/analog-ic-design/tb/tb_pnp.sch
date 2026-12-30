v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
E {}
T {SG13CMOS5L    /    PNP emitter bias and area ratio} -430 -450 0 0 0.63 0.63 {layer=4}
T {VDD = 1.2 V     |     typ     |     -30 to 125 deg C     |     IEset = total current per branch} -430 -398 0 0 0.37 0.37 {layer=7}
C {devices/vsource.sym} -390 -115 0 0 {name=VDD value=1.2}
C {devices/gnd.sym} -390 90 0 0 {name=gs lab=GND}
C {devices/lab_pin.sym} -390 -340 0 0 {name=ls lab=VDD}
N -390 -340 -390 -145 {lab=VDD}
N -390 -85 -390 90 {lab=GND}
N -390 -340 -100 -340 {lab=VDD}
N -100 -340 -100 -270 {lab=VDD}
C {devices/isource.sym} -100 -240 0 0 {name=I1 value="'IEset'"}
N -100 -210 -100 -110 {lab=E1}
C {devices/lab_pin.sym} -100 -160 0 0 {name=em1 lab=E1}
C {sg13cmos5l_pr/pnpMPA.sym} -120 -80 0 0 {name=Q1
model=pnpMPA
spiceprefix=X
w=0.7e-6
l=2.0e-6
m=1
}
T {m = 1} -50 -150 0 0 0.37 0.37 {layer=4}
N -100 -50 -100 0 {lab=C1}
N -235 -80 -140 -80 {lab=B1}
N -235 -80 -235 0 {lab=B1}
C {devices/lab_pin.sym} -235 -40 0 0 {name=b1 lab=B1}
C {devices/lab_pin.sym} -100 -20 0 0 {name=c1 lab=C1}
C {devices/vsource.sym} -235 30 0 0 {name=VB1 value=0}
C {devices/vsource.sym} -100 30 0 0 {name=VC1 value=0}
N -235 60 -235 90 {lab=GND}
N -100 60 -100 90 {lab=GND}
C {devices/gnd.sym} -235 90 0 0 {name=gb1 lab=GND}
C {devices/gnd.sym} -100 90 0 0 {name=gc1 lab=GND}
N -100 -340 250 -340 {lab=VDD}
N 250 -340 250 -270 {lab=VDD}
C {devices/isource.sym} 250 -240 0 0 {name=I8 value="'IEset'"}
N 250 -210 250 -110 {lab=E8}
C {devices/lab_pin.sym} 250 -160 0 0 {name=em8 lab=E8}
C {sg13cmos5l_pr/pnpMPA.sym} 230 -80 0 0 {name=Q8
model=pnpMPA
spiceprefix=X
w=0.7e-6
l=2.0e-6
m=8
}
T {m = 8} 300 -150 0 0 0.37 0.37 {layer=4}
N 250 -50 250 0 {lab=C8}
N 115 -80 210 -80 {lab=B8}
N 115 -80 115 0 {lab=B8}
C {devices/lab_pin.sym} 115 -40 0 0 {name=b8 lab=B8}
C {devices/lab_pin.sym} 250 -20 0 0 {name=c8 lab=C8}
C {devices/vsource.sym} 115 30 0 0 {name=VB8 value=0}
C {devices/vsource.sym} 250 30 0 0 {name=VC8 value=0}
N 115 60 115 90 {lab=GND}
N 250 60 250 90 {lab=GND}
C {devices/gnd.sym} 115 90 0 0 {name=gb8 lab=GND}
C {devices/gnd.sym} 250 90 0 0 {name=gc8 lab=GND}
N 250 -340 600 -340 {lab=VDD}
N 600 -340 600 -270 {lab=VDD}
C {devices/isource.sym} 600 -240 0 0 {name=I16 value="'IEset'"}
N 600 -210 600 -110 {lab=E16}
C {devices/lab_pin.sym} 600 -160 0 0 {name=em16 lab=E16}
C {sg13cmos5l_pr/pnpMPA.sym} 580 -80 0 0 {name=Q16
model=pnpMPA
spiceprefix=X
w=0.7e-6
l=2.0e-6
m=16
}
T {m = 16} 650 -150 0 0 0.37 0.37 {layer=4}
N 600 -50 600 0 {lab=C16}
N 465 -80 560 -80 {lab=B16}
N 465 -80 465 0 {lab=B16}
C {devices/lab_pin.sym} 465 -40 0 0 {name=b16 lab=B16}
C {devices/lab_pin.sym} 600 -20 0 0 {name=c16 lab=C16}
C {devices/vsource.sym} 465 30 0 0 {name=VB16 value=0}
C {devices/vsource.sym} 600 30 0 0 {name=VC16 value=0}
N 465 60 465 90 {lab=GND}
N 600 60 600 90 {lab=GND}
C {devices/gnd.sym} 465 90 0 0 {name=gb16 lab=GND}
C {devices/gnd.sym} 600 90 0 0 {name=gc16 lab=GND}
C {devices/code_shown.sym} -430 200 0 0 {name=BIAS only_toplevel=false value="
.lib cornerPNP.lib typ
.param IEset=1u
.options reltol=1e-8 abstol=1e-16
+ vntol=1e-10 gmin=1e-15
"}
C {devices/code_shown.sym} 50 200 0 0 {name=SWEEP only_toplevel=false value="
.control
set wr_singlescale
set numdgt=14
save all
dc temp -30 125 1
let dv8=v(e1)-v(e8)
let dv16=v(e1)-v(e16)
write tb_pnp.raw all
wrdata tb_pnp.dat v(e1) v(e8) v(e16) dv8 dv16 i(vc1) i(vb1)
.endc
"}
