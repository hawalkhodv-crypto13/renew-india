"""Draw the site's illustrations as SVG, in the site palette. Run after changing a scene."""
from pathlib import Path
import math, random, re

OUT = Path(__file__).resolve().parents[1] / 'dist/assets/illustrations'
PLATE, DEEP, NIGHT, INK, GOLD, MINT, LEAF, GROUND = '#0b7341', '#07402a', '#052c1e', '#14211a', '#ffc233', '#dcefe0', '#74c48b', '#f4f5ef'


def tag(name, body='', **a):
    attrs = ''.join(f' {k.rstrip("_").replace("_", "-")}="{v}"' for k, v in a.items() if v is not None)
    return f'<{name}{attrs}>{body}</{name}>' if body else f'<{name}{attrs}/>'


def rect(x, y, w, h, fill, rx=None, **a): return tag('rect', x=x, y=y, width=w, height=h, fill=fill, rx=rx, **a)
def circle(x, y, r, fill, **a): return tag('circle', cx=x, cy=y, r=r, fill=fill, **a)
def path(d, fill='none', **a): return tag('path', d=d, fill=fill, **a)
def line(d, stroke, width, **a): return path(d, stroke=stroke, stroke_width=width, stroke_linecap='round', stroke_linejoin='round', **a)
def group(body, x=0, y=0, s=1, flip=False, **a):
    return tag('g', body, transform=f'translate({x} {y}) scale({-s if flip else s} {s})', **a)


def wheel(x, y, r, spokes=5):
    out = circle(x, y, r, INK) + circle(x, y, r * .68, '#c9d3cc')
    for i in range(spokes):
        t = 2 * math.pi * i / spokes - math.pi / 2
        out += line(f'M{x} {y}L{x + math.cos(t) * r * .6:.1f} {y + math.sin(t) * r * .6:.1f}', '#5b6a61', round(r * .17, 1))
    return out + circle(x, y, r * .17, INK)


def car(body, shade, light, glass='#143528', shine='#2c5a47'):
    """Compact hatchback, 640 x 262, front to the right, wheels on y=262."""
    shell = ('M36 206C20 196 15 160 22 134C26 118 36 108 48 99L92 40C101 26 114 18 136 14C200 5 298 5 348 16'
             'C386 25 420 54 454 84C512 90 570 100 600 122C622 138 630 166 627 192C626 202 618 207 606 207Z')
    o = path(shell, body)
    o += path('M22 146C130 134 470 128 621 146C628 160 629 178 627 192C626 202 618 207 606 207L36 207C22 200 16 168 22 146Z', shade)
    o += path('M48 99C180 88 330 84 454 84C512 90 570 100 600 122C440 104 180 104 30 116C35 109 41 104 48 99Z', light)
    o += path('M110 85L133 43C139 33 147 30 162 28.500L240 25L240 81Z', glass) + path('M254 81L254 25C300 24 334 28 352 37C376 49 398 66 414 82Z', glass)
    o += path('M150 82L196 27L222 26L176 82Z', shine) + path('M290 81L332 29L350 36L312 81Z', shine)
    o += line('M247 100L250 196M428 102L424 160', shade if shade != body else light, 3)
    o += rect(196, 116, 34, 7, INK, 3) + rect(376, 114, 34, 7, INK, 3)
    o += path('M404 84C408 70 424 66 438 72L440 86Z', body) + path('M404 84L440 86', stroke=INK, stroke_width=2)
    o += path('M572 116C594 116 612 128 618 146C600 146 584 138 572 116Z', '#fff7d6') + path('M22 134C26 118 34 110 44 104L52 128C42 136 32 140 21 140Z', '#d8432f')
    o += path('M30 196L614 192C622 196 618 212 606 212L40 212C32 212 28 204 30 196Z', INK)
    for x in (130, 505):
        o += path(f'M{x-66} 212A66 66 0 0 1 {x+66} 212Z', INK) + wheel(x, 205, 57)
    return o


