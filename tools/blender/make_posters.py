"""Draw the street's paper: old community posters for the bakery's canal wall
and the WUSA committee member's feedback sheet. Plain Python + Pillow (run
with the system python, not Blender's); writes PNGs into concepts/poster_art,
which the Blender scripts load as image textures.

    python3 tools/blender/make_posters.py [handwriting.ttf]

Everything here is invented and generic: no names, numbers or addresses.
"""
import os, sys, random, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = os.path.join(os.path.dirname(__file__), 'concepts', 'poster_art')
os.makedirs(OUT, exist_ok=True)
F = '/usr/share/fonts/truetype/'
SANS_B = F + 'dejavu/DejaVuSans-Bold.ttf'
SANS = F + 'dejavu/DejaVuSans.ttf'
SERIF_B = F + 'dejavu/DejaVuSerif-Bold.ttf'
COND = F + 'liberation/LiberationSansNarrow-Bold.ttf' if os.path.exists(F + 'liberation/LiberationSansNarrow-Bold.ttf') else SANS_B
MONO = F + 'dejavu/DejaVuSansMono-Bold.ttf'
HAND = sys.argv[1] if len(sys.argv) > 1 else SANS
W, H = 600, 850
R = random.Random(7)


def font(path, size):
    return ImageFont.truetype(path, size)


def centred(d, y, text, f, fill, w=W):
    tw = d.textlength(text, font=f)
    d.text(((w - tw) / 2, y), text, font=f, fill=fill)


def paper(col=(236, 228, 210)):
    im = Image.new('RGB', (W, H), col)
    return im, ImageDraw.Draw(im)


def finish(im, name, fade=0.15):
    # cheap print: a little ink spread, then fade towards the paper
    im = im.filter(ImageFilter.GaussianBlur(0.6))
    if fade:
        im = Image.blend(im, Image.new('RGB', im.size, (226, 216, 196)), fade)
    im.save(os.path.join(OUT, name + '.png'))


def jazz():
    im, d = paper((30, 34, 52))
    for k in range(9):   # spotlight rays
        a0 = -1.9 + k * 0.17
        d.polygon([(W / 2, H * 0.62), (W / 2 + math.cos(a0) * 900, H * 0.62 + math.sin(a0) * 900),
                   (W / 2 + math.cos(a0 + 0.07) * 900, H * 0.62 + math.sin(a0 + 0.07) * 900)], fill=(52, 58, 84))
    d.ellipse((150, 420, 450, 720), fill=(218, 160, 64))
    # a saxophone: a curved body and a bell
    d.line([(330, 330), (290, 560), (300, 640), (360, 650), (390, 590)], fill=(30, 34, 52), width=34, joint='curve')
    d.ellipse((360, 545, 440, 625), fill=(30, 34, 52))
    centred(d, 70, 'JAZZ', font(SERIF_B, 170), (232, 196, 120))
    centred(d, 250, 'NIGHT', font(SANS_B, 64), (236, 228, 210))
    centred(d, 740, 'FRIDAYS  ·  9 PM', font(SANS_B, 40), (232, 196, 120))
    centred(d, 795, 'by the canal  ·  pay what you can', font(SANS, 24), (190, 190, 205))
    finish(im, 'p_jazz', 0.22)


def lost_cat():
    im, d = paper((240, 238, 230))
    centred(d, 40, 'LOST CAT', font(SANS_B, 96), (20, 20, 20))
    # a photocopied photo of a cat: grey block, darker cat shape
    d.rectangle((90, 170, 510, 500), fill=(150, 150, 146))
    d.ellipse((190, 260, 410, 470), fill=(60, 60, 58))
    d.ellipse((250, 200, 350, 300), fill=(60, 60, 58))
    d.polygon([(258, 230), (270, 172), (296, 214)], fill=(60, 60, 58))
    d.polygon([(342, 230), (330, 172), (304, 214)], fill=(60, 60, 58))
    d.line([(400, 430), (470, 360), (480, 300)], fill=(60, 60, 58), width=24, joint='curve')
    d.ellipse((278, 238, 292, 252), fill=(200, 200, 120)); d.ellipse((310, 238, 324, 252), fill=(200, 200, 120))
    f = font(SANS, 30)
    for k, line in enumerate(['Answers to "Biscuit".', 'Grey tabby, very friendly,', 'loves the bakery steps.', 'If you see him, tell the', 'bakery — they know us.']):
        centred(d, 530 + k * 40, line, f, (30, 30, 30))
    for k in range(8):   # tear-off tabs, a couple already taken
        x = 18 + k * 71
        if k in (2, 5): continue
        d.line([(x, 742), (x, 850)], fill=(120, 120, 120), width=1)
        tab = Image.new('RGBA', (100, 30), (0, 0, 0, 0)); td = ImageDraw.Draw(tab)
        td.text((4, 4), 'Biscuit!', font=font(SANS, 20), fill=(30, 30, 30))
        im.paste(tab.rotate(90, expand=True), (x + 20, 745), tab.rotate(90, expand=True))
    finish(im, 'p_lostcat', 0.1)


