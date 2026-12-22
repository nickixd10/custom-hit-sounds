#!/usr/bin/env python3
"""Renders the picture of every sound with Blender (pip install bpy pillow).

  python render.py            all pictures that do not exist yet
  python render.py ding coin  only these

The pictures end up in src/main/resources/assets/customhitsounds/pictures/<id>.jpg.
"""
import os
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit
from scenes import SCENES
from PIL import Image, ImageChops, ImageEnhance, ImageFilter

OUT = os.environ.get('PICTURES') or os.path.join(HERE, '../../src/main/resources/assets/customhitsounds/pictures')
FONT = os.environ.get('PICTURE_FONT')


def finish(source, target):
    """Bright parts shine a little, then it is stored as a small JPEG."""
    im = Image.open(source).convert('RGB')
    bright = im.point(lambda v: max(0, v - 168) * 2)
    for radius, amount in ((5, .5), (22, .55)):
        halo = bright.filter(ImageFilter.GaussianBlur(radius)).point(lambda v: round(v * amount))
        im = ImageChops.screen(im, halo)
    im = ImageEnhance.Color(im).enhance(1.2)
    im.save(target, quality=86, optimize=True, progressive=False, subsampling=0)


def main():
    os.makedirs(OUT, exist_ok=True)
    names = sys.argv[1:] or [n for n in SCENES if not os.path.exists(f'{OUT}/{n}.jpg')]
    for name in names:
        start = time.time()
        kit.reset()
        if FONT:
            kit.use_font(FONT)
        try:
            SCENES[name]()
            with tempfile.TemporaryDirectory() as tmp:
                kit.render(tmp + '/picture.png')
                finish(tmp + '/picture.png', f'{OUT}/{name}.jpg')
            print(f'## {name} {time.time() - start:.1f} s', flush=True)
        except Exception as e:
            print(f'## {name} FAILED: {type(e).__name__}: {e}', flush=True)


if __name__ == '__main__':
    main()
