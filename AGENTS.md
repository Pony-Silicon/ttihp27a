# TTIHP27a simulation environment

For local setup or simulation, read `environment/README.md` and `environment/versions.env`. Use the checkout that contains these files. Preserve the user's working files and run the commands from the repository root.

1. Check Bash, Git, realpath, and a running Docker or Podman engine. On Windows use a WSL2 Linux checkout with symlink support. Explain any missing host prerequisites before changing the host.
2. Run `bash environment/setup.sh` for initial setup. It fetches missing dependencies and runs the reference circuit. If a specific container engine is requested, set `CONTAINER_ENGINE` for both setup and simulation.
3. Confirm the command succeeded and read `results/environment/example/ngspice.log`. Report the engine, image, PDK revision, ngspice version, both reference currents, and the result path. If setup fails, report the first failing step and the diagnostic.
4. For a requested simulation, run `bash environment/run.sh <netlist>` with an optional companion Python script as the second argument. Read the log and requested measurements before reporting the outcome.

Keep circuit dimensions, netlists, test conditions and acceptance limits unchanged when reproducing results. The reference circuit checks setup only. Keep downloaded models, compiled objects and simulation outputs local.
