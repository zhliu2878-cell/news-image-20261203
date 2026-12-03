#!/usr/bin/env python3
"""Copy entry.png into the make.fun output directory.

Reads the PNG beside this file and writes it to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output). Warns on stderr if the
poster breaks any competition gate: over 1 MiB, or not 1024x1024.
Standard library only.
"""

import os
import shutil
import struct
import sys

MAX_BYTES = 1_048_576
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024


def png_size(path):
    """Return (width, height) read from the PNG IHDR chunk."""
    with open(path, "rb") as fh:
        header = fh.read(33)
    if len(header) < 33 or header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file: %s" % path)
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def check_gates(path, size, width, height):
    """Return a list of gate failures for the copied poster."""
    failures = []
    if size > MAX_BYTES:
        failures.append(
            "file size %d bytes exceeds the 1 MiB (%d bytes) limit"
            % (size, MAX_BYTES)
        )
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        failures.append(
            "dimensions %dx%d, but the gate requires %dx%d"
            % (width, height, EXPECTED_WIDTH, EXPECTED_HEIGHT)
        )
    return failures


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    if not os.path.isfile(source):
        print("ERROR: entry.png not found next to main.py", file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")

    shutil.copyfile(source, target)

    size = os.path.getsize(target)
    width, height = png_size(target)
    for failure in check_gates(target, size, width, height):
        print("WARNING: GATE FAIL — %s" % failure, file=sys.stderr)
    print("wrote %s (%d bytes, %dx%d)" % (target, size, width, height))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
