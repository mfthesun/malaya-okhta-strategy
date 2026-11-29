"""Подгонка изображения к рамке слайда с прозрачными углами для PPTX."""
import sys

from PIL import Image, ImageDraw, ImageOps

source, target, width, height, radius = sys.argv[1:]
size = (int(width), int(height))
with Image.open(source) as original:
    photo = ImageOps.fit(ImageOps.exif_transpose(original).convert("RGB"), size)
mask = Image.new("L", size)
ImageDraw.Draw(mask).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), int(radius), fill=255)
photo.putalpha(mask)
photo.save(target)
