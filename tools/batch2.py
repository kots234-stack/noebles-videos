import json, sys
sys.path.insert(0, "/home/claude")
from brain2 import *
A = "/home/claude/work/bgm_s.wav"
V = {}
im, a = card_color(8, 0.33, 0.032, 71)
V["c01_color8"] = (dict(bg=[(30,110,70),(10,40,30)], title1="다른 색 1칸", title2="상위 1%만 찾음", subtitle="64칸 중에 몇 번?", end_q="몇 번이었음?", end_cta="댓글로 번호 ㄱㄱ"), im, a)
im = card_text(["정말", "___한 일이네"], [110, 130], [BLK, (230,60,60)])
V["c02_spell_heehan"] = (dict(bg=[(200,70,120),(70,20,50)], title1="어른들도 틀림", title2="맞춤법 ㄷㄷ", subtitle="빈칸에 맞는 거 고르셈", options=["희한", "희안", "희환"], end_q="몇 번 골랐음?", end_cta="댓글로 번호 ㄱㄱ"), im, 1)
im = card_text(["3, 5, 9, 17, 33, ?"], [96])
V["c03_pattern65"] = (dict(bg=[(40,80,190),(10,20,60)], title1="?에 들어갈 숫자", title2="10명 중 1명 맞힘", subtitle="규칙 찾으면 천재", options=["49", "66", "65"], end_q="답 뭐임?", end_cta="댓글로 번호 ㄱㄱ"), im, 3)
im, a = card_letter(10, 9, "웅", "응", 88)
V["c04_letter_ung"] = (dict(bg=[(180,120,20),(70,40,10)], title1="'웅' 사이에", title2="'응' 하나 숨음", subtitle="몇 번째 줄?", end_q="찾았음?", end_cta="댓글로 줄 번호 ㄱㄱ"), im, a)
im = card_text(["1, 2, 6, 24, 120, ?"], [96])
V["c05_pattern720"] = (dict(bg=[(120,40,170),(30,10,60)], title1="?에 들어갈 숫자", title2="7초 컷 가능?", subtitle="이건 진짜 어려움", options=["720", "240", "600"], end_q="답 뭐임?", end_cta="댓글로 번호 ㄱㄱ"), im, 1)
im = card_text(["이러면 정말", "안 ___"], [110, 130], [BLK, (230,60,60)])
V["c06_spell_dwae"] = (dict(bg=[(220,110,40),(100,30,20)], title1="매일 쓰는데 틀림", title2="맞춤법 ㄷㄷ", subtitle="빈칸에 맞는 거 고르셈", options=["되", "돼", "되요"], end_q="몇 번 골랐음?", end_cta="댓글로 번호 ㄱㄱ"), im, 2)
im, a = card_color(8, 0.95, 0.03, 97)
V["c07_color8b"] = (dict(bg=[(160,30,70),(50,10,30)], title1="이거 찾으면", title2="눈썰미 상위 1%", subtitle="다른 색 1칸, 몇 번?", end_q="몇 번이었음?", end_cta="댓글로 번호 ㄱㄱ"), im, a)
mode = sys.argv[1]; ans = {}
from fontTools.ttLib import TTFont
cm = {n: TTFont("/home/claude/fonts/" + n).getBestCmap() for n in ["BlackHanSans-Regular.ttf", "Jua-Regular.ttf", "Gaegu-Bold.ttf"]}
for k, (cfg, im, a) in V.items():
    txt = "".join(str(v) if not isinstance(v, list) else "".join(map(str, v)) for kk, v in cfg.items() if kk != "bg") + "빛빚정답은?"
    miss = {n: [c for c in set(txt) if c.strip() and ord(c) not in m] for n, m in cm.items()}
    ans[k] = a
    if mode == "check": print(k, a, {n: v for n, v in miss.items() if v}); continue
    if mode == "preview":
        render(cfg, im, None, A, preview=[3.5]); import shutil; shutil.move("/home/claude/work/b_3.5.png", f"/home/claude/work/p_{k}.png")
    else:
        render(cfg, im, f"/home/claude/out/{k}.mp4", A); print("done", k)
json.dump(ans, open("/home/claude/work/answers_batch2.json", "w"), ensure_ascii=False); print(ans)
