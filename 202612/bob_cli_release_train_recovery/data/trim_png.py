#!/usr/bin/env python3
"""Crop a screenshot's trailing white rows, keeping a small bottom margin.

Usage: python3 trim_png.py <in.png> <out.png>   (needs Pillow)
"""
import sys

from PIL import Image, ImageChops

src, dst = sys.argv[1], sys.argv[2]
image = Image.open(src).convert("RGB")
blank = Image.new("RGB", image.size, (255, 255, 255))
box = ImageChops.difference(image, blank).getbbox()
bottom = min(image.height, (box[3] if box else image.height) + 18)
image.crop((0, 0, image.width, bottom)).save(dst, optimize=True)
print(f"{dst}: {image.width}x{bottom}")
