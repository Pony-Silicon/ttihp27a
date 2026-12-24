# Device characterization

Read [README.md](README.md) for the current sweep. Keep the reference sweeps separate from future lookup table generation.

- Open Xschem from this directory to load the local `xschemrc`. The base setup installs the simulation models. The schematics also need the Xschem library from the same [PDK revision](../environment/versions.env).
- The [JKU NMOS](https://github.com/iic-jku/analog-circuit-design/blob/main/xschem/techsweep_sg13cmos5l_lv_nmos.sch) and [PMOS](https://github.com/iic-jku/analog-circuit-design/blob/main/xschem/techsweep_sg13cmos5l_lv_pmos.sch) benches illustrate independent bias sources. Here the PMOS gate and drain voltages are negative with respect to the grounded source. At 0.60 V gate bias and 0.75 V drain bias the signed values are −0.60 V and −0.75 V. For these connections `-i(VD)` gives the current magnitude for both polarities.
- To reproduce the paired sweep, use the saved schematics and the command in the README. In the GUI, Ctrl-click **Results** and select **Run both**. Inspect the signed voltages, expressions, netlists and both logs. Changing **Drain bias** should retain the gate point.
- The 0.60 V sweep matches the [standalone reference](gate-sweep.spice). The 0.75 V sweep provides a comparison with a JKU example. Neither bias guarantees saturation. Check the operating point used for sizing.
- For an electrical comparison, run `bash environment/run.sh device-characterization/gate-sweep.spice device-characterization/plot_sweep.py` from the root. Compare all 121 reference points in `results/device-characterization/gate-sweep/gate-sweep.csv` with `results/xschem/gate-sweep-600mv.csv` for current, device $g_m$ and transconductance efficiency.
