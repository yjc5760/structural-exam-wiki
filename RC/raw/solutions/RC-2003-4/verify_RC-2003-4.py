#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_RC-2003-4.py — RC-2003-4 解析數值驗算（可重跑）

建立：2026-12-27（對應解析頁尾「修正日期：2026-12-27」；建築物混凝土結構設計規範 112 年版）
用法（知識庫根目錄）：python RC/raw/solutions/RC-2003-4/verify_RC-2003-4.py
由題目給定量重算解析公佈值，並確認數值字串出現在 RC-2003-4.md；最後印 MISMATCHES: n。
"""
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "RC-2003-4.md"), encoding="utf-8").read()
rows, bad = [], 0


def chk(name, val, claim, nd=2):
    """val 四捨五入到 nd 位要等於 claim，且 claim 字串確實出現在解析中。"""
    global bad
    num = claim.replace(",", "").replace("−", "-")
    ok = abs(val - float(num)) <= 0.5 * 10 ** (-nd) * 1.02 + 1e-9
    found = claim in MD or claim.replace(",", "{,}") in MD
    bad += not (ok and found)
    rows.append((name, val, claim, "OK" if ok else "數值不符", "" if found else "解析中找不到此字串"))


def same(name, a, b, tol=1e-6):
    """第二路徑交叉驗算：兩種算法相對差要小於 tol。"""
    global bad
    ok = abs(a - b) <= tol * max(abs(a), abs(b), 1e-30)
    bad += not ok
    rows.append((name + "（交叉）", a, f"{b:.6g}", "OK" if ok else "交叉不符", ""))


def true(name, cond):
    """關係式檢核（大小、合格與否）。"""
    global bad
    bad += not cond
    rows.append((name, float("nan"), "成立" if cond else "不成立", "OK" if cond else "不符", ""))


def solve(f, lo, hi):
    flo = f(lo)
    for _ in range(200):
        m = (lo + hi) / 2
        if (f(m) > 0) == (flo > 0):
            lo = m
        else:
            hi = m
    return (lo + hi) / 2


FC, FY, LW, TW = 280.0, 4200.0, 930.0, 15.0
ACV = LW * TW; SF = math.sqrt(FC)
Vc = ACV * 0.80 * SF / 1e3; Vn = ACV * (0.80 * SF + 1.27 / (30 * TW) * FY) / 1e3
chk("Vn", Vn, "352.1", 1); chk("φVn", 0.6 * Vn, "211.3", 1); chk("φVc", 0.6 * Vc, "112", 0); chk("門檻", 0.265 * SF * ACV / 1e3, "61.9", 1)
BARS = [(15.0, 30.42), (915.0, 30.42)] + [(15.0 + 30 * i, 1.27) for i in range(1, 30)]
chk("腹版垂直筋", 29 * 1.27, "36.8", 1)


def sec(c):
    a = min(0.85 * c, LW); N = M = 0.0
    for x0, x1, w in ((0, 30, 30), (30, 900, 15), (900, 930, 30)):
        x1 = min(x1, a)
        if x1 > x0:
            F = 0.85 * FC * w * (x1 - x0); N += F; M += F * (LW / 2 - (x0 + x1) / 2)
    for x, As in BARS:
        s = max(-FY, min(FY, 6120 * (c - x) / c)) - (0.85 * FC if x < a else 0)
        N += As * s; M += As * s * (LW / 2 - x)
    return N, M / 1e5


for P, sM, sV in ((233.0e3, "2,823", "428"), (130.5e3, "2,413", "366")):
    c = solve(lambda q: sec(q)[0] - P, 1, 900); M = sec(c)[1]
    chk(f"Mn P={P/1e3:.1f}", M, sM, 0); chk("V@Mn", M * 75 / 495, sV, 0); true("剪力控制", M * 75 / 495 > Vn)

for n, v, c, s, e in rows:
    print(f"{n:<24}{v:>16.6g}   {c:<14}{s} {e}")
print("MISMATCHES:", bad)
