#!/usr/bin/env python3
"""Entry: The Evidence Is On His Forehead.

A calm orange tabby sits beside a freshly tipped-over coffee mug, staring
at the viewer with huge innocent eyes -- while a dark coffee paw-print
stamp sits squarely on his forehead. Wordless, one-image gag.

Standard library only. Copies the bundled entry.png to the output path
(default /output/entry.png, or an optional path argument for local tests)
after validating that it is a complete 1024x1024 PNG of at most 1 MiB.
"""

import struct
import sys
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1024 * 1024


def find_source() -> Path:
    """Locate the bundled entry.png next to this script or in the cwd."""
    here = Path(__file__).resolve().parent
    for candidate in (here / "entry.png", Path.cwd() / "entry.png"):
        if candidate.is_file():
            return candidate
    raise FileNotFoundError("entry.png not found next to main.py or in cwd")


def validate_png(data: bytes) -> None:
    """Raise ValueError unless data is a complete 1024x1024 PNG <= 1 MiB."""
    if len(data) > MAX_BYTES:
        raise ValueError(f"entry.png is {len(data)} bytes, over the 1 MiB limit")
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError("entry.png does not start with the PNG signature")
    # First chunk must be IHDR: length(4) + type(4) + width(4) + height(4).
    if len(data) < 24 or data[12:16] != b"IHDR":
        raise ValueError("entry.png is missing its IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise ValueError(
            f"entry.png is {width}x{height}, expected "
            f"{EXPECTED_WIDTH}x{EXPECTED_HEIGHT}"
        )
    if b"IEND" not in data[-32:]:
        raise ValueError("entry.png is truncated (no IEND chunk at the end)")


def main(argv: list[str]) -> int:
    output = Path(argv[1]) if len(argv) > 1 else Path("/output/entry.png")
    data = find_source().read_bytes()
    validate_png(data)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(data)
    # Re-read and re-validate what actually landed on disk.
    written = output.read_bytes()
    validate_png(written)
    if written != data:
        raise ValueError("written output differs from the bundled entry.png")
    print(f"wrote {output} ({len(written)} bytes, 1024x1024 PNG)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