def scooter(body, shade):
    """Electric scooter, 250 x 190, front to the right, wheels on y=190."""
    o = line('M196 160L176 46', INK, 9) + line('M160 40L188 36', INK, 9) + circle(188, 26, 9, INK)
    o += path('M176 50C192 60 200 96 202 128C194 134 186 134 180 128L166 62Z', body)
    o += path('M182 128L96 146L92 160L190 160Z', INK)
    o += path('M20 118C22 92 44 82 84 82L118 84C120 112 112 140 96 156L48 156C28 150 20 136 20 118Z', body)
    o += path('M20 118C50 112 90 114 112 122C108 138 104 148 96 156L48 156C28 150 20 136 20 118Z', shade)
    o += path('M26 84C30 70 60 68 118 72C126 74 126 84 118 86L34 90C28 90 25 88 26 84Z', INK)
    o += circle(184, 62, 8, '#fff7d6') + rect(12, 104, 12, 14, '#d8432f', 3)
    return o + wheel(56, 160, 30, 3) + wheel(202, 160, 30, 3)


def auto(body, shade, hood):
    """Electric auto-rickshaw, 330 x 262, front to the right, wheels on y=262."""
    o = path('M22 206L22 92C24 44 48 20 96 18L226 18C252 20 268 42 280 84L300 128C314 140 318 176 312 206Z', body)
    o += path('M16 96C18 40 46 12 96 10L228 10C254 12 270 34 282 74L262 78C252 48 242 38 224 38L96 38C62 40 46 60 44 96Z', hood)
    o += path('M58 112L58 78C60 62 72 54 92 54L128 54L128 112Z', '#143528') + path('M142 206L142 54L220 54C236 56 246 78 254 112L226 206Z', NIGHT)
    o += path('M150 150L206 150L206 206L150 206Z', '#2c5a47') + line('M222 112L244 128', INK, 7)
    o += path('M22 140L142 140L142 206L22 206ZM232 176L314 160C316 176 316 192 312 206L224 206Z', shade)
    o += circle(302, 146, 10, '#fff7d6') + rect(16, 130, 9, 20, '#d8432f', 3)
    o += rect(20, 200, 294, 12, INK, 5)
    return o + wheel(82, 226, 36, 4) + wheel(276, 226, 36, 4)


def charger(x, y, s=1, glow=GOLD):
    """Standing charger, base at (x, y)."""
    o = rect(-46, -12, 92, 12, INK, 3) + rect(-36, -222, 72, 212, GROUND, 9) + rect(-36, -222, 72, 60, PLATE, 9) + rect(-36, -178, 72, 18, PLATE)
    o += rect(-24, -148, 48, 34, NIGHT, 4) + path('M4-146L-9-128L0-128L-4-116L10-134L1-134Z', glow)
    o += rect(24, -98, 20, 34, INK, 5)
    return group(o, x, y, s)


def palm(x, y, h, lean, leaf, trunk):
    tx, ty = x + lean, y - h
    o = path(f'M{x-9} {y}Q{x+lean*.2-6} {y-h*.55} {tx-5} {ty}L{tx+5} {ty}Q{x+lean*.2+9} {y-h*.5} {x+11} {y}Z', trunk)
    L = h * .46
    for a in (-168, -140, -112, -70, -40, -10, 14, 194):
        t = math.radians(a)
        ex, ey = tx + math.cos(t) * L, ty + math.sin(t) * L * .75 + L * .28
        mx, my = tx + math.cos(t) * L * .55, ty + math.sin(t) * L * .85 - L * .10
        o += path(f'M{tx} {ty}Q{mx:.0f} {my:.0f} {ex:.0f} {ey:.0f}Q{mx:.0f} {my+L*.24:.0f} {tx} {ty+6}Z', leaf)
    return o + circle(tx - 7, ty + 9, 8, trunk) + circle(tx + 8, ty + 11, 8, trunk)


def tree(x, y, s, c1, c2, trunk):
    o = path('M-9 0L-6-90L6-90L10 0Z', trunk) + line('M0-60L34-104M0-50L-30-96', trunk, 7)
    for a, b, r, c in ((-44, -120, 46, c1), (40, -126, 50, c1), (0, -160, 58, c1), (22, -138, 40, c2), (-28, -146, 30, c2)):
        o += circle(a, b, r, c)
    return group(o, x, y, s)


def panel(x, y, w, h, skew, cols, rows, face='#123f5c', grid='#5f93b0', frame='#e3ebe5'):
    """Tilted panel whose foot runs from (x, y) to (x+w, y)."""
    q = lambda u, v: (x + w * u + skew * v, y - h * v)
    P = lambda *pts: 'M' + 'L'.join(f'{a:.1f} {b:.1f}' for a, b in pts) + 'Z'
    o = path(P(q(0, 0), q(1, 0), q(1, 1), q(0, 1)), face) + path(P(q(.08, 0), q(.34, 0), q(.62, 1), q(.36, 1)), '#1d5677')
    g = ''.join('M%.1f %.1fL%.1f %.1f' % (*q(i / cols, 0), *q(i / cols, 1)) for i in range(1, cols))
    g += ''.join('M%.1f %.1fL%.1f %.1f' % (*q(0, j / rows), *q(1, j / rows)) for j in range(1, rows))
    return o + line(g, grid, 1.6) + path(P(q(0, 0), q(1, 0), q(1, 1), q(0, 1)), stroke=frame, stroke_width=4, stroke_linejoin='round')