def flea():
    im, d = paper((246, 212, 92))
    for k in range(14):
        x, y = R.randint(-40, W), R.randint(-40, H)
        d.ellipse((x, y, x + 80, y + 80), fill=(240, 186, 60))
    centred(d, 60, 'FLEA', font(SANS_B, 150), (180, 48, 40))
    centred(d, 220, 'MARKET', font(SANS_B, 92), (40, 70, 120))
    d.rectangle((60, 360, 540, 370), fill=(40, 40, 40))
    f = font(SANS_B, 44)
    centred(d, 400, 'SUNDAY  10 – 4', f, (40, 40, 40))
    f2 = font(SANS, 32)
    for k, line in enumerate(['books · records · lamps', 'chairs · bikes · plants', 'bring a table, bring a friend']):
        centred(d, 490 + k * 50, line, f2, (50, 40, 30))
    centred(d, 700, 'ON THE BRIDGE', font(SANS_B, 56), (180, 48, 40))
    finish(im, 'p_flea', 0.2)


def soup():
    im, d = paper((232, 224, 200))
    d.rectangle((0, 0, W, 230), fill=(152, 54, 38))
    centred(d, 40, 'FREE SOUP', font(SANS_B, 92), (246, 232, 206))
    centred(d, 150, 'every Thursday · 6 pm', font(SANS, 36), (246, 232, 206))
    # a bowl with steam
    d.chord((150, 330, 450, 560), 0, 180, fill=(70, 96, 120))
    d.rectangle((150, 440, 450, 446), fill=(200, 90, 50))
    for k in range(3):
        x = 230 + k * 70
        d.line([(x, 420), (x - 18, 380), (x + 8, 340), (x - 10, 300)], fill=(120, 110, 100), width=8, joint='curve')
    f = font(SANS, 34)
    for k, line in enumerate(['at the bakery, round the back', 'everyone welcome', 'no need to sign up']):
        centred(d, 600 + k * 52, line, f, (50, 40, 30))
    finish(im, 'p_soup', 0.15)


def choir():
    im, d = paper((214, 226, 218))
    for k in range(5):
        d.line([(40, 300 + k * 24), (560, 300 + k * 24)], fill=(60, 80, 70), width=3)
    for k, (x, y) in enumerate([(110, 324), (200, 300), (290, 348), (380, 276), (470, 324)]):
        d.ellipse((x - 18, y - 13, x + 18, y + 13), fill=(30, 40, 36))
        d.line([(x + 16, y), (x + 16, y - 90)], fill=(30, 40, 36), width=6)
    centred(d, 60, 'COMMUNITY', font(SANS_B, 70), (40, 70, 60))
    centred(d, 150, 'CHOIR', font(SERIF_B, 110), (40, 70, 60))
    f = font(SANS, 34)
    for k, line in enumerate(['all voices welcome', 'no auditions, no experience', 'Tuesdays, 7:30']):
        centred(d, 470 + k * 56, line, f, (40, 50, 44))
    centred(d, 700, '♪  come sing with us  ♪', font(SANS_B, 36), (120, 60, 50))
    finish(im, 'p_choir', 0.18)


def bikes():
    im, d = paper((40, 40, 40))
    for cx in (190, 410):
        d.ellipse((cx - 110, 360, cx + 110, 580), outline=(232, 200, 70), width=14)
        for k in range(12):
            a = k / 12 * 2 * math.pi
            d.line([(cx, 470), (cx + math.cos(a) * 100, 470 + math.sin(a) * 100)], fill=(232, 200, 70), width=3)
    d.line([(190, 470), (290, 360), (410, 470), (300, 470), (190, 470)], fill=(232, 200, 70), width=12)
    d.line([(290, 360), (270, 320)], fill=(232, 200, 70), width=10)
    centred(d, 50, 'BIKE', font(SANS_B, 130), (240, 236, 226))
    centred(d, 200, 'REPAIR CAFÉ', font(SANS_B, 60), (232, 200, 70))
    f = font(SANS, 32)
    for k, line in enumerate(['bring it broken, ride it home', 'tools & tea provided', 'first Saturday of the month']):
        centred(d, 640 + k * 50, line, f, (230, 226, 216))
    finish(im, 'p_bikes', 0.22)


