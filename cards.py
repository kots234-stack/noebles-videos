"""New puzzle card generators for 뇌블스플랜. Each returns (PIL image, answer, extra)."""
import math, random, itertools
from PIL import Image, ImageDraw, ImageFont, ImageOps
from brain2 import BHS, JUA, GAE, WHT, BLK, YEL, RED, CARD_W

CHALK = (38, 66, 52); CHALK_W = (240, 240, 230)
PAPER = (253, 246, 222); LINE = (190, 210, 235)

def _board(w, h, col=CHALK):
    im = Image.new("RGB", (w, h), col); return im, ImageDraw.Draw(im)

# 1. triangles: k lines from apex x m transversals -> C(k,2)*m
def card_triangles(k=5, m=2):
    W_, H_ = CARD_W, 640; im, d = _board(W_, H_)
    ax, ay, by, L, R = W_ / 2, 50, 590, 70, W_ - 70
    xs = [L + (R - L) * i / (k - 1) for i in range(k)]
    for x in xs: d.line((ax, ay, x, by), fill=CHALK_W, width=7)
    for j in range(m):
        y = by - (by - ay) * j * 0.45
        t = (y - ay) / (by - ay); d.line((ax + (L - ax) * t, y, ax + (R - ax) * t, y), fill=CHALK_W, width=7)
    return im, math.comb(k, 2) * m

# 2. squares in n x n grid -> sum k^2
def card_squares(n=4):
    S = 560; im, d = _board(CARD_W, S + 80); x0 = (CARD_W - S) / 2; c = S / n
    for i in range(n + 1):
        d.line((x0 + i * c, 40, x0 + i * c, 40 + S), fill=CHALK_W, width=7)
        d.line((x0, 40 + i * c, x0 + S, 40 + i * c), fill=CHALK_W, width=7)
    return im, sum(k * k for k in range(1, n + 1))

# 3. emoji equations with order-of-operations trap
EMO = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
def _emoji(ch, size):
    t = Image.new("RGBA", (140, 140), (0, 0, 0, 0)); ImageDraw.Draw(t).text((6, 6), ch, font=EMO, embedded_color=True)
    return t.crop(t.getbbox()).resize((size, size), Image.LANCZOS)
def card_emoji(a="🍔", b="🍟", c="🥤", va=10, vb=5, vc=2):
    rows = [([a, a, a], "+", 3 * va), ([b, b, a], "+", 2 * vb + va), ([c, c, b], "+", 2 * vc + vb)]
    im = Image.new("RGB", (CARD_W, 640), WHT); d = ImageDraw.Draw(im); f = BHS(84); E = 96; y = 40
    def row(items, ops, rhs, y):
        x = 70
        for i, it in enumerate(items):
            im.paste(_emoji(it, E), (x, y), _emoji(it, E)); x += E + 12
            if i < len(items) - 1: d.text((x, y + 4), ops[i], font=f, fill=BLK); x += 70
        d.text((x + 10, y + 4), "= " + str(rhs), font=f, fill=BLK if rhs != "?" else RED)
    for items, op, rhs in rows: row(items, [op, op], rhs, y); y += 140
    row([a, b, c], ["+", "×"], "?", y + 10)
    return im, va + vb * vc

# 4. matchstick: 7-seg, move exactly one stick to fix a+b=c / a-b=c
SEG = {0: "abcdef", 1: "bc", 2: "abdeg", 3: "abcdg", 4: "bcfg", 5: "acdfg", 6: "acdefg", 7: "abc", 8: "abcdefg", 9: "abcdfg"}
INV = {frozenset(v): k for k, v in SEG.items()}
def _valid(e):
    a, op, b, c = e; return (a + b == c) if op == "+" else (a - b == c)