def svg(name, w, h, title, body):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><title>{title}</title>{body}</svg>\n')


def home_charging():
    """Night at home: the car charges under a lit porch."""
    rnd = random.Random(4)
    o = rect(0, 0, 1600, 1100, '#0a4a33') + rect(0, 0, 1600, 330, NIGHT) + rect(0, 330, 1600, 180, '#073a28')
    o += ''.join(circle(rnd.randrange(20, 1580), rnd.randrange(20, 420), rnd.choice((2, 2.5, 3.5)), '#cfe6d6') for _ in range(46))
    o += circle(250, 210, 82, '#fff1c9') + circle(284, 190, 74, NIGHT)
    # neighbours
    for x, w, h, c in ((-20, 210, 300, '#083624'), (170, 150, 220, '#0a4029'), (1390, 240, 330, '#083624')):
        o += rect(x, 800 - h, w, h, c)
        for i in range(2):
            for j in range(3): o += rect(x + 34 + i * 72, 800 - h + 40 + j * 74, 30, 38, GOLD if (i + j + x) % 3 == 0 else '#0d5136')
    o += palm(420, 830, 430, -46, '#0f6b42', '#062a1c')
    # house: two storeys, flat roof with parapet, tank and panels
    o += rect(640, 400, 700, 460, '#f0e3c4') + rect(1090, 400, 250, 460, '#e2cfa4')
    o += rect(610, 376, 760, 32, '#fff6de') + rect(640, 408, 700, 12, '#c9b382')
    o += panel(690, 366, 330, 104, 60, 6, 3) + line('M740 366L740 376M970 366L970 376', '#dfe8e1', 7)
    o += rect(1190, 288, 116, 88, INK, 12) + rect(1206, 274, 84, 18, INK, 6) + line('M1190 316L1306 316M1190 344L1306 344', '#33463b', 5)
    # upper windows and balcony
    for x in (700, 850): o += rect(x, 452, 104, 118, '#b9632f', 4) + rect(x + 9, 461, 86, 100, '#ffd56e') + line(f'M{x+52} 461L{x+52} 561M{x+9} 511L{x+95} 511', '#b9632f', 6)
    o += rect(1120, 448, 96, 168, '#ffd56e') + rect(1216, 448, 74, 168, '#a9552a')
    o += rect(1070, 612, 290, 18, '#fff6de') + ''.join(rect(1080 + i * 24, 556, 5, 56, PLATE) for i in range(12)) + rect(1070, 548, 290, 9, PLATE)
    # porch
    o += rect(560, 626, 520, 24, '#fff6de') + rect(560, 650, 520, 10, '#c9b382') + rect(640, 660, 440, 196, '#ffe7a3', opacity='.55')
    o += rect(576, 660, 22, 200, '#fff6de') + circle(820, 666, 13, '#fffbe8')
    # door with marigold garland
    o += rect(1140, 678, 130, 182, '#7d3f1f', 3) + rect(1152, 690, 50, 170, '#96502a') + rect(1208, 690, 50, 170, '#96502a') + circle(1200, 780, 5, GOLD) + circle(1212, 780, 5, GOLD)
    for i in range(13): o += circle(1138 + i * 11.200, 682 + math.sin(math.pi * (i % 4.33) / 4.33) * 13, 7.500, GOLD if i % 2 else '#f08a24')
    # wall charger and forecourt
    o += rect(0, 856, 1600, 244, '#0c5a3a') + path('M0 856L1600 856L1600 900L0 900Z', '#0e6843') + path('M430 856L1180 856L1330 1100L250 1100Z', '#caba8c') + path('M430 856L1180 856L1197 884L413 884Z', '#ddcfa4')
    o += rect(1010, 700, 58, 84, '#f7faf7', 9) + rect(1010, 700, 58, 26, PLATE, 9) + path('M1042 734L1030 754L1038 754L1034 768L1048 748L1040 748Z', PLATE)
    # compound wall and shrubs
    o += rect(1340, 770, 260, 96, '#d9c598') + rect(1330, 756, 280, 18, '#fff6de')
    for i, (x, y, r) in enumerate(((1390, 762, 34), (1440, 744, 42), (1498, 756, 38), (1556, 740, 44), (1600, 760, 36))): o += circle(x, y, r, '#14834d' if i % 2 else '#0f6b42')
    for _ in range(34): o += circle(rnd.randrange(1364, 1600), rnd.randrange(712, 786), rnd.choice((6, 8, 9)), rnd.choice(('#e2467c', '#f06a98')))
    o += tag('ellipse', cx=760, cy=1012, rx=370, ry=24, fill='#8f8259')
    # cable, then car (front to the left)
    o += group(car('#f7faf7', '#cfdcd3', '#ffffff'), 1096, 736, 1.050, True)
    o += line('M1040 782C1052 850 1108 850 1096 900C1086 934 1046 926 1040 892', INK, 9) + circle(1040, 888, 13, PLATE, stroke='#fff', stroke_width=4)
    svg('home-charging.svg', 1600, 1100, 'Electric car charging at a home with rooftop solar', o)


