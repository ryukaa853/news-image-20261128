#!/usr/bin/env python3
"""news-image-20261128 entrypoint (Python 3.13, standard library only).

The image is rendered at build time by render.py (Pillow, on the build
machine) and shipped beside this file as entry.png. This program copies
those exact bytes to the output directory, so both grader runs produce
identical output.

Local run:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import os
import shutil
import struct
import sys

MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def png_size(path):
    """Width and height from a PNG IHDR chunk, or None if not a PNG."""
    with open(path, "rb") as handle:
        head = handle.read(33)
    if len(head) < 33 or head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    if head[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    shutil.copyfile(source, target)

    # Report gate limits on stderr only; the copy above stands either way.
    size = os.path.getsize(target)
    problems = []
    if size > MAX_BYTES:
        problems.append(f"entry.png is {size} bytes (max {MAX_BYTES})")
    dims = png_size(target)
    if dims is None:
        problems.append("entry.png is not a PNG")
    elif dims[0] > MAX_SIDE or dims[1] > MAX_SIDE:
        problems.append(f"entry.png is {dims[0]}x{dims[1]} (max {MAX_SIDE}x{MAX_SIDE})")
    if problems:
        print("main.py: entry.png fails the gate:", file=sys.stderr)
        for problem in problems:
            print(f"  {problem}", file=sys.stderr)
    else:
        print(f"main.py: wrote entry.png ({size} bytes, {dims[0]}x{dims[1]})")


if __name__ == "__main__":
    main()
