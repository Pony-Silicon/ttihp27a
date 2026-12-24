# TTIHP27a simulation

Run commands from the repository root. Check the [host requirements](environment/README.md) and [tool versions](environment/versions.env). The scripts use Bash, Git, `realpath` and a running Docker or Podman engine. On Windows, use a WSL2 Linux checkout with symlink support.

## MOS characterization

Follow [device-characterization/AGENTS.md](device-characterization/AGENTS.md). The `reproduce` command includes environment setup, DC and AC sweeps, and the offline viewer.

## Environment and standalone netlists

1. Run `bash environment/setup.sh`. To select an engine, set `CONTAINER_ENGINE` to `docker` or `podman` for setup and simulation.
2. Read `results/environment/example/ngspice.log`. Check for `MOS reference currents OK` and report both currents, the engine, image, PDK revision and ngspice version.
3. Run `bash environment/run.sh <netlist> [postprocess.py]` for a standalone simulation. Report the requested measurements and output paths.

If a command fails, report the command and its first diagnostic. Keep the original test conditions when reproducing results. Store models in `pdk/` and generated files in `results/` locally.
