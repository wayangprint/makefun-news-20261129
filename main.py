#!/usr/bin/env python3
"""Ship the 29 November 2026 front page as entry.png.

The picture in this repo, source.jpg, is a single photorealistic
broadsheet front page that sums up Sunday 29 November 2026: Spain's
snap election, the school blast in Afghanistan, Taiwan's local vote,
tankers struck near Hormuz, a breach of the US Air Force cloud, two
Italians killed in Kuwait, a unity-government offer in Israel, and a
quake off Los Angeles, with a UTC timeline down one edge and a news
ticker along the foot. This script redraws nothing. It reads
source.jpg, proves it is exactly the file the repo ships (byte size,
frame size, digest), and copies those bytes unchanged to entry.png.
Only the standard library is used, so every run gives the same file.
"""

import argparse
import hashlib
import os
import sys
from pathlib import Path

PICTURE_NAME = "source.jpg"
RESULT_NAME = "entry.png"
KNOWN_SHA256 = (
    "4883cbb14355aa3623c9b3c7448ac9f3e95ca954542c3423d8f550a2741e8446"
)
KNOWN_WIDTH = 1024
KNOWN_HEIGHT = 1024
BYTE_CEILING = 1024 * 1024

START_MARKER = b"\xff\xd8"
END_MARKER = b"\xff\xd9"
# Codes that carry no length field: TEM, restart markers, SOI, EOI.
LONE_CODES = frozenset(
    (0x01, 0xD0, 0xD1, 0xD2, 0xD3, 0xD4, 0xD5, 0xD6, 0xD7, 0xD8)
)
# Start-of-frame codes whose segment stores the picture size.
FRAME_CODES = frozenset(
    (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
     0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF)
)


class PictureProblem(Exception):
    """Raised when the shipped picture fails a check."""


def read_bytes_from(path):
    """Read a file whole, turning OS trouble into PictureProblem."""
    try:
        return Path(path).read_bytes()
    except OSError as exc:
        raise PictureProblem("cannot read %s: %s" % (path, exc))


def check_size(blob):
    """The entry must fit the competition's 1 MiB ceiling."""
    if len(blob) > BYTE_CEILING:
        raise PictureProblem(
            "picture is %d bytes, above the %d-byte limit"
            % (len(blob), BYTE_CEILING))


def check_opens(blob):
    """A JPEG must begin with the SOI marker."""
    if blob[:2] != START_MARKER:
        raise PictureProblem("picture does not start with a JPEG SOI marker")


def check_closes(blob):
    """A JPEG must end with the EOI marker."""
    if blob[-2:] != END_MARKER:
        raise PictureProblem("picture does not end with a JPEG EOI marker")


def iter_segments(blob):
    """Yield (code, payload) for each segment after the SOI.

    The payload excludes the two length bytes. Walking stops at EOI.
    """
    cursor = 2
    while cursor + 1 < len(blob):
        if blob[cursor] != 0xFF:
            raise PictureProblem("bad marker prefix at offset %d" % cursor)
        code = blob[cursor + 1]
        if code == 0xD9:
            return
        if code in LONE_CODES:
            yield code, b""
            cursor += 2
            continue
        if cursor + 4 > len(blob):
            raise PictureProblem("segment header cut off at offset %d" % cursor)
        span = int.from_bytes(blob[cursor + 2:cursor + 4], "big")
        if span < 2 or cursor + 2 + span > len(blob):
            raise PictureProblem("segment at offset %d overruns the file" % cursor)
        yield code, blob[cursor + 4:cursor + 2 + span]
        cursor += 2 + span
    raise PictureProblem("file ends before any frame header appears")


def find_dimensions(blob):
    """Return (width, height) from the first start-of-frame segment.

    A frame segment holds one precision byte, then height and width
    as big-endian 16-bit numbers.
    """
    for code, payload in iter_segments(blob):
        if code not in FRAME_CODES:
            continue
        if len(payload) < 5:
            raise PictureProblem("frame segment too short to hold a size")
        height = int.from_bytes(payload[1:3], "big")
        width = int.from_bytes(payload[3:5], "big")
        return width, height
    raise PictureProblem("no start-of-frame segment in this JPEG")


def check_digest(blob):
    """The bytes must hash to the digest of the shipped picture."""
    digest = hashlib.sha256(blob).hexdigest()
    if digest != KNOWN_SHA256:
        raise PictureProblem(
            "sha256 %s does not match the shipped picture" % digest)
    return digest


def validate(blob):
    """Run every gate in turn; return (width, height, digest)."""
    check_size(blob)
    check_opens(blob)
    check_closes(blob)
    width, height = find_dimensions(blob)
    if (width, height) != (KNOWN_WIDTH, KNOWN_HEIGHT):
        raise PictureProblem(
            "picture is %dx%d, but the entry must be %dx%d"
            % (width, height, KNOWN_WIDTH, KNOWN_HEIGHT))
    return width, height, check_digest(blob)


def pick_input(cli_path):
    """--input wins; otherwise source.jpg next to this script."""
    if cli_path:
        return Path(cli_path)
    return Path(__file__).resolve().parent / PICTURE_NAME


def pick_output(cli_dir):
    """--out wins, then $MAKEFUN_OUTPUT_DIR, then /output."""
    if cli_dir:
        base = cli_dir
    else:
        base = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return Path(base) / RESULT_NAME


def parse_args(argv):
    """Command line: --input, --out, --verify."""
    parser = argparse.ArgumentParser(
        prog="main.py",
        description="Verify source.jpg and copy it unchanged to entry.png.")
    parser.add_argument(
        "--input", default=None,
        help="picture to ship (default: source.jpg beside this script)")
    parser.add_argument(
        "--out", default=None,
        help="directory for entry.png (default: $MAKEFUN_OUTPUT_DIR or /output)")
    parser.add_argument(
        "--verify", action="store_true",
        help="check the picture only and write nothing")
    return parser.parse_args(argv[1:])


def run(argv):
    """Verify, then either report (--verify) or write entry.png."""
    opts = parse_args(argv)
    origin = pick_input(opts.input)
    blob = read_bytes_from(origin)
    try:
        width, height, digest = validate(blob)
    except PictureProblem as exc:
        raise PictureProblem(
            "%s (file: %s; shipped picture sha256: %s)"
            % (exc, origin, KNOWN_SHA256))
    if opts.verify:
        print("verified: %s is a %dx%d JPEG, %d bytes, sha256 %s"
              % (origin.name, width, height, len(blob), digest))
        return 0
    target = pick_output(opts.out)
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(blob)
    except OSError as exc:
        raise PictureProblem("cannot write %s: %s" % (target, exc))
    print("wrote %s: %dx%d JPEG, %d bytes, sha256 %s"
          % (target, width, height, len(blob), digest))
    return 0


def main(argv):
    """Report any picture problem on stderr and exit non-zero."""
    try:
        return run(argv)
    except PictureProblem as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
