#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/container.sh"

if [[ $# -gt 2 ]]; then
    echo "Usage: bash environment/run.sh [testbench.spice [postprocess.py]]" >&2
    exit 2
fi
netlist=$(realpath "${1:-$environment_dir/example.spice}")
if [[ ! -f "$netlist" || "$netlist" != "$project_dir/"* ]]; then
    echo "Choose a netlist inside this project." >&2
    exit 2
fi
input_dir=$(dirname "$netlist")
postprocess=
if [[ $# -eq 2 ]]; then
    script=$(realpath "$2")
    if [[ ! -f "$script" || $(dirname "$script") != "$input_dir" ]]; then
        echo "Keep the Python script next to the netlist." >&2
        exit 2
    fi
    postprocess="/foss/designs/input/$(basename "$script")"
fi

relative_path=${netlist#"$project_dir/"}
filename=$(basename "$netlist")
output_dir="$project_dir/results/$(dirname "$relative_path")/${filename%.*}"
mkdir -p "$output_dir"
"$engine" run "${container_options[@]}" \
    --mount "type=bind,source=$input_dir,target=/foss/designs/input,readonly" \
    --mount "type=bind,source=$output_dir,target=/foss/designs/output" \
    --workdir /foss/designs/output \
    "$IMAGE" -s /bin/bash -ec '
        ngspice -v | grep -F "ngspice-$1 "
        ngspice -b "$2"
        if [[ -n "$3" ]]; then
            python3 "$3"
        fi
    ' run "$NGSPICE_MAJOR" "/foss/designs/input/$filename" "$postprocess" \
    2>&1 | tee "$output_dir/ngspice.log"
printf 'Results: %s\n' "$output_dir"
