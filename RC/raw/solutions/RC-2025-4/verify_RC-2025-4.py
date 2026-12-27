#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_RC-2025-4.py — RC-2025-4 解析數值驗算（可重跑）

建立：2026-12-27（對應解析頁尾「修正日期：2026-12-27」；建築物混凝土結構設計規範 112 年版）
用法（知識庫根目錄）：python RC/raw/solutions/RC-2025-4/verify_RC-2025-4.py
由題目給定量重算解析公佈值，並確認數值字串出現在 RC-2025-4.md；最後印 MISMATCHES: n。
"""
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "RC-2025-4.md"), encoding="utf-8").read()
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


A, Z = 40 * 120.0, 40 * 120.0 ** 2 / 6; PI, PE = 200e3, 170e3
MG = 1.152 * 144 / 8 * 1e5; MT = MG + 1.5 * 144 / 8 * 1e5
fti, ft, ftT = 0.8 * math.sqrt(320), 2.0 * math.sqrt(420), 3.2 * math.sqrt(420)
ftop = lambda e, P, M: P / A - P * e / Z + M / Z
fbot = lambda e, P, M: P / A + P * e / Z - M / Z
e1 = solve(lambda e: ftop(e, PI, MG) + fti, 0, 100); e2p = solve(lambda e: fbot(e, PI, MG) + fti, -100, 0)
e3 = solve(lambda e: fbot(e, PE, MT) + ft, -100, 0); e3T = solve(lambda e: fbot(e, PE, MT) + ftT, -100, 0)
chk("① 上界", e1, "37.24"); chk("②′ 下界", e2p, "−16.50"); chk("③ 下界", e3, "−15.07"); chk("③ T 類", e3T, "−28.95")
true("U 類由 ③ 控制", e3 > e2p); true("T 類由 ②′ 控制", e2p > e3T)
ML = MT - MG; n1 = solve(lambda e: ftop(e, PI, 0) + fti, 0, 100); n2 = solve(lambda e: fbot(e, PI, 0) + fti, -100, 0); n3 = solve(lambda e: fbot(e, PE, ML) + ft, -100, 0)
chk("無自重上界", n1, "26.87"); chk("無自重 ②′", n2, "−26.87"); chk("無自重 ③", n3, "−27.26")

for n, v, c, s, e in rows:
    print(f"{n:<24}{v:>16.6g}   {c:<14}{s} {e}")
print("MISMATCHES:", bad)
