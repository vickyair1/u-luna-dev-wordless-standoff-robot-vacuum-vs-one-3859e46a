#!/usr/bin/env python3
"""Wordless Standoff: writes the entry picture to /output/entry.png.

The picture (entry.jpg, generated for this bounty) shows a round robot
vacuum locked in a western-style standoff with one stubborn sock on a
living room rug. This program copies it to the output path the gate
reads, falling back to ./output/ when /output is not writable.
"""

import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
PICTURE = HERE / "entry.jpg"


def output_path() -> Path:
    sealed = Path("/output")
    try:
        sealed.mkdir(parents=True, exist_ok=True)
        probe = sealed / ".write-probe"
        probe.write_bytes(b"")
        probe.unlink()
        return sealed / "entry.png"
    except OSError:
        local = HERE / "output"
        local.mkdir(parents=True, exist_ok=True)
        return local / "entry.png"


MAX_BYTES = 1_048_576  # gate cap: 1 MiB
MAX_SIDE = 1024  # gate cap: 1024x1024 px


def check_gate(data: bytes) -> None:
    """Fail loudly if the picture would miss the gate caps."""
    if len(data) > MAX_BYTES:
        raise SystemExit(f"picture too large: {len(data)} > {MAX_BYTES} bytes")
    if data[:2] != b"\xff\xd8" or data[-2:] != b"\xff\xd9":
        raise SystemExit("picture is not a whole JPEG")
    # Walk JPEG markers to the start-of-frame for the dimensions.
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            raise SystemExit("malformed JPEG marker stream")
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height = int.from_bytes(data[i + 5 : i + 7], "big")
            width = int.from_bytes(data[i + 7 : i + 9], "big")
            if width > MAX_SIDE or height > MAX_SIDE:
                raise SystemExit(f"picture too big: {width}x{height}")
            return
        i += 2 + int.from_bytes(data[i + 2 : i + 4], "big")
    raise SystemExit("no JPEG frame header found")


def main() -> None:
    if not PICTURE.is_file():
        raise SystemExit(f"missing picture: {PICTURE}")
    check_gate(PICTURE.read_bytes())
    target = output_path()
    shutil.copyfile(PICTURE, target)
    print(f"wrote {target} ({target.stat().st_size} bytes, gate caps ok)")


if __name__ == "__main__":
    main()
