#!/usr/bin/env python3
"""Prepare images for the TGR newsletter (needs Pillow: pip3 install pillow).

  python3 tools/prepare_images.py article  in.jpg  issues/<issue>/assets/article-1.jpg
  python3 tools/prepare_images.py ebook    in.jpg  issues/<issue>/assets/ebook-image.jpg
  python3 tools/prepare_images.py video    in.jpg  issues/<issue>/assets/video-thumbnail.jpg   (adds the play button)
  python3 tools/prepare_images.py hero     in.jpg  issues/<issue>/assets/hero.jpg               (designer hero, 1400 px wide)

All outputs are 2x retina size, centre-cropped to the right aspect ratio, JPEG q86.
"""
import sys
from PIL import Image, ImageDraw

SPECS = {"article": (950, 398), "ebook": (948, 398), "video": (923, 513), "hero": (1400, 992)}

def fit(im, w, h):
    im = im.convert("RGB"); r = w / h
    iw, ih = im.size
    if iw / ih > r:   # too wide -> crop sides
        nw = int(ih * r); x = (iw - nw) // 2; im = im.crop((x, 0, x + nw, ih))
    else:             # too tall -> crop top/bottom
        nh = int(iw / r); y = (ih - nh) // 2; im = im.crop((0, y, iw, y + nh))
    return im.resize((w, h), Image.LANCZOS)

def play_button(im):
    w, h = im.size; S = 4
    d = int(w * 0.173)
    layer = Image.new("RGBA", (d * S, d * S), (0, 0, 0, 0)); dr = ImageDraw.Draw(layer)
    dr.ellipse([0, 0, d * S - 1, d * S - 1], fill=(255, 255, 255, 255))
    cx, cy = d * S / 2, d * S / 2; tw, th = d * S * 0.22, d * S * 0.34
    dr.polygon([(cx - tw * 0.4, cy - th / 2), (cx - tw * 0.4, cy + th / 2), (cx + tw * 0.75, cy)], fill=(0, 0, 0, 255))
    layer = layer.resize((d, d), Image.LANCZOS)
    out = im.convert("RGBA"); out.alpha_composite(layer, ((w - d) // 2, (h - d) // 2))
    return out.convert("RGB")

if len(sys.argv) != 4 or sys.argv[1] not in SPECS:
    sys.exit(__doc__)
kind, src, dst = sys.argv[1:]
w, h = SPECS[kind]
im = fit(Image.open(src), w, h)
if kind == "video": im = play_button(im)
im.save(dst, "JPEG", quality=90 if kind == "hero" else 86, optimize=True)
import os
print(f"{dst}: {w}x{h}, {os.path.getsize(dst)//1024} KB")
