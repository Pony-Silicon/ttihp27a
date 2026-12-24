#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/../environment/container.sh"

gui=ttihp27a-gui
container_project=/foss/designs/ttihp27a
work_dir="$container_project/device-characterization"
case "${1:-reference}" in
    reproduce)
        bash "$project_dir/environment/setup.sh"
        for step in lut ac view; do
            bash "$0" "$step"
        done
        exit 0
        ;;
    reference)
        subdir=xschem
        command_args=(python3 view_sweep.py --run)
        ;;
    lut)
        subdir=device-characterization/lut
        command_args=(python3 -u characterize.py "$container_project/results/$subdir")
        ;;
    ac)
        subdir=device-characterization/lut
        command_args=(python3 -u compare_mos.py "$container_project/results/$subdir")
        ;;
    view)
        subdir=device-characterization/lut
        command_args=(python3 view_lut.py "$container_project/results/$subdir")
        ;;
    *)
        echo "Usage: bash device-characterization/run.sh [reference|lut|ac|view|reproduce]" >&2
        exit 2
        ;;
esac
output="$project_dir/results/$subdir"
mkdir -p "$output"

# Only reuse a desktop running this checkout, model directory and tool image.
mounted=$("$engine" inspect --format \
    '{{if .State.Running}}{{.Config.Image}}{{range .Mounts}}{{if or (eq .Destination "/foss/designs/ttihp27a") (eq .Destination "/foss/designs/pdk")}}{{println}}{{.Destination}}={{.Source}}{{end}}{{end}}{{end}}' \
    "$gui" 2>/dev/null || true)
env_args=(--env PYTHONDONTWRITEBYTECODE=1 --env PDK_REVISION="$PDK_REVISION")
if grep -Fqx "$container_project=$project_dir" <<< "$mounted" &&
   grep -Fqx "$pdk_root=$pdk_dir" <<< "$mounted" &&
   grep -Fqx "$IMAGE" <<< "$mounted"; then
    echo "Using $gui"
    "$engine" exec "${env_args[@]}" --env PDK="$PDK" --env PDK_ROOT="$pdk_root" \
        --env SPICE_USERINIT_DIR="$model_dir" "$gui" \
        bash -lc 'cd "$1" && shift && exec "$@"' run "$work_dir" "${command_args[@]}"
else
    "$engine" run "${container_options[@]}" "${env_args[@]}" \
        --mount "type=bind,source=$project_dir/device-characterization,target=$work_dir,readonly" \
        --mount "type=bind,source=$output,target=$container_project/results/$subdir" \
        --workdir "$work_dir" "$IMAGE" -s "${command_args[@]}"
fi
printf 'Results: %s\n' "$output"
