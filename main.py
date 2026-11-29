#!/usr/bin/env python3
"""news-image-20261129 -- Sunday 29 November 2026 on a single front page.

The picture this entry ships is a photorealistic broadsheet front page
first rendered by the image tool in the build session at 1600x1600,
then shrunk to 1024x1024 with a Lanczos resample (Pillow, quality 90)
so it fits the competition's 1024x1024 ceiling. What ships is
source.jpg, a 1024x1024 JPEG of 366655 bytes, its picture unchanged
apart from the resize. One page carries the whole day:

  * LEAD -- Spain votes in a snap general election: 38.7 million
    voters choose 350 Congress seats, the People's Party leads the
    final polls at 31.4% and Vox trails close behind at 17.9%.
  * The toll from a blast at a mining-explosives depot beside a school
    in Asadabad, Kunar, rises to 10 dead and 110 hurt, most of them
    children.
  * Taiwan's KMT wins the local elections, taking 11 of 22 mayoral
    and county posts, and the nuclear referendum passes with 62% yes.
  * Two more tankers hit mines off Hormuz; a supertanker carrying
    2 million barrels is ablaze, and the US calls Iran's account of
    the strait a fabrication.
  * Hackers breach Cloud One, the US Air Force's flagship cloud
    platform: its control plane is hit, Cyber Command is called in,
    and it is unclear whether data was stolen.
  * Two Italian Rheinmetall technicians, aged 65 and 36, are killed
    in Kuwait by debris from an intercepted drone; a Kuwaiti and a
    Pakistani are hurt.
  * Netanyahu offers rival Gadi Eisenkot the premiership first in a
    proposed unity-government rotation; the talks are stalled.
  * A magnitude 5.0 quake shakes Los Angeles off Manhattan Beach,
    with no major damage reported.
  * A UTC timeline runs down the right edge and a ticker along the
    foot: Myanmar air strikes, the Davis Cup, Macy's 100th parade,
    Gaza, Russia's drone claim, UK migration and New Zealand.

How the entry works: this script reads the shipped JPEG, checks it
against the fingerprint recorded below (byte size, frame size and
sha256 -- the fingerprint of the 1024x1024 file that ships, not of
the 1600x1600 original), and then writes those exact bytes out as
entry.png. Nothing is fetched, nothing is random, nothing reads the
clock, so two runs produce the same file byte for byte. Only the
Python standard library is used.
"""

import argparse
import hashlib
import os
import sys
from pathlib import Path

SOURCE_NAME = "source.jpg"
OUTPUT_NAME = "entry.png"

# Identity of the shipped source.jpg: the digest, frame size and byte
# count below belong to the 1024x1024 downscale that is actually in
# the repo (366655 bytes). The image tool's 1600x1600 original was
# resized with a Lanczos resample (Pillow, quality 90) to meet the
# competition's 1024x1024 ceiling; nothing else about the picture
# changed, and the digest here is that resized file's own hash.
EXPECTED_DIGEST = (
    "4883cbb14355aa3623c9b3c7448ac9f3e95ca954542c3423d8f550a2741e8446"
)
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1024 * 1024  # the competition's 1 MiB ceiling for the image

_SOI = b"\xff\xd8"
_EOI = b"\xff\xd9"
# Markers with no length field after them.
_BARE_MARKERS = frozenset(
    (0x01, 0xD0, 0xD1, 0xD2, 0xD3, 0xD4, 0xD5, 0xD6, 0xD7, 0xD8)
)
# Start-of-frame markers whose payload holds the frame size.
_FRAME_MARKERS = frozenset((0xC0, 0xC1, 0xC2))


class BadSource(Exception):
    """The shipped image, or the output path, is not usable."""


def measure_jpeg(data):
    """Walk a JPEG's marker chain and return its (width, height).

    A start-of-frame segment stores one precision byte, then the height
    and the width as big-endian 16-bit numbers.
    """
    if data[:2] != _SOI:
        raise BadSource("source is not a JPEG (missing SOI marker)")
    pos = 2
    while pos + 1 < len(data):
        if data[pos] != 0xFF:
            raise BadSource("broken JPEG marker at byte %d" % pos)
        marker = data[pos + 1]
        if marker in _BARE_MARKERS:
            pos += 2
            continue
        if marker == 0xD9:
            break
        if pos + 4 > len(data):
            raise BadSource("JPEG segment header is cut short")
        length = int.from_bytes(data[pos + 2:pos + 4], "big")
        if length < 2 or pos + 2 + length > len(data):
            raise BadSource("JPEG segment runs past the end of the file")
        if marker in _FRAME_MARKERS:
            if length < 7:
                raise BadSource("SOF segment too short to hold a size")
            height = int.from_bytes(data[pos + 5:pos + 7], "big")
            width = int.from_bytes(data[pos + 7:pos + 9], "big")
            return width, height
        pos += 2 + length
    raise BadSource("no start-of-frame segment found in the JPEG")


def check_source(data):
    """Enforce every gate on the shipped bytes; return (width, height, sha256)."""
    if len(data) > MAX_BYTES:
        raise BadSource(
            "image is %d bytes, over the 1 MiB cap" % len(data))
    if not data.endswith(_EOI):
        raise BadSource("JPEG is truncated (missing EOI marker)")
    width, height = measure_jpeg(data)
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise BadSource(
            "image is %dx%d, expected %dx%d"
            % (width, height, EXPECTED_WIDTH, EXPECTED_HEIGHT))
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_DIGEST:
        raise BadSource("sha256 mismatch: got %s" % digest)
    return width, height, digest


def source_file():
    """source.jpg sits beside this script, wherever the repo is checked out."""
    return Path(__file__).resolve().parent / SOURCE_NAME


def load_source():
    """Read the shipped JPEG, with a plain-language error when it is gone."""
    path = source_file()
    try:
        return path.read_bytes()
    except OSError as exc:
        raise BadSource(
            "source image missing or unreadable: %s (%s)\n"
            "expected sha256 %s -- recreate source.jpg with the image "
            "generation step, or restore it from the repository"
            % (path, exc, EXPECTED_DIGEST))


def decide_outdir(cli_choice):
    """--out wins, then $MAKEFUN_OUTPUT_DIR, then /output."""
    if cli_choice:
        folder = cli_choice
    else:
        folder = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return Path(folder) / OUTPUT_NAME


def run(argv):
    """Entry point logic: --verify only checks, otherwise write entry.png."""
    parser = argparse.ArgumentParser(
        prog="main.py",
        description="Check source.jpg and write it out as entry.png.")
    parser.add_argument("--out", default=None,
                        help="output directory (default: $MAKEFUN_OUTPUT_DIR or /output)")
    parser.add_argument("--verify", action="store_true",
                        help="only check source.jpg, do not write entry.png")
    opts = parser.parse_args(argv[1:])

    data = load_source()
    try:
        width, height, digest = check_source(data)
    except BadSource as exc:
        raise BadSource(
            "%s\nsource: %s (expected sha256 %s) -- recreate source.jpg "
            "with the image generation step, or restore it from the "
            "repository" % (exc, source_file(), EXPECTED_DIGEST))

    if opts.verify:
        print("source.jpg OK: %dx%d JPEG, %d bytes, sha256 %s"
              % (width, height, len(data), digest))
        return 0

    target = decide_outdir(opts.out)
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    except OSError as exc:
        raise BadSource("cannot write %s: %s" % (target, exc))
    print("wrote %s (%dx%d JPEG, %d bytes, sha256 %s)"
          % (target, width, height, len(data), digest))
    return 0


def main(argv):
    try:
        return run(argv)
    except BadSource as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
