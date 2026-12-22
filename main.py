#!/usr/bin/env python3
"""Write the night-shift cat picture to /output/entry.png.

The picture is a single square illustration shipped in this repository as
picture.png (1024x1024, palette-quantized PNG under the 1 MiB gate). This
program validates it and copies it to the output path the grader reads.
Standard library only; no network, no environment secrets.
"""

import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "picture.png")
OUTPUT_DIR = "/output"
OUTPUT = os.path.join(OUTPUT_DIR, "entry.png")
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1024 * 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def read_png_size(path):
    """Return (width, height) from the PNG IHDR chunk."""
    with open(path, "rb") as handle:
        header = handle.read(33)
    if len(header) < 33 or not header.startswith(PNG_SIGNATURE):
        raise ValueError("picture.png is not a PNG file")
    if header[12:16] != b"IHDR":
        raise ValueError("picture.png has no IHDR chunk first")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def validate(path):
    """Check the shipped picture against the competition gate."""
    size = os.path.getsize(path)
    if size == 0:
        raise ValueError("picture.png is empty")
    if size > MAX_BYTES:
        raise ValueError("picture.png is %d bytes, over the 1 MiB gate" % size)
    width, height = read_png_size(path)
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise ValueError(
            "picture.png is %dx%d, expected %dx%d"
            % (width, height, EXPECTED_WIDTH, EXPECTED_HEIGHT)
        )
    return size, width, height


def main():
    os.umask(0o022)
    size, width, height = validate(SOURCE)
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    # Copy through a plain file write so the output is a fresh, readable file.
    with open(SOURCE, "rb") as src, open(OUTPUT, "wb") as dst:
        shutil.copyfileobj(src, dst, length=64 * 1024)
    os.chmod(OUTPUT, 0o644)
    written = os.path.getsize(OUTPUT)
    if written != size:
        raise ValueError("wrote %d bytes, source is %d" % (written, size))
    # Re-read the output header so a truncated copy can never pass silently.
    out_width, out_height = read_png_size(OUTPUT)
    if (out_width, out_height) != (width, height):
        raise ValueError("output is %dx%d, source is %dx%d"
                         % (out_width, out_height, width, height))
    print("wrote %s (%dx%d, %d bytes)" % (OUTPUT, width, height, written))
    return 0


if __name__ == "__main__":
    sys.exit(main())
