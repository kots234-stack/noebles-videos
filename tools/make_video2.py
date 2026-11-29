import math, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

W, H, FPS = 1080, 1920, 30
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
FONT_R = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
def font(size, bold=True):
    try:
        return ImageFont.truetype(FONT if bold else FONT_R, size, index=1)  # KR
    except Exception:
        return ImageFont.truetype(FONT, size, index=1)

import json
CFG = json.load(open(sys.argv[1]))
SRC = CFG["image"]
OUT = sys.argv[2] if len(sys.argv) > 2 else "out.mp4"
YELLOW = (255, 214, 0)
RED = (255, 59, 48)

# ---- image placement ----
src = Image.open(SRC).convert("RGB")
IW = 1000
scale = IW / src.width
IH = round(src.height * scale)
photo = src.resize((IW, IH), Image.LANCZOS)
IX, IY = (W - IW) // 2, CFG.get("image_y", 470)
photo_dim = ImageEnhance.Brightness(photo).enhance(0.45)

# answer ellipse in source coordinates -> canvas
ecx, ecy, erx, ery = 600, 880, 240, 150
ECX, ECY = IX + ecx * scale, IY + ecy * scale
ERX, ERY = erx * scale, ery * scale

T_COUNT, T_PAUSE, T_ANS, T_END = 10.0, 0.0, 0.0, 3.5
TOTAL = T_COUNT + T_PAUSE + T_ANS + T_END

def ctext(d, y, text, f, fill=(255, 255, 255), stroke=0, sfill=(0, 0, 0)):
    w = d.textlength(text, font=f)
    d.text(((W - w) / 2, y), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill)

def rich_line(d, y, parts, f):
    total = sum(d.textlength(t, font=f) for t, _ in parts)
    x = (W - total) / 2
    for t, c in parts:
        d.text((x, y), t, font=f, fill=c)
        x += d.textlength(t, font=f)

F_T = font(108); F_S = font(54, False); F_N = font(110); F_M = font(66); F_A = font(84)

def frame(t):
    im = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(im)
    if t < T_COUNT:
        im.paste(photo, (IX, IY))
        tl = CFG["title"]
        F_TT = font(CFG.get("title_size", 108))
        y0 = 140 if len(tl) == 1 else 80
        for i, line in enumerate(tl):
            rich_line(d, y0 + i * (CFG.get("title_size", 108) + 22), [(t, YELLOW if hl else (255, 255, 255)) for t, hl in line], F_TT)
        ctext(d, 340 if len(tl) > 1 else 310, CFG["subtitle"], F_S)
        # progress bar
        frac = 1 - t / T_COUNT
        d.rounded_rectangle((IX, 440 - 14, IX + IW, 440), 7, fill=(60, 60, 60))
        col = RED if t >= 7 else YELLOW
        d.rounded_rectangle((IX, 440 - 14, IX + max(14, IW * frac), 440), 7, fill=col)
        # countdown bubble (top-left of photo, over sky)
        n = math.ceil(T_COUNT - t)
        if CFG.get("timer") == "below":
            cx, cy, r = W / 2, IY + IH + 100, 72
        else:
            cx, cy, r = IX + 110, IY + 110, 82
        pop = 1 + 0.12 * max(0, 1 - (t % 1) * 5)
        rr = r * pop
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=(0, 0, 0), outline=col, width=8)
        if CFG.get("timer") == "below":
            s = f"{n}초"; fw = d.textlength(s, font=F_M)
            d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=(0, 0, 0))
            d.rounded_rectangle((cx - fw / 2 - 30 * pop, cy - 55 * pop, cx + fw / 2 + 30 * pop, cy + 55 * pop), 55, fill=(0, 0, 0), outline=col, width=6)
            d.text((cx - fw / 2, cy - 50), s, font=F_M, fill=(255, 255, 255))
        else:
            s = str(n); fw = d.textlength(s, font=F_N)
            d.text((cx - fw / 2, cy - 82), s, font=F_N, fill=(255, 255, 255))
    elif t < T_COUNT + T_PAUSE:
        im.paste(photo_dim, (IX, IY))
        ctext(d, 150, "시간 종료!", F_T, fill=YELLOW)
        k = t - T_COUNT
        dots = "." * min(3, int(k / 0.3) + 1)
        ctext(d, IY + IH / 2 - 60, "정답은" + dots, F_T, stroke=6)
    elif t < T_COUNT + T_PAUSE + T_ANS:
        k = t - T_COUNT - T_PAUSE
        im.paste(photo, (IX, IY))
        ctext(d, 95, "정답: 발자국이 없어요!", F_A, fill=YELLOW)
        ctext(d, 225, "모래사장을 걸어왔는데", F_S)
        ctext(d, 300, "지나온 자리에 발자국이 하나도 없어요", F_S)
        grow = min(1, k / 0.45)
        pulse = 1 + 0.035 * math.sin(k * 6)
        rx, ry = ERX * grow * pulse, ERY * grow * pulse
        if grow > 0.02:
            d.ellipse((ECX - rx, ECY - ry, ECX + rx, ECY + ry), outline=RED, width=12)
        if k > 0.6:
            label = "발자국 0개"
            lw = d.textlength(label, font=F_M)
            lx, ly = ECX - lw / 2, ECY + ERY + 30
            d.rounded_rectangle((lx - 26, ly - 6, lx + lw + 26, ly + 92), 20, fill=RED)
            d.text((lx, ly), label, font=F_M, fill=(255, 255, 255))
    else:
        im.paste(photo_dim, (IX, IY))
        k = t - T_COUNT
        ctext(d, 150, "땡!", F_T, fill=YELLOW)
        if k > 0.25:
            ctext(d, IY + IH / 2 - 200, CFG["end_q"], F_T, stroke=6)
        if k > 0.7:
            ctext(d, IY + IH / 2 - 40, CFG["end_cta"], F_M, fill=YELLOW, stroke=5)
        if k > 1.3:
            ctext(d, IY + IH / 2 + 160, CFG["end_follow"], F_S, stroke=4)
    return im

if __name__ == "__main__":
    if len(sys.argv) > 3:  # preview frames
        for ts in sys.argv[3].split(","):
            frame(float(ts)).save(f"/home/claude/work/prev_{ts}.png")
        sys.exit()
    n = int(TOTAL * FPS)
    tmp = OUT.replace(".mp4", ".tmp.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18",
                          "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()

    # ---- sound ----
    SR = 44100
    audio = np.zeros(int(TOTAL * SR) + SR)
    def add(start, sig):
        i = int(start * SR); audio[i:i + len(sig)] += sig[: len(audio) - i]
    def tone(freq, dur, decay, vol):
        tt = np.arange(int(dur * SR)) / SR
        return vol * np.sin(2 * np.pi * freq * tt) * np.exp(-tt * decay)
    for s in range(10):
        add(s, tone(1500 if s >= 7 else 1000, 0.08, 60, 0.35))
    add(T_COUNT, tone(330, 0.5, 6, 0.4))
    for j, f in enumerate([784, 988]):
        add(T_COUNT + 0.7 + j * 0.09, tone(f, 0.7, 5, 0.22))
    audio = audio[: int(TOTAL * SR)]
    pcm = (np.clip(audio, -1, 1) * 32767).astype(np.int16)
    with wave.open("/home/claude/work/sfx.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-i", "/home/claude/work/sfx.wav", "-map", "0:v",
                    "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", OUT], check=True)
    print("done", OUT)