def match_solutions(a, op, b, c):
    syms = [frozenset(SEG[a]), op, frozenset(SEG[b]), frozenset(SEG[c])]
    sols = set()
    slots = [0, 1, 2, 3]
    def opsticks(o): return {"+": {"h", "v"}, "-": {"h"}}[o]
    for i in slots:
        src = syms[i]; take = opsticks(src) if i == 1 else set(src)
        for s in take:
            for j in slots:
                dst = syms[j] if j != i else None
                base = [x for x in syms]
                if i == 1: nsrc = "-" if src == "+" and s == "v" else None
                else: nsrc = frozenset(set(src) - {s})
                if nsrc is None: continue
                cands = []
                tgt = nsrc if j == i else base[j]
                if j == 1:
                    if (tgt if j != i else nsrc) == "-": cands = ["+"]
                else:
                    t = tgt if j != i else nsrc
                    cands = [frozenset(set(t) | {x}) for x in "abcdefg" if x not in t]
                for nt in cands:
                    nb = list(base); nb[i] = nsrc; nb[j] = nt
                    try:
                        e = (INV[nb[0]], nb[1], INV[nb[2]], INV[nb[3]])
                    except (KeyError, TypeError): continue
                    if nb[1] not in ("+", "-"): continue
                    if _valid(e) and e != (a, op, b, c): sols.add(e)
    return sols
def _digit(d, x, y, digit, w=90, h=170, col=(230, 190, 120)):
    P = {"a": ((x, y), (x + w, y)), "b": ((x + w, y), (x + w, y + h / 2)), "c": ((x + w, y + h / 2), (x + w, y + h)),
         "d": ((x, y + h), (x + w, y + h)), "e": ((x, y + h / 2), (x, y + h)), "f": ((x, y), (x, y + h / 2)), "g": ((x, y + h / 2), (x + w, y + h / 2))}
    for s in SEG[digit]:
        (x1, y1), (x2, y2) = P[s]; d.line((x1, y1, x2, y2), fill=col, width=14)
        hx, hy = (x1 + 4, y1 + 4) if (x1, y1) <= (x2, y2) else (x2, y2)
        d.ellipse((x1 - 9, y1 - 9, x1 + 9, y1 + 9), fill=(200, 50, 40))
def card_match(a, op, b, c):
    im, d = _board(CARD_W, 330, (40, 30, 25)); x = 50; y = 80
    for t in [a, op, b, "=", c]:
        if isinstance(t, int): _digit(d, x, y, t); x += 150
        else:
            cy = y + 85
            d.line((x, cy, x + 80, cy), fill=(230, 190, 120), width=14) if t != "=" else None
            if t == "+": d.line((x + 40, cy - 40, x + 40, cy + 40), fill=(230, 190, 120), width=14)
            if t == "=": d.line((x, cy - 22, x + 80, cy - 22), fill=(230, 190, 120), width=14); d.line((x, cy + 22, x + 80, cy + 22), fill=(230, 190, 120), width=14)
            x += 130
    return im, match_solutions(a, op, b, c)

# 5. tangled lines: which start reaches the cheese
def card_lines(seed=3, n=4):
    rnd = random.Random(seed); W_, H_ = CARD_W, 700; im = Image.new("RGB", (W_, H_), WHT); d = ImageDraw.Draw(im)
    tops = [140 + i * (W_ - 280) / (n - 1) for i in range(n)]; perm = list(range(n)); rnd.shuffle(perm)
    for i in range(n):
        pts = [(tops[i], 110)]
        for k in range(1, 5): pts.append((rnd.uniform(80, W_ - 80), 110 + k * 100))
        pts.append((tops[perm[i]], 610))
        sm = []
        for t in range(200):
            u = t / 199 * (len(pts) - 1); k = min(int(u), len(pts) - 2); f = u - k; f = f * f * (3 - 2 * f)
            sm.append((pts[k][0] + (pts[k + 1][0] - pts[k][0]) * f, pts[k][1] + (pts[k + 1][1] - pts[k][1]) * f))
        d.line(sm, fill=(40, 40, 40), width=9, joint="curve")
    fb = BHS(58)
    for i, x in enumerate(tops):
        d.ellipse((x - 40, 20, x + 40, 100), fill=YEL, outline=BLK, width=4); s = str(i + 1)
        d.text((x - d.textlength(s, font=fb) / 2, 28), s, font=fb, fill=BLK)
    goal = rnd.randrange(n)
    for j, x in enumerate(tops):
        e = _emoji("🧀" if j == goal else "💣", 80); im.paste(e, (int(x - 40), 612), e)
    start = perm.index(goal) + 1
    return im, start

