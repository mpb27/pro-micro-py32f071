#!/usr/bin/env python3
"""Compare two KiCad Gerber ZIP archives ignoring metadata and primitive order.

Checks:
  1. File list parity (files only in old or only in new).
  2. Byte-for-byte identity vs. metadata-only differences.
  3. Order-independent multiset comparison after stripping Gerber/drill
     metadata lines (%TO.N, %TO.P, CreationDate, G04 Created by, DRILL file).

Usage:
  python3 diff_gerbers.py <old.zip> <new.zip>

Exit status:
  0 if physical geometry/drills are identical across all files
  1 if any file is missing/added or has geometry/drill differences
"""

import sys
import zipfile
from collections import Counter
from pathlib import Path

# Non-geometric metadata prefixes emitted by KiCad Gerber / Excellon / gbrjob exports.
METADATA_PREFIXES = (
    "%TO.N,",               # Gerber net-name attribute
    "%TO.P,",               # Gerber pad pin-name attribute
    "%TF.CreationDate",     # Gerber X2 timestamp
    "G04 Created by",       # Gerber comment timestamp
    "; DRILL file",         # Excellon header timestamp
    "; #@! TF.CreationDate",  # Excellon X2 timestamp
    '    "CreationDate"',   # gbrjob JSON timestamp
)


def strip_metadata(raw: bytes) -> Counter[str]:
    lines = raw.decode("utf-8", errors="replace").splitlines()
    return Counter(line for line in lines if not line.startswith(METADATA_PREFIXES))


def main() -> int:
    if len(sys.argv) != 3:
        print(f"Usage: {sys.argv[0]} <old.zip> <new.zip>", file=sys.stderr)
        return 2

    old_path, new_path = Path(sys.argv[1]), Path(sys.argv[2])
    diffs = 0

    with zipfile.ZipFile(old_path) as zo, zipfile.ZipFile(new_path) as zn:
        old_names = set(zo.namelist())
        new_names = set(zn.namelist())

        only_old = sorted(old_names - new_names)
        only_new = sorted(new_names - old_names)
        if only_old:
            print(f"ONLY IN OLD: {only_old}")
            diffs += len(only_old)
        if only_new:
            print(f"ONLY IN NEW: {only_new}")
            diffs += len(only_new)

        for name in sorted(old_names & new_names):
            bo, bn = zo.read(name), zn.read(name)
            delta = len(bn) - len(bo)
            if bo == bn:
                print(f"  IDENTICAL      {name} ({len(bn)} B)")
                continue

            co, cn = strip_metadata(bo), strip_metadata(bn)
            if co == cn:
                print(f"  METADATA ONLY  {name} ({delta:+d} B)")
            else:
                removed = sum((co - cn).values())
                added = sum((cn - co).values())
                print(f"  GEOMETRY DIFF  {name} ({delta:+d} B; -{removed}/+{added} lines)")
                diffs += 1

    print()
    if diffs == 0:
        print("OK: All files match physically (only metadata/timestamps/order differ).")
        return 0

    print(f"DIFF: Found {diffs} file(s) with physical or membership differences.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
