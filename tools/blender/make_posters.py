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



# ---------------------------------------------------------------- posters that hint at the projects
# (each writes over one of the generic posters' file names, so the wall layout stays the same)

def pipe_robots():          # big pink spot: the pipe-exploring robots
    im, d = paper((236, 226, 200))
    d.rectangle((0, 0, W, 250), fill=(36, 52, 66))
    centred(d, 40, 'WHAT\u2019S DOWN', font(SANS_B, 62), (240, 200, 90))
    centred(d, 124, 'THERE?', font(SANS_B, 100), (240, 236, 226))
    # a cut-away of branching pipes under the street
    pipe = (110, 120, 124); inner = (64, 70, 76)
    for seg_ in [((60, 360), (540, 360)), ((200, 360), (200, 620)), ((200, 620), (520, 620)), ((420, 360), (420, 520)), ((420, 520), (560, 520))]:
        d.line(seg_, fill=pipe, width=56); d.line(seg_, fill=inner, width=40)
    d.rectangle((40, 290, 90, 360), fill=pipe); d.rectangle((50, 290, 80, 345), fill=inner)   # the one opening
    # dotted path out and back, and two little robots
    for a, b in [((70, 360), (200, 360)), ((200, 360), (200, 620)), ((200, 620), (470, 620)), ((200, 360), (420, 360)), ((420, 360), (420, 520)), ((420, 520), (520, 520))]:
        n = int(math.dist(a, b) // 22)
        for k in range(n):
            x = a[0] + (b[0] - a[0]) * k / max(1, n); y = a[1] + (b[1] - a[1]) * k / max(1, n)
            d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(240, 200, 90))
    for (x, y) in ((470, 620), (520, 520)):
        d.rounded_rectangle((x - 22, y - 13, x + 22, y + 11), 6, fill=(220, 90, 60))
        d.ellipse((x - 18, y + 4, x - 6, y + 16), fill=(30, 30, 30)); d.ellipse((x + 6, y + 4, x + 18, y + 16), fill=(30, 30, 30))
        d.ellipse((x + 14, y - 8, x + 24, y + 2), fill=(250, 240, 180))
    f = font(SANS, 30)
    for k, line in enumerate(['little robots go in one opening,', 'explore every branch alone,', 'come back with a map + video']):
        centred(d, 680 + k * 42, line, f, (36, 52, 66))
    finish(im, 'p_gig', 0.18)


def lost_robot():           # lost cat -> a robot that will find its own way back
    im, d = paper((240, 238, 230))
    centred(d, 44, 'LOST ROBOT?', font(SANS_B, 70), (20, 20, 20))
    d.rectangle((90, 170, 510, 500), fill=(150, 150, 146))
    d.ellipse((200, 270, 400, 470), fill=(110, 110, 106))   # a drain cover
    for k in range(5):
        d.line([(225, 300 + k * 34), (375, 300 + k * 34)], fill=(70, 70, 68), width=10)
    d.rounded_rectangle((250, 205, 350, 255), 12, fill=(60, 60, 58))
    d.ellipse((330, 215, 346, 231), fill=(200, 200, 120))
    f = font(SANS, 30)
    for k, line in enumerate(['Small, four wheels, one camera.', 'Last seen going down the drain.', 'Don\u2019t worry \u2014 it maps every', 'branch and finds its own', 'way back out.']):
        centred(d, 530 + k * 40, line, f, (30, 30, 30))
    for k in range(8):
        x = 18 + k * 71
        if k in (1, 6): continue
        d.line([(x, 742), (x, 850)], fill=(120, 120, 120), width=1)
        tab = Image.new('RGBA', (100, 30), (0, 0, 0, 0)); td = ImageDraw.Draw(tab)
        td.text((4, 4), 'it\u2019s fine', font=font(SANS, 20), fill=(30, 30, 30))
        im.paste(tab.rotate(90, expand=True), (x + 20, 745), tab.rotate(90, expand=True))
    finish(im, 'p_lostcat', 0.1)


def food_drive():           # flea market -> the donation drives / Squirrels & Seeds
    im, d = paper((246, 212, 92))
    for k in range(14):
        x, y = R.randint(-40, W), R.randint(-40, H)
        d.ellipse((x, y, x + 80, y + 80), fill=(240, 186, 60))
    centred(d, 60, 'FOOD', font(SANS_B, 150), (150, 70, 30))
    centred(d, 220, 'DRIVE', font(SANS_B, 110), (40, 70, 120))
    # an acorn
    d.ellipse((240, 420, 360, 560), fill=(150, 90, 40)); d.chord((228, 380, 372, 470), 180, 360, fill=(100, 64, 30))
    d.rectangle((228, 424, 372, 440), fill=(100, 64, 30)); d.line([(300, 384), (310, 356)], fill=(100, 64, 30), width=10)
    f2 = font(SANS, 32)
    for k, line in enumerate(['tins \u00b7 rice \u00b7 pasta \u00b7 warm socks', 'drop off at the bakery', 'every bit gets counted']):
        centred(d, 600 + k * 50, line, f2, (50, 40, 30))
    finish(im, 'p_flea', 0.2)


