"""Leaded stained glass for the door under the Lilies windows: an Art Nouveau
lily in a pointed frame, whiplash stems, a border of small squares. Strong lead
lines and a few calm colour fields so it stays tidy at street distance.
Writes ../lily_transom.png (the alpha is unused; colour = light through the glass)."""
import math, os, random
from PIL import Image, ImageDraw, ImageFilter

W, H = 680, 760          # the transom is 0.34 x 0.38 m
S = 2                    # supersample
im = Image.new('RGB', (W * S, H * S)); d = ImageDraw.Draw(im)
rnd = random.Random(7)
P = lambda x, y: (x * S, y * S)

amber = (236, 168, 70); honey = (250, 208, 120); cream = (252, 236, 196)
leaf = (88, 150, 92); leaf2 = (124, 178, 104); rose = (214, 84, 70); plum = (130, 62, 92); sky = (120, 170, 196)
LEAD = (26, 22, 20)

def tint(c, k=14):   # glass is never one flat colour: a slight mottle per piece
    j = rnd.randint(-k, k); return tuple(max(0, min(255, v + j)) for v in c)

def poly(pts, col, lw=7):
    d.polygon([P(*p) for p in pts], fill=tint(col), outline=None)
    d.line([P(*p) for p in pts + [pts[0]]], fill=LEAD, width=lw * S, joint='curve')

# background: pale cream field in a quarry grid
for y in range(0, H, 76):
    for x in range(0, W, 68):
        poly([(x, y), (x + 68, y), (x + 68, y + 76), (x, y + 76)], cream, 4)
# border of small squares, amber and sky alternating
bw = 40
for x in range(0, W, bw):
    for y0 in (0, H - bw):
        poly([(x, y0), (x + bw, y0), (x + bw, y0 + bw), (x, y0 + bw)], (amber, sky)[(x // bw) % 2], 5)
for y in range(bw, H - bw, bw):
    for x0 in (0, W - bw):
        poly([(x0, y), (x0 + bw, y), (x0 + bw, y + bw), (x0, y + bw)], (amber, sky)[(y // bw) % 2], 5)
# pointed (lancet) inner frame in honey
cx = W / 2
arch = [(bw + 30, H - bw - 30), (bw + 30, 330)]
for i in range(0, 21):
    a = math.pi * i / 20; arch.append((cx - (cx - bw - 30) * math.cos(a), 330 - 230 * math.sin(a) ** 0.8))
arch += [(W - bw - 30, 330), (W - bw - 30, H - bw - 30)]
# outside the arch: a diamond lattice in pale blue; inside it stays cream quarries
from PIL import ImageChops
dia = Image.new('RGB', im.size); dd = ImageDraw.Draw(dia)
for j in range(-2, 20):
    for i in range(-2, 16):
        x = i * 56 + (28 if j % 2 else 0); y = j * 40
        pts = [(x, y - 40), (x + 28, y), (x, y + 40), (x - 28, y)]
        dd.polygon([P(*q) for q in pts], fill=tint((178, 206, 214), 12)); dd.line([P(*q) for q in pts + [pts[0]]], fill=LEAD, width=4 * S)
mask = Image.new('L', im.size, 0); md = ImageDraw.Draw(mask)
md.rectangle([P(bw, bw), P(W - bw, H - bw)], fill=255)
md.polygon([P(*q) for q in arch + [(W - bw - 30, H - bw), (bw + 30, H - bw)]], fill=0)
md.rectangle([P(bw, 330), P(bw + 30, H - bw)], fill=0); md.rectangle([P(W - bw - 30, 330), P(W - bw, H - bw)], fill=0)
im.paste(dia, (0, 0), mask); d = ImageDraw.Draw(im)
d.line([P(*p) for p in arch], fill=LEAD, width=12 * S, joint='curve')

def bez(p0, p1, p2, p3, n=24):
    out = []
    for i in range(n + 1):
        t = i / n; u = 1 - t
        out.append((u**3*p0[0]+3*u*u*t*p1[0]+3*u*t*t*p2[0]+t**3*p3[0], u**3*p0[1]+3*u*u*t*p1[1]+3*u*t*t*p2[1]+t**3*p3[1]))
    return out

# whiplash stems and two long leaves
stem = bez((cx, H - bw - 30), (cx - 30, 560), (cx + 40, 420), (cx, 300))
d.line([P(*p) for p in stem], fill=LEAD, width=16 * S, joint='curve')
d.line([P(*p) for p in stem], fill=leaf, width=8 * S, joint='curve')
for sg in (-1, 1):
    a = bez((cx, 640), (cx + sg * 120, 600), (cx + sg * 210, 470), (cx + sg * 150, 360))
    b = bez((cx + sg * 150, 360), (cx + sg * 130, 470), (cx + sg * 60, 560), (cx, 640))
    poly(a + b, leaf if sg < 0 else leaf2, 8)
    # a vein
    d.line([P(*p) for p in bez((cx, 640), (cx + sg * 90, 580), (cx + sg * 150, 470), (cx + sg * 150, 360))], fill=LEAD, width=4 * S)
    # side buds
    poly([(cx + sg * 30, 470), (cx + sg * 80, 430), (cx + sg * 95, 380), (cx + sg * 55, 410)], rose, 6)

# the lily: six petals, three back (plum) and three front (rose), recurved tips
fc = (cx, 250)
def petal(ang, L, wdt, col):
    ca, sa = math.cos(ang), math.sin(ang)
    T = lambda u, v: (fc[0] + u * ca - v * sa, fc[1] + u * sa + v * ca)
    side1 = bez(T(0, 0), T(L * 0.3, wdt), T(L * 0.75, wdt * 0.9), T(L, wdt * 0.15))
    tip = [T(L * 1.08, -wdt * 0.25)]
    side2 = bez(T(L * 0.95, -wdt * 0.35), T(L * 0.7, -wdt * 0.8), T(L * 0.3, -wdt * 0.9), T(0, 0))
    poly(side1 + tip + side2, col, 8)
    d.line([P(*T(L * 0.12, 0)), P(*T(L * 0.85, 0))], fill=LEAD, width=4 * S)
for a_ in (-0.55, 0.55): petal(-math.pi / 2 + a_, 150, 44, plum)
for a_ in (-1.15, 0.0, 1.15): petal(-math.pi / 2 + a_, 168, 50, rose)
# stamens
for k_ in range(6):
    a = -math.pi / 2 + (k_ - 2.5) * 0.26
    e = (fc[0] + 120 * math.cos(a), fc[1] + 120 * math.sin(a))
    d.line([P(*fc), P(*e)], fill=LEAD, width=4 * S)
    d.ellipse([P(e[0] - 10, e[1] - 7), P(e[0] + 10, e[1] + 7)], fill=amber, outline=LEAD, width=3 * S)
# centre jewel
d.ellipse([P(fc[0] - 22, fc[1] - 22), P(fc[0] + 22, fc[1] + 22)], fill=honey, outline=LEAD, width=6 * S)
# outer frame lead
d.rectangle([P(0, 0), P(W - 1, H - 1)], outline=LEAD, width=10 * S)

im = im.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.4))
im.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lily_transom.png'))
print('ok')
