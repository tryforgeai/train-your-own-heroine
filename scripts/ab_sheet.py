#!/usr/bin/env python3
"""ab_sheet.py — grid a folder of generated images into one review sheet."""
import glob
import os
import sys

from PIL import Image, ImageDraw, ImageFont

def main() -> None:
    src, out = sys.argv[1], sys.argv[2]
    files = sorted(p for ext in ("*.png", "*.jpg", "*.jpeg", "*.webp") for p in glob.glob(os.path.join(src, ext)))
    if not files:
        sys.exit(f"no images in {src}")
    cols = 4
    cw, ch = 300, 460
    rows = (len(files) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cw, rows * ch), "white")
    d = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 13)
    except OSError:
        try:
            font = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 13)
        except OSError:
            font = ImageFont.load_default()
    for i, f in enumerate(files):
        im = Image.open(f)
        im.thumbnail((280, 420))
        x, y = (i % cols) * cw, (i // cols) * ch
        sheet.paste(im, (x + 10, y + 10))
        d.text((x + 10, y + 432), os.path.basename(f), fill="black", font=font)
    sheet.save(out, quality=90)
    print(f"saved {out} ({len(files)} images, {sheet.size})")

if __name__ == "__main__":
    main()
