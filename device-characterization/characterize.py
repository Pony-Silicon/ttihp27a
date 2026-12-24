"""Build separate SG13CMOS5L NMOS and PMOS tables with ngspice."""

import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

import numpy as np


LENGTH_UM = np.array([0.13, 0.20, 0.30, 0.40, 0.50, 1, 1.5, 2, 3, 4, 5, 10])
WIDTH_UM = 5.0
GATE_V = np.arange(61) * 0.025
DRAIN_V = np.arange(61) * 0.025
BODY_V = np.array([0.0, 0.4, 0.8, 1.2])
CORNER = "mos_tt"
TEMP_C = 27
# PSP operating-point names and SI quantities, in wrdata order.
PARAMETERS = {
    "gm": "gm_s", "gmb": "gmb_s", "gds": "gds_s", "vth": "vth_v", "vdss": "vdss_v",
    "cgg": "cgg_f", "cgs": "cgs_f", "cgd": "cgd_f", "cgb": "cgb_f", "cdd": "cdd_f",
    "css": "css_f", "cgsol": "cgsol_f", "cgdol": "cgdol_f", "cjs": "cjs_f", "cjd": "cjd_f",
    "fug": "fug_hz", "rg": "rg_ohm", "sid": "sid", "sfl": "sfl", "ids": "ids_a",
}


def make_deck(device, length_um, body_v):
    name = device[0]
    # Long PMOS devices need a slightly larger absolute current tolerance.
    abstol = "1e-13" if device == "pmos" and length_um >= 5 else "1e-14"
    gate, drain, bulk = ("g 0", "d 0", "0 b") if name == "n" else ("0 g", "0 d", "b 0")
    instance = f"@n.x{name}.nsg13_lv_{device}"
    fields = " ".join(f"{instance}[{key}]" for key in [*PARAMETERS, "w", "l"])
    return f"""SG13CMOS5L {device} DC characterization
.lib cornerMOSlv.lib {CORNER}
.temp {TEMP_C}
.option reltol=1e-6 abstol={abstol}
VG {gate} 0
VD {drain} 0
VB {bulk} {body_v:g}
X{name} d g 0 b sg13_lv_{device} w={WIDTH_UM:g}u l={length_um:g}u ng=1 m=1 mm_ok=0
.control
set num_threads=1
save v(g) v(d) v(b) i(VD) {fields}
dc VG 0 {GATE_V[-1]:g} {GATE_V[1]:g} VD 0 {DRAIN_V[-1]:g} {DRAIN_V[1]:g}
set wr_singlescale
set numdgt=15
wrdata sweep.dat v(g) v(d) v(b) i(VD) {fields}
quit
.endc
.end
"""


def measure(device, length_um, body_v, log):
    with TemporaryDirectory() as path:
        folder = Path(path)
        (folder / "sweep.spice").write_text(make_deck(device, length_um, body_v))
        run = subprocess.run(["ngspice", "-b", "sweep.spice"], cwd=folder, text=True,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             env={**os.environ, "OMP_NUM_THREADS": "1"})
        print(f"{device}  L={length_um:g} um  body={body_v:g} V", run.stdout, file=log, flush=True)
        if run.returncode or "error" in run.stdout.lower() or "warning" in run.stdout.lower():
            raise RuntimeError(f"{device} L={length_um:g} um body={body_v:g} V\n{run.stdout}")
        data = np.loadtxt(folder / "sweep.dat")

    # VG changes fastest. Check the signed terminals before transposing the data.
    sign = 1 if device == "nmos" else -1
    expected = (DRAIN_V.size * GATE_V.size, 5 + len(PARAMETERS) + 2)
    if data.shape != expected or not np.isfinite(data).all():
        raise ValueError(f"Invalid {device} block at {length_um} um, {body_v} V: {data.shape}")
    grid = data.reshape(DRAIN_V.size, GATE_V.size, -1).transpose(2, 1, 0)
    if not (np.allclose(grid[1], sign * GATE_V[:, None], atol=1e-10, rtol=0)
            and np.allclose(grid[2], sign * DRAIN_V[None, :], atol=1e-10, rtol=0)
            and np.allclose(grid[3], -sign * body_v, atol=1e-10, rtol=0)
            and np.allclose(grid[-2], WIDTH_UM * 1e-6, atol=1e-15, rtol=0)
            and np.allclose(grid[-1], length_um * 1e-6, atol=1e-15, rtol=0)):
        raise ValueError("Unexpected terminal voltage or geometry")
    return {"drain_a": -sign * grid[4], **dict(zip(PARAMETERS.values(), grid[5:-2]))}


