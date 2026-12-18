"""뇌블스플랜 brain-quiz generator (100% code-made puzzles), variety-show style, 10 s."""
import colorsys, json, math, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
FD = "/home/claude/fonts/"
BHS = lambda s: ImageFont.truetype(FD + "BlackHanSans-Regular.ttf", s)
JUA = lambda s: ImageFont.truetype(FD + "Jua-Regular.ttf", s)
GAE = lambda s: ImageFont.truetype(FD + "Gaegu-Bold.ttf", s)
YEL, RED, WHT, BLK = (255, 221, 0), (255, 62, 62), (255, 255, 255), (20, 20, 20)
STICK = [(255, 221, 0), (255, 140, 170), (120, 225, 200), (170, 190, 255)]
CARD_W = 940

# ---------- puzzle cards ----------
def card_color(n, hue, delta, seed):
    rnd = random.Random(seed); ans = rnd.randrange(n * n)
    gap = 10; cell = (CARD_W - 60 - gap * (n - 1)) // n
    side = cell * n + gap * (n - 1) + 60
    im = Image.new("RGB", (side, side), WHT); d = ImageDraw.Draw(im)
    base = [int(c * 255) for c in colorsys.hls_to_rgb(hue, 0.55, 0.75)]
    odd = [int(c * 255) for c in colorsys.hls_to_rgb(hue, 0.55 + delta, 0.75)]
    f = JUA(max(22, cell // 4))
    for i in range(n * n):
        r, c = divmod(i, n); x, y = 30 + c * (cell + gap), 30 + r * (cell + gap)
        d.rounded_rectangle((x, y, x + cell, y + cell), 14, fill=tuple(odd if i == ans else base))
        d.text((x + 10, y + 6), str(i + 1), font=f, fill=(255, 255, 255))
    return im, ans + 1

def card_letter(rows, cols, ch, odd, seed):
    rnd = random.Random(seed); ar, ac = rnd.randrange(rows), rnd.randrange(cols)
    f = JUA(62); fl = BHS(44); cw, rh, lw = 76, 82, 80
    im = Image.new("RGB", (lw + cols * cw + 40, rows * rh + 50), WHT); d = ImageDraw.Draw(im)
    for r in range(rows):
        y = 25 + r * rh
        d.rounded_rectangle((12, y + 10, lw - 8, y + rh - 10), 12, fill=(30, 30, 30))
        s = str(r + 1); tw = d.textlength(s, font=fl); d.text(((lw + 4 - tw) / 2, y + 14), s, font=fl, fill=YEL)
        for c in range(cols):
            g = odd if (r, c) == (ar, ac) else ch
            d.text((lw + 10 + c * cw, y + 4), g, font=f, fill=BLK)
    return im, ar + 1

def card_text(lines, sizes, colors=None):
    d0 = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    fs = []
    for l, s in zip(lines, sizes):
        while d0.textlength(l, font=BHS(s)) > CARD_W - 80: s -= 4
        fs.append(BHS(s))
    hs = [d0.textbbox((0, 0), l, font=f)[3] + 30 for l, f in zip(lines, fs)]
    im = Image.new("RGB", (CARD_W, sum(hs) + 120), WHT); d = ImageDraw.Draw(im); y = 60
    for i, (l, f) in enumerate(zip(lines, fs)):
        tw = d.textlength(l, font=f); d.text(((CARD_W - tw) / 2, y), l, font=f, fill=(colors or [BLK] * 9)[i]); y += hs[i]
    return im

# ---------- shared rendering ----------
def gradient(c1, c2):
    g = Image.new("RGB", (1, H))
    for y in range(H):
        k = y / H; g.putpixel((0, y), tuple(int(a + (b - a) * k) for a, b in zip(c1, c2)))
    g = g.resize((W, H)); d = ImageDraw.Draw(g); rnd = random.Random(3)
    for _ in range(70):
        x, y, r = rnd.randrange(W), rnd.randrange(H), rnd.randrange(6, 26)
        d.ellipse((x - r, y - r, x + r, y + r), fill=tuple(min(255, v + 18) for v in g.getpixel((x, y))))
    return g.filter(ImageFilter.GaussianBlur(3))

def paste_rot(im, layer, cx, cy, ang):
    r = layer.rotate(ang, resample=Image.BICUBIC, expand=True)
    im.alpha_composite(r, (int(cx - r.width / 2), int(cy - r.height / 2)))
def text_layer(s, f, fill, stroke=0, sfill=BLK, pad=20):
    d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1))); l, t, r, b = d0.textbbox((0, 0), s, font=f, stroke_width=stroke)
    lay = Image.new("RGBA", (r - l + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(lay).text((pad - l, pad - t), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill); return lay
def sticker(s, f, bgc, pad=(34, 18)):
    d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1))); l, t, r, b = d0.textbbox((0, 0), s, font=f)
    w, h = r - l + 2 * pad[0], b - t + 2 * pad[1]
    lay = Image.new("RGBA", (w + 16, h + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((10, 12, w + 10, h + 12), 18, fill=(0, 0, 0, 170))
    d.rounded_rectangle((2, 2, w + 2, h + 2), 18, fill=bgc, outline=BLK, width=5)
    d.text((2 + pad[0] - l, 2 + pad[1] - t), s, font=f, fill=BLK); return lay
def ease_back(k):
    k = max(0, min(1, k)); c = 1.70158; return 1 + (c + 1) * (k - 1) ** 3 + c * (k - 1) ** 2
def scaled(l, k): return l.resize((max(1, int(l.width * k)), max(1, int(l.height * k))))

def render(cfg, card_img, out, audio, count=7.0, end=3.0, preview=None):
    total = count + end
    bg = gradient(tuple(cfg["bg"][0]), tuple(cfg["bg"][1])).convert("RGBA")
    maxh = 1000 if not cfg.get("options") else 760
    sc = min(1, CARD_W / card_img.width, maxh / card_img.height)
    pic = card_img.resize((int(card_img.width * sc), int(card_img.height * sc)), Image.LANCZOS)
    B = 18; card = Image.new("RGBA", (pic.width + 2 * B, pic.height + 2 * B), WHT + (255,)); card.paste(pic, (B, B))
    sh = Image.new("RGBA", (card.width + 60, card.height + 60), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((30, 40, card.width + 30, card.height + 40), 12, fill=(0, 0, 0, 140)); sh = sh.filter(ImageFilter.GaussianBlur(14))
    CY = 470
    T1 = text_layer(cfg["title1"], BHS(112), WHT, 10); T2 = text_layer(cfg["title2"], BHS(124), YEL, 11)
    SUB = text_layer(cfg["subtitle"], GAE(74), WHT, 6)
    OPTS = [sticker(f"{i + 1}. {o}", JUA(74), STICK[i % 4]) for i, o in enumerate(cfg.get("options", []))]
    ANG = [-2.5, 1.8, -1.2, 2.2]
    _et, _es = cfg.get("end_title", "정답은?"), 230
    while True:
        E1 = text_layer(_et, BHS(_es), YEL, 14, BLK)
        if E1.width <= 900 or _es <= 120: break
        _es -= 10
    EQ = text_layer(cfg["end_q"], BHS(118), WHT, 10)
    EC = text_layer(cfg["end_cta"], GAE(88), YEL, 7); EF = text_layer(cfg.get("end_follow", "팔로우하면 문제 계속 나옴"), JUA(52), WHT, 5)
    oy = CY + card.height + 80
    ANS = cfg.get("answer"); ai = cfg.get("answer_idx")
    if ANS:
        PNL = Image.new("RGBA", (940, 430), (0, 0, 0, 0)); ImageDraw.Draw(PNL).rounded_rectangle((0, 0, 939, 429), 40, fill=(15, 15, 20, 225), outline=(255, 220, 40, 255), width=6)
        AL = text_layer("정답", BHS(96), YEL, 8); _as = 140
        while True:
            AV = sticker(ANS, BHS(_as), (255, 220, 40), pad=(50, 24))
            if AV.width <= 860 or _as <= 70: break
            _as -= 8
        AC = text_layer(cfg.get("answer_cta", "몇 초 만에 맞혔음? 댓글 ㄱㄱ"), GAE(64), YEL, 7)

    def frame(t):
        im = bg.copy(); fin = t >= count
        z = 1 + 0.025 * min(t, count) / count
        c = card.resize((int(card.width * z), int(card.height * z)), Image.LANCZOS)
        if fin: c = Image.eval(c, lambda v: int(v * 0.5))
        paste_rot(im, sh, W / 2, CY + c.height / 2 + 8, -1.2); paste_rot(im, c, W / 2, CY + c.height / 2, -1.2)
        d = ImageDraw.Draw(im); frac = min(1, t / count); col = RED if t >= count - 3 else YEL
        d.rounded_rectangle((40, 40, W - 40, 52), 6, fill=(255, 255, 255, 90)); d.rounded_rectangle((40, 40, 40 + (W - 80) * frac, 52), 6, fill=col)
        if not fin:
            k = ease_back(t / 0.35); paste_rot(im, scaled(T1, k), W / 2, 150, -2)
            k2 = ease_back((t - 0.15) / 0.35)
            if k2 > 0.02: paste_rot(im, scaled(T2, k2), W / 2, 285, 2)
            if t > 0.5: paste_rot(im, SUB, W / 2, 405, -1)
            for i, o in enumerate(OPTS):
                k = ease_back((t - 0.6 - i * 0.18) / 0.3)
                if k > 0.02: paste_rot(im, scaled(o, k), W / 2 + (i % 2 * 2 - 1) * 40, oy + i * 135, ANG[i])
            n = math.ceil(count - t); pop = 1 + 0.25 * max(0, 1 - (t % 1) * 6)
            paste_rot(im, text_layer(str(n), BHS(int(150 * pop)), col, 10), W - 140, CY + 10, 8)
        else:
            k = t - count; s = ease_back(k / 0.3)
            if s > 0.02: paste_rot(im, scaled(E1, s), W / 2, 230, -6)
            mid = CY + card.height / 2
            rv = ANS and k > 1.0
            if not rv:
                if k > 0.3: paste_rot(im, EQ, W / 2, mid - 70, -2)
                if k > 0.6: paste_rot(im, EC, W / 2, mid + 75, 1.5)
            else:
                s2 = ease_back((k - 1.0) / 0.3)
                paste_rot(im, PNL, W / 2, mid + 30, 0)
                paste_rot(im, AL, W / 2, mid - 120, -2)
                if s2 > 0.02: paste_rot(im, scaled(AV, s2), W / 2, mid + 30, -3)
                if k > 1.5: paste_rot(im, AC, W / 2, mid + 190, 1.5)
            for i, o in enumerate(OPTS):
                if rv and ai is not None and i != ai: o = Image.eval(o, lambda v: int(v * 0.35))
                sc2 = (1 + 0.12 * ease_back((k - 1.0) / 0.3)) if (rv and i == ai) else 1
                paste_rot(im, scaled(o, sc2), W / 2 + (i % 2 * 2 - 1) * 40, oy + i * 135, ANG[i])
            if k > 1.0 and not ANS: paste_rot(im, EF, W / 2, (oy + len(OPTS) * 135 + 30) if OPTS else CY + card.height + 90, 0)
        return im.convert("RGB")

    if preview is not None:
        for ts in preview: frame(ts).save(f"/home/claude/work/b_{ts}.png")
        return
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", audio, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", out + ".tmp.mp4"], stdin=subprocess.PIPE)
    for i in range(int(total * FPS)): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); subprocess.run(["mv", out + ".tmp.mp4", out], check=True)
