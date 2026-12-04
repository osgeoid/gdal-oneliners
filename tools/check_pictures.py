"""How every picture stored in the notebooks looks on a white page: share of transparent pixels, and contrast with the page."""
import base64, glob, io, json, re, sys
import numpy as np
from PIL import Image
for p in sorted(glob.glob('en/*.ipynb')):
    for c in json.load(open(p, encoding='utf8'))['cells']:
        for o in c.get('outputs', []):
            b = o.get('data', {}).get('image/png') or o.get('data', {}).get('image/jpeg')
            if not b: continue
            i = Image.open(io.BytesIO(base64.b64decode(''.join(b)))); a = np.array(i.convert('RGBA')); clear = (a[..., 3] < 128).mean()
            page = a[..., :3] * (a[..., 3:] / 255.) + 255 * (1 - a[..., 3:] / 255.); dark = (page.mean(-1) < 225).mean()
            name = re.search(r'(?:show|preview)\("([^"]+)"', ''.join(c['source']))
            if clear > 0.0005 or dark < 0.05: print(f"{p[3:5]} {name.group(1) if name else '?':18} transparent {clear:6.2%}  not white {dark:6.1%}  {i.size}")
