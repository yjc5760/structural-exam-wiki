#!/usr/bin/env python3
"""113.3.1 修正版耐震規範更新的核對：數值獨立重算＋題解文字檢查。
用法：在 SD/ 下執行 python3 scripts/fixes/2026-12-22_verify_SD-seismic-113.py"""
import math, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[2]
bad = 0
def ck(name, got, want, tol=5e-4):
    global bad
    ok = got == want if isinstance(want, (str, bool)) else abs(got - want) <= tol
    bad += not ok
    print("OK " if ok else "BAD", name, got, want)

Ra = lambda R, basin=False: 1 + (R - 1) / (2.0 if basin else 1.5)
m = lambda x: x if x <= .3 else (.7 * x if x >= .8 else .52 * x + .144)
V = lambda I, S, Fu, ay: I / (1.4 * ay) * m(S / Fu)
Vs = lambda I, S, Fu, ay, c: I * Fu / (c * ay) * m(S / Fu)
# R = 4.0 長週期時 V* = V
ck("Ra(4)", Ra(4), 3.0); ck("Ra(4) 盆地", Ra(4, True), 2.5)
ck("1.4*Ra", 1.4 * Ra(4), 4.2); ck("1.4*Ra 盆地", 1.4 * Ra(4, True), 3.5)
for S in (.2, .5, .8, 1.2):
    for R in (2.4, 4.0, 4.8):
        for b, c in ((False, 4.2), (True, 3.5)):
            Fu = Ra(R, b)
            ck(f"V*/V S={S} R={R} basin={b}", Vs(1, S, Fu, 1, c) / V(1, S, Fu, 1), Fu / (2.5 if b else 3))
ck("S/Fu<=0.3 時 V* = S/(4.2ay)", Vs(1, .6, 3, 1.5, 4.2), .6 / (4.2 * 1.5))
ck("R=4.8 長週期 V*/V", Ra(4.8) / 3, 1.178); ck("R=4.8 中週期", math.sqrt(2 * Ra(4.8) - 1) / 3, .821)
ck("R=4.8 盆地 V*/V", Ra(4.8, True) / 2.5, 1.160)
ck("30 年 50 年超越機率", 1 - (1 - 1 / 30) ** 50, .816)
# 阻尼力與彈性力合力最大狀態 = CF1, CF2
for z in (.1, .25):
    best = max(range(0, 90001), key=lambda k: math.cos(math.radians(k / 1000)) + 2 * z * math.sin(math.radians(k / 1000)))
    ck(f"CF1 z={z}", math.cos(math.radians(best / 1000)), math.cos(math.atan(2 * z)))
    ck(f"CF2 z={z}", math.sin(math.radians(best / 1000)), math.sin(math.atan(2 * z)))
# 文字：內文（不含修正日期與舊解對照）不得再以 111 年版為現行、不得有舊說法
hist = ("SD-2006-3",)
for p in sorted(ROOT.glob("raw/solutions/SD-*/SD-????-?.md")):
    body = [l for l in p.read_text(encoding="utf-8").splitlines() if "修正日期" not in l and "舊解對照" not in l]
    t = "\n".join(body)
    if p.stem not in hist: ck(f"{p.stem} 無 111 年版", bool(re.search(r"111 ?年版", t)), False)
    if re.search(r"小震相對較大|÷ 中小度地震譜值 ≈|譜值比只有|由.*N_A \\cdot", t): ck(f"{p.stem} 舊說法", True, False)
idx = (ROOT / "raw/json/question_index.json").read_text(encoding="utf-8")
ck("索引無 @111", "TW-SEIS@111" in idx, False)
print("MISMATCHES:", bad)
