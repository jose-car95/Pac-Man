"""Pixel-art data for the two end screens. Writes end_data.js and previews."""
import json
import math
import random
import sys

W, H, C = 148, 90, 10          # background grid: 148x90 cells of 10 px
TC = 14                         # cell of the big titles, in px

FONT = {
 'A': "01110 10001 10001 11111 10001 10001 10001",
 'B': "11110 10001 10001 11110 10001 10001 11110",
 'C': "01110 10001 10000 10000 10000 10001 01110",
 'D': "11110 10001 10001 10001 10001 10001 11110",
 'E': "11111 10000 10000 11110 10000 10000 11111",
 'F': "11111 10000 10000 11110 10000 10000 10000",
 'G': "01110 10001 10000 10111 10001 10001 01111",
 'H': "10001 10001 10001 11111 10001 10001 10001",
 'I': "01110 00100 00100 00100 00100 00100 01110",
 'K': "10001 10010 10100 11000 10100 10010 10001",
 'L': "10000 10000 10000 10000 10000 10000 11111",
 'M': "10001 11011 10101 10101 10001 10001 10001",
 'O': "01110 10001 10001 10001 10001 10001 01110",
 'R': "11110 10001 10001 11110 10100 10010 10001",
 'S': "01111 10000 10000 01110 00001 00001 11110",
 'T': "11111 00100 00100 00100 00100 00100 00100",
 'V': "10001 10001 10001 10001 10001 01010 00100",
 'Y': "10001 10001 01010 00100 00100 00100 00100",
 '0': "01110 10001 10011 10101 11001 10001 01110",
 '1': "00100 01100 00100 00100 00100 00100 01110",
 '2': "01110 10001 00001 00010 00100 01000 11111",
 '4': "00010 00110 01010 10010 11111 00010 00010",
 '5': "11111 10000 11110 00001 00001 10001 01110",
}


def text_cells(text, scale=1, space=3):
    """Return (set of (x, y) cells, width in cells) of a pixel text."""
    cells = set()
    x = 0
    for i, ch in enumerate(text):
        if ch == ' ':
            x += space * scale + (scale if i else 0)
            continue
        rows = FONT[ch].split()
        for y, row in enumerate(rows):
            for k, bit in enumerate(row):
                if bit == '1':
                    for sy in range(scale):
                        for sx in range(scale):
                            cells.add((x + k * scale + sx, y * scale + sy))
        x += 5 * scale + scale
    return cells, x - scale


class Grid:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = [[None] * w for _ in range(h)]

    def put(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = col

    def get(self, x, y):
        return self.px[y][x] if 0 <= x < self.w and 0 <= y < self.h else None

    def text(self, cells, ox, oy, col, shadow=None):
        if shadow:
            for (x, y) in cells:
                self.put(ox + x + 1, oy + y + 1, shadow)
        for (x, y) in cells:
            self.put(ox + x, oy + y, col)

    def rects(self):
        """Merge horizontal runs of the same color: [x, y, w, h, hex]."""
        out = []
        for y, row in enumerate(self.px):
            x = 0
            while x < self.w:
                c = row[x]
                if c is None:
                    x += 1
                    continue
                s = x
                while x < self.w and row[x] == c:
                    x += 1
                out.append([s, y, x - s, 1, c])
        return out


def hex_rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def preview(grid, cell, path, bg=None):
    from PIL import Image
    img = Image.new('RGBA', (grid.w * cell, grid.h * cell), bg or (0, 0, 0, 0))
    px = img.load()
    for y in range(grid.h):
        for x in range(grid.w):
            c = grid.px[y][x]
            if c:
                r, g, b = hex_rgb(c)
                for yy in range(cell):
                    for xx in range(cell):
                        px[x * cell + xx, y * cell + yy] = (r, g, b, 255)
    img.save(path)


def checker(x, y):
    return (x + y) % 2 == 0


def star_cross(g, x, y, c, big=False):
    g.put(x, y, c)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        g.put(x + dx, y + dy, c)
    if big:
        for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)):
            g.put(x + dx, y + dy, c)


