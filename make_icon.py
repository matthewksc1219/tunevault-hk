#!/usr/bin/env python3
"""Generate TuneVault HK icons (so CI does not need binary assets in git)."""
from PIL import Image, ImageDraw

def make(size):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im); s = size
    for i in range(s // 2, 0, -4):
        t = i / (s // 2)
        col = (int(14 + 30 * (1 - t)), int(124 + 40 * (1 - t)), int(97 + 20 * (1 - t)), 255)
        d.rounded_rectangle([s/2-i, s/2-i, s/2+i, s/2+i], radius=i*0.45, fill=col)
    r = s * 0.30; cx, cy = s * 0.42, s * 0.55
    d.ellipse([cx-r, cy-r, cx+r, cy+r], fill=(255, 197, 66, 255),
              outline=(255, 240, 200, 255), width=max(2, s // 64))
    d.ellipse([cx-r*0.35, cy-r*0.35, cx+r*0.35, cy+r*0.35], fill=(23, 53, 43, 255))
    x = cx + r * 0.75
    d.rectangle([x, cy-r*1.55, x+s*0.045, cy+r*0.55], fill=(255, 255, 255, 255))
    d.polygon([(x, cy-r*1.55), (x+s*0.20, cy-r*1.30), (x+s*0.20, cy-r*0.95), (x, cy-r*1.20)],
              fill=(255, 255, 255, 255))
    ax, ay, w = s * 0.72, s * 0.74, s * 0.045
    d.rectangle([ax-w, ay-s*0.14, ax+w, ay+s*0.05], fill=(255, 255, 255, 255))
    d.polygon([(ax-s*0.11, ay+s*0.02), (ax+s*0.11, ay+s*0.02), (ax, ay+s*0.16)],
              fill=(255, 255, 255, 255))
    return im

if __name__ == "__main__":
    for size in (512, 256, 128, 64, 32):
        make(size).save(f"icon-{size}.png")
    print("icons generated")
