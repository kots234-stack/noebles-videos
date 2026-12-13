import sys, shutil
sys.path.insert(0, "/home/claude")
from brain2 import *
from cards import *
A = "/home/claude/work/bgm_s.wav"; V = {}
im, act, nv = card_mirror_clock(2, 35); assert (act, nv) == ("2:35", "9:25")
V["h01_mirror4"] = (dict(bg=[(170,70,40),(60,22,12)], title1="거울에 비친 시계", title2="실제로 몇 시?", subtitle="바로 읽으면 함정", options=["2:35", "9:25", "10:25"], end_q="몇 시였음?", end_cta="댓글로 번호 ㄱㄱ"), im, "2:35 (1번)")
im, a = card_triangles(4, 4); assert a == 24
V["h02_triangles24"] = (dict(bg=[(60,60,160),(18,18,55)], title1="삼각형 몇 개?", title2="층이 늘어나면?", subtitle="대충 세면 틀림", options=["16개", "20개", "24개"], end_q="몇 개 나왔음?", end_cta="댓글로 번호 ㄱㄱ"), im, "24개 (3번)")
im, a = card_emoji("🍔", "🍟", "🥤", 8, 5, 3); assert a == 23
V["h04_emoji3"] = (dict(bg=[(200,50,50),(80,15,15)], title1="?에 들어갈 숫자", title2="계산 순서 함정", subtitle="곱하기 먼저임", options=["39", "23", "24"], end_q="답 뭐임?", end_cta="댓글로 번호 ㄱㄱ"), im, "23 (2번)")
im = card_note(["세상에서 가장", "빠른 닭은?"], [96, 116], [BLK, (220, 60, 60)])
V["h05_nonsense"] = (dict(bg=[(90,60,170),(30,18,60)], title1="넌센스 퀴즈", title2="맞히면 센스 인정", subtitle="답은 댓글로", end_q="뭐 같음?", end_cta="댓글로 답 ㄱㄱ"), im, "후다닭")
im, sols = card_match(6, "-", 2, 8); assert sols == {(8, "-", 2, 6)}
V["h06_match"] = (dict(bg=[(30,100,70),(10,40,25)], title1="성냥개비 1개만 옮겨서", title2="식을 맞춰봐", subtitle="6 - 2 = 8 ?!", end_q="몇 초 걸렸음?", end_cta="댓글로 정답 식 ㄱㄱ"), im, "8 - 2 = 6")
im, a = card_rotation(3); assert a == 2
V["h07_rotation"] = (dict(bg=[(200,120,30),(90,50,10)], title1="혼자 다른 도형은?", title2="돌려도 안 맞는 거", subtitle="뒤집힌 거 하나 있음", end_q="몇 번이었음?", end_cta="댓글로 번호 ㄱㄱ"), im, "2번")
mode = sys.argv[1]; ans = {}
for k, (cfg, im, label) in V.items():
    ans[k] = label
    if mode == "preview":
        render(cfg, im, None, A, preview=[3.5]); shutil.move("/home/claude/work/b_3.5.png", f"/home/claude/work/p_{k}.png")
    elif mode == "render": render(cfg, im, f"/home/claude/out/{k}.mp4", A); print("done", k)
print(ans)