def add_metrics(table, sign):
    current = np.abs(table["drain_a"])
    gm = table["gm_s"]
    gds = table["gds_s"]
    table["id_a"] = current
    table["id_w_a_per_um"] = current / WIDTH_UM
    forward = (sign * table["drain_a"] > 0) & (DRAIN_V[None, None, :, None] > 0)
    table["gm_id_per_v"] = np.divide(gm, current, out=np.full_like(gm, np.nan), where=forward)
    table["gm_gds"] = np.divide(gm, gds, out=np.full_like(gm, np.nan), where=forward & (gds > 0))
    table["cgate_f"] = table["cgg_f"] + table["cgsol_f"] + table["cgdol_f"]
    table["headroom_v"] = DRAIN_V[None, None, :, None] - np.abs(table["vdss_v"])
    # Required span of external node potentials with reverse body bias.
    span_v = np.maximum(GATE_V[:, None, None], DRAIN_V[None, :, None]) + BODY_V[None, None, :]
    table["span_v"] = span_v
    table["in_1v2"] = span_v <= 1.2 + 1e-12
    table["in_1v5"] = span_v <= 1.5 + 1e-12


def run(output):
    start = monotonic()
    version = subprocess.check_output(["ngspice", "-v"], text=True)
    simulator = next(line.strip() for line in version.splitlines() if "ngspice-" in line)
    output.mkdir(parents=True, exist_ok=True)
    shape = (LENGTH_UM.size, GATE_V.size, DRAIN_V.size, BODY_V.size)
    with TemporaryDirectory(dir=output) as temp:
        stage = Path(temp)
        with (stage / "ngspice.log").open("w") as log:
            print(simulator, os.environ["PDK"], os.environ["PDK_REVISION"], file=log)
            for device, sign in (("nmos", 1), ("pmos", -1)):
                table = {key: np.empty(shape) for key in ["drain_a", *PARAMETERS.values()]}
                for i_length, length in enumerate(LENGTH_UM):
                    for i_body, body in enumerate(BODY_V):
                        values = measure(device, length, body, log)
                        for key, matrix in values.items():
                            table[key][i_length, :, :, i_body] = matrix
                    print(f"{device} L={length:g} um  {i_length + 1}/{len(LENGTH_UM)}", flush=True)
                add_metrics(table, sign)
                np.savez_compressed(
                    stage / f"{device}.npz", length_um=LENGTH_UM, vgs_v=GATE_V, vds_v=DRAIN_V,
                    vsb_v=BODY_V, width_um=WIDTH_UM, sign=sign, model=f"sg13_lv_{device}",
                    corner=CORNER, temp_c=TEMP_C, ng=1, m=1, simulator=simulator,
                    pdk=os.environ["PDK"], pdk_revision=os.environ["PDK_REVISION"], **table,
                )
                print(f"{device}: {np.prod(shape):,} points; {LENGTH_UM.size * table['in_1v2'].sum():,} at ≤1.2 V")
        for file in stage.iterdir():
            file.replace(output / file.name)
    print(f"Finished in {monotonic() - start:.1f} s")


if __name__ == "__main__":
    run(Path(sys.argv[1]))