def farm():
    """Early light on a field irrigated by a solar pump."""
    o = rect(0, 0, 1600, 760, '#ffe9b0') + rect(0, 0, 1600, 210, '#ffd97a') + rect(0, 210, 1600, 130, '#ffe195')
    o += circle(1130, 330, 128, '#fff8df') + circle(1130, 330, 98, GOLD)
    o += path('M0 440Q160 330 330 400T700 372T1040 410T1360 352T1600 400L1600 560L0 560Z', '#a9d3a0') + path('M0 480Q220 410 460 456T900 440T1300 462T1600 436L1600 580L0 580Z', LEAF)
    o += rect(0, 516, 1600, 384, '#1c8a50')
    # rows converge on a point at the horizon
    for i in range(-13, 15):
        x0, x1 = 800 + i * 34, 800 + i * 190
        o += path(f'M{x0} 516L{x0+13} 516L{x1+84} 900L{x1} 900Z', '#0f6b42' if i % 2 else '#38a567')
    for x, s in ((90, .62), (210, .5), (1490, .7), (1380, .5)): o += tree(x, 530, s, PLATE, '#1c8a50', '#5b3a1e')
    o += palm(1270, 540, 250, 34, '#0b7341', '#5b3a1e') + palm(1330, 540, 200, -20, '#0f6b42', '#5b3a1e')
    # water channel
    o += path('M1010 690C940 730 820 760 640 900L330 900C520 800 760 700 960 664Z', '#8a5a2b') + path('M1004 690C930 728 800 764 610 900L372 900C560 800 780 706 962 672Z', '#4fb3c9') + line('M900 716C800 750 690 800 590 870M850 716C740 754 620 806 520 872', '#c9eef2', 5)
    # panels on posts
    o += line('M250 640L250 742M540 640L540 742', '#5a6b61', 13) + panel(150, 668, 480, 210, 130, 8, 4)
    # pump house and pipe
    o += rect(1080, 540, 220, 160, '#f0e3c4') + path('M1052 548L1100 480L1290 480L1330 548Z', '#c65f34') + line('M1090 514L1306 514', '#a94c27', 4) + rect(1120, 596, 62, 104, PLATE, 3) + rect(1216, 584, 52, 46, '#143528', 3) + line('M1242 584L1242 630', '#f0e3c4', 4)
    o += line('M1080 652L1000 652Q978 652 978 676', '#3f5f7a', 22) + path('M966 674L990 674L994 700L960 700Z', '#c9eef2')
    o += line('M630 610C760 590 960 640 1080 620', INK, 5)
    # egrets
    for x, y, s in ((760, 790, 1), (842, 838, 1.2), (1220, 812, 1.1)):
        o += group(path('M0-30C14-46 40-44 58-24C40-18 16-14 0-30Z', '#fff') + line('M4-32C-8-46 6-58-4-70', '#fff', 6) + line('M-6-70L-20-66', GOLD, 5) + line('M24-20L24 2M32-20L34 2', INK, 3), x, y, s)
    for x, y in ((420, 170), (474, 146), (540, 184)): o += line(f'M{x} {y}q12-14 22 0q12-14 22 0', '#8a6a2a', 4)
    svg('solar-farm.svg', 1600, 900, 'Solar panels powering an irrigation pump beside a field', o)


