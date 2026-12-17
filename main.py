#!/usr/bin/env python3
"""Sleepy Owl Barista — make.fun picture entry.

A tiny, sleepy owl barista pours steamed milk into a big ceramic mug
and the latte art comes out a hilariously crooked heart: one lobe big
and round, the other small and sagging, the whole heart tilted. The
picture is a fixed asset shipped with this repository (image.jpg);
this program simply hands those exact bytes to the grader as
/output/entry.png, then proves the write landed intact.

Deterministic by design: same input bytes, same output bytes, every
run. Standard library only. No network, no model call, no secret, no
environment beyond an optional ENTRY_OUTPUT override.
"""

import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PICTURE = os.path.join(HERE, "image.jpg")
DEFAULT_OUTPUT = "/output/entry.png"


MAX_BYTES = 1_048_576  # sealed gate: picture at most 1 MiB


def load_picture(path):
    """Read the shipped picture and reject anything that is not a JPEG."""
    with open(path, "rb") as handle:
        data = handle.read()
    if not data:
        raise ValueError("image.jpg is empty")
    if len(data) > MAX_BYTES:
        raise ValueError(
            f"image.jpg is {len(data)} bytes, over the 1 MiB gate limit"
        )
    if not data.startswith(b"\xff\xd8\xff"):
        raise ValueError("image.jpg does not start with a JPEG marker")
    if not data.endswith(b"\xff\xd9"):
        raise ValueError("image.jpg is truncated: missing JPEG end marker")
    return data


def write_entry(data, output):
    """Write the bytes, then read them back and confirm they match."""
    directory = os.path.dirname(output)
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(output, "wb") as handle:
        handle.write(data)
    with open(output, "rb") as handle:
        written = handle.read()
    if written != data:
        raise ValueError("verification failed: entry.png differs from image.jpg")
    if not written.startswith(b"\xff\xd8\xff"):
        raise ValueError("verification failed: entry.png is not a JPEG")
    return written


def main():
    try:
        data = load_picture(PICTURE)
        output = os.environ.get("ENTRY_OUTPUT", DEFAULT_OUTPUT)
        write_entry(data, output)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    digest = hashlib.sha256(data).hexdigest()
    print(f"wrote {output} ({len(data)} bytes, sha256 {digest})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
