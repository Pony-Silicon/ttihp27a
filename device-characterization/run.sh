#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/../environment/container.sh"

gui=ttihp27a-gui
container_project=/foss/designs/ttihp27a
work_dir="$container_project/device-characterization"
output="$project_dir/results/xschem"
mkdir -p "$output"

# Reuse the live desktop only when it belongs to this checkout.
mounted_project=$("$engine" inspect --format \
    '{{if .State.Running}}{{range .Mounts}}{{if eq .Destination "/foss/designs/ttihp27a"}}{{.Source}}{{end}}{{end}}{{end}}' \
    "$gui" 2>/dev/null || true)
if [[ "$mounted_project" == "$project_dir" ]]; then
    "$engine" exec --env PYTHONDONTWRITEBYTECODE=1 "$gui" \
        bash -lc 'cd "$1" && exec python3 view_sweep.py --run' run "$work_dir"
else
    "$engine" run "${container_options[@]}" \
        --env PYTHONDONTWRITEBYTECODE=1 \
        --mount "type=bind,source=$project_dir/device-characterization,target=$work_dir,readonly" \
        --mount "type=bind,source=$output,target=$container_project/results/xschem" \
        --workdir "$work_dir" "$IMAGE" -s python3 view_sweep.py --run
fi
printf 'Results: %s\n' "$output"
