#!/usr/bin/env python3
"""Write the corgi astronaut ramen entry image to the output folder.

The artwork ships beside this file as corgi-astronaut.png. Before
copying it out, the program checks the PNG signature, the IHDR
dimensions and the file size so a broken bundle fails loudly
instead of submitting a bad picture.
"""

import os
import struct
import sys

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1024 * 1024  # 1 MiB


def load_artwork(path):
    """Read the bundled PNG and return its bytes after validation."""
    with open(path, "rb") as handle:
        data = handle.read()

    if len(data) > MAX_BYTES:
        raise ValueError(
            "artwork is %d bytes, over the 1 MiB limit" % len(data)
        )
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError("artwork does not start with a PNG signature")

    # The first chunk after the signature must be IHDR; its payload
    # begins with width and height as big-endian 32-bit integers.
    if len(data) < 33 or data[12:16] != b"IHDR":
        raise ValueError("artwork is missing its IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise ValueError(
            "artwork is %dx%d, expected %dx%d"
            % (width, height, EXPECTED_WIDTH, EXPECTED_HEIGHT)
        )
    # A complete PNG ends with the IEND chunk; a truncated copy
    # would otherwise pass the header checks above.
    if not data.rstrip().endswith(b"IEND\xaeB`\x82"):
        raise ValueError("artwork is truncated: no closing IEND chunk")
    return data


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    artwork = os.path.join(here, "corgi-astronaut.png")
    data = load_artwork(artwork)

    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(output_dir, exist_ok=True)
    destination = os.path.join(output_dir, "entry.png")

    # Write only entry.png by name; anything else already in the
    # output folder is left exactly as it was found.
    with open(destination, "wb") as handle:
        handle.write(data)

    print("wrote %s (%d bytes, 1024x1024)" % (destination, len(data)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
