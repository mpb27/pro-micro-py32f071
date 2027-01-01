#!/usr/bin/env python3
"""Convert a raw KiCad CSV position export into a JLCPCB CPL CSV.

Applies:
  - Header rename: Designator,Mid X,Mid Y,Layer,Rotation
  - Unit formatting: appends "mm" with 4 decimal places
  - Layer capitalization: "Top" / "Bottom"
  - DNP exclusion: skips refs listed in DNP_REFS
  - Verified KiCad PCB -> JLCPCB CPL rotation offsets

Usage:
  python3 make_cpl_jlcpcb.py <raw_pos.csv> <output_cpl.csv>
"""

import csv
import sys
from pathlib import Path

# Do-not-populate components excluded from SMT pick-and-place
DNP_REFS = {"J1", "J2", "J3", "J5"}

# Verified KiCad PCB -> JLCPCB CPL rotation offsets in degrees:
#   cpl_rot = (kicad_rot + offset) % 360
# LED_0603_1608Metric and GT-USB-7010ASV were corrected from +180 -> 0 after
# checking the live JLCPCB placement viewer.
ROTATION_OFFSETS = {
    "C_0402_1005Metric": 0.0,
    "C_0805_2012Metric": 0.0,
    "R_0402_1005Metric": 0.0,
    "Fuse_0603_1608Metric": 0.0,
    "Crystal_SMD_3225-4Pin_3.2x2.5mm": 0.0,
    "SW_SPST_TS-1088-xR020": 0.0,
    "D_SOD-882": 0.0,
    "D_SOD-323": 180.0,
    "SOT-23": 180.0,
    "SOT-323_SC-70": 180.0,
    "LED_0603_1608Metric": 0.0,
    "LQFP-48_7x7mm_P0.5mm": 270.0,
    "USB_C_Receptacle_G-Switch_GT-USB-7010ASV": 0.0,
}


def main() -> int:
    if len(sys.argv) != 3:
        print(f"Usage: {sys.argv[0]} <raw_pos.csv> <output_cpl.csv>", file=sys.stderr)
        return 2

    raw_path = Path(sys.argv[1])
    out_path = Path(sys.argv[2])
    out_path.parent.mkdir(parents=True, exist_ok=True)

    count = 0
    with raw_path.open(newline="", encoding="utf-8") as fin, out_path.open(
        "w", newline="", encoding="utf-8"
    ) as fout:
        reader = csv.DictReader(fin)
        writer = csv.writer(fout)
        writer.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])

        for row in reader:
            ref = row["Ref"].strip()
            if ref in DNP_REFS:
                continue

            pkg = row["Package"].strip()
            x = f"{float(row['PosX']):.4f}mm"
            y = f"{float(row['PosY']):.4f}mm"
            layer = "Top" if row["Side"].strip().lower() == "top" else "Bottom"

            raw_rot = float(row["Rot"])
            offset = ROTATION_OFFSETS.get(pkg, 0.0)
            rot = (raw_rot + offset) % 360.0

            writer.writerow([ref, x, y, layer, f"{rot:g}"])
            count += 1

    print(f"Wrote {count} CPL entries to {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
