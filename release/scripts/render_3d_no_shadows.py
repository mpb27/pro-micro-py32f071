#!/usr/bin/env python3
"""Render ray-traced 3D PCB PNGs without floor/raytrace shadows.

KiCad's `--quality high` flag forces shadows on. This helper temporarily sets
`raytrace_shadows: false` (and `raytrace_backfloor: false`) in the user's
KiCad 3d_viewer.json, invokes `kicad-cli pcb render --quality user`, and
always restores the original config file afterwards.

Usage:
  python3 render_3d_no_shadows.py <top|bottom|isometric> <input.kicad_pcb> <output.png>
"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

# Locate the newest KiCad 3d_viewer.json (defaults to 10.0).
def find_3d_viewer_config() -> Path:
    base = Path.home() / ".config" / "kicad"
    candidates = sorted(base.glob("*/3d_viewer.json"), reverse=True)
    if not candidates:
        raise FileNotFoundError(f"No 3d_viewer.json found under {base}")
    return candidates[0]


# Per-view render arguments (transparent background, DNP parts rendered per user config).
VIEW_ARGS = {
    "top": [
        "--side", "top",
        "--zoom", "0.85",
        "--width", "1200",
        "--height", "1600",
    ],
    "bottom": [
        "--side", "bottom",
        "--zoom", "0.85",
        "--width", "1200",
        "--height", "1600",
    ],
    "isometric": [
        "--side", "top",
        "--perspective",
        "--rotate", "-45,0,35",
        "--zoom", "0.72",
        "--width", "1600",
        "--height", "1200",
    ],
}


def main() -> int:
    if len(sys.argv) != 4 or sys.argv[1] not in VIEW_ARGS:
        views = "|".join(VIEW_ARGS)
        print(f"Usage: {sys.argv[0]} <{views}> <input.kicad_pcb> <output.png>", file=sys.stderr)
        return 2

    view, pcb_path, out_path = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    out_path.parent.mkdir(parents=True, exist_ok=True)

    cfg = find_3d_viewer_config()
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        backup = Path(tmp.name)

    shutil.copy2(cfg, backup)
    try:
        text = cfg.read_text(encoding="utf-8")
        text = text.replace('"raytrace_shadows": true', '"raytrace_shadows": false')
        text = text.replace('"raytrace_backfloor": true', '"raytrace_backfloor": false')
        cfg.write_text(text, encoding="utf-8")

        cmd = [
            "kicad-cli", "pcb", "render",
            "--quality", "user",
            "--use-board-stackup-colors",
            "--background", "transparent",
            *VIEW_ARGS[view],
            "-o", str(out_path),
            str(pcb_path),
        ]
        subprocess.run(cmd, check=True)
    finally:
        # Always restore the user's original 3D viewer settings.
        shutil.copy2(backup, cfg)
        backup.unlink(missing_ok=True)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
