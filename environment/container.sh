#!/usr/bin/env bash
# Shared settings for setup.sh and run.sh.
environment_dir=$(dirname "$(realpath "${BASH_SOURCE[0]}")")
project_dir=$(dirname "$environment_dir")
source "$environment_dir/versions.env"

pdk_dir="$project_dir/pdk/${PDK_REVISION:0:7}"
tech_dir="$pdk_dir/$PDK/libs.tech"
pdk_root=/foss/designs/pdk
model_dir="$pdk_root/$PDK/libs.tech/ngspice"

# Docker Desktop can install the CLI in the user's home directory on macOS.
PATH="$PATH:$HOME/.docker/bin"
engine=${CONTAINER_ENGINE:-}
if [[ -z "$engine" ]]; then
    for candidate in docker podman; do
        if command -v "$candidate" >/dev/null && "$candidate" info >/dev/null 2>&1; then
            engine=$candidate
            break
        fi
    done
fi
case "$engine" in
    docker|podman) ;;
    *) echo "Start Docker or Podman, then retry. See environment/README.md." >&2; exit 1 ;;
esac

container_options=(
    --rm --network=none --pull=never
    --user "$(id -u):$(id -g)"
    --env IIC_OSIC_TOOLS_QUIET=1 --env MPLBACKEND=Agg
    --env PDK="$PDK" --env PDK_ROOT="$pdk_root"
    --env SPICE_USERINIT_DIR="$model_dir"
    --mount "type=bind,source=$pdk_dir,target=$pdk_root,readonly"
)
if [[ "$engine" == podman ]]; then
    container_options+=(--userns=keep-id)
fi
if [[ $(uname -m) == arm64 || $(uname -m) == aarch64 ]]; then
    container_options+=(--env OPENSSL_armcap=0)
fi