# 6. mirrored clock: draw actual time, flip horizontally
def card_mirror_clock(h=9, m=20, nums=True):
    S = 600; im = Image.new("RGB", (S, S), WHT); d = ImageDraw.Draw(im); c = S / 2; R = 270
    d.ellipse((c - R, c - R, c + R, c + R), outline=BLK, width=14); f = BHS(60)
    for k in range(1, 13):
        a = math.radians(k * 30 - 90); s = str(k); x, y = c + 205 * math.cos(a), c + 205 * math.sin(a)
        if nums: d.text((x - d.textlength(s, font=f) / 2, y - 34), s, font=f, fill=BLK)
        else:
            L, wd = (60, 16) if k % 3 == 0 else (32, 8)
            if k == 12: L, wd = 75, 26
            d.line((c + (R - 20 - L) * math.cos(a), c + (R - 20 - L) * math.sin(a), c + (R - 20) * math.cos(a), c + (R - 20) * math.sin(a)), fill=BLK, width=wd)
    am = math.radians(m * 6 - 90); ah = math.radians((h % 12 + m / 60) * 30 - 90)
    d.line((c, c, c + 230 * math.cos(am), c + 230 * math.sin(am)), fill=BLK, width=12)
    d.line((c, c, c + 150 * math.cos(ah), c + 150 * math.sin(ah)), fill=RED, width=18)
    d.ellipse((c - 16, c - 16, c + 16, c + 16), fill=BLK)
    im = ImageOps.mirror(im)
    mh, mm = divmod((12 * 60 - (h % 12 * 60 + m)) % 720, 60)
    return im, f"{h}:{m:02d}", f"{mh if mh else 12}:{mm:02d}"

# 7. mental rotation: 3 rotations + 1 mirror
SHAPE = [(1, 0), (2, 0), (0, 1), (1, 1), (1, 2)]
def _cells(cells, rot, mir):
    out = []
    for x, y in cells:
        if mir: x = -x
        for _ in range(rot): x, y = -y, x
        out.append((x, y))
    mx, my = min(p[0] for p in out), min(p[1] for p in out); return frozenset((x - mx, y - my) for x, y in out)
def card_rotation(seed=5):
    rnd = random.Random(seed)
    base = {_cells(SHAPE, r, False) for r in range(4)}; mir = {_cells(SHAPE, r, True) for r in range(4)}
    assert not (base & mir)
    odd = rnd.randrange(4); rots = rnd.sample(range(4), 3)
    shapes = []; ri = 0
    for i in range(4):
        if i == odd: shapes.append(_cells(SHAPE, rnd.randrange(4), True))
        else: shapes.append(_cells(SHAPE, rots[ri], False)); ri += 1
    im = Image.new("RGB", (CARD_W, 300), WHT); d = ImageDraw.Draw(im); cs = 52; fb = BHS(50)
    cols = [(90, 160, 240)] * 4
    for i, sh in enumerate(shapes):
        ox = 30 + i * 228; oy = 70
        d.text((ox, 6), f"{i + 1}", font=fb, fill=BLK)
        for x, y in sh: d.rectangle((ox + x * cs, oy + y * cs, ox + x * cs + cs - 4, oy + y * cs + cs - 4), fill=cols[i], outline=BLK, width=3)
    return im, odd + 1

# 8. count a digit in a noisy grid
def card_count(seed=8, target="6", rows=7, cols=9):
    rnd = random.Random(seed); pool = "9" * 6 + "8" * 3 + "0" * 2 + "5" * 2
    g = [[rnd.choice(pool) for _ in range(cols)] for _ in range(rows)]
    k = rnd.randint(4, 7); cells = rnd.sample([(r, c) for r in range(rows) for c in range(cols)], k)
    for r, c in cells: g[r][c] = target
    im = Image.new("RGB", (CARD_W, rows * 86 + 40), WHT); d = ImageDraw.Draw(im); f = JUA(70)
    for r in range(rows):
        for c in range(cols): d.text((40 + c * 98, 20 + r * 86), g[r][c], font=f, fill=BLK)
    return im, sum(row.count(target) for row in g)