def asl():                  # choir -> Signwise
    im, d = paper((214, 226, 218))
    centred(d, 60, 'LEARN THE', font(SANS_B, 60), (40, 70, 60))
    centred(d, 140, 'ASL', font(SERIF_B, 150), (40, 70, 60))
    centred(d, 310, 'ALPHABET', font(SANS_B, 60), (40, 70, 60))
    # a raised hand (the letter B): palm and four straight fingers, thumb folded
    c = (40, 50, 44)
    d.rounded_rectangle((220, 520, 380, 650), 30, fill=c)
    for k in range(4):
        d.rounded_rectangle((224 + k * 39, 400 + (8 if k in (0, 3) else 0), 258 + k * 39, 540), 16, fill=c)
    d.rounded_rectangle((250, 560, 350, 590), 14, fill=(214, 226, 218))
    f = font(SANS, 32)
    for k, line in enumerate(['practice with a webcam coach', 'fingerspelling meetup \u00b7 all levels']):
        centred(d, 690 + k * 50, line, f, (40, 50, 44))
    finish(im, 'p_choir', 0.18)


def drones():               # bike repair -> the drone team
    im, d = paper((40, 40, 40))
    y0 = 450; col = (232, 200, 70)
    d.line([(170, y0 - 90), (430, y0 + 90)], fill=col, width=14); d.line([(170, y0 + 90), (430, y0 - 90)], fill=col, width=14)
    for (x, y) in ((170, y0 - 90), (430, y0 + 90), (170, y0 + 90), (430, y0 - 90)):
        d.ellipse((x - 70, y - 16, x + 70, y + 16), outline=col, width=5); d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=col)
    d.rounded_rectangle((260, y0 - 34, 340, y0 + 34), 10, fill=col)
    centred(d, 50, 'DRONE', font(SANS_B, 130), (240, 236, 226))
    centred(d, 200, 'TEAM', font(SANS_B, 70), col)
    f = font(SANS, 32)
    for k, line in enumerate(['vision \u00b7 autonomy \u00b7 geolocation', 'no experience needed', 'test flights on Saturdays']):
        centred(d, 640 + k * 50, line, f, (230, 226, 216))
    finish(im, 'p_bikes', 0.22)


def forest():               # open-air film -> forest loss from satellites
    im, d = paper((46, 78, 52))
    d.rectangle((40, 40, W - 40, H - 40), outline=(226, 214, 170), width=6)
    centred(d, 80, 'WHERE DID', font(SANS_B, 58), (226, 214, 170))
    centred(d, 150, 'THE TREES GO?', font(SERIF_B, 50), (226, 214, 170))
    # two satellite tiles side by side: full canopy, then cleared patches
    for k, cleared in enumerate((False, True)):
        x0 = 80 + k * 230
        d.rectangle((x0, 280, x0 + 210, 490), fill=(40, 96, 50))
        rr = random.Random(3)
        for j in range(60):
            x, y = x0 + rr.randint(0, 190), 280 + rr.randint(0, 190)
            d.ellipse((x, y, x + 22, y + 22), fill=(30, 120, 54))
        if cleared:
            d.polygon([(x0 + 30, 300), (x0 + 120, 320), (x0 + 100, 420), (x0 + 20, 400)], fill=(150, 120, 80))
            d.rectangle((x0 + 120, 400, x0 + 200, 480), fill=(160, 130, 90))
            d.rectangle((x0 + 26, 296, x0 + 124, 424), outline=(230, 70, 60), width=4)
    f = font(SANS_B, 30); d.text((150, 500), '2018', font=f, fill=(226, 214, 170)); d.text((380, 500), '2025', font=f, fill=(226, 214, 170))
    f = font(SANS, 32)
    for k, line in enumerate(['satellite map night', '+ tree planting', 'bring gloves']):
        centred(d, 620 + k * 50, line, f, (226, 214, 170))
    finish(im, 'p_film', 0.2)


def hack_day():             # jazz night -> build-it-in-a-day
    im, d = paper((30, 34, 52))
    for k in range(0, H, 28):
        d.line([(0, k), (W, k)], fill=(38, 44, 66), width=2)
    centred(d, 80, 'BUILD IT', font(SANS_B, 110), (232, 196, 120))
    centred(d, 210, 'IN A DAY', font(SANS_B, 80), (236, 228, 210))
    d.rounded_rectangle((150, 380, 450, 590), 14, outline=(232, 196, 120), width=8)   # a laptop
    d.polygon([(110, 600), (490, 600), (520, 640), (80, 640)], fill=(232, 196, 120))
    f = font(MONO, 30)
    for k, line in enumerate(['> idea', '> prototype', '> ship it_']):
        d.text((180, 410 + k * 50), line, font=f, fill=(150, 220, 160))
    centred(d, 700, 'CASE COMPETITION', font(SANS_B, 44), (232, 196, 120))
    centred(d, 770, 'teams of four \u00b7 snacks provided', font(SANS, 26), (190, 190, 205))
    finish(im, 'p_jazz', 0.22)

for f_ in (hack_day, lost_robot, food_drive, soup, asl, drones, forest, pipe_robots, housing, feedback_sheet):
    f_()
print('posters in', OUT, sorted(os.listdir(OUT)))
