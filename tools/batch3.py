import json, sys
sys.path.insert(0, "/home/claude")
from brain2 import *
from cards import *
A = "/home/claude/work/bgm_s.wav"; V = {}
im, a = card_triangles(5, 2); assert a == 20
V["d01_triangles"] = (dict(bg=[(30,90,70),(10,35,30)], title1="삼각형 몇 개?", title2="다 세면 천재", subtitle="의외로 다 틀림", options=["16개", "18개", "20개"], end_q="몇 개 나왔음?", end_cta="댓글로 번호 ㄱㄱ"), im, 3, "20개")
im, a = card_squares(4); assert a == 30
V["d02_squares"] = (dict(bg=[(50,70,140),(15,20,50)], title1="정사각형 몇 개?", title2="10명 중 9명 틀림", subtitle="작은 것만 세면 틀림", options=["30개", "16개", "26개"], end_q="몇 개 나왔음?", end_cta="댓글로 번호 ㄱㄱ"), im, 1, "30개")
im, a = card_emoji(); assert a == 20
V["d03_emoji"] = (dict(bg=[(230,120,40),(110,40,20)], title1="?에 들어갈 숫자", title2="계산 순서 함정", subtitle="천천히 보셈", options=["30", "20", "25"], end_q="답 뭐임?", end_cta="댓글로 번호 ㄱㄱ"), im, 2, "20 (10+5×2)")
im, sols = card_match(5, "+", 7, 2); assert sols == {(9, "-", 7, 2)}
V["d04_match"] = (dict(bg=[(120,60,30),(45,20,10)], title1="성냥개비 1개만 옮겨서", title2="식을 맞춰봐", subtitle="5 + 7 = 2 ?!", end_q="몇 초 걸렸음?", end_cta="댓글로 정답 식 ㄱㄱ"), im, None, "9 - 7 = 2")
im, a = card_lines(3)
V["d05_lines"] = (dict(bg=[(240,180,40),(150,90,10)], title1="치즈까지 가는 건", title2="몇 번?", subtitle="눈으로만 따라가기", end_q="몇 번이었음?", end_cta="댓글로 번호 ㄱㄱ"), im, a, str(a))
im, actual, naive = card_mirror_clock(9, 20)
V["d06_mirror"] = (dict(bg=[(70,50,150),(20,15,50)], title1="거울에 비친 시계", title2="실제로 몇 시?", subtitle="바로 읽으면 함정", options=[naive, actual, "3:40"], end_q="몇 시였음?", end_cta="댓글로 번호 ㄱㄱ"), im, 2, actual)
im, a = card_rotation(5)
V["d07_rotation"] = (dict(bg=[(30,120,170),(10,40,70)], title1="혼자 다른 도형은?", title2="돌려도 안 맞는 거", subtitle="뒤집힌 거 하나 있음", end_q="몇 번이었음?", end_cta="댓글로 번호 ㄱㄱ"), im, a, str(a))
im, a = card_count(8, "6")
opts = [f"{a - 1}개", f"{a}개", f"{a + 1}개"]
V["d08_count6"] = (dict(bg=[(200,60,90),(70,15,35)], title1="숫자 6은 몇 개?", title2="5초 안에 세기", subtitle="9랑 헷갈리지 마셈", options=opts, end_q="몇 개 나왔음?", end_cta="댓글로 번호 ㄱㄱ"), im, 2, f"{a}개")
im = card_note(["세상에서 가장", "뜨거운 과일은?"], [96, 110], [BLK, (220, 60, 60)])
V["d09_nonsense"] = (dict(bg=[(60,160,120),(20,60,45)], title1="넌센스 퀴즈", title2="맞히면 센스 인정", subtitle="답은 댓글로", end_q="뭐 같음?", end_cta="댓글로 답 ㄱㄱ"), im, None, "천도복숭아")
im = card_note(["ㅇ ㅅ ㅇ ㅈ", "힌트: 한 번에 두 가지 이득"], [170, 58], [BLK, (90, 90, 90)])
V["d10_chosung"] = (dict(bg=[(150,40,160),(50,10,60)], title1="초성 사자성어", title2="3초 컷 가능?", subtitle="모르면 아재 아님", end_q="뭐 같음?", end_cta="댓글로 정답 ㄱㄱ"), im, None, "일석이조")
mode = sys.argv[1]; keep = sys.argv[2].split(",") if len(sys.argv) > 2 else list(V)
from fontTools.ttLib import TTFont
cm = {n: TTFont("/home/claude/fonts/" + n).getBestCmap() for n in ["BlackHanSans-Regular.ttf", "Jua-Regular.ttf", "Gaegu-Bold.ttf"]}
ans = {}
for k, (cfg, im, a, label) in V.items():
    if k not in keep: continue
    ans[k] = label
    t1 = cfg["title1"] + cfg["title2"] + cfg["end_q"] + "정답은?"; tj = "".join(cfg.get("options", [])) + "0123456789."; tg = cfg["subtitle"] + cfg["end_cta"]
    miss = [c for c in set(t1) if c.strip() and ord(c) not in cm["BlackHanSans-Regular.ttf"]] + [c for c in set(tj) if c.strip() and ord(c) not in cm["Jua-Regular.ttf"]] + [c for c in set(tg) if c.strip() and ord(c) not in cm["Gaegu-Bold.ttf"]]
    if miss: print("MISSING", k, miss)
    if mode == "preview":
        render(cfg, im, None, A, preview=[3.5]); import shutil; shutil.move("/home/claude/work/b_3.5.png", f"/home/claude/work/p_{k}.png")
    elif mode == "render":
        render(cfg, im, f"/home/claude/out/{k}.mp4", A); print("done", k)
if mode == "render": json.dump(ans, open("/home/claude/work/answers_batch3.json", "w"), ensure_ascii=False)
print(ans)
