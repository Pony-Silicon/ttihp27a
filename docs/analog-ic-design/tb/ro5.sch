v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
E {}
T {SG13CMOS5L   /   5-stage ring oscillator} -240 -310 0 0 0.58 0.58 {layer=4}
T {FO1     TT     27 C     VDD = 1.20 V     L = 130 nm     Wn / Wp = 1 / 2 um} -240 -260 0 0 0.33 0.33 {layer=7}
B 2 -240 270 550 620 {flags=graph
y1=-0.15
y2=1.4
ypos1=0
ypos2=2
divy=5
subdivy=1
unity=1
x1=6e-09
x2=7.08e-09
divx=6
subdivx=1
dataset=-1
unitx=n
logx=0
logy=0
color="4 5 8"
node="q0
q1
q2"}
C {devices/launcher.sym} 600 588 0 0 {name=load_waves descr="Load waves   (Ctrl + click)" tclcommand="xschem raw_read $netlist_dir/ro5.raw tran"}
C {devices/vsource.sym} -180 0 0 0 {name=VDD value=1.2}
C {devices/gnd.sym} -180 160 0 0 {name=G0 lab=GND}
C {devices/lab_pin.sym} -180 -160 0 0 {name=sup lab=VDD}
C {devices/code_shown.sym} 600 275 0 0 {name=simulation only_toplevel=false value="
.lib cornerMOSlv.lib mos_tt
.temp 27
.options reltol=1e-4 abstol=1e-13 vntol=1e-7
+ itl4=100 method=trap
.ic v(q0)=1.2 v(q1)=0 v(q2)=1.2 v(q3)=0 v(q4)=1.2
.control
save v(q0) v(q1) v(q2) v(q3) v(q4) i(vdd)
tran 1.5p 9n 0 1.5p
meas tran ten_cycles TRIG v(q0) VAL=0.6 RISE=16
+ TARG v(q0) VAL=0.6 RISE=26
let freq_ghz = 1e-8 / ten_cycles
let delay_ps = ten_cycles * 1e10
print freq_ghz delay_ps
write ro5.raw
.endc
"}
N -180 -160 -180 -30 {lab=VDD}
N -180 30 -180 160 {lab=GND}
C {sg13cmos5l_pr/sg13_lv_nmos.sym} 0 70 0 0 {name=Mn0 l=0.13u w=1u ng=1 m=1 mm_ok=1 model=sg13_lv_nmos spiceprefix=X}
N 20 100 20 160 {lab=GND}
N 20 70 115 70 {lab=GND}
N 115 70 115 160 {lab=GND}
N 20 160 115 160 {lab=GND}
N -180 160 20 160 {lab=GND}
N -50 70 -20 70 {lab=q4}
N -50 70 -50 0 {lab=q4}
N 20 40 20 0 {lab=q0}
C {sg13cmos5l_pr/sg13_lv_pmos.sym} 0 -70 0 0 {name=Mp0 l=0.13u w=2u ng=1 m=1 mm_ok=1 model=sg13_lv_pmos spiceprefix=X}
N 20 -100 20 -160 {lab=VDD}
N 20 -70 115 -70 {lab=VDD}
N 115 -70 115 -160 {lab=VDD}
N 20 -160 115 -160 {lab=VDD}
N -180 -160 20 -160 {lab=VDD}
N -50 -70 -20 -70 {lab=q4}
N -50 -70 -50 0 {lab=q4}
N 20 -40 20 0 {lab=q0}
N 20 0 130 0 {lab=q0}
C {devices/lab_wire.sym} 130 0 0 0 {name=out0 lab=q0}
N 130 0 170 0 {lab=q0}
C {sg13cmos5l_pr/sg13_lv_nmos.sym} 220 70 0 0 {name=Mn1 l=0.13u w=1u ng=1 m=1 mm_ok=1 model=sg13_lv_nmos spiceprefix=X}
N 240 100 240 160 {lab=GND}
N 240 70 335 70 {lab=GND}
N 335 70 335 160 {lab=GND}
N 240 160 335 160 {lab=GND}
N 115 160 240 160 {lab=GND}
N 170 70 200 70 {lab=q0}
N 170 70 170 0 {lab=q0}
N 240 40 240 0 {lab=q1}
C {sg13cmos5l_pr/sg13_lv_pmos.sym} 220 -70 0 0 {name=Mp1 l=0.13u w=2u ng=1 m=1 mm_ok=1 model=sg13_lv_pmos spiceprefix=X}
N 240 -100 240 -160 {lab=VDD}
N 240 -70 335 -70 {lab=VDD}
N 335 -70 335 -160 {lab=VDD}
N 240 -160 335 -160 {lab=VDD}
N 115 -160 240 -160 {lab=VDD}
N 170 -70 200 -70 {lab=q0}
N 170 -70 170 0 {lab=q0}
N 240 -40 240 0 {lab=q1}
N 240 0 350 0 {lab=q1}
C {devices/lab_wire.sym} 350 0 0 0 {name=out1 lab=q1}
N 350 0 390 0 {lab=q1}
C {sg13cmos5l_pr/sg13_lv_nmos.sym} 440 70 0 0 {name=Mn2 l=0.13u w=1u ng=1 m=1 mm_ok=1 model=sg13_lv_nmos spiceprefix=X}
N 460 100 460 160 {lab=GND}
N 460 70 555 70 {lab=GND}
N 555 70 555 160 {lab=GND}
N 460 160 555 160 {lab=GND}
N 335 160 460 160 {lab=GND}
N 390 70 420 70 {lab=q1}
N 390 70 390 0 {lab=q1}
N 460 40 460 0 {lab=q2}
C {sg13cmos5l_pr/sg13_lv_pmos.sym} 440 -70 0 0 {name=Mp2 l=0.13u w=2u ng=1 m=1 mm_ok=1 model=sg13_lv_pmos spiceprefix=X}
N 460 -100 460 -160 {lab=VDD}
N 460 -70 555 -70 {lab=VDD}
N 555 -70 555 -160 {lab=VDD}
N 460 -160 555 -160 {lab=VDD}
N 335 -160 460 -160 {lab=VDD}
N 390 -70 420 -70 {lab=q1}
N 390 -70 390 0 {lab=q1}
N 460 -40 460 0 {lab=q2}
N 460 0 570 0 {lab=q2}
C {devices/lab_wire.sym} 570 0 0 0 {name=out2 lab=q2}
N 570 0 610 0 {lab=q2}
C {sg13cmos5l_pr/sg13_lv_nmos.sym} 660 70 0 0 {name=Mn3 l=0.13u w=1u ng=1 m=1 mm_ok=1 model=sg13_lv_nmos spiceprefix=X}
N 680 100 680 160 {lab=GND}
N 680 70 775 70 {lab=GND}
N 775 70 775 160 {lab=GND}
N 680 160 775 160 {lab=GND}
N 555 160 680 160 {lab=GND}
N 610 70 640 70 {lab=q2}
N 610 70 610 0 {lab=q2}
N 680 40 680 0 {lab=q3}
C {sg13cmos5l_pr/sg13_lv_pmos.sym} 660 -70 0 0 {name=Mp3 l=0.13u w=2u ng=1 m=1 mm_ok=1 model=sg13_lv_pmos spiceprefix=X}
N 680 -100 680 -160 {lab=VDD}
N 680 -70 775 -70 {lab=VDD}
N 775 -70 775 -160 {lab=VDD}
N 680 -160 775 -160 {lab=VDD}
N 555 -160 680 -160 {lab=VDD}
N 610 -70 640 -70 {lab=q2}
N 610 -70 610 0 {lab=q2}
N 680 -40 680 0 {lab=q3}
N 680 0 790 0 {lab=q3}
C {devices/lab_wire.sym} 790 0 0 0 {name=out3 lab=q3}
N 790 0 830 0 {lab=q3}
C {sg13cmos5l_pr/sg13_lv_nmos.sym} 880 70 0 0 {name=Mn4 l=0.13u w=1u ng=1 m=1 mm_ok=1 model=sg13_lv_nmos spiceprefix=X}
N 900 100 900 160 {lab=GND}
N 900 70 995 70 {lab=GND}
N 995 70 995 160 {lab=GND}
N 900 160 995 160 {lab=GND}
N 775 160 900 160 {lab=GND}
N 830 70 860 70 {lab=q3}
N 830 70 830 0 {lab=q3}
N 900 40 900 0 {lab=q4}
C {sg13cmos5l_pr/sg13_lv_pmos.sym} 880 -70 0 0 {name=Mp4 l=0.13u w=2u ng=1 m=1 mm_ok=1 model=sg13_lv_pmos spiceprefix=X}
N 900 -100 900 -160 {lab=VDD}
N 900 -70 995 -70 {lab=VDD}
N 995 -70 995 -160 {lab=VDD}
N 900 -160 995 -160 {lab=VDD}
N 775 -160 900 -160 {lab=VDD}
N 830 -70 860 -70 {lab=q3}
N 830 -70 830 0 {lab=q3}
N 900 -40 900 0 {lab=q4}
N 900 0 1010 0 {lab=q4}
C {devices/lab_wire.sym} 1010 0 0 0 {name=out4 lab=q4}
N 1010 0 1070 0 {lab=q4}
N 1070 0 1070 215 {lab=q4}
N 1070 215 -90 215 {lab=q4}
N -90 215 -90 0 {lab=q4}
N -90 0 -50 0 {lab=q4}