# 9/10. notepad text cards (nonsense, chosung)
def card_note(lines, sizes, colors=None):
    d0 = ImageDraw.Draw(Image.new("RGB", (1, 1))); fs = []
    for l, s in zip(lines, sizes):
        while d0.textlength(l, font=JUA(s)) > CARD_W - 140: s -= 4
        fs.append(JUA(s))
    hs = [d0.textbbox((0, 0), l, font=f)[3] + 40 for l, f in zip(lines, fs)]
    H_ = sum(hs) + 140; im = Image.new("RGB", (CARD_W, H_), PAPER); d = ImageDraw.Draw(im)
    for y in range(90, H_, 62): d.line((0, y, CARD_W, y), fill=LINE, width=3)
    d.line((90, 0, 90, H_), fill=(235, 140, 140), width=4)
    y = 70
    for i, (l, f) in enumerate(zip(lines, fs)):
        tw = d.textlength(l, font=f); d.text(((CARD_W + 60 - tw) / 2, y), l, font=f, fill=(colors or [BLK] * 9)[i]); y += hs[i]
    return im

# 11. VS dilemma (no right answer)
def card_vs(left, right, lc=(60, 120, 230), rc=(230, 70, 80)):
    W_, H_ = CARD_W, 660; im = Image.new("RGB", (W_, H_), WHT); d = ImageDraw.Draw(im)
    half = (W_ - 30) // 2
    for i, (lines, col) in enumerate([(left, lc), (right, rc)]):
        x0 = 10 + i * (half + 10); d.rounded_rectangle((x0, 10, x0 + half, H_ - 10), 30, fill=col)
        fl = BHS(110); lab = "A" if i == 0 else "B"
        d.text((x0 + 30, 26), lab, font=fl, fill=(255, 255, 255, 120))
        s = 100
        while any(d.textlength(l, font=JUA(s)) > half - 150 for l in lines): s -= 4
        f = JUA(s); lh = s + 22; y = (H_ - lh * len(lines)) / 2 + 40
        for l in lines:
            d.text((x0 + (half - d.textlength(l, font=f)) / 2, y), l, font=f, fill=WHT); y += lh
    cx, cy, r = W_ / 2, H_ / 2 + 20, 78
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=BLK, outline=YEL, width=8)
    fv = BHS(80); d.text((cx - d.textlength("VS", font=fv) / 2, cy - 52), "VS", font=fv, fill=YEL)
    return im

SEG7 = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg"}
MIRROR_DIGIT = {"0": "0", "1": "1", "2": "5", "5": "2", "8": "8"}
def card_mirror_digital(t="15:20"):
    W_, H_ = 900, 400; im = Image.new("RGB", (W_, H_), (18, 18, 22)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, W_ - 10, H_ - 10), 40, outline=(70, 70, 80), width=8)
    dw, dh, th = 150, 260, 26; x = 80; y0 = 70; ON = (255, 60, 60); OFF = (45, 30, 32)
    for ch in t:
        if ch == ":":
            for cy in (y0 + 80, y0 + 180): d.ellipse((x + 10, cy - 15, x + 40, cy + 15), fill=ON)
            x += 60; continue
        segs = SEG7[ch]; L, T, R, B, M = x, y0, x + dw, y0 + dh, y0 + dh // 2
        S = {"a": (L + th, T, R - th, T + th), "d": (L + th, B - th, R - th, B), "g": (L + th, M - th // 2, R - th, M + th // 2),
             "f": (L, T + th, L + th, M - th // 2), "b": (R - th, T + th, R, M - th // 2), "e": (L, M + th // 2, L + th, B - th), "c": (R - th, M + th // 2, R, B - th)}
        for k, r in S.items(): d.rounded_rectangle(r, 8, fill=ON if k in segs else OFF)
        x += dw + 40
    im = im.transpose(Image.FLIP_LEFT_RIGHT)
    naive = "".join(MIRROR_DIGIT.get(c, c) for c in reversed(t))
    return im, t, naive