def highway():
    """A charging stop on a hill road, with a kilometre stone."""
    o = rect(0, 0, 1600, 800, '#e9f6ec') + rect(0, 0, 1600, 150, '#cfe9d6') + circle(330, 190, 74, GOLD)
    for x, y, w in ((620, 120, 240), (1180, 180, 300), (90, 300, 180)): o += rect(x, y, w, 24, '#fff', 12) + rect(x + 46, y - 20, w * .5, 24, '#fff', 12)
    o += path('M0 420L190 270L330 370L540 210L760 390L930 280L1150 420L1340 300L1600 440L1600 620L0 620Z', '#a9d9b6')
    o += path('M0 500L240 390L470 480L700 370L980 490L1230 400L1600 510L1600 640L0 640Z', LEAF) + path('M0 560Q300 470 640 540T1200 530T1600 560L1600 800L0 800Z', '#1c8a50')
    for x, y, s in ((70, 590, .8), (190, 574, .6), (1520, 600, .9), (1408, 582, .6), (560, 556, .42), (630, 558, .34)): o += tree(x, y, s, PLATE, '#1c8a50', '#5b3a1e')
    # stop canopy
    o += line('M990 420L990 640M1330 420L1330 640', '#dfe8e1', 16) + path('M930 372L1390 372L1410 424L910 424Z', PLATE) + rect(910, 420, 500, 14, DEEP) + panel(960, 372, 360, 62, 50, 8, 2)
    o += rect(860, 636, 600, 16, '#d9ddcf') + charger(1290, 640, .9) + charger(1060, 640, .9)
    # road
    o += rect(0, 648, 1600, 152, '#39443e') + rect(0, 648, 1600, 9, '#f4f5ef') + ''.join(rect(20 + i * 170, 728, 96, 10, '#f4f5ef') for i in range(10)) + rect(0, 788, 1600, 12, GOLD)
    # kilometre stone: yellow cap for a national highway
    o += path('M196 660L196 566A58 58 0 0 1 312 566L312 660Z', '#fff') + path('M196 584L196 566A58 58 0 0 1 312 566L312 584Z', GOLD) + path('M196 660L196 566A58 58 0 0 1 312 566L312 660Z', stroke='#7a857d', stroke_width=4)
    o += tag('text', 'NH 48', x=254, y=570, text_anchor='middle', font_family='Arial, sans-serif', font_weight=700, font_size=26, fill=INK) + tag('text', '120', x=254, y=634, text_anchor='middle', font_family='Arial, sans-serif', font_weight=700, font_size=42, fill=INK)
    o += tag('ellipse', cx=1010, cy=712, rx=300, ry=13, fill='#28312c') + group(car('#ffc233', '#e2a313', '#ffd874'), 740, 484, .860)
    o += line('M1308 566C1326 640 1262 652 1236 600', INK, 8) + circle(1234, 598, 10, PLATE, stroke='#fff', stroke_width=3)
    o += tag('ellipse', cx=520, cy=768, rx=120, ry=9, fill='#28312c') + group(scooter('#d8432f', '#b13322'), 404, 592, .930)
    svg('highway-stop.svg', 1600, 800, 'Electric car charging at a highway stop beside a kilometre stone', o)


