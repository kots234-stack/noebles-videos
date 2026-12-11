import json, sys, shutil
sys.path.insert(0, "/home/claude")
from brain2 import *
from cards import *
A = "/home/claude/work/bgm_s.wav"; V = {}
im, act, nv = card_mirror_clock(4, 50); assert (act, nv) == ("4:50", "7:10")
V["g01_mirror2"] = (dict(bg=[(40,110,160),(12,35,60)], title1="거울에 비친 시계", title2="실제로 몇 시?", subtitle="바로 읽으면 함정", options=["7:10", "5:10", "4:50"], end_q="몇 시였음?", end_cta="댓글로 번호 ㄱㄱ"), im, "4:50 (3번)")
im, a = card_triangles(5, 3); assert a == 30
V["g02_triangles30"] = (dict(bg=[(150,40,60),(55,12,25)], title1="삼각형 몇 개?", title2="역대급 난이도", subtitle="대충 세면 틀림", options=["30개", "20개", "24개"], end_q="몇 개 나왔음?", end_cta="댓글로 번호 ㄱㄱ"), im, "30개 (1번)")
im, a = card_count(21, "3"); assert a == 5
V["g03_count3"] = (dict(bg=[(40,140,90),(12,50,30)], title1="숫자 3은 몇 개?", title2="5초 안에 세기", subtitle="8이랑 헷갈리지 마셈", options=["4개", "5개", "6개"], end_q="몇 개 나왔음?", end_cta="댓글로 번호 ㄱㄱ"), im, "5개 (2번)")
im, act, nv = card_mirror_clock(10, 25); assert (act, nv) == ("10:25", "1:35")
V["g04_mirror3"] = (dict(bg=[(110,60,170),(35,18,60)], title1="거울에 비친 시계", title2="이번엔 진짜 몇 시?", subtitle="저번 거 맞힌 사람만", options=["1:35", "10:25", "2:35"], end_q="몇 시였음?", end_cta="댓글로 번호 ㄱㄱ"), im, "10:25 (2번)")
im, a = card_squares(5); assert a == 55
V["g05_squares55"] = (dict(bg=[(30,80,150),(10,25,55)], title1="정사각형 몇 개?", title2="5x5 버전", subtitle="큰 것도 세야 함", options=["25개", "50개", "55개"], end_q="몇 개 나왔음?", end_cta="댓글로 번호 ㄱㄱ"), im, "55개 (3번)")
im = card_note(["왕이 넘어지면", "뭐게?"], [100, 120], [BLK, (220, 60, 60)])
V["g06_nonsense"] = (dict(bg=[(230,140,40),(110,55,10)], title1="넌센스 퀴즈", title2="맞히면 센스 인정", subtitle="답은 댓글로", end_q="뭐 같음?", end_cta="댓글로 답 ㄱㄱ"), im, "킹콩")
im, a = card_rotation(9); assert a == 4
V["g07_rotation"] = (dict(bg=[(30,130,150),(10,45,55)], title1="혼자 다른 도형은?", title2="돌려도 안 맞는 거", subtitle="뒤집힌 거 하나 있음", end_q="몇 번이었음?", end_cta="댓글로 번호 ㄱㄱ"), im, "4번")
im, a = card_lines(9); assert a == 2
V["g08_lines"] = (dict(bg=[(240,180,40),(150,90,10)], title1="치즈까지 가는 건", title2="몇 번?", subtitle="눈으로만 따라가기", end_q="몇 번이었음?", end_cta="댓글로 번호 ㄱㄱ"), im, "2번")
im, sols = card_match(9, "+", 3, 6); assert sols == {(5, "+", 3, 8)}
V["g09_match"] = (dict(bg=[(120,60,30),(45,20,10)], title1="성냥개비 1개만 옮겨서", title2="식을 맞춰봐", subtitle="9 + 3 = 6 ?!", end_q="몇 초 걸렸음?", end_cta="댓글로 정답 식 ㄱㄱ"), im, "5 + 3 = 8")
im = card_vs(["평생", "여름만", "살기"], ["평생", "겨울만", "살기"], (240,120,40), (60,140,230))
V["g10_vs_season"] = (dict(bg=[(25,25,35),(5,5,10)], title1="평생 고민될 선택", title2="님이라면?", subtitle="딱 하나만 고르셈", end_title="님의 선택은?", end_q="A? B?", end_cta="댓글로 A / B ㄱㄱ"), im, "정답 없음")
mode = sys.argv[1]; keep = sys.argv[2].split(",") if len(sys.argv) > 2 else list(V); ans = {}
for k, (cfg, im, label) in V.items():
    if k not in keep: continue
    ans[k] = label
    if mode == "preview":
        render(cfg, im, None, A, preview=[3.5]); shutil.move("/home/claude/work/b_3.5.png", f"/home/claude/work/p_{k}.png")
    elif mode == "render": render(cfg, im, f"/home/claude/out/{k}.mp4", A); print("done", k)
print(ans)
