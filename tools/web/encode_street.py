"""Encode the street renders for the web, in four widths.

AVIF: 10-bit, full 4:4:4 colour, BT.709, full range, quality 92 (avifenc).
The 8-bit 4:2:0 default smeared the brick and leaves and broke the dark sky
into blocks. WebP (quality 94) is the fallback for browsers without AVIF.
Each size is downscaled from the full render with Lanczos, so a screen gets
an image already filtered for its size instead of the GPU skipping pixels.

usage: python3 tools/web/encode_street.py <canal_master.png> <canal-off_master.png>
"""
import subprocess, sys, tempfile, os
from PIL import Image

OUT = 'public/canal'
WIDTHS = {2800: '', 2100: '-2100', 1400: '-1400', 1050: '-1050'}

def encode(src: Image.Image, name: str):
    for w, sfx in WIDTHS.items():
        im = src if src.width == w else src.resize((w, round(src.height * w / src.width)), Image.LANCZOS)
        with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as t:
            im.save(t.name)
        subprocess.run(['avifenc', '-d', '10', '-y', '444', '--cicp', '1/13/1', '-r', 'full', '-q', '92',
                        '-s', '4', '-j', 'all', '--ignore-icc', t.name, f'{OUT}/{name}{sfx}.avif'], check=True, capture_output=True)
        os.unlink(t.name)
        im.save(f'{OUT}/{name}{sfx}.webp', quality=94, method=6)
        print(name + sfx, w, os.path.getsize(f'{OUT}/{name}{sfx}.avif') // 1024, 'KB avif,',
              os.path.getsize(f'{OUT}/{name}{sfx}.webp') // 1024, 'KB webp')

encode(Image.open(sys.argv[1]).convert('RGB'), 'canal')
encode(Image.open(sys.argv[2]).convert('RGB'), 'canal-off')

# The window close-up stills (public/windows/<zone>/<zone>.avif/.webp) use the
# same AVIF settings at quality 90, and WebP quality 92, from their 2400x1800 renders.
