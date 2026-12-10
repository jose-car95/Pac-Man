"""Data for screen_game_over / screen_victory / screen_highscores (1480x900)."""
import json
import math
import random
from PIL import Image
from gen_end_art import FONT, text_cells, Grid, star_cross

C = 10
GW, GH = 148, 90
NAVY = '#0A0F2C'
TC = 12                       # cell of the big title letters (px)


def hx(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def mix(a, b, t):
    A, B = hx(a), hx(b)
    return '#%02x%02x%02x' % tuple(round(A[i] + (B[i] - A[i]) * t)
                                   for i in range(3))


class Screen:
    def __init__(self, seed, keepouts):
        self.rnd = random.Random(seed)
        self.g = Grid(GW, GH)
        self.occ = set()
        self.keep = keepouts          # px rects (x0, y0, x1, y1)
        self.px = []                  # extra px rects [x, y, w, h, col]

    # ---- helpers
    def kept(self, i, j, m=1):
        for (x0, y0, x1, y1) in self.keep:
            if (i + m + 1) * C > x0 and (i - m) * C < x1 and \
                    (j + m + 1) * C > y0 and (j - m) * C < y1:
                return True
        return False

    def mark(self, cells, m=1):
        for (i, j) in cells:
            for a in range(-m, m + 1):
                for b in range(-m, m + 1):
                    self.occ.add((i + a, j + b))

    def is_free(self, cells, m=1):
        return all((i + a, j + b) not in self.occ
                   for (i, j) in cells
                   for a in range(-m, m + 1) for b in range(-m, m + 1)) \
            and not any(self.kept(i, j, 0) for (i, j) in cells)

    # ---- sky: 4 bands with dotted edges
    def sky(self):
        bands = [(0, '#070b24'), (22, '#090f2c'), (45, '#0b1334'),
                 (67, '#0e173d')]
        for y in range(GH):
            col = [c for (r, c) in bands if y >= r][-1]
            for x in range(GW):
                self.g.put(x, y, col)
        for k in range(1, 4):
            r0, col = bands[k]
            prev = bands[k - 1][1]
            for i in range(GW):
                if (i // 2) % 2 == 0 and self.rnd.random() < 0.92:
                    self.g.put(i, r0 - 1, col)
                elif self.rnd.random() < 0.5:
                    self.g.put(i, r0, prev)

    # ---- planets
    def planet(self, cx, cy, R, pal, ring=None, ringlen=0, craters=(),
               L=(-0.55, -0.83)):
        cells = {}
        for dy in range(-R - 1, R + 2):
            for dx in range(-R - 1, R + 2):
                if dx * dx + dy * dy <= R * R + R * 0.6:
                    s = (dx * L[0] + dy * L[1]) / max(R, 1)
                    t = 0 if s > 0.45 else 1 if s > 0.0 else \
                        2 if s > -0.45 else 3
                    cells[(cx + dx, cy + dy)] = pal[t]
        for (dx, dy, w, h, ci) in craters:
            for a in range(w):
                for b in range(h):
                    if (cx + dx + a, cy + dy + b) in cells:
                        cells[(cx + dx + a, cy + dy + b)] = pal[ci]
        if ring:
            for dx in range(-ringlen, ringlen + 1):
                dy = round(dx * 0.18)
                cells[(cx + dx, cy + dy)] = ring
                if abs(dx) > R and abs(dx) < ringlen - 1:
                    cells[(cx + dx, cy + dy + 1)] = mix(ring, '#0e173d', 0.35)
        for (i, j), c in cells.items():
            self.g.put(i, j, c)
        self.mark(cells.keys(), 1)

    # ---- stars
    def stars(self, nbig=9, nsmall=24, ndot=75):
        BRIGHT = ['#FFFFFF', '#A6EAF2', '#FF8A66', '#FFE96B', '#86E3C3',
                  '#8890C8']
        DIM = ['#3A4680', '#5A66A8', '#8890C8']
        rnd = self.rnd

        def band(j):
            return j < 15 or j >= 82

        def go(kind, count):
            n = tries = 0
            while n < count and tries < 20000:
                tries += 1
                i, j = rnd.randint(2, GW - 3), rnd.randint(2, GH - 3)
                if kind == 'dot':
                    cells = [(i, j)]
                elif kind == 'small':
                    cells = [(i, j), (i - 1, j), (i + 1, j), (i, j - 1),
                             (i, j + 1)]
                else:
                    cells = [(i, j), (i - 1, j), (i + 1, j), (i, j - 1),
                             (i, j + 1), (i - 2, j), (i + 2, j), (i, j - 2),
                             (i, j + 2)]
                if band(j):
                    if kind == 'big' or rnd.random() < 0.82:
                        continue
                if not self.is_free(cells, 1 if kind != 'dot' else 0):
                    continue
                if kind == 'dot':
                    c = rnd.choice(DIM) if rnd.random() < 0.7 \
                        else rnd.choice(BRIGHT)
                    if band(j):
                        c = rnd.choice(DIM)
                    self.g.put(i, j, c)
                else:
                    c = rnd.choice(BRIGHT)
                    if band(j):
                        c = rnd.choice(['#8890C8', '#A6EAF2'])
                    arm = mix(c, '#0e173d', 0.45)
                    self.g.put(i, j, c)
                    for (a, b) in cells[1:5]:
                        self.g.put(a, b, arm)
                    if kind == 'big':
                        far = mix(c, '#0e173d', 0.7)
                        for (a, b) in cells[5:]:
                            self.g.put(a, b, far)
                self.mark(cells, 0 if kind == 'dot' else 1)
                n += 1
        go('big', nbig)
        go('small', nsmall)
        go('dot', ndot)


Y = ['#FFE96B', '#F2D200', '#C9A800', '#8A6E00']
T = ['#A6EAF2', '#5CC0D8', '#3A97B4', '#25708F']
G = ['#86E3C3', '#2BB58C', '#1E8A6E', '#14634F']
Rr = ['#FF8A66', '#F0603F', '#D4412A', '#A62B1A']


# ------------------------------------------------------------ title & box
def title_px(text, light, mid, dark, extrude):
    """Big letters: face in 3 tones plus a one-cell extrusion. Returns
    (rects in px relative to the top left corner, width, height)."""
    cells, w = text_cells(text, space=3)
    out = []
    for (x, y) in cells:
        out.append([(x + 1) * TC, (y + 1) * TC, TC, TC, extrude])
    for (x, y) in cells:
        col = light if y < 2 else mid if y < 5 else dark
        out.append([x * TC, y * TC, TC, TC, col])
    return out, (w + 1) * TC, 8 * TC


def title_block(text, colors, frame_y=48, frame_h=132, pad=40):
    rects, tw, th = title_px(text, *colors)
    fw = tw + 2 * pad
    fx = (1480 - fw) // 2
    tx = fx + pad
    ty = frame_y + (frame_h - th) // 2
    px = [[tx + r[0], ty + r[1], r[2], r[3], r[4]] for r in rects]
    return {'x': fx, 'y': frame_y, 'w': fw, 'h': frame_h}, px


def box_px(x, y, w, h):
    out = [[x, y, w, h, NAVY]]
    B = '#3278A1'
    out += [[x, y, w, 2, B], [x, y + h - 2, w, 2, B],
            [x, y, 2, h, B], [x + w - 2, y, 2, h, B]]
    for (cx, cy) in ((x, y), (x + w - 8, y), (x, y + h - 8),
                     (x + w - 8, y + h - 8)):
        out.append([cx, cy, 8, 8, '#A3E9FF'])
    return out


# ------------------------------------------------------------------ Pac-Man
def pacman(g, cx, cy, R, axis=0, half=34, cap=True, teeth=False,
           tongue=False):
    L = (-0.55, -0.83)
    for y in range(cy - R - 1, cy + R + 2):
        for x in range(cx - R - 1, cx + R + 2):
            dx, dy = x - cx, y - cy
            rho = math.hypot(dx, dy)
            if rho > R + 0.2:
                continue
            ang = math.degrees(math.atan2(dy, dx))
            diff = (ang - axis + 180) % 360 - 180
            if abs(diff) < half and rho > 0.5:
                if tongue and diff > 6 and 2.5 < rho < R - 1.2:
                    g.put(x, y, '#FF5C8A')
                continue
            s = (dx * L[0] + dy * L[1]) / R
            col = '#FFE96B' if s > 0.45 else '#FFD60A' if s > 0 else \
                '#E0A800' if s > -0.45 else '#C99A00'
            g.put(x, y, col)
    if teeth:
        for sign in (-1, 1):
            a = math.radians(axis + sign * half)
            for rho in range(2, R):
                if rho % 2 == 0:
                    g.put(cx + round(rho * math.cos(a)),
                          cy + round(rho * math.sin(a)), '#FFFFFF')
    ex, ey = cx + max(1, R // 4), cy - max(2, R // 2)
    eh = 2 if R >= 7 else 1
    for i in range(eh):
        for j in range(eh + 1):
            g.put(ex + i, ey + j, '#1a1a2d')
    g.put(ex, ey, '#FFFFFF')
    if cap:
        base = cy - R + 2
        w = R + 0.8
        for y in range(base - 5, base + 1):
            for x in range(cx - R - 2, cx + R + 3):
                dx, dy = x - cx, y - base
                if dy <= 0 and (dx / w) ** 2 + (dy / 4.4) ** 2 <= 1:
                    g.put(x, y, '#FF6A33' if dx - dy < w * 0.5 else '#D94E1F')
        for x in range(cx - R - 3, cx - R + 2):
            g.put(x, base, '#1C86BA')
            g.put(x, base + 1, '#14688F')
        g.put(cx, base - 5, '#1C86BA')


# ----------------------------------------------------------- GAME OVER hero
def hero_game_over(s):
    """Black hole. Returns the overlay grid (accretion band in front)."""
    g = s.g
    cx, cy, a, b = 74, 39, 14, 14.5
    rnd = s.rnd
    # purple glow: 3 dithered tiers, elliptical so it fades before the clip
    GA, GB = 27, 18
    for y in range(19, 57):
        for x in range(GW):
            dx, dy = x - cx, y - cy
            w = math.hypot(dx / GA, dy / GB)
            if w >= 1.0:
                continue
            ck = (x + y) % 2 == 0
            if w < 0.55 and ck:
                g.put(x, y, '#36186a')
            elif w < 0.72 and ck and x % 2 == 0:
                g.put(x, y, '#2a1450')
            elif w < 0.9 and (x % 2 == 0 and y % 2 == 0):
                g.put(x, y, '#1a0c38')
    for y in range(19, 57):
        for x in range(GW):
            dx, dy = x - cx, y - cy
            u = math.hypot(dx / a, dy / b)
            if u < 1.0:
                g.put(x, y, '#000005')
                # faint inner lensing sparkle near the rim
                if u > 0.9 and (x * 7 + y * 3) % 5 == 0:
                    g.put(x, y, '#12304a')
            elif u < 1.07:
                g.put(x, y, '#EFFFFF' if (dy < 0 and (x + y) % 4 == 0)
                      else '#A3E9FF' if dy < 4 else '#4FB6D0')
            elif dy < 4 and u < 1.15:
                g.put(x, y, '#FFE45E')
            elif dy < 4 and u < 1.22:
                g.put(x, y, '#FFD60A')
            elif dy < 4 and u < 1.29:
                g.put(x, y, '#FF7A4D')
            elif dy < 4 and u < 1.36:
                g.put(x, y, '#E8431D')
    # thin lower rim glow
    ov = Grid(GW, GH)
    bcx, bcy, ba, bb = 74, 42, 36, 5.5
    tiers = ['#FFF3A3', '#FFD60A', '#FFB02E', '#FF7A4D', '#E8431D',
             '#B02E10', '#6E1608']
    lims = [0.16, 0.34, 0.48, 0.62, 0.78, 0.9, 1.0]
    for y in range(int(bcy - bb) - 1, int(bcy + bb) + 2):
        for x in range(bcx - ba - 1, bcx + ba + 2):
            v = math.hypot((x - bcx) / ba, (y - bcy) / bb)
            if v >= 1.0:
                continue
            if not (y >= bcy - 1 or abs(x - bcx) > a + 1):
                continue
            k = next(i for i, l in enumerate(lims) if v < l)
            # dither across tier boundaries
            if k > 0 and v > lims[k] - 0.035 and (x + y) % 2 == 0:
                k = min(k + 1, len(tiers) - 1)
            col = tiers[k]
            # swirl streaks: darker rows following the disk
            if (y - int(bcy)) % 3 == 0 and v > 0.3 and (x + y) % 5 < 3:
                col = tiers[min(k + 1, len(tiers) - 1)]
            ov.put(x, y, col)
    for x in range(bcx - a, bcx + a + 1):
        ov.put(x, bcy - 1, '#FFE45E')
    # sparks pulled into the disk
    for (x, y, c) in ((38, 41, '#FFB02E'), (36, 44, '#FF7A4D'),
                      (110, 41, '#FFB02E'), (112, 43, '#FF7A4D'),
                      (44, 37, '#FFD60A'), (104, 38, '#FFD60A'),
                      (31, 42, '#E8431D'), (117, 42, '#E8431D')):
        ov.put(x, y, c)
    return ov


# ------------------------------------------------------------ VICTORY hero
def hero_victory(s):
    g = s.g
    cx, cy = 74, 37
    A, B = 25, 18
    for y in range(19, 57):
        for x in range(GW):
            dx, dy = x - cx, y - cy
            th = math.atan2(dy / B, dx / A)
            edge = 0.96 + 0.045 * max(0.0, math.cos(26 * th))
            u = math.hypot(dx / A, dy / B)
            if u > edge:
                continue
            col = '#FFE45E' if dx / A + dy / B < 0.35 else '#E0A800'
            if 0.86 <= u < 0.91:
                col = '#8A5A00'
            elif u < 0.86:
                col = '#0f2a6e'
                if 0.77 <= u < 0.83:
                    col = '#3DDC84' if dx / A + dy / B < 0.3 else '#1FA862'
            g.put(x, y, col)
    c42, w42 = text_cells('42', scale=2)
    ox, oy = 74 - w42 // 2, 31
    for (x, y) in c42:
        g.put(ox + x + 2, oy + y + 2, '#8A5A00')
    for (x, y) in c42:
        g.put(ox + x + 1, oy + y + 1, '#E8A100')
    for (x, y) in c42:
        col = '#FFF3A3' if y < 5 else '#FFD60A' if y < 14 else '#E8A100'
        g.put(ox + x, oy + y, col)
    star_cross(g, 74, 23, '#FFD60A')
    trophy(g, 117, 30)
    for (sx, sy) in ((113, 28), (134, 31), (120, 48)):
        star_cross(g, sx, sy, '#FFD60A')


def confetti(s, count=420):
    cols = ['#FFD60A', '#3DDC84', '#A3E9FF', '#FF87C8', '#FF9B28', '#FFFFFF',
            '#2D5FEB', '#FF5A5A']
    rnd = s.rnd
    n = tries = 0
    while n < count and tries < 40000:
        tries += 1
        x, y = rnd.randrange(1, GW - 2), rnd.randrange(1, GH - 2)
        sh = rnd.choice(((1, 1), (2, 1), (1, 2), (1, 1)))
        cells = [(x + i, y + j) for i in range(sh[0]) for j in range(sh[1])]
        if not s.is_free(cells, 0) or any(
                s.g.get(i, j) not in (None,) and (i, j) in s.occ
                for (i, j) in cells):
            continue
        c = rnd.choice(cols)
        for (i, j) in cells:
            s.g.put(i, j, c)
        s.mark(cells, 0)
        n += 1


# ------------------------------------------------------------- HIGHSCORES
def trophy(g, ox, oy):
    """Golden cup, 14 cols x 15 rows."""
    rows = [
        "..GGGGGGGGGG..",
        "GGGGGGGGGGGGGG",
        "G.GGGGGGGGGG.G",
        "G.GGGGGGGGGG.G",
        "G.GGGGGGGGGG.G",
        "GGGGGGGGGGGGGG",
        "..GGGGGGGGGG..",
        "...GGGGGGGG...",
        ".....GGGG.....",
        "......GG......",
        "......GG......",
        "....GGGGGG....",
        "...BBBBBBBB...",
        "...BBBBBBBB...",
        "..BBBBBBBBBB..",
    ]
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == '.':
                continue
            if ch == 'B':
                col = '#8A5A00' if y == 14 else '#C99A00'
            else:
                col = '#FFF3A3' if x < 4 else '#FFD60A' if x < 9 else '#E0A800'
                if y >= 6 and x > 9:
                    col = '#C99A00'
            g.put(ox + x, oy + y, col)
    star_cross(g, ox + 7, oy + 3, '#FFFFFF')


COL = {'L': '#FFF08A', 'Y': '#FFD60A', 'D': '#E5AD00', 'B': '#B98300',
       'O': '#FF6A33', 'K': '#D94E1F', 'V': '#1C86BA', 'v': '#14688F',
       'E': '#15152B', 'W': '#FFFFFF', 'T': '#E8507F'}
PRIO = 'EWVvT'


def base16(tongue=False):
    """Hand-composed 16x16 Pac-Man (asset look), facing right."""
    cells = {}
    for r in range(16):
        for c in range(16):
            x, y = c + 0.5, r + 0.5
            dx, dy = x - 8.0, y - 8.6
            rho = math.hypot(dx, dy)
            if rho > 7.7:
                continue
            ang = math.degrees(math.atan2(y - 9.4, x - 8.2))
            mouth = (x > 8.2) and abs(ang) < 36 and r >= 6
            if mouth:
                continue
            sh = (dx * -0.55 + dy * -0.83) / 7.7
            k = 'L' if sh > 0.55 else 'Y' if sh > 0.0 else \
                'D' if sh > -0.5 else 'B'
            if r >= 7 and x > 8.2 and 36 <= abs(ang) < 62 and 3.2 < rho < 7:
                k = 'T' if (tongue and ang > 0) else 'W'
            cells[(c, r)] = k
    for r in range(0, 6):
        for c in range(16):
            ex = ((c + 0.5 - 8) / 7.6) ** 2 + ((r + 0.5 - 5.4) / 5.0) ** 2
            if ex <= 1:
                lit = ((c + 0.5 - 8) * -0.55 + (r + 0.5 - 5) * -0.83) > -2.5
                cells[(c, r)] = 'O' if lit else 'K'
    for c in range(1, 15):
        if (c, 5) in cells:
            cells[(c, 5)] = 'K'
    for c in range(0, 3):
        cells[(c, 4)] = 'V'
        cells[(c, 5)] = 'v'
    for (c, r) in ((9, 6), (10, 6), (9, 7), (10, 7)):
        cells[(c, r)] = 'E'
    return cells


def pac_cells(ci, cj, rot, scale, tongue=False):
    """Rotate the hand-made 16x16 sprite `rot` degrees counter-clockwise
    and resample it onto the 10 px grid (centre in cell units)."""
    base = base16(tongue)
    a = math.radians(rot)
    ca, sa = math.cos(a), math.sin(a)
    g = Grid(GW, GH)
    n = int(11 * scale) + 3
    for j in range(int(cj) - n, int(cj) + n + 1):
        for i in range(int(ci) - n, int(ci) + n + 1):
            cnt = {}
            tot = 0
            for sy in range(4):
                for sx in range(4):
                    dx = i + (sx + 0.5) / 4 - ci
                    dy = j + (sy + 0.5) / 4 - cj
                    u = (dx * ca - dy * sa) / scale
                    v = (dx * sa + dy * ca) / scale
                    k = base.get((int(math.floor(u + 8)),
                                  int(math.floor(v + 8))))
                    if k:
                        tot += 1
                        cnt[k] = cnt.get(k, 0) + 1
            if tot >= 7:
                pick = max(cnt, key=cnt.get)
                for f in PRIO:
                    if cnt.get(f, 0) >= 4:
                        pick = f
                        break
                g.put(i, j, COL[pick])
    return g


def build(name):
    frame_y, frame_h = 48, 132
    if name == 'game_over':
        fr, tpx = title_block('GAME OVER', ('#FF7A4D', '#E8431D', '#B02E10',
                                            '#5A1608'))
    elif name == 'victory':
        fr, tpx = title_block('VICTORY', ('#FFF3A3', '#FFD60A', '#E8A100',
                                          '#8A5A00'))
    else:
        fr, tpx = title_block('HIGHSCORES', ('#FFF3A3', '#FFD60A', '#E8A100',
                                             '#8A5A00'))
    if name == 'highscores':
        box = (460, 220, 560, 470)
    else:
        box = (480, 580, 520, 220)
    keep = [(fr['x'] - 40, fr['y'] - 40, fr['x'] + fr['w'] + 40,
             fr['y'] + fr['h'] + 40),
            (box[0] - 30, box[1] - 30, box[0] + box[2] + 30,
             box[1] + box[3] + 30),
            (0, 805, 790, 900)]
    if name != 'highscores':
        keep.append((330, 180, 1150, 575))     # hero area
    else:
        keep.append((190, 50, 330, 200))       # trophy
        keep.append((1160, 60, 1400, 200))     # 42
    s = Screen({'game_over': 21, 'victory': 22, 'highscores': 23}[name], keep)
    s.sky()
    if name == 'game_over':
        s.planet(14, 71, 10, G, craters=[(-4, -3, 2, 1, 3), (2, 4, 3, 2, 3),
                                         (-1, 7, 2, 1, 3)])
        s.planet(131, 11, 5, T, craters=[(-1, -1, 2, 1, 3)])
        s.planet(121, 74, 2, Y)
        s.planet(139, 78, 9, Rr, craters=[(-4, -4, 3, 2, 3), (2, 2, 2, 2, 3)])
    elif name == 'victory':
        s.planet(14, 14, 5, Y, ring='#FF8A66', ringlen=9,
                 craters=[(-2, -2, 2, 1, 3)])
        s.planet(133, 12, 5, T, craters=[(-1, -1, 2, 1, 3)])
        s.planet(14, 74, 8, G, craters=[(-3, -2, 2, 1, 3), (1, 3, 2, 1, 3)])
        s.planet(139, 79, 11, Rr, craters=[(-5, -5, 3, 2, 3), (2, 2, 2, 2, 3)])
    else:
        s.planet(11, 38, 6, Y, ring='#FF8A66', ringlen=10,
                 craters=[(-2, -2, 2, 1, 3), (1, 2, 1, 1, 3)])
        s.planet(15, 70, 8, G, ring='#A6EAF2', ringlen=12,
                 craters=[(-2, -1, 1, 1, 3), (1, 3, 2, 1, 3)])
        s.planet(135, 38, 7, T, craters=[(-2, -2, 2, 1, 3), (2, 2, 1, 1, 3)])
        s.planet(139, 78, 12, Rr, craters=[(-5, -5, 3, 2, 3), (2, 2, 2, 2, 3),
                                           (-3, 6, 2, 2, 3)])
        s.planet(128, 60, 2, Y)
    s.stars()
    overlay = []
    sprites = []
    if name == 'game_over':
        ov = hero_game_over(s)
        overlay = ov.rects()
        sprites = [{'file': 'pac_gameover_src.png', 'cx': 740, 'cy': 332,
                    'size': 144, 'rot': -25}]
    elif name == 'victory':
        import pac_pixel
        overlay = [[17 + x, 29 + y, 1, 1, c] for x, y, c in
                   pac_pixel.pix('../png/player_right_1.png', 19, 14)]
        hero_victory(s)
        s.keep += [(130, 250, 370, 540), (1040, 250, 1450, 540),
                   (440, 190, 1040, 575)]
        confetti(s, 70)
    else:
        trophy(s.g, 18, 5)
        
        c42, w42 = text_cells('42', scale=2)
        ox, oy = 128 - w42 // 2, 6
        for (x, y) in c42:
            s.g.put(ox + x + 1, oy + y + 1, '#8A5A00')
        for (x, y) in c42:
            s.g.put(ox + x, oy + y, '#FFF3A3' if y < 4 else '#FFD60A')
        # golden pacgums on both sides of the table
        for col in (39, 108):
            for r in range(25, 70, 4):
                for dx in (0, 1):
                    s.g.put(col + dx, r, '#FFD60A')
                    s.g.put(col + dx, r + 1, '#E0A800')
        for (px_, py_) in ((38, 22), (107, 22), (38, 70), (107, 70)):
            for i in range(3):
                for j in range(3):
                    s.g.put(px_ + i, py_ + j,
                            '#FFE45E' if j < 2 else '#E0A800')
    return {'cells': s.g.rects(), 'frame': fr, 'title': tpx,
            'box': box_px(*box), 'boxrect': list(box),
            'overlay': overlay, 'sprites': sprites}


def main():
    out = {'cell': C}
    for n in ('game_over', 'victory', 'highscores'):
        out[n] = build(n)
        print(n, len(out[n]['cells']), 'rects; frame', out[n]['frame'])
    with open('screens_data.js', 'w') as f:
        f.write('var SCREENS = ' + json.dumps(out, separators=(',', ':'))
                + ';\n')


main()
