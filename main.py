#!/usr/bin/env python3
"""Grade-time entry point for The World in One Picture - 3 Dec 2026.

The image itself is drawn at build time by compose.py and shipped in
this repository as entry.png. This program only carries that file to
the directory the grader names in MAKEFUN_OUTPUT_DIR (or /output by
default), after checking it is a whole 1024x1024 PNG under 1 MiB.

It uses the standard library only. Pillow is used for one extra load
check when it happens to be installed, but the program works fully
without it: the fallback check reads the PNG signature, the IHDR
dimensions, and walks every chunk verifying lengths and CRCs, so a
truncated or damaged file is refused instead of copied. That matters
because the grader's pinned Python image ships no Pillow - the
previous version of this file imported PIL at the top and exited 1
there. No network, no clock, no randomness: run it twice and the
bytes in /output are identical.
"""

import hashlib
import os
import shutil
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")
EXPECTED_W, EXPECTED_H = 1024, 1024
LIMIT = 1024 * 1024
SIGNATURE = b"\x89PNG\r\n\x1a\n"


def fail(message):
    print("main.py: " + message, file=sys.stderr)
    raise SystemExit(1)


def check_without_pillow(data):
    """Validate PNG bytes with the standard library alone.

    Returns the (width, height) from the IHDR chunk. Refuses the
    file when the signature is wrong, the IHDR is missing, any chunk
    overruns the file, any chunk CRC mismatches, or no IEND chunk
    is found.
    """
    if data[: len(SIGNATURE)] != SIGNATURE:
        fail("entry.png is not a PNG file")
    if len(data) < 33 or data[12:16] != b"IHDR":
        fail("entry.png has no IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    pos = 8
    while pos + 8 <= len(data):
        length = struct.unpack(">I", data[pos : pos + 4])[0]
        chunk_type = data[pos + 4 : pos + 8]
        if pos + 12 + length > len(data):
            fail("entry.png is truncated")
        chunk = data[pos + 4 : pos + 8 + length]
        stored_crc = struct.unpack(
            ">I", data[pos + 8 + length : pos + 12 + length]
        )[0]
        if zlib.crc32(chunk) & 0xFFFFFFFF != stored_crc:
            fail("entry.png has a bad chunk CRC")
        pos += 12 + length
        if chunk_type == b"IEND":
            return width, height
    fail("entry.png has no IEND chunk")


def check_with_pillow(path):
    """Validate through Pillow when it is installed; None otherwise."""
    try:
        from PIL import Image
    except ImportError:
        return None
    try:
        with Image.open(path) as picture:
            picture.load()
            return picture.size, picture.format
    except Exception as exc:
        fail("entry.png failed to load as an image: %s" % exc)


def main():
    if not os.path.isfile(SOURCE):
        fail("entry.png is missing from the repository")

    size = os.path.getsize(SOURCE)
    if size > LIMIT:
        fail("entry.png is %d bytes, over the 1 MiB limit" % size)

    checked = check_with_pillow(SOURCE)
    if checked is None:
        with open(SOURCE, "rb") as handle:
            data = handle.read()
        width, height = check_without_pillow(data)
        kind = "PNG"
    else:
        (width, height), kind = checked

    if kind != "PNG":
        fail("entry.png is %s, not PNG" % kind)
    if (width, height) != (EXPECTED_W, EXPECTED_H):
        fail(
            "entry.png is %dx%d, not 1024x1024" % (width, height)
        )

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    with open(SOURCE, "rb") as handle:
        source_digest = hashlib.sha256(handle.read()).hexdigest()
    shutil.copyfile(SOURCE, target)
    os.chmod(target, 0o644)
    with open(target, "rb") as handle:
        target_digest = hashlib.sha256(handle.read()).hexdigest()
    if target_digest != source_digest:
        fail("copied entry.png does not match the shipped file")
    print("wrote %s (%d bytes, 1024x1024 PNG)" % (target, size))
    return 0


if __name__ == "__main__":
    sys.exit(main())