def film():
    im, d = paper((120, 36, 40))
    d.rectangle((40, 40, W - 40, H - 40), outline=(236, 214, 170), width=6)
    centred(d, 90, 'OPEN-AIR', font(SANS_B, 60), (236, 214, 170))
    centred(d, 170, 'FILM', font(SERIF_B, 190), (236, 214, 170))
    # a film strip
    d.rectangle((60, 430, 540, 560), fill=(26, 20, 20))
    for k in range(12):
        d.rectangle((70 + k * 40, 440, 90 + k * 40, 452), fill=(236, 214, 170))
        d.rectangle((70 + k * 40, 538, 90 + k * 40, 550), fill=(236, 214, 170))
    for k in range(4):
        d.rectangle((80 + k * 118, 462, 180 + k * 118, 528), fill=(90 + k * 20, 80, 70))
    f = font(SANS, 34)
    for k, line in enumerate(['on the wall by the water', 'bring a blanket', 'saturdays at dusk']):
        centred(d, 610 + k * 50, line, f, (236, 214, 170))
    finish(im, 'p_film', 0.2)


def gig():
    im, d = paper((236, 120, 150))
    for k in range(0, W, 40):
        d.line([(k, 0), (k + 300, H)], fill=(230, 104, 136), width=14)
    centred(d, 70, 'THE', font(SANS_B, 60), (30, 30, 60))
    centred(d, 140, 'LOW', font(SANS_B, 170), (30, 30, 60))
    centred(d, 320, 'TIDES', font(SANS_B, 140), (250, 244, 230))
    centred(d, 520, '+ SUPPORT', font(MONO, 40), (30, 30, 60))
    centred(d, 620, 'LIVE · LATE · LOUD', font(SANS_B, 46), (30, 30, 60))
    finish(im, 'p_gig', 0.25)


def housing():
    im, d = paper((244, 242, 236))
    d.rectangle((0, 0, W, 120), fill=(40, 70, 110))
    centred(d, 30, 'RENTING?', font(SANS_B, 64), (244, 242, 236))
    f = font(SANS_B, 46)
    centred(d, 170, 'Know your rights', f, (40, 70, 110))
    f2 = font(SANS, 30)
    for k, line in enumerate(['free drop-in for students', 'leases · deposits · repairs', 'bring your questions', 'and your lease if you can']):
        centred(d, 270 + k * 48, line, f2, (40, 40, 40))
    # a little house
    d.polygon([(220, 560), (300, 490), (380, 560)], fill=(40, 70, 110))
    d.rectangle((236, 560, 364, 660), fill=(40, 70, 110))
    d.rectangle((285, 600, 315, 660), fill=(244, 242, 236))
    centred(d, 700, 'WEDNESDAYS · 5 – 7', font(SANS_B, 40), (40, 40, 40))
    finish(im, 'p_housing', 0.12)


def feedback_sheet():
    """The committee member's notes: a printed form with handwriting on it."""
    w, h = 700, 990
    im = Image.new('RGB', (w, h), (246, 244, 238)); d = ImageDraw.Draw(im)
    d.text((50, 40), 'Student feedback', font=font(SANS_B, 46), fill=(30, 30, 34))
    d.text((50, 102), 'Advocacy committee · notes', font=font(SANS, 24), fill=(90, 90, 96))
    d.line([(50, 145), (w - 50, 145)], fill=(40, 40, 44), width=3)
    for k in range(17):
        d.line([(50, 210 + k * 44), (w - 50, 210 + k * 44)], fill=(170, 190, 210), width=2)
    d.line([(110, 160), (110, h - 40)], fill=(220, 150, 150), width=2)
    hf = font(HAND, 30); ink = (28, 44, 110)
    notes = ['rent went up again — 2nd yr', 'no quiet study space in exams', 'library closes too early', 'co-op fees: what are they for?',
             '', '→ bring to next council mtg', '→ ask about late-night space', '', 'follow up next week ✓']
    for k, t in enumerate(notes):
        if t: d.text((122, 172 + k * 44), t, font=hf, fill=ink)
    im = im.filter(ImageFilter.GaussianBlur(0.5))
    im.save(os.path.join(OUT, 'form.png'))


for f_ in (jazz, lost_cat, flea, soup, choir, bikes, film, gig, housing, feedback_sheet):
    f_()
print('posters in', OUT, sorted(os.listdir(OUT)))
