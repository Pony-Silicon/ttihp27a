# MOS characterization

## Reproduce the results

1. Check the [host requirements](../environment/README.md), [tool versions](../environment/versions.env) and [sweep grid](README.md#dc-lookup-tables).
2. From the repository root, run `bash device-characterization/run.sh reproduce`. It sets up the models, checks the reference circuit and runs `lut`, `ac` and `view` in order.
3. Check both reference currents in `results/environment/example/ngspice.log`. Inspect the logs in `results/device-characterization/lut/` for warnings and compare the outputs with the values below.
4. Return the path to `index.html`, the PDK and ngspice versions, reference currents, point counts and example crossings.

| Output | Expected result |
| --- | --- |
| `ngspice.log` | 96 DC sweeps of 3,721 points each |
| `nmos.npz`, `pmos.npz` | 12 × 61 × 61 × 4 points per device |
| `ac.log` | 196 paired sweeps of 601 frequencies each |
| `ft.csv` | 196 NMOS and 196 PMOS rows |
| `index.html` | **Operating points**, **Length comparison** and **AC current gain** |

## Four-dimensional tables

[characterize.py](characterize.py) generates the DC netlists and saves one NPZ file per device. Load each file with `numpy.load`.

- `length_um`, `vgs_v`, `vds_v`, `vsb_v` are the four axes. Multiply each voltage magnitude by `sign` (+1 NMOS, −1 PMOS) for the signed terminal difference. With the source at *GND*, the bulk voltage is $-V_{SB}$.
- `drain_a` is the signed current entering the drain. `id_a` is its magnitude and `id_w_a_per_um` is the magnitude per unit width. `ids_a` is the raw PSP current.
- `gm_id_per_v` and `gm_gds` store transconductance efficiency and intrinsic gain. Both are NaN at zero drain bias or nonforward current. Intrinsic gain also requires positive `gds_s`.
- `in_1v2` and `in_1v5` mask the three voltage axes at every length. Check terminal limits for the chosen device. `headroom_v` is $\lvert V_{DS}\rvert-\lvert V_{DSS}\rvert$.
- `fug_hz` is the PSP estimate $g_m/(2\pi C_{gate})$. `cgate_f` sums `cgg_f`, `cgsol_f` and `cgdol_f`. `sid` and `sfl` are PSP operating-point fields.

The DC sweep uses `mm_ok = 0` and `reltol = 1e-6`. The absolute current tolerance is 10 fA for most devices and 100 fA for PMOS at $L = 5$ and 10 µm.

## AC comparison

[ft.spice](ft.spice) grounds source and bulk, applies a unit AC voltage to the gate and holds the drain at AC ground. At each length, it sweeps 49 gate bias magnitudes from 0 to 1.20 V. [compare_mos.py](compare_mos.py) matches each length, bias and signed DC drain current to its lookup table entry.

The sweep runs from 10 Hz to 100 GHz at 60 points per decade. The script interpolates the downward 0 dB crossing of $20\log_{10}\lvert i_d/i_g\rvert$ on a log frequency axis and stores the result in `ft_ac_hz`.

At $L = 1$ µm, $\lvert V_{GS}\rvert = \lvert V_{DS}\rvert = 0.60$ V and $V_{SB} = 0$, the simulation gives these reference values.

| Device | AC crossing (GHz) | PSP estimate (GHz) |
| --- | ---: | ---: |
| NMOS | 2.344 | 2.158 |
| PMOS | 0.382 | 0.356 |

## Xschem reference sweeps

Use the Xschem symbols from the [pinned PDK](../environment/versions.env). Open Xschem in `device-characterization/` to load `xschemrc`. Ctrl-click **Results** and choose **Run both**.

The [JKU NMOS](https://github.com/iic-jku/analog-circuit-design/blob/main/xschem/techsweep_sg13cmos5l_lv_nmos.sch) and [PMOS](https://github.com/iic-jku/analog-circuit-design/blob/main/xschem/techsweep_sg13cmos5l_lv_pmos.sch) benches illustrate independent bias sources. In the local schematics, the source is at *GND*, the PMOS gate and drain biases are negative, and `-i(VD)` gives the current magnitude for both devices.

To check the 0.60 V sweep, run `bash environment/run.sh device-characterization/gate-sweep.spice device-characterization/plot_sweep.py` from the root. Compare current, $g_m$ and $g_m/\lvert I_D\rvert$ at all 121 points in `results/device-characterization/gate-sweep/gate-sweep.csv` and `results/xschem/gate-sweep-600mv.csv`.

## Updating the workflow

When the model, sweep or scripts change, update the commands, README and agent instructions together. Run `reproduce` without `.local/`, compare the arrays and inspect both figures. Copy the updated `gain-speed.png` to `device-characterization/figures/` when the plot changes.
