import json, sys
sys.path.insert(0, "/home/claude")
from brain2 import *
A = "/home/claude/work/bgm_s.wav"
V = {}
im, a = card_color(6, 0.58, 0.06, 11)
V["b01_color6"] = (dict(bg=[(70,40,140),(20,20,60)], title1="다른 색 하나 찾으면", title2="눈 좋은 거임", subtitle="몇 번?", end_q="몇 번이었음?", end_cta="댓글로 번호 ㄱㄱ"), im, a)
im, a = card_letter(10, 9, "봉", "봄", 21)
V["b02_letter_bom"] = (dict(bg=[(10,120,120),(10,40,60)], title1="'봉' 사이에", title2="'봄' 하나 숨음", subtitle="몇 번째 줄?", end_q="찾았음?", end_cta="댓글로 줄 번호 ㄱㄱ"), im, a)
im = card_text(["다 끝내는 데", "___ 걸려?"], [110, 130], [BLK, (230,60,60)])
V["b03_spell_myeochil"] = (dict(bg=[(240,120,40),(120,30,30)], title1="은근 헷갈리는", title2="맞춤법 ㄷㄷ", subtitle="빈칸에 맞는 거 고르셈", options=["몇일", "며칠", "몇 일"], end_q="몇 번 골랐음?", end_cta="댓글로 번호 ㄱㄱ"), im, 2)
im = card_text(["2, 6, 12, 20, 30, ?"], [96])
V["b04_pattern42"] = (dict(bg=[(60,60,200),(15,15,50)], title1="?에 들어갈 숫자", title2="7초 컷 가능?", subtitle="규칙만 찾으면 쉬움", options=["40", "42", "44"], end_q="답 뭐임?", end_cta="댓글로 번호 ㄱㄱ"), im, 2)
im, a = card_color(7, 0.02, 0.045, 33)
V["b05_color7"] = (dict(bg=[(150,30,90),(40,10,40)], title1="이거 찾으면", title2="상위권 눈썰미", subtitle="다른 색 1칸, 몇 번?", end_q="몇 번이었음?", end_cta="댓글로 번호 ㄱㄱ"), im, a)
im = card_text(["소문이", "___ 퍼졌다"], [110, 130], [BLK, (230,60,60)])
V["b06_spell_geumse"] = (dict(bg=[(230,90,60),(90,20,60)], title1="은근 헷갈리는", title2="맞춤법 ㄷㄷ", subtitle="빈칸에 맞는 거 고르셈", options=["금새", "금쎄", "금세"], end_q="몇 번 골랐음?", end_cta="댓글로 번호 ㄱㄱ"), im, 3)
im, a = card_letter(10, 9, "뇌", "되", 45)
V["b07_letter_noe"] = (dict(bg=[(20,140,90),(10,50,40)], title1="'뇌' 사이에", title2="'되' 하나 숨음", subtitle="몇 번째 줄?", end_q="찾았음?", end_cta="댓글로 줄 번호 ㄱㄱ"), im, a)
im = card_text(["1, 1, 2, 3, 5, 8, ?"], [92])
V["b08_pattern_fib"] = (dict(bg=[(90,40,180),(20,10,60)], title1="?에 들어갈 숫자", title2="7초 컷 가능?", subtitle="천재는 1초 컷", options=["11", "12", "13"], end_q="답 뭐임?", end_cta="댓글로 번호 ㄱㄱ"), im, 3)
mode = sys.argv[1]
ans = {}
KEEP = sys.argv[2].split(",") if len(sys.argv) > 2 else list(V)
for k, (cfg, im, a) in [(k, v) for k, v in V.items() if k in KEEP]:
    ans[k] = a
    if mode == "preview":
        render(cfg, im, None, A, preview=[3.5]); import shutil; shutil.move("/home/claude/work/b_3.5.png", f"/home/claude/work/p_{k}.png")
    else:
        render(cfg, im, f"/home/claude/out/{k}_v2.mp4", A); print("done", k)

print(ans)
