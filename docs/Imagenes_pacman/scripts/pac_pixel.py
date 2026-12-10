"""Real player sprite -> clean 10 px pixel art.

Every source pixel is classified into a material (body, cap, visor, eye,
teeth, tongue) by hue; each grid cell takes the majority material and the
mean lightness of that material picks a step of a fixed clean ramp.
"""
import colorsys
from PIL import Image

RAMPS = {
    'body': ['#7E6604', '#A88A06', '#D2AE08', '#F2CC0A', '#FFDF30',
             '#FFF09A'],
    'cap': ['#6E2410', '#9E2F14', '#C8461E', '#E8602E', '#FF8450'],
    'visor': ['#0F4E6E', '#14658C', '#1F86BA', '#2AA0D8', '#7FD0F2'],
    'eye': ['#14110F'],
    'teeth': ['#D8DDE6', '#FFFFFF'],
    'tongue': ['#8E1E40', '#C42F5C', '#E8507F'],
}


def material(r, g, b):
    h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    h *= 360
    if l < 0.13:
        return 'eye', l
    if s < 0.18 and l > 0.75:
        return 'teeth', l
    if 180 <= h <= 230:
        return 'visor', l
    if 300 <= h or h < 0 or (h > 320):
        return 'tongue', l
    if 36 <= h <= 70:
        return 'body', l
    if h < 36:
        if s > 0.5 and l > 0.45 and 330 > h > 300:
            return 'tongue', l
        return 'cap', l
    return 'body', l


def pix(src, grid, rot, S=360):
    im = Image.open(src).convert('RGBA').resize((S, S), Image.NEAREST)
    big = Image.new('RGBA', (S * 2, S * 2), (0, 0, 0, 0))
    big.paste(im, (S // 2, S // 2))
    big = big.rotate(rot, resample=Image.NEAREST)
    big = big.crop(big.getbbox())
    w, h = big.size
    side = max(w, h)
    sq = Image.new('RGBA', (side, side), (0, 0, 0, 0))
    sq.paste(big, ((side - w) // 2, (side - h) // 2))
    px = sq.load()
    cs = side / grid
    out = []
    for gy in range(grid):
        for gx in range(grid):
            x0, x1 = int(gx * cs), int((gx + 1) * cs)
            y0, y1 = int(gy * cs), int((gy + 1) * cs)
            votes, ls, tot = {}, {}, 0
            for y in range(y0, y1, 2):
                for x in range(x0, x1, 2):
                    r, g, b, a = px[x, y]
                    tot += 1
                    if a < 128:
                        continue
                    m, l = material(r, g, b)
                    votes[m] = votes.get(m, 0) + 1
                    ls.setdefault(m, []).append(l)
            n = sum(votes.values())
            if n < tot * 0.5:
                continue
            m = max(votes, key=votes.get)
            # thin features win if they cover enough of the cell
            for f, th in (('eye', 0.3), ('teeth', 0.35), ('tongue', 0.35)):
                if votes.get(f, 0) >= tot * th:
                    m = f
                    break
            ramp = RAMPS[m]
            lv = sorted(ls[m])[len(ls[m]) // 2]
            lo = {'body': 0.25, 'cap': 0.22, 'visor': 0.2, 'eye': 0,
                  'teeth': 0.8, 'tongue': 0.35}[m]
            hi = {'body': 0.72, 'cap': 0.62, 'visor': 0.62, 'eye': 1,
                  'teeth': 1.0, 'tongue': 0.7}[m]
            k = int((lv - lo) / (hi - lo) * len(ramp))
            out.append((gx, gy, ramp[max(0, min(len(ramp) - 1, k))]))
    return clean(out)


def clean(cells):
    """Replace isolated cells whose colour differs from all 4 neighbours
    by the most common neighbour colour (keeps the eye)."""
    d = {(x, y): c for x, y, c in cells}
    res = dict(d)
    for (x, y), c in d.items():
        if c == '#14110F':
            continue
        nb = [d.get((x + a, y + b)) for a, b in ((1, 0), (-1, 0), (0, 1),
                                                 (0, -1))]
        nb = [n for n in nb if n]
        if len(nb) >= 3 and c not in nb:
            res[(x, y)] = max(set(nb), key=nb.count)
    return [(x, y, c) for (x, y), c in res.items()]


def preview(cells, grid, path, bg=(10, 15, 44)):
    im = Image.new('RGB', (grid, grid), bg)
    for x, y, c in cells:
        im.putpixel((x, y), tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)))
    im.resize((grid * 20, grid * 20), Image.NEAREST).save(path)


if __name__ == '__main__':
    for name, rot, grid in (('player_right_0', -30, 18),
                            ('player_right_1', 14, 19)):
        preview(pix('../png/%s.png' % name, grid, rot), grid,
                '../maquetas/_pv_%s.png' % name)
