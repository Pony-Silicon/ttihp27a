v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
E {}
T {SG13CMOS5L    /    Resistor temperature sweep} -500 -420 0 0 0.65 0.65 {layer=4}
T {1 mV per branch      |      res_typ      |      -30 to 125 deg C      |      W = 2 um} -500 -362 0 0 0.4 0.4 {layer=7}
C {devices/vsource.sym} -480 -150 0 0 {name=V1 value=1m}
C {devices/gnd.sym} -480 -40 0 0 {name=g1 lab=GND}
C {devices/lab_pin.sym} -480 -250 0 0 {name=lp1 lab=P1}
N -480 -250 -480 -180 {lab=P1}
N -480 -250 -390 -250 {lab=P1}
N -390 -250 -390 -180 {lab=P1}
N -480 -120 -480 -40 {lab=GND}
N -480 -60 -390 -60 {lab=GND}
N -390 -120 -390 -60 {lab=GND}
C {sg13cmos5l_pr/rsil.sym} -390 -150 0 0 {name=R1
w=2e-6
l=20e-6
model=rsil
body=0
spiceprefix=X
m=1
mm_ok=1
}
C {devices/vsource.sym} -190 -150 0 0 {name=V2 value=1m}
C {devices/gnd.sym} -190 -40 0 0 {name=g2 lab=GND}
C {devices/lab_pin.sym} -190 -250 0 0 {name=lp2 lab=P2}
N -190 -250 -190 -180 {lab=P2}
N -190 -250 -100 -250 {lab=P2}
N -100 -250 -100 -180 {lab=P2}
N -190 -120 -190 -40 {lab=GND}
N -190 -60 -100 -60 {lab=GND}
N -100 -120 -100 -60 {lab=GND}
C {sg13cmos5l_pr/rppd.sym} -100 -150 0 0 {name=R2
w=2e-6
l=20e-6
model=rppd
body=0
spiceprefix=X
b=0
m=1
mm_ok=1
}
C {devices/vsource.sym} 100 -150 0 0 {name=V3 value=1m}
C {devices/gnd.sym} 100 -40 0 0 {name=g3 lab=GND}
C {devices/lab_pin.sym} 100 -250 0 0 {name=lp3 lab=P3}
N 100 -250 100 -180 {lab=P3}
N 100 -250 190 -250 {lab=P3}
N 190 -250 190 -180 {lab=P3}
N 100 -120 100 -40 {lab=GND}
N 100 -60 190 -60 {lab=GND}
N 190 -120 190 -60 {lab=GND}
C {sg13cmos5l_pr/rhigh.sym} 190 -150 0 0 {name=R3
w=2e-6
l=20e-6
model=rhigh
body=0
spiceprefix=X
b=0
m=1
mm_ok=1
}
C {devices/vsource.sym} 390 -150 0 0 {name=V4 value=1m}
C {devices/gnd.sym} 390 -40 0 0 {name=g4 lab=GND}
C {devices/lab_pin.sym} 390 -250 0 0 {name=lp4 lab=P4}
N 390 -250 390 -180 {lab=P4}
N 390 -250 480 -250 {lab=P4}
N 480 -250 480 -180 {lab=P4}
N 390 -120 390 -40 {lab=GND}
N 390 -60 480 -60 {lab=GND}
N 480 -120 480 -60 {lab=GND}
C {sg13cmos5l_pr/rppd.sym} 480 -150 0 0 {name=R4
w=2e-6
l=1.5e-6
model=rppd
body=0
spiceprefix=X
b=0
m=1
mm_ok=1
}
C {devices/code_shown.sym} -500 60 0 0 {name=MODEL only_toplevel=false value="
.lib cornerRES.lib res_typ
.options tnom=27 reltol=1e-9 abstol=1e-16
+ vntol=1e-10 gmin=1e-15
"}
C {devices/code_shown.sym} 30 60 0 0 {name=SWEEP only_toplevel=false value="
.control
set wr_singlescale
set numdgt=14
save all
dc temp -30 125 1
let rsil20=-v(p1)/i(v1)
let rppd20=-v(p2)/i(v2)
let rhigh20=-v(p3)/i(v3)
let rppd1p5=-v(p4)/i(v4)
write tb_res.raw all
wrdata tb_res.dat rsil20 rppd20 rhigh20 rppd1p5
.endc
"}
