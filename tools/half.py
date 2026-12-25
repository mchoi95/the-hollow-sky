"""half-size copies of the big textures, for phones, which draw them at half size anyway: python tools/half.py   (needs Pillow)"""
import glob, os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
def half(f):
    im = Image.open(f); w, h = im.size[0] // 2, im.size[1] // 2; out = os.path.join(os.path.dirname(f), 's', os.path.basename(f)); os.makedirs(os.path.dirname(out), exist_ok=True)
    # each channel by itself: alpha is a height here, not a transparency, and must not bleed into the colour
    im = Image.merge(im.mode, [c.resize((w, h), Image.LANCZOS) for c in im.split()]); im.save(out, quality=84 if f.endswith(('_n.webp', '_nra.webp', '_normal.webp')) else 74, alpha_quality=60, method=6, exact=True); return os.path.getsize(f), os.path.getsize(out)
if __name__ == '__main__':
    fs = [f for d in ('nature/terrain', 'places/materials') for f in glob.glob(f'public/assets/{d}/*.webp')] + glob.glob('public/assets/creatures/hoarback_[an].webp')
    with ThreadPoolExecutor(2) as ex: r = list(ex.map(half, sorted(fs)))
    print(len(fs), 'files', round(sum(a for a, _ in r) / 1e6, 2), 'MB ->', round(sum(b for _, b in r) / 1e6, 2), 'MB')
