"""Data for panel_victory / panel_game_over (pixel art, 6 px cell)."""
import json
import math
import random
from gen_end_art import Grid, text_cells, star_cross, title

CELL = 6
PW, PH = 624, 516            # panel size (without margin/shadow)
MARGIN = 24                  # transparent margin that holds the shadow
COLS, ROWS = PW // CELL, PH // CELL   # 104 x 86
ZONE = (144, 252, 336, 186)  # free text zone, panel coordinates (px)
ZFRAME = (136, 244, 352, 202)  # thin frame around the zone (px)
CX, CY = 52, 31              # centre of the band, in cells


def cell_rect(x0, y0, x1, y1):
    return (x0 * CELL, y0 * CELL, x1 * CELL, y1 * CELL)


def inside(x, y, r):
    px, py = x * CELL, y * CELL
    return r[0] <= px < r[2] and r[1] <= py < r[3]


def keepouts(title_rect):
    zf = (ZFRAME[0] - 6, ZFRAME[1] - 6, ZFRAME[0] + ZFRAME[2] + 6,
          ZFRAME[1] + ZFRAME[3] + 6)
    return [title_rect, zf]


def border(x, y):
    return x < 3 or y < 3 or x >= COLS - 3 or y >= ROWS - 3


def zone_frame_px():
    x, y, w, h = ZFRAME
    out = [[x, y, w, 2, '#1F4B73'], [x, y + h - 2, w, 2, '#1F4B73'],
           [x, y, 2, h, '#1F4B73'], [x + w - 2, y, 2, h, '#1F4B73']]
    for (cx, cy) in ((x, y), (x + w - 6, y), (x, y + h - 6),
                     (x + w - 6, y + h - 6)):
        out.append([cx, cy, 6, 6, '#3278A1'])
    return out


# --------------------------------------------------------------- GAME OVER
def game_over():
    rnd = random.Random(5)
    g = Grid(COLS, ROWS)
    title_rect = (42 - 6, 20 - 6, 42 + 540 + 6, 120 + 6)
    ko = keepouts(title_rect)

    def free(x, y):
        return not border(x, y) and not any(inside(x, y, r) for r in ko)

    sq = 0.8
    trail = ['#2c3566', '#3A4680', '#5A66A8', '#8890C8', '#A3E9FF', '#FFFFFF']
    dim = ['#3A4680', '#5A66A8', '#8890C8']
    for _ in range(70):
        x, y = rnd.randrange(COLS), rnd.randrange(ROWS)
        if free(x, y) and math.hypot(x - CX, (y - CY) / sq) > 20:
            g.put(x, y, rnd.choice(dim))
    for _ in range(190):
        th = rnd.random() * 2 * math.pi
        r0 = rnd.uniform(22, 70)
        ln = rnd.randint(7, 16)
        for i in range(ln):
            r = r0 - i * 0.9
            if r < 24:
                break
            a = th + i * 0.05
            x = round(CX + r * math.cos(a))
            y = round(CY + sq * r * math.sin(a))
            if not free(x, y):
                continue
            k = min(5, int(5 * (1 - i / ln)))
            g.put(x, y, trail[k] if i else trail[min(5, k + 1)])
    # accretion disk (tilted: flat ellipse) with spiral arms
    purple = [('#F7C6FF', '#C46CF0'), ('#C46CF0', '#8E3FD0'),
              ('#8E3FD0', '#5A2A9E'), ('#5A2A9E', '#341A62')]
    e = 0.30
    for y in range(CY - 11, CY + 12):
        for x in range(COLS):
            dx, dy = x - CX, y - CY
            rho = math.hypot(dx, dy / e)
            if rho < 6 or rho > 41:
                continue
            if 18 <= rho < 19.5 or 27 <= rho < 28.5:
                continue
            if rho > 34 and rnd.random() < (rho - 34) / 7.5:
                continue
            if border(x, y) or any(inside(x, y, r) for r in ko):
                continue
            th = math.atan2(dy / e, dx)
            tier = 0 if rho < 11 else 1 if rho < 18 else 2 if rho < 27 else 3
            t = (th / (2 * math.pi) * 3 + rho * 0.075) % 1.0
            col = purple[tier][0 if t < 0.5 else 1]
            if 0.72 <= t < 0.84 and 11 <= rho < 27:
                col = '#B3203F'
            g.put(x, y, col)
    for y in range(CY - 8, CY + 9):
        for x in range(CX - 8, CX + 9):
            d = math.hypot(x - CX, y - CY)
            if d < 4.2:
                g.put(x, y, '#000005')
            elif d < 5.2:
                g.put(x, y, '#A3E9FF')
    return g


