import sys, shutil
sys.path.insert(0, "/home/claude")
from brain2 import *
from cards import *
A = "/home/claude/work/bgm_s.wav"; V = {}
def M(key, h, m, nums, bg, t2, sub, opts, idx):
    im, act, nv = card_mirror_clock(h, m, nums)
    assert opts[idx] == act and nv in opts
    V[key] = (dict(bg=bg, title1="거울에 비친 시계" if nums else "숫자 없는 거울 시계", title2=t2, subtitle=sub, options=opts, end_q="몇 시였음?", end_cta="", answer=f"{idx+1}번  {act}", answer_idx=idx), im)
def D(key, t, bg, opts, idx):
    im, act, nv = card_mirror_digital(t); assert opts[idx] == act and nv in opts
    V[key] = (dict(bg=bg, title1="거울에 비친 전자시계", title2="실제로 몇 시?", subtitle="숫자까지 뒤집힘 ㄷㄷ", options=opts, end_q="몇 시였음?", end_cta="", answer=f"{idx+1}번  {act}", answer_idx=idx), im)
M("p01_lv2", 4, 40, False, [(30,30,40),(8,8,12)], "Lv.2 고수만", "숫자가 없음 ㄷㄷ", ["7:20", "4:40", "5:40"], 1)
M("p02_lv2", 9, 50, False, [(110,60,170),(35,18,60)], "Lv.2 고수만", "숫자가 없음 ㄷㄷ", ["9:50", "2:10", "3:10"], 0)
M("p03_lv2", 2, 15, False, [(30,120,90),(10,45,30)], "Lv.2 고수만", "숫자가 없음 ㄷㄷ", ["9:45", "10:45", "2:15"], 2)
D("p04_digital", "12:05", [(20,20,30),(5,5,10)], ["20:51", "12:05", "12:02"], 1)
M("p05_lv2", 6, 50, False, [(150,40,60),(55,12,25)], "Lv.2 진짜 고수만", "숫자가 없음 ㄷㄷ", ["5:10", "6:50", "7:50"], 1)
M("p06_mirror", 3, 35, True, [(40,110,160),(12,35,60)], "실제로 몇 시?", "바로 읽으면 함정", ["8:25", "9:25", "3:35"], 2)
M("p07_lv2", 12, 25, False, [(200,120,30),(90,50,10)], "Lv.2 12시 함정", "숫자가 없음 ㄷㄷ", ["12:25", "11:35", "1:25"], 0)
M("p08_lv2", 8, 5, False, [(170,70,40),(60,22,12)], "Lv.2 진짜 고수만", "숫자가 없음 ㄷㄷ", ["3:55", "4:55", "8:05"], 2)
D("p09_digital", "21:50", [(40,20,60),(12,5,20)], ["02:15", "21:50", "21:20"], 1)
mode = sys.argv[1]
for k, (cfg, im) in V.items():
    if mode == "preview":
        render(cfg, im, None, A, preview=[3.5, 9.5]); shutil.move("/home/claude/work/b_3.5.png", f"/home/claude/work/p_{k}.png"); shutil.move("/home/claude/work/b_9.5.png", f"/home/claude/work/q_{k}.png")
    elif mode == "render": render(cfg, im, f"/home/claude/out/{k}.mp4", A); print("done", k)