def street(name='street.svg', sky=True):
    """A Bengaluru street with an electric auto, scooter and car. Without the sky, the page colour shows through."""
    rnd = random.Random(9)
    o = (rect(0, 0, 1800, 700, '#ffe195') + rect(0, 0, 1800, 150, '#ffd05c') if sky else '') + circle(1390, 230, 92, '#fff8df')
    for i, (x, w, h, c) in enumerate(((0, 170, 330, '#8cc79a'), (150, 130, 420, '#79bb8a'), (300, 190, 280, '#8cc79a'), (1180, 150, 400, '#79bb8a'), (1310, 210, 300, '#8cc79a'), (1500, 140, 450, '#79bb8a'), (1630, 180, 340, '#8cc79a'))):
        o += rect(x, 560 - h, w, h, c)
        for a in range(3):
            for b in range(int(h / 62)): o += rect(x + 22 + a * (w - 30) / 3, 560 - h + 26 + b * 58, 22, 28, '#b9e0c2')
    # shopfronts
    for x, w, h, wall, trim, awn in ((40, 330, 300, '#f7efda', PLATE, '#d8432f'), (370, 300, 372, '#d8432f', '#fff6de', GOLD), (670, 340, 270, '#fff', PLATE, PLATE), (1010, 300, 340, GOLD, DEEP, '#fff'), (1310, 360, 290, '#cfe9d6', DEEP, '#d8432f')):
        top = 570 - h
        if not sky and trim == PLATE: trim = DEEP  # green roofs would vanish into the green band behind
        o += rect(x, top, w, h, wall) + rect(x - 8, top - 14, w + 16, 20, trim)
        for a in range(3):
            wx = x + 30 + a * (w - 60 - 58) / 2
            o += rect(wx, top + 40, 58, 74, trim, 3) + rect(wx + 7, top + 47, 44, 60, '#143528') + path(f'M{wx+7} {top+107}L{wx+34} {top+47}L{wx+48} {top+47}L{wx+21} {top+107}Z', '#2c5a47')
        o += rect(x + 22, 470, w - 44, 100, '#143528') + rect(x + 40, 486, (w - 96) / 2, 84, '#2c5a47') + rect(x + w / 2 + 8, 486, (w - 96) / 2, 84, '#2c5a47')
        n = 8; sw = (w - 20) / n
        for a in range(n): o += path(f'M{x+10+a*sw:.1f} 436L{x+10+(a+1)*sw:.1f} 436L{x+10+(a+1)*sw:.1f} 470A{sw/2:.1f} 11 0 0 1 {x+10+a*sw:.1f} 470Z', awn if a % 2 else '#fff6de' if awn != '#fff' else PLATE)
    o += panel(706, 286, 230, 60, 40, 6, 2) + rect(420, 126, 90, 60, INK, 10) + rect(434, 116, 62, 14, INK, 5)
    # pavement, trees, road
    o += rect(0, 566, 1800, 30, '#e6dcc0') + rect(0, 594, 1800, 8, '#bfae82')
    o += rect(0, 602, 1800, 148, '#39443e') + ''.join(rect(30 + i * 190, 676, 104, 9, '#f4f5ef') for i in range(10))
    for x, s in ((26, 1.35), (1010, 1.150), (1720, 1.5)): o += tree(x, 580, s, PLATE, '#1c8a50', '#5b3a1e')
    for x in (26, 1010, 1720):
        for _ in range(16): o += circle(x + rnd.randrange(-90, 95), 580 - rnd.randrange(130, 270), rnd.choice((5, 7)), rnd.choice(('#f08a24', GOLD)))
    o += tag('ellipse', cx=390, cy=724, rx=180, ry=11, fill='#28312c') + group(auto('#0b7341', '#07402a', GOLD), 216, 452, 1.040)
    o += tag('ellipse', cx=800, cy=736, rx=130, ry=10, fill='#28312c') + group(scooter('#ffffff', '#cfdcd3'), 680, 548, .990)
    o += tag('ellipse', cx=1360, cy=724, rx=310, ry=12, fill='#28312c') + group(car('#2f7fb5', '#21618c', '#56a0d0'), 1066, 480, .920)
    svg(name, 1800, 750, 'Electric auto, scooter and car on an Indian street', o)


def tonal(source, name, stops):
    """Redraw a scene in one family of tones: each colour keeps its lightness and takes its hue from the ramp."""
    ramp = [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in stops]

    def tone(match):
        h = match[1]
        r, g, b = (int(h[i] * 2 if len(h) == 3 else h[2 * i:2 * i + 2], 16) for i in range(3))
        at = (.299 * r + .587 * g + .114 * b) / 255 * (len(ramp) - 1)
        i = min(int(at), len(ramp) - 2)
        return '#' + ''.join(f'{round(x + (y - x) * (at - i)):02x}' for x, y in zip(ramp[i], ramp[i + 1]))
    (OUT / name).write_text(re.sub(r'#([0-9a-f]{6}|[0-9a-f]{3})\b', tone, (OUT / source).read_text()))


if __name__ == '__main__':
    for scene in (home_charging, farm, highway, street): scene()
    street('street-skyline.svg', sky=False)
    tonal('street-skyline.svg', 'street-evergreen.svg', ('#0c2a20', '#235443', '#5f8b79', '#a9c3b7', '#eef3f0'))
    tonal('street-skyline.svg', 'street-navy.svg', ('#0a1b2d', '#1f4163', '#5b7d9d', '#a8bccf', '#eef2f6'))
    print('Drew', len(list(OUT.glob('*.svg'))), 'illustrations.')
