"""WatIf's planner screen for the laptop on the sill: four years side by
side, each with its fall and winter terms, courses as coloured chips, a
"what if" switch, and a progress bar towards graduation. Big, simple type
so it still reads at close-up size."""
from PIL import Image, ImageDraw, ImageFont
import sys
W, H = 1280, 800
F = '/usr/share/fonts/opentype/inter/Inter-%s.otf'
f = lambda w, s: ImageFont.truetype(F % w, s)
im = Image.new('RGB', (W, H), (246, 242, 234)); d = ImageDraw.Draw(im)
# top bar
d.rectangle((0, 0, W, 84), fill=(28, 30, 40))
d.text((40, 20), 'WatIf', font=f('Bold', 40), fill=(250, 204, 70))
d.text((190, 32), 'plan your degree, year by year', font=f('Medium', 24), fill=(210, 212, 220))
d.rounded_rectangle((W - 330, 20, W - 40, 64), 22, fill=(250, 204, 70))
d.text((W - 312, 28), 'what if I switch?', font=f('SemiBold', 24), fill=(28, 30, 40))
cols = [(232, 116, 97), (98, 160, 214), (122, 186, 120), (240, 176, 72), (170, 130, 210)]
x0, gap, cw = 40, 22, (W - 80 - 3 * 22) / 4
for y in range(4):
    x = x0 + y * (cw + gap)
    d.text((x, 108), 'Year %d' % (y + 1), font=f('Bold', 36), fill=(28, 30, 40))
    for t, term in enumerate(('Fall', 'Winter')):
        ty = 168 + t * 262
        d.rounded_rectangle((x, ty, x + cw, ty + 246), 16, fill=(255, 255, 255), outline=(220, 214, 204), width=2)
        d.text((x + 16, ty + 10), term, font=f('SemiBold', 22), fill=(120, 116, 110))
        n = 4 if y < 3 else (3 if t == 0 else 2)
        for k in range(n):
            c = cols[(y * 2 + t + k) % 5]
            if y == 3 and t == 1 and k == 1: c = (210, 206, 198)
            cy = ty + 46 + k * 48
            d.rounded_rectangle((x + 14, cy, x + cw - 14, cy + 38), 10, fill=c)
            d.rounded_rectangle((x + 26, cy + 14, x + 26 + 60 + (k * 23 + y * 11) % 70, cy + 24), 5, fill=(255, 255, 255))
# progress to graduation
d.text((40, 708), 'On track to graduate', font=f('SemiBold', 26), fill=(28, 30, 40))
d.rounded_rectangle((360, 712, W - 160, 742), 15, fill=(226, 220, 210))
d.rounded_rectangle((360, 712, 360 + (W - 520) * 0.62, 742), 15, fill=(122, 186, 120))
d.text((W - 140, 706), '62%', font=f('Bold', 30), fill=(28, 30, 40))
im.save(sys.argv[1] if len(sys.argv) > 1 else 'watif_screen.png')
