# SG13CMOS5L MOS characterization

Use the NMOS and PMOS lookup tables to choose a bias point and compare intrinsic gain and transition frequency across channel lengths.

## Run the sweeps

Check the [host requirements](../environment/README.md), start Docker or Podman and run this command from the repository root.

```bash
bash device-characterization/run.sh reproduce
```

Open `results/device-characterization/lut/index.html` in a browser. This standalone file includes the operating points, both comparison plots and CSV export.

Load `nmos.npz` and `pmos.npz` from the same directory to [use the full tables in Python](AGENTS.md#four-dimensional-tables). To run individual steps, replace `reproduce` with `lut` for DC, `ac` for the AC comparison or `view` for the HTML viewer. Run them in that order after changing the sweep.

## DC lookup tables

Each table contains 178,608 operating points at $W = 5$ µm, `ng = m = 1`, `mos_tt` and 27 °C. The sweep follows the [JKU characterization method](https://iic-jku.github.io/analog-circuit-design/aicd.html#sec-techsweep-testbench) using [ngspice 47 and IHP PDK revision `04d45a1`](../environment/versions.env).

| Axis in array order | Values |
| --- | --- |
| Channel length (µm) | 0.13, 0.20, 0.30, 0.40, 0.50, 1, 1.5, 2, 3, 4, 5, 10 |
| Gate bias $\lvert V_{GS}\rvert$ | 0 to 1.50 V in 25 mV steps |
| Drain bias $\lvert V_{DS}\rvert$ | 0 to 1.50 V in 25 mV steps |
| Reverse body bias $\lvert V_{SB}\rvert$ | 0, 0.40, 0.80, 1.20 V |

For a 1.2 V supply, `in_1v2` selects the 45,360 points per device where $\max(\lvert V_{GS}\rvert,\lvert V_{DS}\rvert)+\lvert V_{SB}\rvert \leq 1.2\,\mathrm{V}$. Use `headroom_v` to check saturation at the selected bias.

## Gain and speed

![Transition frequency and intrinsic gain versus transconductance efficiency for four channel lengths](figures/gain-speed.png)

The dashed curves show $g_m r_o = g_m/g_{ds}$ from the DC tables. The solid curves show $f_T$, the frequency at which $\lvert i_d/i_g\rvert$ falls to one in the [short-circuit AC sweep](ft.spice). In `ft.csv`, `ft_ac_hz` gives this crossing and `fug_hz` gives the PSP model estimate at the same bias.

The sweep covers 392 points across both polarities at $L = 1, 2, 3, 4$ µm, $\lvert V_{DS}\rvert = 0.60$ V and $V_{SB} = 0$. Rows with `plotted = 1` lie on the higher-current side of the efficiency peak, with nonnegative saturation margin and $g_m/\lvert I_D\rvert \leq 25$ V⁻¹.

## Xschem reference sweeps

The [NMOS](gate-nmos.sch) and [PMOS](gate-pmos.sch) benches use $W = 2$ µm and $L = 1$ µm at TT and 27 °C. Each sweeps gate bias magnitude from 0 to 1.20 V in 10 mV steps at drain bias magnitudes of 0.60 and 0.75 V.

With the matching Xschem symbols installed, run `bash device-characterization/run.sh reference`. Each curve has 121 points in `results/xschem/`.
