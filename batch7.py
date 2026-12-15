import sys, shutil
sys.path.insert(0, "/home/claude")
from brain2 import *
from cards import *
A = "/home/claude/work/bgm_s.wav"; V = {}
im, act, nv = card_mirror_clock(7, 40); assert (act, nv) == ("7:40", "4:20")
V["i01_mirror5"] = (dict(bg=[(40,110,160),(12,35,60)], title1="거울에 비친 시계", title2="실제로 몇 시?", subtitle="바로 읽으면 함정", options=["4:20", "7:40", "8:20"], end_q="몇 시였음?", end_cta="", answer="2번  7:40", answer_idx=1), im)
im, a = card_triangles(6, 2); assert a == 30
V["i02_triangles30b"] = (dict(bg=[(150,40,60),(55,12,25)], title1="삼각형 몇 개?", title2="선이 많아지면?", subtitle="대충 세면 틀림", options=["30개", "24개", "36개"], end_q="몇 개 나왔음?", end_cta="", answer="1번  30개", answer_idx=0), im)
im, sols = card_match(9, "-", 5, 6); assert sols == {(9, "-", 3, 6)}
V["i03_match"] = (dict(bg=[(120,60,30),(45,20,10)], title1="성냥개비 1개만 옮겨서", title2="식을 맞춰봐", subtitle="9 - 5 = 6 ?!", end_q="몇 초 걸렸음?", end_cta="", answer="9 - 3 = 6"), im)
im = card_note(["자동차가 놀라면", "뭐게?"], [100, 120], [BLK, (220, 60, 60)])
V["i04_nonsense"] = (dict(bg=[(230,140,40),(110,55,10)], title1="넌센스 퀴즈", title2="맞히면 센스 인정", subtitle="3초 안에 맞혀봐", end_q="뭐 같음?", end_cta="", answer="카놀라유"), im)
im, a = card_rotation(2); assert a == 1
V["i05_rotation"] = (dict(bg=[(30,130,150),(10,45,55)], title1="혼자 다른 도형은?", title2="돌려도 안 맞는 거", subtitle="뒤집힌 거 하나 있음", end_q="몇 번이었음?", end_cta="", answer="1번"), im)
im, a = card_count(31, "6"); assert a == 5
V["i06_count6"] = (dict(bg=[(200,60,90),(70,15,35)], title1="숫자 6은 몇 개?", title2="5초 안에 세기", subtitle="9랑 헷갈리지 마셈", options=["4개", "6개", "5개"], end_q="몇 개 나왔음?", end_cta="", answer="3번  5개", answer_idx=2), im)
im, a = card_squares(6); assert a == 91
V["i07_squares91"] = (dict(bg=[(30,80,150),(10,25,55)], title1="정사각형 몇 개?", title2="6x6 지옥 버전", subtitle="큰 것도 세야 함", options=["36개", "91개", "72개"], end_q="몇 개 나왔음?", end_cta="", answer="2번  91개", answer_idx=1), im)
mode = sys.argv[1]
for k, (cfg, im) in V.items():
    if mode == "preview":
        render(cfg, im, None, A, preview=[3.5, 9.5]); shutil.move("/home/claude/work/b_3.5.png", f"/home/claude/work/p_{k}.png"); shutil.move("/home/claude/work/b_9.5.png", f"/home/claude/work/q_{k}.png")
    elif mode == "render": render(cfg, im, f"/home/claude/out/{k}.mp4", A); print("done", k)
