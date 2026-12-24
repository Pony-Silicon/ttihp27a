"""Build a standalone browser view from the measured samples. No simulator is launched."""

import base64
import json
import sys
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
COLUMNS = ("drain_a", "gm_s", "gds_s", "gmb_s", "fug_hz", "cgate_f", "vdss_v", "vth_v")


def export_view(folder):
    parts = []
    for device in ("nmos", "pmos"):
        with np.load(folder / f"{device}.npz") as lut:
            meta = {key: lut[key].tolist() for key in (
                "length_um", "vgs_v", "vds_v", "vsb_v", "width_um", "temp_c", "corner", "pdk_revision", "simulator"
            )}
            if parts and meta != grid:
                raise ValueError("The two tables use different grids or process settings.")
            grid = meta
            values = np.stack([lut[key] for key in COLUMNS], axis=-1)
            parts.append(base64.b64encode(values.astype("<f8", copy=False).tobytes()).decode("ascii"))
    ac = None
    curves = [folder / name for name in ("gain-speed.png", "current-gain.png", "ft.csv")]
    last_dc = max((folder / f"{device}.npz").stat().st_mtime_ns for device in ("nmos", "pmos"))
    if all(path.is_file() and path.stat().st_mtime_ns >= last_dc for path in curves):
        ac = {path.stem: base64.b64encode(path.read_bytes()).decode("ascii") for path in curves}
    theme = HERE / ".local" / "lut.css"
    html = (HERE / "lut.html").read_text()
    html = html.replace("/* LOCAL_THEME */", theme.read_text() if theme.exists() else "")
    html = html.replace("/* AC */", json.dumps(ac))
    html = html.replace("/* AXES */", json.dumps(grid)).replace("/* SAMPLES */", json.dumps(parts))
    (folder / "index.html").write_text(html, encoding="utf-8")


if __name__ == "__main__":
    export_view(Path(sys.argv[1]))
