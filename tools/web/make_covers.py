"""Card covers for projects without a photo yet: a crop of each project's
window from its close-up still. Run from the repo root:
    python3 tools/web/make_covers.py
Writes public/projects/covers/<project-id>.webp (800x500)."""
import json, os
from PIL import Image

ZONES = {
    'shop': ['squirrels-and-seeds'],
    'design': ['warg', 'medtechresolve', 'wrl'],
    'firsts': ['forest-loss', 'physics-engine', 'signwise'],
    'swarm': ['pipe-swarm'],
    'robot': ['brita-robot'],
    'watif': ['watif'],
    'lilies': ['lily-and-rain', None, 'lily-and-fire'],
    'community': ['community', 'wusa'],
}
OUT = 'public/projects/covers'
os.makedirs(OUT, exist_ok=True)
for zone, ids in ZONES.items():
    meta = json.load(open(f'public/windows/{zone}/closeup.json'))
    im = Image.open(f'public/windows/{zone}/{zone}.webp').convert('RGB')
    W, H = im.size
    for pane, pid in zip(meta.get('panes') or [meta['pane']], ids):
        if not pid:
            continue
        tl, tr, bl = pane['tl'], pane['tr'], pane['bl']
        br = [tr[0] + bl[0] - tl[0], tr[1] + bl[1] - tl[1]]
        xs = [p[0] * W for p in (tl, tr, bl, br)]; ys = [p[1] * H for p in (tl, tr, bl, br)]
        cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        h = (max(ys) - min(ys)) * 1.55
        w = max(h * 1.6, (max(xs) - min(xs)) * 1.7)
        w = min(w, W, H * 1.6)
        h = w / 1.6
        cy += h * 0.06  # a little more sill than lintel
        x0 = min(max(cx - w / 2, 0), W - w); y0 = min(max(cy - h / 2, 0), H - h)
        im.crop((round(x0), round(y0), round(x0 + w), round(y0 + h))).resize((800, 500), Image.LANCZOS).save(f'{OUT}/{pid}.webp', quality=80, method=6)
        print(pid)
