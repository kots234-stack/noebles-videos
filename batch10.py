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
M("n01_mirror", 4, 10, True, [(40,110,160),(12,35,60)], "실제로 몇 시?", "바로 읽으면 함정", ["7:50", "4:10", "5:10"], 1)
M("n02_mirror_lv2", 7, 25, False, [(30,30,40),(8,8,12)], "Lv.2 고수만", "숫자가 없음 ㄷㄷ", ["7:25", "4:35", "5:35"], 0)
D("n03_digital", "15:20", [(20,20,30),(5,5,10)], ["05:21", "15:50", "15:20"], 2)
M("n04_mirror", 9, 35, True, [(170,70,40),(60,22,12)], "이건 몇 시?", "바로 읽으면 함정", ["2:25", "9:35", "3:25"], 1)
M("n05_mirror_lv2", 1, 50, False, [(110,60,170),(35,18,60)], "Lv.2 고수만", "숫자가 없음 ㄷㄷ", ["10:10", "11:10", "1:50"], 2)
D("n06_digital", "20:15", [(40,20,60),(12,5,20)], ["21:05", "20:15", "20:51"], 1)
M("n07_mirror_lv2", 3, 5, False, [(30,120,90),(10,45,30)], "Lv.2 고수만", "숫자가 없음 ㄷㄷ", ["3:05", "8:55", "9:05"], 0)
M("n08_mirror_lv2", 10, 40, False, [(150,40,60),(55,12,25)], "Lv.2 진짜 고수만", "숫자가 없음 ㄷㄷ", ["1:20", "10:40", "2:20"], 1)
M("n09_mirror", 11, 45, True, [(200,120,30),(90,50,10)], "12시 근처 함정", "바로 읽으면 틀림", ["12:15", "11:15", "11:45"], 2)
mode = sys.argv[1]
for k, (cfg, im) in V.items():
    if mode == "preview":
        render(cfg, im, None, A, preview=[3.5, 9.5]); shutil.move("/home/claude/work/b_3.5.png", f"/home/claude/work/p_{k}.png"); shutil.move("/home/claude/work/b_9.5.png", f"/home/claude/work/q_{k}.png")
    elif mode == "render": render(cfg, im, f"/home/claude/out/{k}.mp4", A); print("done", k)
