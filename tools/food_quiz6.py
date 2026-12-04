"""오디게 food quiz v4 — clean 'food magazine' look.
usage: python3 food_quiz4.py cfg.json out.mp4 [t1,t2,...]   (times -> preview PNGs)
cfg: image, audio, count, end, style(A|B), kicker, title1, title2, subtitle, options, end_title, end_q, end_cta
"""
import json, math, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance, ImageChops

W, H, FPS = 1080, 1920, 30
FD = "/home/claude/fonts/"
PT = lambda w, s: ImageFont.truetype(FD + f"Pretendard-{w}.otf", s)
GB = lambda s: ImageFont.truetype(FD + "GowunBatang-Bold.ttf", s)
CFG = json.load(open(sys.argv[1])); OUT = sys.argv[2]
T_COUNT, T_END = CFG.get("count", 7.0), CFG.get("end", 3.0); TOTAL = CFG.get("total", T_COUNT + T_END)
HITS = CFG.get("hits", []); OPT_T = CFG.get("opt_times", [0.0, 0.12, 0.24]); FINAL = CFG.get("final_hit", T_COUNT + 0.55)
Q_T = CFG.get("q_time", T_COUNT + 0.3); MID = CFG.get("mid_drop"); TICKS = CFG.get("ticks")
def since_hit(t):
    p = [h for h in HITS if h <= t]; return t - p[-1] if p else 9
def pulse(t, amp=0.025, dec=0.18): return 1 + amp * math.exp(-since_hit(t) / dec * 3) if since_hit(t) < 0.6 else 1
STYLE = CFG.get("style", "A")
def HAH(wt):
    def mk(sz):
        f = ImageFont.truetype(FD + "Hahmlet.ttf", sz); f.set_variation_by_axes([wt]); return f
    return mk
if STYLE == "M":
    ACC = (236, 200, 128); HEAD = HAH(800); HEAD2 = HAH(600)
elif STYLE == "A":
    ACC = (255, 184, 72); HEAD = lambda s: PT("Black", s); HEAD2 = lambda s: PT("Bold", s)
else:
    ACC = (246, 226, 190); HEAD = lambda s: GB(s); HEAD2 = lambda s: GB(s)
WHT = (255, 255, 255)

# ---------- photo: warm grade ----------
src = ImageOps.exif_transpose(Image.open(CFG["image"])).convert("RGB")
for bx in CFG.get("blur_boxes", []):          # hide logos / signage
    reg = src.crop(tuple(bx)).filter(ImageFilter.GaussianBlur(14)); src.paste(reg, tuple(bx[:2]))
