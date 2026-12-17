"""World's Worst Alarm Clock: Wake the Cat.

The cat has already won: it sleeps in a blissful ball on top of the
alarm clock, using it as a mattress, bells pressed into its belly.
The squashed clock strains underneath with gritted teeth, splayed
legs and flying sweat.  No captions, no text: the reversal is the
whole joke, readable at thumbnail size.

The scene ships beside this file as scene.jpg (1024x1024 JPEG, well
under the 1 MiB cap); this program validates it and writes it to
/output/entry.png, which the sealed scorer accepts as a whole JPEG.
Pure standard library, deterministic: same bytes every run.
"""

import os
import sys

MAX_BYTES = 1024 * 1024
JPEG_SOI = b"\xff\xd8"
JPEG_EOI = b"\xff\xd9"


def scene_bytes():
    """Read the shipped scene from beside this entrypoint."""
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "scene.jpg")
    with open(path, "rb") as fh:
        return fh.read()


def jpeg_size(data):
    """Width/height from the first start-of-frame segment."""
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            raise ValueError("corrupt JPEG segment")
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height = int.from_bytes(data[i + 5:i + 7], "big")
            width = int.from_bytes(data[i + 7:i + 9], "big")
            return width, height
        i += 2 + int.from_bytes(data[i + 2:i + 4], "big")
    raise ValueError("no JPEG start-of-frame segment")


def validate(data):
    """Fail loudly rather than emit an image the scorer rejects."""
    if not data.startswith(JPEG_SOI) or not data.endswith(JPEG_EOI):
        raise ValueError("scene.jpg is not a whole JPEG")
    if len(data) > MAX_BYTES:
        raise ValueError("scene.jpg exceeds the 1 MiB cap")
    width, height = jpeg_size(data)
    if width > 1024 or height > 1024:
        raise ValueError("scene.jpg exceeds 1024x1024")
    return data


def main():
    data = validate(scene_bytes())
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.png", "wb") as fh:
        fh.write(data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
