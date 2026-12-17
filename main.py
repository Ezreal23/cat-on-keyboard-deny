"""Deny Everything: The Cat on the Keyboard.

Writes the single entry image (1024x1024 JPEG, well under the 1 MiB
gate) to /output/entry.png. The gate accepts a whole PNG or JPEG at
that path. Deterministic: the shipped image bytes are copied verbatim,
so every run produces a byte-identical file.

The gag: a chubby orange tabby sprawled across a keyboard, one paw
still planted on the keys, keycaps flying, tail curled around the
mouse, wearing a sideways-eyed "wasn't me" face while the monitor
behind it glows with the gibberish it just typed.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main() -> None:
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "cat-keyboard.jpg")
    target = os.environ.get("ENTRY_OUTPUT", "/output/entry.png")

    with open(source, "rb") as fh:
        data = fh.read()

    assert data[:2] == b"\xff\xd8" and data[-2:] == b"\xff\xd9", "not a JPEG"
    assert len(data) <= 1_048_576, "image over the 1 MiB gate"

    # Parse the JPEG frame header so a swapped asset of the wrong
    # size fails loudly here instead of at the sealed gate.
    pos = 2
    while pos < len(data) - 9:
        if data[pos] != 0xFF:
            pos += 1
            continue
        marker = data[pos + 1]
        if marker in (0xC0, 0xC1, 0xC2):  # start of frame
            height = int.from_bytes(data[pos + 5 : pos + 7], "big")
            width = int.from_bytes(data[pos + 7 : pos + 9], "big")
            assert (width, height) == (1024, 1024), f"image is {width}x{height}"
            break
        length = int.from_bytes(data[pos + 2 : pos + 4], "big")
        pos += 2 + length
    else:
        raise AssertionError("no JPEG frame header found")

    parent = os.path.dirname(os.path.abspath(target))
    os.makedirs(parent, exist_ok=True)
    with open(target, "wb") as fh:
        fh.write(data)


if __name__ == "__main__":
    main()
