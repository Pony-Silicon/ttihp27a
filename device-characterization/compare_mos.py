"""Compare DC intrinsic gain and the short-circuit AC current gain crossing."""

import csv
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
from matplotlib.ticker import FixedLocator, StrMethodFormatter


HERE = Path(__file__).resolve().parent
LENGTHS_UM = (1, 2, 3, 4)
MARKERS = ("o", "s", "^", "D")
GATE_V = np.linspace(0, 1.2, 49)
DRAIN_V = 0.60
BLUE = "#1565c0"
ORANGE = "#c75105"
INK = "#282824"
GREY = "#5e625f"
CONDITIONS = (r"SG13CMOS5L   ·   TT   ·   27 °C   ·   $W$ = 5 µm   ·   "
              r"$|V_{DS}|$ = 0.60 V   ·   $V_{SB}$ = 0 V")


def run_ac(directory):
    result = subprocess.run(["ngspice", "-b", str(HERE / "ft.spice")], cwd=directory,
                            text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            env={**os.environ, "OMP_NUM_THREADS": "1"})
    (directory / "ac.log").write_text(result.stdout)
    issues = [line for line in result.stdout.splitlines()
              if "error" in line.lower() or "warning" in line.lower()]
    if result.returncode or issues:
        raise RuntimeError("\n".join(issues[:12]) or result.stdout[-2000:])
    bias = np.loadtxt(directory / "bias.dat")
    signals = np.loadtxt(directory / "h21.dat").reshape(len(bias), -1, 3)
    frequency = signals[0, :, 0]
    if not (np.isfinite(signals).all() and (np.diff(frequency) > 0).all()
            and (signals[:, :, 0] == frequency).all()):
        raise ValueError("Unexpected AC sweep data")
    return bias, frequency, signals[:, :, 1:]


def find_ft(frequency, gain_db):
    crossing = (gain_db[:, :-1] >= 0) & (gain_db[:, 1:] < 0)
    if not (crossing.sum(axis=1) == 1).all():
        raise ValueError("Expected one downward 0 dB crossing per AC sweep")
    row, lower = np.nonzero(crossing)
    before = gain_db[row, lower]
    after = gain_db[row, lower + 1]
    fraction = before / (before - after)
    return frequency[lower] * (frequency[lower + 1] / frequency[lower]) ** fraction


def compare_device(lut, bias, ft_hz, channel):
    lengths = np.repeat(LENGTHS_UM, len(GATE_V))
    gates = np.tile(GATE_V, len(LENGTHS_UM))
    sign = 1 if channel == 0 else -1
    if not (lut["pdk_revision"] == os.environ["PDK_REVISION"] and lut["pdk"] == os.environ["PDK"]
            and lut["width_um"] == 5 and lut["temp_c"] == 27 and lut["corner"] == "mos_tt"
            and lut["ng"] == lut["m"] == 1 and lut["sign"] == sign):
        raise ValueError("The saved table does not match ft.spice")
    i_length = np.array([list(lut["length_um"]).index(length) for length in LENGTHS_UM])
    i_drain = np.flatnonzero(np.isclose(lut["vds_v"], DRAIN_V)).item()
    i_body = np.flatnonzero(lut["vsb_v"] == 0).item()
    section = (i_length, slice(0, len(GATE_V)), i_drain, i_body)
    np.testing.assert_allclose(lut["vgs_v"][:len(GATE_V)], GATE_V, atol=1e-12, rtol=0)
    np.testing.assert_allclose(bias[:, 7 + channel] * 1e6, lengths, rtol=1e-9)
    np.testing.assert_allclose(bias[:, 1 + channel], sign * gates, atol=1e-12, rtol=0)
    np.testing.assert_allclose(bias[:, 3 + channel], sign * DRAIN_V, atol=1e-12, rtol=0)
    np.testing.assert_allclose(-sign * bias[:, 5 + channel], lut["drain_a"][section].ravel(),
                               atol=1e-16, rtol=1e-5)
    efficiency = lut["gm_id_per_v"][section]
    margin = lut["headroom_v"][section]
    gain = lut["gm_gds"][section]
    # Keep the higher-current branch if the curve turns back near cutoff.
    peak = np.nanargmax(efficiency, axis=1)[:, None]
    shown = ((np.arange(len(GATE_V)) >= peak) & (efficiency > 0) & (efficiency <= 25)
             & (margin >= 0) & np.isfinite(gain) & lut["in_1v2"][:len(GATE_V), i_drain, i_body])
    return dict(length_um=lengths, width_um=np.full(len(gates), 5), vgs_v=sign * gates,
                vds_v=bias[:, 3 + channel], vsb_v=np.zeros(len(gates)),
                gm_id_per_v=efficiency.ravel(), gm_gds=gain.ravel(), headroom_v=margin.ravel(),
                fug_hz=lut["fug_hz"][section].ravel(), ft_ac_hz=ft_hz, plotted=shown.ravel().astype(int))


