import sys, shutil
sys.path.insert(0, "/home/claude")
from brain2 import *
from cards import *
A = "/home/claude/work/bgm_s.wav"; V = {}
im, act, nv = card_mirror_clock(11, 10); assert (act, nv) == ("11:10", "12:50")
V["j01_mirror6"] = (dict(bg=[(40,110,160),(12,35,60)], title1="거울에 비친 시계", title2="실제로 몇 시?", subtitle="바로 읽으면 함정", options=["12:50", "11:10", "1:10"], end_q="몇 시였음?", end_cta="", answer="2번  11:10", answer_idx=1), im)
im = card_note(["세상에서 가장", "쉬운 숫자는?"], [96, 116], [BLK, (220, 60, 60)])
V["j02_nonsense"] = (dict(bg=[(90,60,170),(30,18,60)], title1="넌센스 퀴즈", title2="맞히면 센스 인정", subtitle="3초 안에 맞혀봐", end_q="뭐 같음?", end_cta="", answer="190000 = 쉽구만"), im)
im, act, nv = card_mirror_clock(5, 15); assert (act, nv) == ("5:15", "6:45")
V["j03_mirror7"] = (dict(bg=[(170,70,40),(60,22,12)], title1="거울에 비친 시계", title2="이건 몇 시?", subtitle="저번 거 맞힌 사람만", options=["5:15", "6:45", "7:15"], end_q="몇 시였음?", end_cta="", answer="1번  5:15", answer_idx=0), im)
im, sols = card_match(1, "+", 1, 3); assert sols == {(1, "+", 1, 2)}
V["j04_match"] = (dict(bg=[(30,100,70),(10,40,25)], title1="성냥개비 1개만 옮겨서", title2="식을 맞춰봐", subtitle="1 + 1 = 3 ?!", end_q="몇 초 걸렸음?", end_cta="", answer="1 + 1 = 2"), im)
im, a = card_rotation(13); assert a == 3
V["j05_rotation"] = (dict(bg=[(200,120,30),(90,50,10)], title1="혼자 다른 도형은?", title2="돌려도 안 맞는 거", subtitle="뒤집힌 거 하나 있음", end_q="몇 번이었음?", end_cta="", answer="3번"), im)
im = card_note(["소가 웃으면", "뭐게?"], [104, 120], [BLK, (220, 60, 60)])
V["j06_nonsense"] = (dict(bg=[(60,160,120),(20,60,45)], title1="넌센스 퀴즈", title2="맞히면 센스 인정", subtitle="3초 안에 맞혀봐", end_q="뭐 같음?", end_cta="", answer="우하하"), im)
im, act, nv = card_mirror_clock(3, 50); assert (act, nv) == ("3:50", "8:10")
V["j07_mirror8"] = (dict(bg=[(110,60,170),(35,18,60)], title1="거울에 비친 시계", title2="진짜 마지막 판", subtitle="바로 읽으면 함정", options=["8:10", "9:10", "3:50"], end_q="몇 시였음?", end_cta="", answer="3번  3:50", answer_idx=2), im)
im, a = card_count(40, "3"); assert a == 4
V["j08_count3"] = (dict(bg=[(40,140,90),(12,50,30)], title1="숫자 3은 몇 개?", title2="5초 안에 세기", subtitle="8이랑 헷갈리지 마셈", options=["4개", "5개", "3개"], end_q="몇 개 나왔음?", end_cta="", answer="1번  4개", answer_idx=0), im)
mode = sys.argv[1]
for k, (cfg, im) in V.items():
    if mode == "preview":
        render(cfg, im, None, A, preview=[3.5, 9.5]); shutil.move("/home/claude/work/b_3.5.png", f"/home/claude/work/p_{k}.png"); shutil.move("/home/claude/work/b_9.5.png", f"/home/claude/work/q_{k}.png")
    elif mode == "render": render(cfg, im, f"/home/claude/out/{k}.mp4", A); print("done", k)