if src.height / src.width > 880 / 1080:          # portrait photo -> crop band around focus
    ch = round(src.width * 880 / 1080); cy = int(src.height * CFG.get("focus_y", 0.5))
    y0 = max(0, min(src.height - ch, cy - ch // 2)); src = src.crop((0, y0, src.width, y0 + ch))
g = ImageEnhance.Color(src).enhance(1.18)
g = ImageEnhance.Contrast(g).enhance(1.06)
g = ImageEnhance.Brightness(g).enhance(1.04)
r, gg, b = g.split()
r = r.point(lambda v: min(255, int(v * 1.04))); b = b.point(lambda v: int(v * 0.95))
g = Image.merge("RGB", (r, gg, b))

PH_Y = 470; PW = W; PH = round(src.height * PW / src.width)
big = g.resize((int(PW * 1.08), int(PH * 1.08)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 50, 2))

bg = ImageOps.fit(g, (W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(40))
bg = Image.eval(bg, lambda v: int(v * 0.30)).convert("RGBA")
grad = Image.new("L", (1, H))
for y in range(H): grad.putpixel((0, y), int(120 * max(0, (y - 1200) / 720)))
bg = Image.alpha_composite(bg, Image.merge("RGBA", [Image.new("L", (W, H), 0)] * 3 + [grad.resize((W, H))]))

if STYLE == "M":
    gl = ImageOps.grayscale(ImageOps.fit(g, (W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(45)))
    bg = ImageOps.colorize(gl, (8, 6, 22), (88, 70, 140)).convert("RGBA")
    bg = Image.eval(bg.convert("RGB"), lambda v: int(v * 0.55)).convert("RGBA")
    vg = Image.new("L", (W, H), 0); vd = ImageDraw.Draw(vg)
    for i in range(60):
        a = int(200 * (1 - i / 60) ** 2); vd.rectangle((i * 9, i * 16, W - i * 9, H - i * 16), outline=a, width=16)
    vg = vg.filter(ImageFilter.GaussianBlur(40))
    bg = Image.alpha_composite(bg, Image.merge("RGBA", [Image.new("L", (W, H), 0)] * 3 + [vg]))
    GHOST = True
else:
    GHOST = []
import random as _r; _r.seed(5)
GRAIN = [Image.effect_noise((W // 2, H // 2), 40).resize((W, H)).point(lambda v: int(abs(v - 128) * 0.35)) for _ in range(3)] if STYLE == "M" else []
mask = Image.new("L", (PW, PH), 255); md = ImageDraw.Draw(mask)
FE = 70
for i in range(FE):
    a = int(255 * (i / FE) ** 1.5)
    md.line((0, i, PW, i), fill=a); md.line((0, PH - 1 - i, PW, PH - 1 - i), fill=a)

def photo(z):
    cw, ch = int(PW * 1.08 / z), int(PH * 1.08 / z)
    x0, y0 = (big.width - cw) // 2, (big.height - ch) // 2
    return big.crop((x0, y0, x0 + cw, y0 + ch)).resize((PW, PH), Image.LANCZOS)

# ---------- text helpers ----------
def tsize(s, f):
    l, t, r, b = ImageDraw.Draw(Image.new("L", (1, 1))).textbbox((0, 0), s, font=f); return l, t, r, b

def text_layer(s, f, fill, shadow=True, pad=30):
    l, t, r, b = tsize(s, f)
    lay = Image.new("RGBA", (r - l + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", lay.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((pad - l, pad - t + 4), s, font=f, fill=(0, 0, 0, 170))
        lay = Image.alpha_composite(lay, sh.filter(ImageFilter.GaussianBlur(9)))
    ImageDraw.Draw(lay).text((pad - l, pad - t), s, font=f, fill=fill)
    return lay

def fit_font(s, mk, size, maxw):
    while size > 40:
        l, t, r, b = tsize(s, mk(size))
        if r - l <= maxw: break
        size -= 4
    return mk(size)

def put(im, lay, cx, cy, alpha=1.0, scale=1.0):
    if alpha <= 0.01: return
    if scale != 1.0: lay = lay.resize((max(1, int(lay.width * scale)), max(1, int(lay.height * scale))), Image.LANCZOS)
    if alpha < 1: lay = lay.copy(); lay.putalpha(lay.getchannel("A").point(lambda v: int(v * alpha)))
    im.alpha_composite(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)))

def pill(s, f, fill, fg, pad=(30, 14), outline=None):
    l, t, r, b = tsize(s, f); w, h = r - l + 2 * pad[0], b - t + 2 * pad[1]
    lay = Image.new("RGBA", (w + 4, h + 4), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((2, 2, w + 2, h + 2), h // 2, fill=fill, outline=outline, width=2 if outline else 0)
    d.text((2 + pad[0] - l, 2 + pad[1] - t), s, font=f, fill=fg); return lay

def ease(k): k = max(0, min(1, k)); return 1 - (1 - k) ** 3

# ---------- static layers ----------
if GHOST: GHOST = [text_layer("?", HAH(800)(520), ACC + (22,), shadow=False), text_layer("?", HAH(800)(380), ACC + (16,), shadow=False)]
KICK = pill(CFG.get("kicker", ""), PT("Bold", CFG.get("kicker_size", 34)), (255, 255, 255, 38) if not CFG.get("kicker_gold") else ACC + (255,), (255, 255, 255, 235) if not CFG.get("kicker_gold") else (25, 20, 15), (30, 12), (255, 255, 255, 90)) if CFG.get("kicker") else None
T1 = text_layer(CFG["title1"], HEAD2(66), (255, 255, 255, 235))
T2 = text_layer(CFG["title2"], fit_font(CFG["title2"], HEAD, 156, 960), ACC)
SUB = text_layer(CFG["subtitle"], PT("Medium", 40), (255, 255, 255, 200))
ENDT = text_layer(CFG["end_title"], fit_font(CFG["end_title"], HEAD, 170, 900), ACC)
ENDQ = text_layer(CFG["end_q"], HEAD2(84), WHT)
ENDC = pill(CFG["end_cta"], PT("Bold", 48), ACC + (255,), (25, 20, 15), (40, 18))

OX0, OX1, OH, OG = 70, W - 70, 108, 20
OPT_Y = PH_Y + PH + 40
def opt_row(i, name, hot):
    lay = Image.new("RGBA", (OX1 - OX0, OH), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((0, 0, lay.width - 1, OH - 1), 26, fill=(255, 255, 255, 46 if hot else 26),
                        outline=ACC + (255,) if hot else (255, 255, 255, 70), width=3 if hot else 2)
    cx, cy, rr = 60, OH // 2, 33
    d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=ACC)
    f = PT("ExtraBold", 40); l, t, r, b = tsize(str(i + 1), f)
    d.text((cx - (r - l) / 2 - l, cy - (b - t) / 2 - t), str(i + 1), font=f, fill=(25, 20, 15))
    f2 = PT("Bold", 56); l, t, r, b = tsize(name, f2)
    d.text((122 - l, cy - (b - t) / 2 - t), name, font=f2, fill=WHT)
    return lay
OPTS = [(opt_row(i, n, False), opt_row(i, n, True)) for i, n in enumerate(CFG["options"])]

def ring(t):
    R = 58; lay = Image.new("RGBA", (2 * R + 12, 2 * R + 12), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    c = R + 6; d.ellipse((6, 6, 6 + 2 * R, 6 + 2 * R), fill=(15, 12, 10, 170))
    frac = max(0, 1 - t / T_COUNT); col = (255, 140, 110) if (TICKS and t >= TICKS[-3]) or (not TICKS and t >= T_COUNT - 3) else ACC
    d.arc((10, 10, 2 + 2 * R, 2 + 2 * R), -90, -90 + 360 * frac, fill=col, width=7)
    n = str(max(1, len(TICKS) + 1 - sum(1 for x in TICKS if x <= t))) if TICKS else str(min(int(CFG.get('count_from', 8)), max(1, math.ceil(T_COUNT - t)))); f = PT("Black", 62); l, tt, r, b = tsize(n, f)
    d.text((c - (r - l) / 2 - l, c - (b - tt) / 2 - tt), n, font=f, fill=WHT)
    return lay

DARK = Image.new("RGBA", (PW, PH), (10, 8, 6, 0)); dd = ImageDraw.Draw(DARK)
for y in range(PH): dd.line((0, y, PW, y), fill=(10, 8, 6, int(120 + 40 * (y / PH))))

def frame(t):
    im = bg.copy()
    if GHOST:
        put(im, GHOST[0], 140 + 30 * math.sin(t * 0.6), 1500 - 25 * t, alpha=1)
        put(im, GHOST[1], W - 130 + 20 * math.cos(t * 0.5), 300 + 12 * t, alpha=1)
    end = t >= T_COUNT
    z = (1 + 0.06 * min(t, TOTAL) / TOTAL) * (pulse(t, 0.018) if t < T_COUNT else 1)
    if t >= FINAL: z *= 1 + 0.05 * math.exp(-(t - FINAL) * 6)
    if MID and t >= MID: z *= 1 + 0.035 * math.exp(-(t - MID) * 7)
    p = photo(z).convert("RGBA")
    if end:
        k = ease((t - T_COUNT) / 0.4)
        dk = DARK.copy(); dk.putalpha(DARK.getchannel("A").point(lambda v: int(v * k))); p = Image.alpha_composite(p, dk)
    p.putalpha(mask)
    im.alpha_composite(p, (0, PH_Y))
    d = ImageDraw.Draw(im)
    frac = min(1, t / T_COUNT)
    d.rounded_rectangle((60, 60, W - 60, 66), 3, fill=(255, 255, 255, 60))
    d.rounded_rectangle((60, 60, 60 + (W - 120) * frac, 66), 3, fill=(255, 140, 110) if (TICKS and t >= TICKS[-3]) or (not TICKS and t >= T_COUNT - 3) else ACC)
    if KICK: put(im, KICK, W / 2, 118)
    put(im, T1, W / 2, 200)
    put(im, T2, W / 2, 345)
    if not end:
        if CFG.get("subtitle"): put(im, SUB, W / 2, 432, alpha=ease(t / 0.4))
        tk = [x for x in (TICKS or []) if x <= t]; rp = 1 + 0.14 * math.exp(-(t - tk[-1]) * 12) if tk else 1
        put(im, ring(t), W - 110, PH_Y + 90, scale=rp)
    hh = [h for h in HITS if h <= t and h >= OPT_T[-1] + 0.3]
    hot = (len(hh) - 1) % len(OPTS) if hh and t < T_COUNT else -1
    for i, (o, oh) in enumerate(OPTS):
        k = 1.0 if t >= OPT_T[i] + 0.25 else ease((t - OPT_T[i]) / 0.25) if t >= OPT_T[i] else 0.0
        put(im, oh if i == hot else o, W / 2, OPT_Y + OH / 2 + i * (OH + OG) + (1 - k) * 40, alpha=k, scale=(pulse(t, 0.03) if i == hot else 1))
    if end:
        k = t - T_COUNT
        s = ease(k / 0.3); put(im, ENDT, W / 2, PH_Y + 230, alpha=s, scale=0.85 + 0.15 * s)
        put(im, ENDQ, W / 2, PH_Y + 390, alpha=ease((t - Q_T) / 0.3))
        q = ease((t - FINAL) / 0.12); put(im, ENDC, W / 2, PH_Y + 530, alpha=q, scale=(1.35 - 0.35 * ease((t - FINAL) / 0.25)) if t >= FINAL else 1)
    if GRAIN:
        gr = GRAIN[int(t * FPS) % 3]; im = Image.alpha_composite(im, Image.merge("RGBA", [gr, gr, gr, gr.point(lambda v: v // 2)]))
    if MID and MID <= t < MID + 0.15:
        im = Image.alpha_composite(im, Image.new("RGBA", (W, H), ACC + (int(60 * (1 - (t - MID) / 0.15)),)))
    if FINAL <= t < FINAL + 0.2:
        fl = Image.new("RGBA", (W, H), (255, 255, 255, int(110 * (1 - (t - FINAL) / 0.2)))); im = Image.alpha_composite(im, fl)
    return im.convert("RGB")

if __name__ == "__main__":
    if len(sys.argv) > 3:
        for ts in sys.argv[3].split(","): frame(float(ts)).save(f"/home/claude/work/g6_{ts}.png")
        sys.exit()
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", CFG["audio"], "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", OUT + ".tmp.mp4"], stdin=subprocess.PIPE)
    for i in range(int(TOTAL * FPS)): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()
    subprocess.run(["mv", OUT + ".tmp.mp4", OUT], check=True); print("done", OUT)