# ----------------------------------------------------------------- VICTORY
def victory():
    rnd = random.Random(9)
    g = Grid(COLS, ROWS)
    title_rect = (92 - 6, 20 - 6, 92 + 440 + 6, 120 + 6)
    ko = keepouts(title_rect)
    ko.append(cell_rect(38, 20, 66, 41))           # Pac-Man
    ko.append(cell_rect(58, 28, 103, 36))          # the pacgums
    ko.append(cell_rect(15, 28, 36, 38))
    ko.append(cell_rect(15, 75, 89, 84))           # the "42" strip
    cols = ['#FFD60A', '#3DDC84', '#A3E9FF', '#FF87C8', '#FF9B28', '#FFFFFF',
            '#2D5FEB', '#FF5A5A']

    def free(x, y):
        return not border(x, y) and not any(inside(x, y, r) for r in ko)

    for _ in range(330):
        x, y = rnd.randrange(COLS), rnd.randrange(ROWS)
        if not free(x, y):
            continue
        c = rnd.choice(cols)
        sh = rnd.choice(((1, 1), (2, 1), (1, 2), (1, 1)))
        if all(free(x + i, y + j) for i in range(sh[0]) for j in range(sh[1])):
            for i in range(sh[0]):
                for j in range(sh[1]):
                    g.put(x + i, y + j, c)
    for _ in range(40):
        x, y = rnd.randrange(4, COLS - 4), rnd.randrange(4, ROWS - 4)
        if all(free(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
            star_cross(g, x, y, rnd.choice(['#FFD60A', '#FFFFFF', '#A3E9FF']))
    # "42" strip
    c42, w42 = text_cells('42')
    g.text(c42, CX - w42 // 2, 76, '#FFD60A', '#8A5A00')
    for sx in (30, 40, 64, 74):
        star_cross(g, sx, 79, '#FFD60A' if sx in (30, 74) else '#FFFFFF')
    # pacgum trail in front of Pac-Man
    for x in range(60, 96, 6):
        for dx in (0, 1):
            g.put(x + dx, 31, '#FFD60A')
            g.put(x + dx, 32, '#E0A800')
    for dx in range(3):
        for dy in range(3):
            g.put(98 + dx, 30 + dy, '#FFE45E' if dy < 2 else '#E0A800')
    star_cross(g, 20, 30, '#FFD60A')
    star_cross(g, 31, 36, '#FFFFFF')
    star_cross(g, 84, 25, '#A3E9FF')
    # Pac-Man with a backwards cap, celebrating
    pcx, pcy, R = 52, 32, 7
    for y in range(pcy - R, pcy + R + 1):
        for x in range(pcx - R, pcx + R + 1):
            dx, dy = x - pcx, y - pcy
            rho = math.hypot(dx, dy)
            if rho > R:
                continue
            th = math.degrees(math.atan2(dy, dx))
            if abs(th) < 34 and rho > 0.5:
                if dy > 1 and 3 < rho < R - 1.5:
                    g.put(x, y, '#FF5C8A')
                continue
            col = '#FFD60A'
            if dx + dy > 6:
                col = '#E0A800'
            if rho > R - 1 and dx + dy > 3:
                col = '#C99A00'
            g.put(x, y, col)
    for ex in (2, 3):
        for ey in (-4, -3, -2):
            g.put(pcx + ex, pcy + ey, '#1a1a2d')
    g.put(pcx + 2, pcy - 4, '#FFFFFF')
    base = pcy - 5
    for y in range(base - 5, base + 1):
        for x in range(pcx - 8, pcx + 9):
            dx, dy = x - pcx, y - base
            if math.hypot(dx, dy * 1.5) <= 6.6:
                g.put(x, y, '#FF6A33' if dx - dy < 4 else '#D94E1F')
    for x in range(pcx - 9, pcx - 5):
        g.put(x, base, '#1C86BA')
        g.put(x, base + 1, '#14688F')
    g.put(pcx, base - 5, '#1C86BA')
    return g


def main():
    out = {'cell': CELL, 'pw': PW, 'ph': PH, 'margin': MARGIN, 'zone': ZONE,
           'zframe': zone_frame_px()}
    gg, gv = game_over(), victory()
    tg = title('GAME OVER', '#FF9AA9', '#E8355A', '#9B1B4B', '#4A0E2E',
               '#12031A')
    tv = title('VICTORY', '#FFF3A3', '#FFD60A', '#E8A100', '#8A5A00',
               '#0A0F2C')
    out['game_over'] = {'art': gg.rects(),
                        'title': {'ox': 42, 'oy': 20, 'cell': 10,
                                  'rects': tg.rects()}}
    out['victory'] = {'art': gv.rects(),
                      'title': {'ox': 92, 'oy': 20, 'cell': 10,
                                'rects': tv.rects()}}
    with open('panels_data.js', 'w') as f:
        f.write('var PANELS = ' + json.dumps(out, separators=(',', ':'))
                + ';\n')
    print('game_over', len(out['game_over']['art']), 'victory',
          len(out['victory']['art']),
          'title widths', tg.w * 10, tv.w * 10)


main()