def style_axis(axis):
    axis.spines[["top", "right"]].set_visible(False)
    axis.spines[["bottom", "left"]].set_color("#8f959b")
    axis.tick_params(labelsize=10, colors=INK, length=3, pad=5)
    axis.grid(color="#dce1e5", linestyle=(0, (3, 3)), linewidth=0.7)
    axis.set_axisbelow(True)


def draw_comparison(tables, path):
    figure = Figure(figsize=(13.5, 6.65), facecolor="white")
    figure.subplots_adjust(left=0.072, right=0.925, bottom=0.174, top=0.737, wspace=0.43)
    figure.text(0.035, 0.927, "Transistor speed and intrinsic gain", size=19, weight="bold", color=INK)
    figure.text(0.036, 0.864, CONDITIONS, size=11, color=GREY)
    handles = [Line2D([], [], color=INK, marker=marker, markersize=6, linestyle="none",
                      markerfacecolor="white", markeredgewidth=1.5, label=f"{length} µm")
               for marker, length in zip(MARKERS, LENGTHS_UM)]
    figure.legend(handles=handles, loc="upper right", ncol=4, frameon=False, handletextpad=0.1,
                  columnspacing=1.1, bbox_to_anchor=(0.974, 0.943), title="Channel length", fontsize=11)
    for axis, (device, data) in zip(figure.subplots(1, 2), tables.items()):
        style_axis(axis)
        other = axis.twinx()
        other.spines[["top", "bottom", "left"]].set_visible(False)
        other.spines["right"].set_color("#8f959b")
        axis.set_title(device.upper(), fontsize=14, fontweight="bold", loc="left", pad=12, color=INK)
        axis.set_xlim(0, 25)
        axis.set_xlabel(r"Transconductance efficiency   $g_m / |I_D|$  (V$^{-1}$)", fontsize=11, labelpad=7)
        axis.set_ylabel(r"$f_T$  (MHz)", color=ORANGE, fontsize=12, labelpad=8)
        other.set_ylabel(r"$g_m r_o$  (V/V)", color=BLUE, fontsize=12, labelpad=8)
        axis.set_yscale("log")
        if device == "nmos":
            ticks = [20, 50, 100, 200, 500, 1000, 2000, 5000]
        else:
            ticks = [4, 10, 20, 40, 100, 200, 400, 1000]
        axis.set_ylim(ticks[0], ticks[-1])
        axis.yaxis.set_major_locator(FixedLocator(ticks))
        axis.yaxis.set_minor_locator(FixedLocator([]))
        axis.yaxis.set_major_formatter(StrMethodFormatter("{x:g}"))
        other.set_ylim(0, 60 if device == "nmos" else 1000)
        axis.tick_params(axis="y", colors=ORANGE)
        other.tick_params(axis="y", labelsize=10, colors=BLUE, length=3, pad=5)
        for length, marker in zip(LENGTHS_UM, MARKERS):
            subset = (data["length_um"] == length) & (data["plotted"] == 1)
            x = data["gm_id_per_v"][subset]
            style = dict(marker=marker, ms=5, mfc="white", mew=1.25, lw=1.7)
            axis.plot(x, data["ft_ac_hz"][subset] / 1e6, color=ORANGE, markevery=[0, 5, 11, -1], **style)
            other.plot(x, data["gm_gds"][subset], color=BLUE, linestyle=(0, (4, 2)),
                       markevery=[2, 7, -1], **style)
    figure.text(0.038, 0.041, r"Solid   $f_T$ from AC current gain  (log scale)", color=ORANGE, size=10.5)
    figure.text(0.355, 0.041, r"Dashed   $g_m / g_{ds}$ from DC", color=BLUE, size=10.5)
    figure.text(0.963, 0.041, r"Shown for $|V_{DS}| \geq |V_{DSS}|$ on the sizing branch", ha="right",
                color=GREY, size=10)
    figure.savefig(path, dpi=160)


