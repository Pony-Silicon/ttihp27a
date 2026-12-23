#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/container.sh"

printf 'Engine: %s\nImage: %s\nPDK: %s @ %s\n' "$engine" "$IMAGE" "$PDK" "$PDK_REVISION"
if ! "$engine" image inspect "$IMAGE" >/dev/null 2>&1; then
    "$engine" pull "$IMAGE"
fi

# Fetch the four source directories together to preserve shared model symlinks.
if [[ ! -d "$pdk_dir" ]]; then
    mkdir -p "$project_dir/pdk"
    staging=$(mktemp -d "$project_dir/pdk/.download.XXXXXXXX")
    trap 'rm -rf -- "$staging"' EXIT
    git init -q "$staging"
    git -C "$staging" remote add origin "$PDK_REPOSITORY"
    git -C "$staging" fetch --quiet --depth=1 --no-tags --filter=blob:none origin "$PDK_REVISION"
    git -C "$staging" sparse-checkout set --no-cone /LICENSE \
        "/$PDK"/libs.tech/{ngspice,verilog-a}/ /ihp-sg13g2/libs.tech/{ngspice,verilog-a}/
    git -C "$staging" -c core.symlinks=true checkout --quiet --detach "$PDK_REVISION"
    mkdir "$staging/models"
    mv "$staging/LICENSE" "$staging/$PDK" "$staging/ihp-sg13g2" "$staging/models/"
    mv "$staging/models" "$pdk_dir"
fi

if [[ ! -f "$tech_dir/ngspice/.spiceinit" || ! -f "$tech_dir/ngspice/models/cornerMOSlv.lib" ]]; then
    echo "Incomplete model directory: $pdk_dir. Check the checkout and symbolic links." >&2
    exit 1
fi
osdi_dir="$tech_dir/ngspice/osdi"
models=(psp103 psp103_nqs mosvar r3_cmc cap_cmomi cap_cmomf)
mkdir -p "$osdi_dir"
for model in "${models[@]}"; do
    if [[ ! -s "$osdi_dir/$model.osdi" ]]; then
        "$engine" run "${container_options[@]}" \
            --mount "type=bind,source=$osdi_dir,target=$model_dir/osdi" \
            --workdir "$pdk_root/$PDK/libs.tech/verilog-a" \
            "$IMAGE" -s /bin/bash -e openvaf-compile-va.sh --compile-model-generic
        break
    fi
done

bash "$environment_dir/run.sh"
log="$project_dir/results/environment/example/ngspice.log"
if ! grep -Fqx 'MOS reference currents OK' "$log"; then
    echo "The reference simulation did not pass. Inspect $log." >&2
    exit 1
fi
echo "Setup complete."
