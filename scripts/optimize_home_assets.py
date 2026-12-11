"""Regenerate the homepage WebP assets from the original artwork (requires Pillow)."""

import base64
from io import BytesIO
from pathlib import Path
import xml.etree.ElementTree as ET

from PIL import Image


HOME = Path(__file__).resolve().parents[1] / "content" / "home"
OUTPUT = HOME / "optimized"
ASSETS = (
    ("background/魔法科技風_軟木塞.svg", "board.webp", 88),
    ("background/魔法教室宣傳圖.png", "classroom.webp", 88),
    ("photos/115年度新人訓練.svg", "title.webp", 95),
    ("photos/文字魔法變簡報.svg", "review.webp", 88),
    ("photos/圖文玩出簡報力.svg", "outlook.webp", 88),
    ("photos/創意應用分享.svg", "other.webp", 88),
)


def open_artwork(source):
    if source.suffix != ".svg":
        return Image.open(source)

    # These SVGs wrap a single full-size PNG. Fail if an edited source gains
    # vector artwork, rather than silently discarding it during extraction.
    root = ET.parse(source).getroot()
    children = [child for child in root if child.tag.rsplit("}", 1)[-1] not in ("title", "desc")]
    if len(children) != 1 or children[0].tag != "{http://www.w3.org/2000/svg}image":
        raise ValueError(f"Expected a single PNG image in {source}")
    element = children[0]
    href = element.get("href") or element.get("{http://www.w3.org/1999/xlink}href")
    if not href or not href.startswith("data:image/png;base64,"):
        raise ValueError(f"Expected an embedded PNG in {source}")
    image = Image.open(BytesIO(base64.b64decode(href.split(",", 1)[1])))
    if root.get("viewBox") != f"0 0 {image.width} {image.height}":
        raise ValueError(f"Expected the original image canvas in {source}")
    return image


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    before = after = 0
    for original, filename, quality in ASSETS:
        source = HOME / original
        destination = OUTPUT / filename
        with open_artwork(source) as image:
            # Keep the original dimensions and alpha for the zoom transitions
            # and transparent title. Strip unused source metadata on export.
            image.save(destination, "WEBP", quality=quality, method=6)
        original_size = source.stat().st_size
        optimized_size = destination.stat().st_size
        before += original_size
        after += optimized_size
        print(f"{filename}: {original_size:,} -> {optimized_size:,} bytes")
    print(f"Total: {before:,} -> {after:,} bytes ({1 - after / before:.1%} smaller)")


if __name__ == "__main__":
    main()