def draw_crossings(tables, frequency, gain_db, row, path):
    figure = Figure(figsize=(11.6, 5.7), facecolor="white")
    figure.subplots_adjust(left=0.093, right=0.697, bottom=0.17, top=0.75)
    figure.text(0.043, 0.91, "Where current gain reaches unity", size=18, weight="bold", color=INK)
    figure.text(0.044, 0.839, CONDITIONS + r"   ·   $L$ = 1 µm   ·   $|V_{GS}|$ = 0.60 V",
                size=11, color=GREY)
    axis = figure.subplots()
    style_axis(axis)
    axis.set_xscale("log")
    axis.set_xlim(0.01, 100)
    axis.set_ylim(-26, 52)
    axis.set_xticks([0.01, 0.1, 1, 10, 100], labels=["0.01", "0.1", "1", "10", "100"])
    axis.set_yticks([-20, -10, 0, 10, 20, 30, 40, 50])
    axis.set_xlabel("Frequency  (GHz)", labelpad=7, size=11)
    axis.set_ylabel(r"Current gain   $20\log_{10}|i_d/i_g|$  (dB)", labelpad=8, size=11)
    axis.axhline(0, color="#767a7d", lw=1.1)
    for channel, (device, data) in enumerate(tables.items()):
        color, line, marker = [(BLUE, "-", "o"), (ORANGE, "--", "s")][channel]
        ft = data["ft_ac_hz"][row] / 1e9
        fug = data["fug_hz"][row] / 1e9
        axis.plot(frequency / 1e9, gain_db[row, :, channel], line, color=color, lw=2)
        axis.vlines(ft, -26, 0, colors=color, lw=1.1, linestyles=":")
        axis.plot(ft, 0, marker, ms=8, color=color, mec="white", mew=1.2)
        axis.annotate(f"{ft:.3f} GHz", (ft, 0), xytext=((-10, -18) if channel else (10, 12)),
                      textcoords="offset points", ha="right" if channel else "left",
                      color=color, fontsize=10.5, weight="bold")
        y = 0.685 - channel * 0.302
        figure.text(0.741, y, device.upper(), color=color, size=12, weight="bold")
        figure.text(0.741, y - 0.082, f"{ft:.3f} GHz", color=INK, size=18, weight="bold")
        figure.text(0.741, y - 0.143, f"PSP estimate   {fug:.3f} GHz", color=GREY, size=10)
    figure.savefig(path, dpi=160)


def run(folder):
    tables = {}
    with TemporaryDirectory(dir=folder) as temp:
        stage = Path(temp)
        bias, frequency, gain_db = run_ac(stage)
        with (stage / "ft.csv").open("w", newline="") as stream:
            writer = csv.writer(stream)
            for channel, device in enumerate(("nmos", "pmos")):
                ft = find_ft(frequency, gain_db[:, :, channel])
                with np.load(folder / f"{device}.npz") as lut:
                    data = compare_device(lut, bias, ft, channel)
                tables[device] = data
                if channel == 0:
                    writer.writerow(["device", *data])
                writer.writerows((device, *row) for row in zip(*data.values()))
                print(f"{device}: {len(ft)} AC crossings, {sum(data['plotted'])} plotted")
        row = np.flatnonzero((tables["nmos"]["length_um"] == 1) & np.isclose(bias[:, 1], 0.6)).item()
        draw_comparison(tables, stage / "gain-speed.png")
        draw_crossings(tables, frequency, gain_db, row, stage / "current-gain.png")
        for name in ("ac.log", "gain-speed.png", "current-gain.png", "ft.csv"):
            (stage / name).replace(folder / name)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
