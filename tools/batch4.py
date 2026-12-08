import json, sys
sys.path.insert(0, "/home/claude")
from brain2 import *
from cards import *
A = "/home/claude/work/bgm_s.wav"; V = {}
im, a = card_rotation(5)
V["d07_rotation"] = (dict(bg=[(30,120,170),(10,40,70)], title1="혼자 다른 도형은?", title2="돌려도 안 맞는 거", subtitle="뒤집힌 거 하나 있음", end_q="몇 번이었음?", end_cta="댓글로 번호 ㄱㄱ"), im, f"{a}번")
im, a = card_count(8, "6")
V["d08_count6"] = (dict(bg=[(200,60,90),(70,15,35)], title1="숫자 6은 몇 개?", title2="5초 안에 세기", subtitle="9랑 헷갈리지 마셈", options=[f"{a-1}개", f"{a}개", f"{a+1}개"], end_q="몇 개 나왔음?", end_cta="댓글로 번호 ㄱㄱ"), im, f"{a}개 (2번)")
im = card_note(["세상에서 가장", "뜨거운 과일은?"], [96, 110], [BLK, (220, 60, 60)])
V["d09_nonsense"] = (dict(bg=[(60,160,120),(20,60,45)], title1="넌센스 퀴즈", title2="맞히면 센스 인정", subtitle="답은 댓글로", end_q="뭐 같음?", end_cta="댓글로 답 ㄱㄱ"), im, "천도복숭아")
im = card_vs(["모든 언어", "다 할 줄", "알기"], ["모든 악기", "다 칠 줄", "알기"], (40,160,120), (240,140,40))
V["e02_vs_lang"] = (dict(bg=[(25,25,35),(5,5,10)], title1="평생 고민될 선택", title2="님이라면?", subtitle="딱 하나만 고르셈", end_title="님의 선택은?", end_q="A? B?", end_cta="댓글로 A / B ㄱㄱ"), im, "정답 없음")
im = card_vs(["과거로", "딱 1번", "돌아가기"], ["미래를", "딱 1번", "보기"], (110,80,220), (230,70,120))
V["e03_vs_time"] = (dict(bg=[(25,25,35),(5,5,10)], title1="평생 고민될 선택", title2="님이라면?", subtitle="딱 하나만 고르셈", end_title="님의 선택은?", end_q="A? B?", end_cta="댓글로 A / B ㄱㄱ"), im, "정답 없음")
im, a = card_triangles(4, 3); assert a == 18
V["f01_triangles18"] = (dict(bg=[(30,90,70),(10,35,30)], title1="삼각형 몇 개?", title2="이번엔 더 어려움", subtitle="대충 세면 틀림", options=["12개", "18개", "15개"], end_q="몇 개 나왔음?", end_cta="댓글로 번호 ㄱㄱ"), im, "18개 (2번)")
im, a = card_lines(8)
V["f02_lines8"] = (dict(bg=[(240,180,40),(150,90,10)], title1="치즈까지 가는 건", title2="몇 번?", subtitle="눈으로만 따라가기", end_q="몇 번이었음?", end_cta="댓글로 번호 ㄱㄱ"), im, f"{a}번")
im, a = card_emoji("🍕", "🍩", "🍓", 6, 4, 3); assert a == 18
V["f03_emoji2"] = (dict(bg=[(230,120,40),(110,40,20)], title1="?에 들어갈 숫자", title2="계산 순서 함정", subtitle="천천히 보셈", options=["30", "24", "18"], end_q="답 뭐임?", end_cta="댓글로 번호 ㄱㄱ"), im, "18 (3번)")
mode = sys.argv[1]; keep = sys.argv[2].split(",") if len(sys.argv) > 2 else list(V); ans = {}
for k, (cfg, im, label) in V.items():
    if k not in keep: continue
    ans[k] = label
    if mode == "preview":
        render(cfg, im, None, A, preview=[3.5]); import shutil; shutil.move("/home/claude/work/b_3.5.png", f"/home/claude/work/p_{k}.png")
    elif mode == "render": render(cfg, im, f"/home/claude/out/{k}.mp4", A); print("done", k)
print(ans)
