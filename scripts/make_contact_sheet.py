#!/usr/bin/env python3
"""make_contact_sheet.py — numbered audit sheets with captions printed under each image.

The single most valuable QA tool in character LoRA work: human-review every
caption against its image. In one real audit pass, ~15% of auto-assigned
captions had drifted to the wrong image — batch pipelines miss this, eyes don't.

Usage:
    python make_contact_sheet.py <image_dir> <output.jpg> [--per-sheet 10]
"""
import argparse
import glob
import os
import sys
import textwrap

from PIL import Image, ImageDraw, ImageFont

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("image_dir")
    ap.add_argument("output")
    ap.add_argument("--per-sheet", type=int, default=10)
    args = ap.parse_args()

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 14)
    except OSError:
        try:
            font = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 14)
        except OSError:
            font = ImageFont.load_default()

    files = sorted(
        p
        for ext in ("*.png", "*.jpg", "*.jpeg", "*.webp")
        for p in glob.glob(os.path.join(args.image_dir, ext))
    )
    if not files:
        sys.exit(f"no images in {args.image_dir}")

    cw, ch = 420, 560
    for s in range(0, len(files), args.per_sheet):
        batch = files[s : s + args.per_sheet]
        cols = 5
        rows = (len(batch) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * cw, rows * ch), "white")
        d = ImageDraw.Draw(sheet)
        for i, f in enumerate(batch):
            im = Image.open(f)
            im.thumbnail((400, 440))
            x, y = (i % cols) * cw, (i // cols) * ch
            sheet.paste(im, (x + 10, y + 10))
            name = os.path.basename(f)
            cap = os.path.splitext(f)[0] + ".txt"
            text = name
            if os.path.exists(cap):
                with open(cap, encoding="utf-8") as fh:
                    caption = fh.read().strip()
                # cap length so long captions stay inside the cell; wrap to fit width
                if len(caption) > 260:
                    caption = caption[:260] + "…"
                wrapped = textwrap.fill(caption, width=46)
                text += "\n" + wrapped
            d.multiline_text((x + 10, y + 456), text, fill="black", font=font)
        out = args.output
        if len(files) > args.per_sheet:
            base, ext = os.path.splitext(args.output)
            out = f"{base}_{s // args.per_sheet + 1:02d}{ext}"
        sheet.save(out, quality=88)
        print(f"saved {out} ({len(batch)} images)")

if __name__ == "__main__":
    main()
