#!/usr/bin/env python3
"""Shiba Barista Latte Art Sprint entry: "One Paw Tap From Perfect".

A focused Shiba barista — glasses pushed up, one bead of sweat,
bow tie straight — pours a rosetta while his grey cat customer
taps one impatient paw on the counter. The picture ships beside
this file as artwork.jpg; running the entry writes those bytes to
/output/entry.png, where the make.fun gate reads them. The gate
accepts a whole PNG or JPEG of at most 1 MiB and 1024x1024, so
before writing, the entry checks the JPEG header itself: magic
bytes, frame dimensions from the SOF segment, and total size.
Only a picture that passes all three is written out.
"""

import os
import struct
import sys

TITLE = "One Paw Tap From Perfect"
MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def artwork_path():
    """The artwork sits beside main.py, wherever the grader puts it."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "artwork.jpg")


def jpeg_dimensions(data):
    """Walk JPEG segments to the start-of-frame and read its size."""
    if len(data) < 4 or data[:2] != b"\xff\xd8":
        raise ValueError("artwork.jpg does not start with JPEG magic")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError(f"lost JPEG segment sync at byte {pos}")
        marker = data[pos + 1]
        if marker in (0xC0, 0xC1, 0xC2):  # SOF0/1/2 carry the frame size
            height, width = struct.unpack(">HH", data[pos + 5:pos + 9])
            return width, height
        if marker == 0xDA:  # start of scan: no frame header found
            break
        seg_len = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        pos += 2 + seg_len
    raise ValueError("no JPEG frame header found in artwork.jpg")


def check_gate(data):
    """Refuse to ship anything the make.fun gate would reject."""
    if len(data) > MAX_BYTES:
        raise ValueError(f"artwork is {len(data)} bytes, over the 1 MiB cap")
    width, height = jpeg_dimensions(data)
    if width > MAX_SIDE or height > MAX_SIDE:
        raise ValueError(f"artwork is {width}x{height}, over 1024x1024")
    return width, height


def main():
    with open(artwork_path(), "rb") as fh:
        data = fh.read()
    width, height = check_gate(data)
    os.makedirs("/output", exist_ok=True)
    dest = "/output/entry.png"
    with open(dest, "wb") as fh:
        fh.write(data)
    print(f"{TITLE}: {width}x{height}, {len(data)} bytes -> {dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