# ---------------------------------------------------------------- GAME OVER
def game_over():
    rnd = random.Random(42)
    g = Grid(W, H)
    cx, cy, sq = 74, 43, 0.8
    skies = ['#0b1033', '#090f2c', '#070b24', '#05081c']
    edges = [30, 52, 78]
    for y in range(H):
        for x in range(W):
            d = math.hypot(x - cx, (y - cy) / sq)
            idx = sum(1 for e in edges if d >= e)
            for k, e in enumerate(edges):
                if abs(d - e) < 1.1 and checker(x, y):
                    idx = k if idx > k else k + 1
            col = skies[idx]
            if y >= 82:
                col = '#04061a' if (y >= 83 or checker(x, y)) else col
            g.put(x, y, col)

    def free(x, y):
        if y >= 81 or y < 15:
            return False
        if 14 < y < 25 and abs(x - 74) < 37:
            return False
        return True

    dim = ['#3A4680', '#5A66A8', '#8890C8']
    for _ in range(150):
        x, y = rnd.randrange(W), rnd.randrange(H)
        if free(x, y) and math.hypot(x - cx, (y - cy) / sq) > 25:
            g.put(x, y, rnd.choice(dim))
    for _ in range(22):
        x, y = rnd.randrange(3, W - 3), rnd.randrange(3, H - 3)
        if free(x, y) and math.hypot(x - cx, (y - cy) / sq) > 30:
            star_cross(g, x, y, rnd.choice(dim[:2]))
    # absorbed stars: spiral trails falling to the centre
    trail = ['#2c3566', '#3A4680', '#5A66A8', '#8890C8', '#A3E9FF', '#FFFFFF']
    for _ in range(70):
        th = rnd.random() * 2 * math.pi
        r0 = rnd.uniform(28, 74)
        ln = rnd.randint(8, 18)
        for i in range(ln):
            r = r0 - i * 0.9
            if r < 24:
                break
            a = th + i * 0.045
            x = round(cx + r * math.cos(a))
            y = round(cy + sq * r * math.sin(a))
            if not free(x, y):
                continue
            k = min(5, int(5 * (1 - i / ln)))
            g.put(x, y, trail[k] if i else trail[min(5, k + 1)])
    # accretion disk
    purple = [('#F7C6FF', '#C46CF0'), ('#C46CF0', '#8E3FD0'),
              ('#8E3FD0', '#5A2A9E'), ('#5A2A9E', '#341A62')]
    for y in range(H):
        for x in range(W):
            dx, dy = x - cx, (y - cy) / sq
            rho = math.hypot(dx, dy)
            if rho < 8 or rho > 23.5:
                continue
            if 14.2 <= rho < 15.0 or 19.0 <= rho < 19.8:
                continue
            th = math.atan2(dy, dx)
            if rho < 9.2:
                g.put(x, y, '#A3E9FF')
                continue
            if rho > 21 and rnd.random() < (rho - 21) / 3.2:
                continue
            tier = 0 if rho < 12 else 1 if rho < 14.2 else 2 if rho < 19 else 3
            t = (th / (2 * math.pi) * 3 + rho * 0.11) % 1.0
            col = purple[tier][0 if t < 0.5 else 1]
            if 0.72 <= t < 0.82 and 12 <= rho < 19:
                col = '#B3203F'
            g.put(x, y, col)
    # event horizon with a faint 42
    for y in range(H):
        for x in range(W):
            if math.hypot(x - cx, (y - cy) / sq) < 8 and \
                    math.hypot(x - cx, y - cy) < 8:
                g.put(x, y, '#000005')
    for y in range(H):
        for x in range(W):
            dx, dy = x - cx, (y - cy) / sq
            if 7.2 <= math.hypot(dx, dy) < 8:
                g.put(x, y, '#3b1f6b')
    c42, w42 = text_cells('42')
    g.text(c42, cx - w42 // 2, cy - 3, '#2a1450')
    # subtitle
    sub, sw = text_cells('0 DAYS LEFT')
    g.text(sub, 74 - sw // 2, 17, '#FF8FA3', '#4A0E2E')
    return g


# ------------------------------------------------------------------ VICTORY
def victory():
    rnd = random.Random(7)
    g = Grid(W, H)
    sx, sy = 74, 39
    for y in range(H):
        for x in range(W):
            th = math.atan2(y - sy, x - sx)
            sector = int((th + math.pi) / (2 * math.pi) * 28) % 2
            d = math.hypot(x - sx, y - sy)
            a, b = ('#0f2260', '#0b1646') if d < 62 else ('#0b1646', '#0a0f2c')
            col = a if sector else b
            if abs(d - 62) < 1.1 and checker(x, y):
                col = '#0b1646'
            if y >= 82:
                col = '#090f2c' if (y >= 83 or checker(x, y)) else col
            g.put(x, y, col)
    # seal
    for y in range(H):
        for x in range(W):
            dx, dy = x - sx, y - sy
            rho = math.hypot(dx, dy)
            th = math.atan2(dy, dx)
            edge = 22.4 + 1.6 * max(0.0, math.cos(22 * th))
            if rho <= edge:
                g.put(x, y, '#FFE45E' if dx + dy < 10 else '#E0A800')
            if 20.4 <= rho < 21.4:
                g.put(x, y, '#8A5A00')
            if rho < 20.4:
                g.put(x, y, '#0f2a6e')
                if 19.0 <= rho < 20.0:
                    g.put(x, y, '#3DDC84' if dx + dy < 12 else '#1FA862')
    c42, w42 = text_cells('42')
    g.text(c42, sx - w42 // 2, sy - 16, '#FFD60A', '#8A5A00')
    c125, w125 = text_cells('125', scale=2)
    g.text(c125, sx - w125 // 2, sy - 6, '#3DDC84', '#0A5C34')
    for (x, y) in c125:
        if y < 2:
            g.put(sx - w125 // 2 + x, sy - 6 + y, '#B8FFD6')
    # ribbon with VALIDATED
    vt, vw = text_cells('VALIDATED')
    rw = vw + 8
    rx, ry = sx - rw // 2, sy + 10
    for y in range(ry, ry + 11):
        for x in range(rx, rx + rw):
            edge = y in (ry, ry + 10) or x in (rx, rx + rw - 1)
            g.put(x, y, '#0A5C34' if edge else '#1FA862')
    for x in range(rx + 1, rx + rw - 1):
        g.put(x, ry + 1, '#3DDC84')
    g.text(vt, sx - vw // 2, ry + 2, '#FFFFFF', '#0A5C34')
    # confetti
    cols = ['#FFD60A', '#3DDC84', '#A3E9FF', '#FF87C8', '#FF9B28', '#FFFFFF',
            '#2D5FEB', '#FF5A5A']
    pacx, pacy = 25, 53
    for _ in range(190):
        x, y = rnd.randrange(1, W - 2), rnd.randrange(14, 81)
        if math.hypot(x - sx, y - sy) < 28 or math.hypot(x - pacx, y - pacy) < 11:
            continue
        if 40 <= x <= 108 and y > 44:
            continue
        c = rnd.choice(cols)
        sh = rnd.choice(((1, 1), (2, 1), (1, 2), (1, 1)))
        for i in range(sh[0]):
            for j in range(sh[1]):
                g.put(x + i, y + j, c)
    for _ in range(16):
        x, y = rnd.randrange(4, W - 4), rnd.randrange(16, 78)
        if math.hypot(x - sx, y - sy) < 30 or math.hypot(x - pacx, y - pacy) < 13 \
                or (38 <= x <= 110 and y > 40):
            continue
        star_cross(g, x, y, rnd.choice(['#FFD60A', '#FFFFFF', '#A3E9FF']),
                   big=rnd.random() < 0.3)
    # pacgum trail towards the right
    for i, x in enumerate(range(104, 130, 5)):
        g.put(x, 52, '#FFD60A')
        g.put(x + 1, 52, '#FFD60A')
        g.put(x, 53, '#E0A800')
        g.put(x + 1, 53, '#E0A800')
    for dx in range(3):
        for dy in range(3):
            g.put(135 + dx, 51 + dy, '#FFE45E')
    # celebrating Pac-Man with a backwards cap
    R = 9
    for y in range(pacy - R - 1, pacy + R + 2):
        for x in range(pacx - R - 1, pacx + R + 2):
            dx, dy = x - pacx, y - pacy
            rho = math.hypot(dx + 0.0, dy + 0.0)
            if rho > R:
                continue
            th = math.degrees(math.atan2(dy, dx))
            if abs(th) < 34 and rho > 0.5:       # open mouth
                if dy > 1 and 3 < rho < R - 1.5:
                    g.put(x, y, '#FF5C8A')       # tongue
                else:
                    g.put(x, y, None if g.get(x, y) is None else
                          g.get(x, y))
                continue
            col = '#FFD60A'
            if dx + dy > 7:
                col = '#E0A800'
            if rho > R - 1 and dx + dy > 3:
                col = '#C99A00'
            g.put(x, y, col)
    # re-open the mouth: restore the sky behind it
    sky_g = victory_sky_cell
    for y in range(pacy - R, pacy + R + 1):
        for x in range(pacx - R, pacx + R + 1):
            dx, dy = x - pacx, y - pacy
            rho = math.hypot(dx, dy)
            th = math.degrees(math.atan2(dy, dx))
            if rho <= R and abs(th) < 34 and rho > 0.5 and \
                    not (dy > 1 and 3 < rho < R - 1.5):
                g.put(x, y, sky_g(x, y))
    for ex in (2, 3):
        for ey in (-5, -4, -3):
            g.put(pacx + ex, pacy + ey, '#1a1a2d')
    g.put(pacx + 2, pacy - 5, '#FFFFFF')
    # cap: orange crown, blue visor to the back (left), blue button
    base = pacy - 6
    for y in range(base - 5, base + 1):
        for x in range(pacx - 8, pacx + 9):
            dx, dy = x - pacx, y - base
            if math.hypot(dx, dy * 1.5) <= 6.6:
                g.put(x, y, '#FF6A33' if dx - dy < 4 else '#D94E1F')
    for x in range(pacx - 11, pacx - 5):
        g.put(x, base, '#1C86BA')
        g.put(x, base + 1, '#14688F')
    g.put(pacx, base - 5, '#1C86BA')
    # jump marks under Pac-Man
    for dx in (-4, 0, 4):
        g.put(pacx + dx, pacy + 12, '#A3E9FF')
        g.put(pacx + dx, pacy + 13, '#A3E9FF')
    return g


def victory_sky_cell(x, y):
    sx, sy = 74, 39
    th = math.atan2(y - sy, x - sx)
    sector = int((th + math.pi) / (2 * math.pi) * 28) % 2
    d = math.hypot(x - sx, y - sy)
    a, b = ('#0f2260', '#0b1646') if d < 62 else ('#0b1646', '#0a0f2c')
    return a if sector else b


# ------------------------------------------------------------------- TITLES
def title(text, light, mid, dark, extrude, outline):
    cells, w = text_cells(text, space=3)
    cols, rows = w + 3, 7 + 3
    g = Grid(cols, rows)
    face = {(x + 1, y + 1) for (x, y) in cells}
    body = set(face) | {(x + 1, y + 1) for (x, y) in face}
    ring = set()
    for (x, y) in body:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if (x + dx, y + dy) not in body:
                    ring.add((x + dx, y + dy))
    for (x, y) in ring:
        g.put(x, y, outline)
    for (x, y) in body:
        g.put(x, y, extrude)
    for (x, y) in face:
        r = y - 1
        g.put(x, y, light if r < 2 else mid if r < 5 else dark)
    return g


def main():
    out = {}
    gg = game_over()
    gv = victory()
    tg = title('GAME OVER', '#FF9AA9', '#E8355A', '#9B1B4B', '#4A0E2E', '#12031A')
    tv = title('VICTORY', '#FFF3A3', '#FFD60A', '#E8A100', '#8A5A00', '#0A0F2C')
    out['end_background_gameover'] = {'w': W * C, 'h': H * C, 'cell': C,
                                      'rects': gg.rects()}
    out['end_background_victory'] = {'w': W * C, 'h': H * C, 'cell': C,
                                     'rects': gv.rects()}
    out['title_game_over'] = {'w': tg.w * TC, 'h': tg.h * TC, 'cell': TC,
                              'rects': tg.rects()}
    out['title_victory'] = {'w': tv.w * TC, 'h': tv.h * TC, 'cell': TC,
                            'rects': tv.rects()}
    with open('end_data.js', 'w') as f:
        f.write('var END_DATA = ' + json.dumps(out, separators=(',', ':')) + ';\n')
    for k, v in out.items():
        print(k, v['w'], v['h'], len(v['rects']), 'rects')
    if '--preview' in sys.argv:
        import os
        os.makedirs('../maquetas/prev', exist_ok=True)
        preview(gg, C, '../maquetas/prev/p_gameover.png', (0, 0, 0, 255))
        preview(gv, C, '../maquetas/prev/p_victory.png', (0, 0, 0, 255))
        preview(tg, TC, '../maquetas/prev/p_title_go.png', None)
        preview(tv, TC, '../maquetas/prev/p_title_vic.png', None)


if __name__ == '__main__':
    main()
