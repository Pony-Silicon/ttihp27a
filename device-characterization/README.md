# SG13CMOS5L MOS characterization

The goal is a four-dimensional lookup table for sizing low-voltage NMOS and PMOS devices across channel length, gate bias, drain bias and reverse body bias. The current [NMOS](gate-nmos.sch) and [PMOS](gate-pmos.sch) testbenches provide reference sweeps. The full table is pending.

| Quantity | Reference settings at TT and 27 °C |
| --- | --- |
| Width and length | 2 µm and 1 µm |
| Gate bias magnitude | 0 to 1.20 V in 10 mV steps |
| Drain bias magnitude | 0.60 V and 0.75 V |
| Source and bulk | Both at 0 V |

Each device has 121 points per drain bias. The outputs are drain current magnitude, device $g_m$ and $g_m/\lvert I_D\rvert$. The four axes follow the [JKU characterization method](https://iic-jku.github.io/analog-circuit-design/aicd.html#sec-techsweep-testbench).

With the [simulation environment](../environment/README.md) and matching Xschem symbols installed, run `bash device-characterization/run.sh` from the repository root. Results go to `results/xschem/`.
