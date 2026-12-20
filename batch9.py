import sys, shutil
sys.path.insert(0, "/home/claude")
from brain2 import *
from cards import *
A = "/home/claude/work/bgm_s.wav"; V = {}
def M(key, h, m, nums, bg, t2, sub, opts, idx):
    im, act, nv = card_mirror_clock(h, m, nums)
    assert opts[idx] == act and nv in opts
    V[key] = (dict(bg=bg, title1="거울에 비친 시계" if nums else "숫자 없는 거울 시계", title2=t2, subtitle=sub, options=opts, end_q="몇 시였음?", end_cta="", answer=f"{idx+1}번  {act}", answer_idx=idx), im)
M("k01_mirror9", 1, 25, True, [(40,110,160),(12,35,60)], "실제로 몇 시?", "바로 읽으면 함정", ["10:35", "1:25", "2:25"], 1)
M("k02_mirror10", 8, 35, False, [(30,30,40),(8,8,12)], "Lv.2 고수만", "숫자가 없음 ㄷㄷ", ["8:35", "3:25", "4:35"], 0)
M("k03_mirror11", 10, 5, True, [(170,70,40),(60,22,12)], "이건 몇 시?", "바로 읽으면 함정", ["1:55", "2:05", "10:05"], 2)
M("k04_mirror12", 2, 50, False, [(110,60,170),(35,18,60)], "Lv.2 고수만", "숫자가 없음 ㄷㄷ", ["9:10", "2:50", "3:50"], 1)
M("k05_mirror13", 6, 20, True, [(30,120,90),(10,45,30)], "헷갈리는 버전", "6시 근처 주의", ["6:20", "5:40", "7:20"], 0)
im, sols = card_match(3, "+", 4, 9); assert sols == {(5, "+", 4, 9)}
V["k06_match"] = (dict(bg=[(120,60,30),(45,20,10)], title1="성냥개비 1개만 옮겨서", title2="식을 맞춰봐", subtitle="3 + 4 = 9 ?!", end_q="몇 초 걸렸음?", end_cta="", answer="5 + 4 = 9"), im)
im, a = card_rotation(11); assert a == 4
V["k07_rotation"] = (dict(bg=[(30,130,150),(10,45,55)], title1="혼자 다른 도형은?", title2="돌려도 안 맞는 거", subtitle="뒤집힌 거 하나 있음", end_q="몇 번이었음?", end_cta="", answer="4번"), im)
mode = sys.argv[1]
for k, (cfg, im) in V.items():
    if mode == "preview":
        render(cfg, im, None, A, preview=[3.5, 9.5]); shutil.move("/home/claude/work/b_3.5.png", f"/home/claude/work/p_{k}.png"); shutil.move("/home/claude/work/b_9.5.png", f"/home/claude/work/q_{k}.png")
    elif mode == "render": render(cfg, im, f"/home/claude/out/{k}.mp4", A); print("done", k)
