"""Variety-show style food quiz (less template-y)."""
import json, math, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

W, H, FPS = 1080, 1920, 30
FD = "/home/claude/fonts/"
BHS = lambda s: ImageFont.truetype(FD + "BlackHanSans-Regular.ttf", s)
JUA = lambda s: ImageFont.truetype(FD + "Jua-Regular.ttf", s)
GAE = lambda s: ImageFont.truetype(FD + "Gaegu-Bold.ttf", s)
CFG = json.load(open(sys.argv[1])); OUT = sys.argv[2]
T_COUNT, T_END = CFG.get("count", 7.0), CFG.get("end", 3.0); TOTAL = T_COUNT + T_END
YEL, RED, WHT, BLK = (255, 221, 0), (255, 62, 62), (255, 255, 255), (20, 20, 20)
STICK = [(255, 221, 0), (255, 140, 170), (120, 225, 200), (170, 190, 255)]

src = Image.open(CFG["image"]).convert("RGB")
# blurred full-bleed background
bg = ImageOps.fit(src, (W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(28))
bg = Image.eval(bg, lambda v: int(v * 0.45))
# polaroid card
PW = 1010; PH = round(src.height * PW / src.width)
pic = src.resize((PW, PH), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
B = 18
card = Image.new("RGBA", (PW + 2 * B, PH + 2 * B), (255, 255, 255, 255)); card.paste(pic, (B, B))
shadow = Image.new("RGBA", (card.width + 60, card.height + 60), (0, 0, 0, 0))
ImageDraw.Draw(shadow).rounded_rectangle((30, 40, card.width + 30, card.height + 40), 10, fill=(0, 0, 0, 150))
shadow = shadow.filter(ImageFilter.GaussianBlur(14))
CARD_Y = 450

def paste_rot(im, layer, cx, cy, ang):
    r = layer.rotate(ang, resample=Image.BICUBIC, expand=True)
    im.alpha_composite(r, (int(cx - r.width / 2), int(cy - r.height / 2)))

def text_layer(s, f, fill, stroke=0, sfill=BLK, pad=20):
    d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    l, t, r, b = d0.textbbox((0, 0), s, font=f, stroke_width=stroke)
    lay = Image.new("RGBA", (r - l + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(lay).text((pad - l, pad - t), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill)
    return lay

def sticker(s, f, bgc, pad=(34, 18)):
    d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    l, t, r, b = d0.textbbox((0, 0), s, font=f)
    w, h = r - l + 2 * pad[0], b - t + 2 * pad[1]
    lay = Image.new("RGBA", (w + 16, h + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((10, 12, w + 10, h + 12), 18, fill=(0, 0, 0, 170))        # hard shadow
    d.rounded_rectangle((2, 2, w + 2, h + 2), 18, fill=bgc, outline=BLK, width=5)
    d.text((2 + pad[0] - l, 2 + pad[1] - t), s, font=f, fill=BLK)
    return lay

def ease_back(k):                       # overshoot pop
    k = max(0, min(1, k)); c = 1.70158
    return 1 + (c + 1) * (k - 1) ** 3 + c * (k - 1) ** 2

T1 = text_layer(CFG["title1"], BHS(118), WHT, 10)
T2 = text_layer(CFG["title2"], BHS(130), YEL, 11)
def tape(s, f, bgc=BLK, fg=WHT, pad=(26, 12)):
    d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    l, t, r, b = d0.textbbox((0, 0), s, font=f)
    lay = Image.new("RGBA", (r - l + 2 * pad[0], b - t + 2 * pad[1]), bgc + (255,))
    ImageDraw.Draw(lay).text((pad[0] - l, pad[1] - t), s, font=f, fill=fg)
    return lay
SUB = tape(CFG["subtitle"], JUA(52))
HINT = sticker(CFG["hint"], JUA(46), WHT, (22, 10)) if CFG.get("hint") else None
F_OPT = JUA(74)
OPTS = [sticker(f"{i + 1}. {n}", F_OPT, STICK[i % 4]) for i, n in enumerate(CFG["options"])]
ANG = [-2.5, 1.8, -1.2, 2.2]
GAP = 125
_es = 230
while True:
    END1 = text_layer(CFG["end_title"], BHS(_es), RED, 12, WHT)
    if END1.width <= 600 or _es <= 100: break
    _es -= 10
ENDC = sticker(CFG["end_cta"], BHS(84), YEL, (36, 16))
ENDQ = sticker(CFG["end_q"], BHS(96), WHT, (36, 16))

def frame(t):
    im = bg.copy().convert("RGBA")
    end = t >= T_COUNT
    z = 1 + 0.03 * min(t, T_COUNT) / T_COUNT                       # slow push-in
    c = card.resize((int(card.width * z), int(card.height * z)), Image.LANCZOS)
    paste_rot(im, shadow, W / 2, CARD_Y + c.height / 2 + 8, -1.5)
    paste_rot(im, c, W / 2, CARD_Y + c.height / 2, -1.5)
    d = ImageDraw.Draw(im)
    # top progress bar (story style)
    frac = min(1, t / T_COUNT); col = RED if t >= T_COUNT - 3 else YEL
    d.rounded_rectangle((40, 40, W - 40, 52), 6, fill=(255, 255, 255, 90))
    d.rounded_rectangle((40, 40, 40 + (W - 80) * frac, 52), 6, fill=col)
    oy = CARD_Y + card.height + 85
    if not end:
        wob = math.sin(t * 5) * 1.2
        paste_rot(im, T1, W / 2, 180, -2 + wob * 0.5)
        paste_rot(im, T2, W / 2, 310, 2 - wob)
        paste_rot(im, SUB, W / 2 - 40, CARD_Y + 6, -2)
        if HINT: paste_rot(im, HINT, 170, CARD_Y + card.height - 10, 4)
        for i, o in enumerate(OPTS):
            k = ease_back((t + 0.3 - i * 0.15) / 0.3)
            if t > 1.0: k *= 1 + 0.07 * max(0, math.sin(math.pi * ((t * 1.6 - i * 0.33) % 1)) ) ** 8
            if k > 0.02:
                o2 = o.resize((max(1, int(o.width * k)), max(1, int(o.height * k))))
                paste_rot(im, o2, W / 2 + (i % 2 * 2 - 1) * 40, oy + i * GAP, ANG[i])
        # countdown number, bottom-right, stamp style
        n = math.ceil(T_COUNT - t); pop = 1 + 0.25 * max(0, 1 - (t % 1) * 6)
        num = text_layer(str(n), BHS(int(150 * pop)), col, 10)
        paste_rot(im, num, W - 120, CARD_Y + 30, 8)
    else:
        k = t - T_COUNT
        s = ease_back(k / 0.3)
        paste_rot(im, T1, W / 2, 180, -2); paste_rot(im, T2, W / 2, 310, 2)
        if s > 0.02: paste_rot(im, END1.resize((max(1, int(END1.width * s)), max(1, int(END1.height * s)))), W - END1.width / 2 - 30, CARD_Y + 50, -8)
        q = ease_back((k - 0.3) / 0.3)
        if q > 0.02: paste_rot(im, ENDQ.resize((max(1, int(ENDQ.width * q)), max(1, int(ENDQ.height * q)))), W / 2, CARD_Y + card.height - 200, -2)
        q2 = ease_back((k - 0.55) / 0.3)
        if q2 > 0.02: paste_rot(im, ENDC.resize((max(1, int(ENDC.width * q2)), max(1, int(ENDC.height * q2)))), W / 2, CARD_Y + card.height - 80, 1.5)
        for i, o in enumerate(OPTS):
            paste_rot(im, o, W / 2 + (i % 2 * 2 - 1) * 40, oy + i * GAP, ANG[i])
    return im.convert("RGB")

if __name__ == "__main__":
    if len(sys.argv) > 3:
        for ts in sys.argv[3].split(","): frame(float(ts)).save(f"/home/claude/work/g_{ts}.png")
        sys.exit()
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", CFG["audio"], "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", OUT + ".tmp.mp4"], stdin=subprocess.PIPE)
    for i in range(int(TOTAL * FPS)): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()
    subprocess.run(["mv", OUT + ".tmp.mp4", OUT], check=True); print("done", OUT)
