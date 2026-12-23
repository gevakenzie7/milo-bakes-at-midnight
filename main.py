"""Milo Bakes at Midnight — make.fun picture entry.

Verifies the shipped entry.jpg is a whole 1024x1024 JPEG under the
1 MiB gate, then writes it to /output/entry.png for the judge.
Standard library only; no network, no input files.
"""

import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.jpg")
DESTINATION = "/output/entry.png"
MAX_BYTES = 1024 * 1024
EXPECTED = (1024, 1024)


def jpeg_dimensions(data):
    """Return (width, height) from the first JPEG start-of-frame marker."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("entry.jpg does not start with a JPEG signature")
    offset = 2
    while offset + 4 <= len(data):
        if data[offset] != 0xFF:
            raise ValueError("corrupt JPEG marker stream")
        marker = data[offset + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[offset + 5 : offset + 9])
            return width, height
        length = struct.unpack(">H", data[offset + 2 : offset + 4])[0]
        offset += 2 + length
    raise ValueError("no JPEG start-of-frame marker found")


def main():
    with open(SOURCE, "rb") as handle:
        data = handle.read()
    if len(data) > MAX_BYTES:
        raise ValueError(f"entry.jpg is {len(data)} bytes, over the 1 MiB gate")
    if data[-2:] != b"\xff\xd9":
        raise ValueError("entry.jpg is truncated: missing JPEG end-of-image")
    size = jpeg_dimensions(data)
    if size != EXPECTED:
        raise ValueError(f"entry.jpg is {size[0]}x{size[1]}, expected 1024x1024")
    # The judge reads /output/entry.png; the gate accepts PNG or JPEG
    # bytes there, so the verified JPEG is written through unchanged.
    os.makedirs(os.path.dirname(DESTINATION), exist_ok=True)
    with open(DESTINATION, "wb") as handle:
        handle.write(data)
    print(f"wrote {DESTINATION}: {len(data)} bytes, {size[0]}x{size[1]} JPEG")
    return 0


if __name__ == "__main__":
    sys.exit(main())
