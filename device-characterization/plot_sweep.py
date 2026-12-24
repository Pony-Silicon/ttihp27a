from pathlib import Path

import matplotlib as mpl
import numpy as np
from matplotlib.figure import Figure
from matplotlib.ticker import AutoMinorLocator, MaxNLocator

STYLE_DIR = Path(__file__).resolve().parent / ".local"
style_file = STYLE_DIR / "plot.mplstyle"
PLOT_STYLE = mpl.rc_params_from_file(style_file, use_default_template=False) if style_file.is_file() else {}
SERIES = (("NMOS", "C0", "-", "o"), ("PMOS", "C1", "--", "s"))


def draw_sweep(figure, values, widths_um):
    current, efficiency = figure.subplots(1, 2)
    gate_v = values[:, 0]
    for index, (device, color, style, _) in enumerate(SERIES):
        offset = 1 + 3 * index
        current_ua = values[:, offset] * 1e6
        ratio_per_v = values[:, offset + 2]
        current.semilogy(gate_v, current_ua, style, color=color, label=device)
        efficiency.semilogx(current_ua / widths_um[index], ratio_per_v, style, color=color)
    current.set(xlabel=r"$|V_{GS}|$ (V)", ylabel=r"$|I_D|$ (µA)", xlim=(gate_v[0], gate_v[-1]))
    current.xaxis.set_major_locator(MaxNLocator(nbins=7, steps=[1, 2, 2.5, 5, 10]))
    current.legend(loc="lower right", handlelength=2.6)
    efficiency.set(xlabel=r"$|I_D|/W$ (µA/µm)", ylabel=r"$g_m/|I_D|$ (V$^{-1}$)", ylim=(0, None))
    current.set_title("Drain current")
    efficiency.set_title("Transconductance efficiency")
    current.xaxis.set_minor_locator(AutoMinorLocator(2))
    efficiency.yaxis.set_minor_locator(AutoMinorLocator(2))
    return current, efficiency


def export_sweep(path, values, widths_um, conditions):
    np.savetxt(
        path.with_suffix(".csv"), values, delimiter=",", fmt="%.13g", comments="",
        header="vgs_mag_v,id_n_a,gm_n_s,gm_id_n_per_v,id_p_a,gm_p_s,gm_id_p_per_v",
    )
    with mpl.rc_context(PLOT_STYLE):
        figure = Figure(figsize=(11.4, 5.2))
        figure.subplots_adjust(left=0.085, right=0.976, top=0.745, bottom=0.155, wspace=0.27)
        figure.text(0.043, 0.91, "IHP SG13CMOS5L   /   DC gate sweep", fontsize=18, weight="bold")
        figure.text(0.044, 0.845, conditions, fontsize=11)
        draw_sweep(figure, values, widths_um)
        figure.savefig(path.with_suffix(".png"), dpi=170)


if __name__ == "__main__":
    gate_v, id_n_a, gm_n_s, id_p_a, gm_p_s = np.loadtxt("/tmp/gate-sweep.dat", unpack=True)
    reference = np.column_stack((
        gate_v, id_n_a, gm_n_s, gm_n_s / id_n_a, id_p_a, gm_p_s, gm_p_s / id_p_a,
    ))
    export_sweep(Path("gate-sweep"), reference, [2, 2],
                 "TTIHP27a    ·    Reference    ·    W/L = 2 µm / 1 µm    ·    "
                 "|VDS| = 0.60 V    ·    VSB = 0 V    ·    TT    ·    27 °C")
