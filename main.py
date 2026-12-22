#!/usr/bin/env python3
"""Corgi astronaut slurping ramen in zero gravity — one 1024x1024 PNG."""
import math, os, random
from PIL import Image, ImageDraw, ImageFilter

S = 2  # supersample
W = 1024 * S
INK = (27, 34, 64)
img = Image.new("RGB", (W, W), (13, 20, 52))
d = ImageDraw.Draw(img, "RGBA")

def sc(v): return v * S
def box(x0, y0, x1, y1): return [sc(x0), sc(y0), sc(x1), sc(y1)]
def ell(x0, y0, x1, y1, fill, outline=None, w=0):
    d.ellipse(box(x0, y0, x1, y1), fill=fill, outline=outline, width=sc(w) if w else 1)
def circ(cx, cy, r, fill, outline=None, w=0):
    ell(cx - r, cy - r, cx + r, cy + r, fill, outline, w)
def line(pts, fill, w, joint=True):
    # segment-by-segment with round caps: PIL joint="curve" spikes on thick lines;
    # translucent strokes go through an overlay so overlaps don't stack darker
    global d
    if len(fill) == 4 and fill[3] < 255:
        lay = Image.new("RGBA", (W, W), (0, 0, 0, 0))
        keep = d; d = ImageDraw.Draw(lay, "RGBA")
        line(pts, fill[:3] + (255,), w, joint)
        d = keep
        lay.putalpha(lay.getchannel("A").point(lambda a: a * fill[3] // 255))
        img.paste(lay, (0, 0), lay)
        d = ImageDraw.Draw(img, "RGBA")
        return
    for a, b in zip(pts, pts[1:]):
        d.line([(sc(a[0]), sc(a[1])), (sc(b[0]), sc(b[1]))], fill=fill, width=sc(w))
    step = 1 if len(pts) < 40 else 3
    for x, y in pts[::step]:
        circ(x, y, w / 2, fill)
    circ(pts[-1][0], pts[-1][1], w / 2, fill)
def poly(pts, fill, outline=None, w=0):
    p = [(sc(x), sc(y)) for x, y in pts]
    d.polygon(p, fill=fill)
    if outline:
        d.line(p + [p[0]], fill=outline, width=sc(w), joint="curve")
def rrect(x0, y0, x1, y1, r, fill, outline=None, w=0):
    d.rounded_rectangle(box(x0, y0, x1, y1), radius=sc(r), fill=fill,
                        outline=outline, width=sc(w) if w else 1)
def curve(p0, p1, p2, p3, n=60):
    out = []
    for i in range(n + 1):
        t = i / n; u = 1 - t
        out.append((u**3*p0[0] + 3*u*u*t*p1[0] + 3*u*t*t*p2[0] + t**3*p3[0],
                    u**3*p0[1] + 3*u*u*t*p1[1] + 3*u*t*t*p2[1] + t**3*p3[1]))
    return out
def star(cx, cy, r, fill=(255, 240, 190)):
    pts = []
    for i in range(8):
        a = math.pi / 4 * i - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.38
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    poly(pts, fill)

# ---------- background: cabin wall gradient ----------
for y in range(W):
    t = y / W
    c = (int(16 + 26 * t), int(24 + 30 * t), int(62 + 38 * t))
    d.line([(0, y), (W, y)], fill=c)
random.seed(7)
for _ in range(90):  # faint wall stars / rivet sparkle
    x, y, r = random.uniform(0, 1024), random.uniform(0, 1024), random.uniform(1, 2.6)
    circ(x, y, r, (255, 255, 255, random.randint(40, 130)))
# wall panels
for x in (70, 954):
    line([(x, 0), (x, 1024)], (255, 255, 255, 26), 3)
line([(0, 920), (1024, 920)], (255, 255, 255, 22), 3)
for x, y in [(70, 120), (70, 880), (954, 120), (954, 880)]:
    circ(x, y, 9, (90, 110, 165), INK, 3); circ(x - 3, y - 3, 3, (200, 220, 255))

# ---------- porthole window with Earth ----------
WX, WY, WR = 690, 330, 305
circ(WX, WY, WR + 34, (52, 66, 112), INK, 6)          # outer frame
circ(WX, WY, WR + 16, (150, 172, 214), INK, 4)       # metal ring
for i in range(12):                                   # bolts
    a = i * math.pi / 6
    circ(WX + (WR + 25) * math.cos(a), WY + (WR + 25) * math.sin(a), 8,
         (210, 224, 248), INK, 3)
# space inside window (clipped via mask layer)
win = Image.new("RGBA", (W, W), (0, 0, 0, 0))
wd = ImageDraw.Draw(win)
for y in range(int(sc(WY - WR)), int(sc(WY + WR))):
    t = (y / S - (WY - WR)) / (2 * WR)
    wd.line([(0, y), (W, y)], fill=(int(6 + 14 * t), int(12 + 26 * t), int(44 + 52 * t), 255))
random.seed(11)
for _ in range(150):
    x = random.uniform(WX - WR, WX + WR); y = random.uniform(WY - WR, WY + WR)
    if (x - WX) ** 2 + (y - WY) ** 2 < (WR - 8) ** 2:
        r = random.uniform(1, 3.2)
        wd.ellipse(box(x - r, y - r, x + r, y + r), fill=(255, 255, 255, random.randint(120, 255)))
# Earth: big limb lower-right of window
EX, EY, ER = 880, 560, 330
wd.ellipse(box(EX - ER, EY - ER, EX + ER, EY + ER), fill=(46, 128, 220, 255))
wd.ellipse(box(EX - ER, EY - ER, EX + ER, EY + ER), outline=(140, 220, 255, 255), width=sc(10))
for (x, y, rx, ry, rot) in [(720, 380, 95, 52, -20), (840, 320, 70, 40, 15),
                            (790, 470, 80, 44, -10), (920, 440, 62, 36, 25), (660, 480, 52, 30, 10)]:
    blob = Image.new("RGBA", (sc(rx * 2 + 20), sc(ry * 2 + 20)), (0, 0, 0, 0))
    bd = ImageDraw.Draw(blob)
    for (ox, oy, orx, ory) in [(0, 0, rx, ry), (-rx * .5, 8, rx * .55, ry * .7),
                               (rx * .5, 6, rx * .6, ry * .75), (0, -ry * .45, rx * .5, ry * .6)]:
        bd.ellipse(box(rx + 10 + ox - orx, ry + 10 + oy - ory, rx + 10 + ox + orx, ry + 10 + oy + ory),
                   fill=(64, 190, 120, 255))
    blob = blob.rotate(rot, resample=Image.BICUBIC, expand=True)
    win.alpha_composite(blob, (int(sc(x - rx - 10)), int(sc(y - ry - 10))))
wd = ImageDraw.Draw(win)
for (x, y, rx, ry) in [(700, 330, 90, 20), (860, 410, 110, 24), (760, 540, 95, 20), (930, 300, 70, 16)]:
    wd.ellipse(box(x - rx, y - ry, x + rx, y + ry), fill=(255, 255, 255, 215))
    wd.ellipse(box(x - rx * .6, y - ry * 1.7, x + rx * .5, y + ry * .4), fill=(255, 255, 255, 235))
mask = Image.new("L", (W, W), 0)
ImageDraw.Draw(mask).ellipse(box(WX - WR, WY - WR, WX + WR, WY + WR), fill=255)
img.paste(win, (0, 0), mask)
d = ImageDraw.Draw(img, "RGBA")
circ(WX, WY, WR, None, (20, 30, 70), 5)
# glass shine
line(curve((500, 180), (560, 110), (660, 70), (760, 78)), (255, 255, 255, 70), 26)
line(curve((478, 260), (520, 190), (590, 140), (660, 128)), (255, 255, 255, 45), 14)

# ---------- floating extras (behind corgi) ----------
# dog treat bone top-left
def bone(cx, cy, ang, s=1.0, fill=(240, 200, 140)):
    lay = Image.new("RGBA", (sc(150), sc(90)), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for x, y in [(42, 30), (42, 60), (108, 30), (108, 60)]:
        ld.ellipse(box(x - 19, y - 19, x + 19, y + 19), fill=fill, outline=INK, width=sc(5))
    ld.rounded_rectangle(box(38, 30, 112, 60), radius=sc(14), fill=fill)
    ld.line([(sc(42), sc(30)), (sc(108), sc(30))], fill=INK, width=sc(5))
    ld.line([(sc(42), sc(60)), (sc(108), sc(60))], fill=INK, width=sc(5))
    lay = lay.resize((int(sc(150 * s)), int(sc(90 * s))), Image.LANCZOS).rotate(ang, resample=Image.BICUBIC, expand=True)
    img.paste(lay, (int(sc(cx) - lay.width / 2), int(sc(cy) - lay.height / 2)), lay)
bone(150, 150, 24, 0.95)
bone(905, 760, -30, 0.7)
star(120, 330, 20); star(250, 90, 14); star(930, 130, 16); star(90, 700, 15)
# little floating paw-print sticker on wall
for (x, y, r) in [(150, 830, 26), (112, 792, 13), (150, 780, 14), (188, 792, 13)]:
    ell(x - r, y - r * .8, x + r, y + r * .8, (255, 255, 255, 46))

# ================= CORGI =================
# tail nub + back leg (behind body)
circ(215, 700, 46, (255, 250, 240), INK, 6)
line(curve((300, 800), (250, 870), (270, 930), (350, 940)), (245, 248, 255), 74)
line(curve((300, 800), (250, 870), (270, 930), (350, 940)), INK, 82) if False else None
# body: white suit, chubby loaf tilted
body = Image.new("RGBA", (sc(620), sc(520)), (0, 0, 0, 0)); bd = ImageDraw.Draw(body)
bd.ellipse(box(30, 60, 590, 470), fill=(248, 250, 255, 255), outline=INK, width=sc(7))
bd.ellipse(box(150, 190, 470, 460), fill=(255, 240, 222, 255))          # cream belly
bd.arc(box(30, 60, 590, 470), 20, 150, fill=(190, 205, 235, 255), width=sc(16))
body = body.rotate(14, resample=Image.BICUBIC, expand=True)
img.paste(body, (int(sc(95)), int(sc(430))), body)
d = ImageDraw.Draw(img, "RGBA")
# suit details: chest control pack, patches, stripes
rrect(360, 640, 500, 748, 22, (225, 235, 250), INK, 5)
for i, c in enumerate([(240, 90, 90), (250, 190, 70), (80, 200, 140)]):
    circ(392 + i * 40, 678, 13, c, INK, 3)
rrect(382, 706, 478, 730, 8, (70, 110, 190), INK, 3)
circ(565, 745, 32, (255, 170, 60), INK, 4)                              # mission patch
star(565, 745, 18, (255, 250, 230))
line([(205, 760), (330, 800)], (240, 100, 90), 16)                      # suit stripe
line([(215, 790), (340, 828)], (70, 130, 220), 16)
# front short legs kicking
line(curve((430, 820), (470, 900), (540, 930), (610, 905)), INK, 86)
line(curve((430, 820), (470, 900), (540, 930), (610, 905)), (248, 250, 255), 72)
ell(575, 862, 665, 938, (248, 250, 255), INK, 6)                        # boot
line([(600, 930), (655, 922)], (240, 100, 90), 14)
line(curve((250, 830), (220, 905), (265, 955), (345, 950)), INK, 80)
line(curve((250, 830), (220, 905), (265, 955), (345, 950)), (248, 250, 255), 66)
ell(310, 912, 398, 982, (248, 250, 255), INK, 6)
line([(338, 976), (392, 968)], (240, 100, 90), 13)

# left arm waving (behind helmet edge)
line(curve((250, 600), (150, 560), (105, 470), (130, 385)), INK, 84)
line(curve((250, 600), (150, 560), (105, 470), (130, 385)), (248, 250, 255), 70)
circ(132, 372, 44, (248, 250, 255), INK, 6)                             # glove
for dx in (-24, 0, 24):
    line([(132 + dx, 338), (132 + dx * 1.2, 312)], INK, 7)

# ---------- head inside helmet ----------
HX, HY = 415, 400
# ears
for sgn in (-1, 1):
    ex = HX + sgn * 128
    poly([(ex - 62, HY - 78), (ex + sgn * 6, HY - 228), (ex + 66, HY - 70)],
         (238, 140, 62), INK, 6)
    poly([(ex - 34, HY - 92), (ex + sgn * 2, HY - 188), (ex + 38, HY - 84)], (255, 183, 170))
# face
ell(HX - 178, HY - 152, HX + 178, HY + 168, (244, 158, 74), INK, 7)
ell(HX - 178, HY - 152, HX + 178, HY + 40, (250, 176, 92))              # forehead light
# white blaze + muzzle
poly([(HX - 42, HY - 150), (HX + 42, HY - 150), (HX + 78, HY + 60), (HX - 78, HY + 60)],
     (255, 250, 240))
ell(HX - 118, HY + 28, HX + 118, HY + 168, (255, 250, 240))
ell(HX - 178, HY - 30, HX - 96, HY + 92, (250, 186, 110))               # cheeks
ell(HX + 96, HY - 30, HX + 178, HY + 92, (250, 186, 110))
# happy closed-ish eyes looking right toward noodles
for sgn in (-1, 1):
    ex = HX + sgn * 82
    ell(ex - 27, HY - 58, ex + 27, HY + 6, (38, 30, 34))
    circ(ex + 10, HY - 40, 9, (255, 255, 255)); circ(ex - 8, HY - 16, 5, (255, 255, 255, 200))
    line(curve((ex - 34, HY - 84), (ex - 10, HY - 100), (ex + 22, HY - 98), (ex + 38, HY - 82)), INK, 9)
# blush
ell(HX - 168, HY + 52, HX - 104, HY + 92, (255, 140, 140, 150))
ell(HX + 104, HY + 52, HX + 168, HY + 92, (255, 140, 140, 150))
# nose + open slurping mouth (noodle goes in here)
ell(HX - 36, HY + 42, HX + 36, HY + 88, (52, 36, 44))
ell(HX - 20, HY + 50, HX + 6, HY + 66, (255, 255, 255, 160))
ell(HX - 8, HY + 96, HX + 74, HY + 162, (120, 44, 52), INK, 5)           # open mouth right
ell(HX + 14, HY + 128, HX + 66, HY + 160, (255, 130, 150))              # tongue
line(curve((HX - 66, HY + 104), (HX - 40, HY + 132), (HX - 14, HY + 134), (HX + 2, HY + 118)), INK, 8)
MOUTH = (HX + 58, HY + 112)

# helmet bubble over head
ell(HX - 238, HY - 252, HX + 238, HY + 224, (190, 225, 255, 52), (225, 240, 255), 10)
ell(HX - 238, HY - 252, HX + 238, HY + 224, None, INK, 3)
line(curve((HX - 190, HY - 120), (HX - 150, HY - 205), (HX - 60, HY - 238), (HX + 30, HY - 232)),
     (255, 255, 255, 190), 20)
line(curve((HX - 205, HY - 40), (HX - 190, HY - 110), (HX - 150, HY - 160), (HX - 105, HY - 188)),
     (255, 255, 255, 110), 11)
circ(HX + 196, HY + 150, 17, (255, 255, 255, 90))
# helmet ring / collar
d.arc(box(HX - 215, HY + 96, HX + 215, HY + 300), 15, 165, fill=(150, 172, 214), width=sc(34))
d.arc(box(HX - 215, HY + 96, HX + 215, HY + 300), 15, 165, fill=INK, width=sc(4))
for i in range(7):
    a = math.radians(30 + i * 20)
    circ(HX + 215 * math.cos(a), HY + 198 + 102 * math.sin(a), 8, (240, 200, 90), INK, 3)
# headset mic
line(curve((HX + 205, HY + 40), (HX + 215, HY + 110), (HX + 170, HY + 150), (HX + 118, HY + 148)), INK, 9)
circ(HX + 112, HY + 148, 13, (240, 100, 90), INK, 4)

# ---------- ramen cup floating right ----------
CX, CY = 790, 690
# escaped noodle strands from cup to mouth (draw before cup/arm)
noodle = (255, 214, 110); noodle_dk = (232, 168, 64)
strands = [
    curve(MOUTH, (600, 430), (660, 560), (742, 618)),
    curve((MOUTH[0] + 6, MOUTH[1] + 14), (615, 480), (690, 585), (775, 622)),
    curve((MOUTH[0] - 4, MOUTH[1] + 24), (590, 520), (700, 620), (812, 626)),
]
for pts in strands:
    line(pts, noodle_dk, 17); line(pts, noodle, 11)
# wavy loose noodle loops in zero-g
for (cx, cy, r, ph) in [(905, 520, 38, 2), (585, 640, 34, 4)]:
    pts = [(cx + r * math.cos(t + ph) * (1 + .25 * math.sin(3 * t)),
            cy + r * .62 * math.sin(t + ph)) for t in [i * .22 for i in range(30)]]
    line(pts, noodle_dk, 13); line(pts, noodle, 8)
# broth droplets as floating spheres
for (x, y, r) in [(610, 300, 17), (700, 470, 13), (880, 600, 19), (660, 730, 14),
                  (920, 660, 12), (560, 560, 11), (845, 800, 15)]:
    circ(x, y, r, (255, 176, 84, 235), (205, 120, 40), 3)
    circ(x - r * .35, y - r * .35, r * .32, (255, 255, 255, 220))
# floating egg half + narutomaki + spring onion rings
ell(618, 168, 706, 240, (255, 252, 244), INK, 5)
circ(662, 204, 24, (255, 180, 60), (225, 140, 40), 3)
circ(940, 420, 34, (255, 252, 244), INK, 5)
pts = [(940 + (26 - i * 1.5) * math.cos(i * .55), 420 + (26 - i * 1.5) * math.sin(i * .55)) for i in range(15)]
line(pts, (255, 120, 150), 8)
for (x, y) in [(905, 255), (700, 820), (135, 640)]:
    circ(x, y, 15, None, (90, 200, 120), 8)

# cup body (tilted trapezoid) + lid peeled back
poly([(CX - 118, CY - 62), (CX + 118, CY - 62), (CX + 88, CY + 128), (CX - 88, CY + 128)],
     (255, 252, 246), INK, 7)
poly([(CX - 118, CY - 62), (CX + 118, CY - 62), (CX + 110, CY - 6), (CX - 110, CY - 6)], (240, 90, 80))
poly([(CX - 104, CY + 34), (CX + 104, CY + 34), (CX + 98, CY + 72), (CX - 98, CY + 72)], (255, 190, 80))
circ(CX, CY + 96, 25, (255, 255, 255), INK, 4); star(CX, CY + 96, 14, (240, 90, 80))
ell(CX - 122, CY - 92, CX + 122, CY - 34, (255, 226, 160), INK, 6)      # broth surface
for i in range(5):                                                       # noodle swirls in cup
    x = CX - 72 + i * 36
    d.arc(box(x - 20, CY - 84, x + 20, CY - 48), 0, 300, fill=noodle_dk, width=sc(7))
poly([(CX + 96, CY - 84), (CX + 196, CY - 150), (CX + 212, CY - 96), (CX + 118, CY - 48)],
     (255, 214, 120), INK, 5)                                             # peeled foil lid
circ(CX + 168, CY - 112, 12, (240, 90, 80))

# right arm reaching with chopsticks chasing a strand
line(curve((520, 640), (610, 620), (665, 575), (700, 520)), INK, 84)
line(curve((520, 640), (610, 620), (665, 575), (700, 520)), (248, 250, 255), 70)
circ(706, 512, 43, (248, 250, 255), INK, 6)                              # glove
line([(706, 512), (838, 392)], (150, 92, 52), 13)                        # chopsticks
line([(722, 528), (862, 438)], (178, 112, 62), 13)
line([(838, 392), (862, 438)], noodle_dk, 15); line([(838, 392), (862, 438)], noodle, 9)
pts = curve((850, 415), (880, 480), (845, 545), (862, 600))              # dangling caught noodle
line(pts, noodle_dk, 14); line(pts, noodle, 9)
for dx in (-20, 4, 26):
    line([(706 + dx, 478), (712 + dx, 452)], INK, 7)                     # glove fingers

# steam hearts / sparkles near cup
for (x, y, s) in [(690, 262, 1.0)]:
    circ(x - 13 * s, y, 15 * s, (255, 140, 165)); circ(x + 13 * s, y, 15 * s, (255, 140, 165))
    poly([(x - 26 * s, y + 6 * s), (x + 26 * s, y + 6 * s), (x, y + 40 * s)], (255, 140, 165))
star(520, 150, 18); star(975, 900, 18); star(180, 540, 13)

# soft vignette
vig = Image.new("L", (W, W), 0); vd = ImageDraw.Draw(vig)
vd.ellipse(box(-260, -260, 1284, 1284), fill=255)
vig = vig.filter(ImageFilter.GaussianBlur(sc(120)))
dark = Image.new("RGB", (W, W), (8, 12, 34))
img = Image.composite(img, dark, vig)
img = img.resize((1024, 1024), Image.LANCZOS)

out = os.environ.get("ENTRY_OUT", "/output/entry.png")
os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
img.save(out, "PNG", optimize=True)
print(out, img.size, os.path.getsize(out))
