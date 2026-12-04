import sys; sys.path.insert(0, "/home/claude")
from brain2 import *; from cards import card_vs
A = "/home/claude/work/bgm_s.wav"
im = card_vs(["10억 받고", "1년 기억", "싹 삭제"], ["1억 받고", "기억은", "그대로"])
cfg = dict(bg=[(25,25,35),(5,5,10)], title1="평생 고민될 선택", title2="님이라면?", subtitle="딱 하나만 고르셈", end_title="님의 선택은?", end_q="A? B?", end_cta="댓글로 A / B ㄱㄱ")
mode = sys.argv[1]
if mode == "preview":
    for t in [3.5, 8.6]:
        render(cfg, im, None, A, preview=[t]); import shutil; shutil.move(f"/home/claude/work/b_{t}.png", f"/home/claude/work/p_vs_{t}.png")
else: render(cfg, im, "/home/claude/out/e01_vs_memory.mp4", A); print("done")
