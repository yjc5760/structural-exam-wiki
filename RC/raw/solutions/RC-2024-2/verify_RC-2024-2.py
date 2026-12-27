#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_RC-2024-2.py — RC-2024-2 解析數值驗算（可重跑）

建立：2026-12-27（對應解析頁尾「修正日期：2026-12-27」；建築物混凝土結構設計規範 112 年版）
用法（知識庫根目錄）：python RC/raw/solutions/RC-2024-2/verify_RC-2024-2.py
由題目給定量重算解析公佈值，並確認數值字串出現在 RC-2024-2.md；最後印 MISMATCHES: n。
"""
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "RC-2024-2.md"), encoding="utf-8").read()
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


FC, FY, B, D, DP, L = 210.0, 4200.0, 30.0, 52.0, 8.0, 3.0
AS, ASP = 3 * 8.14, 2 * 8.14


def res(c):
    return 0.85 * FC * B * 0.85 * c + ASP * (6120 * (c - DP) / c - 0.85 * FC) - AS * FY


c = solve(res, 9, 30); a = 0.85 * c; fs = 6120 * (c - DP) / c
Mn = (0.85 * FC * B * a * (D - a / 2) + ASP * (fs - 0.85 * FC) * (D - DP)) / 1e5
chk("c", c, "13.89"); chk("a", a, "11.81"); chk("f's", fs, "2,595", 0); chk("εt", 0.003 * (D - c) / c, "0.00823", 5)
chk("Mn", Mn, "46.5", 1); chk("φMn", 0.9 * Mn, "41.8", 1); chk("ωu 彎矩", 2 * 0.9 * Mn / L ** 2, "9.29")
qb = -5836.4; same("c 二次式", c, (5836.4 + math.sqrt(qb * qb + 4 * 4551.75 * 797069)) / (2 * 4551.75), 1e-4)
Vc = 0.53 * math.sqrt(FC) * B * D / 1e3; Vs = 1.42 * FY * D / 25 / 1e3; pV = 0.75 * (Vc + Vs)
chk("Vc", Vc, "11.98"); chk("Vs", Vs, "12.41", 2); chk("φVn", pV, "18.29"); chk("ωu 剪力", pV / (L - D / 100), "7.37")
chk("取支承面", pV / L, "6.10"); chk("fyt 2800", 0.75 * (Vc + Vs * 2 / 3) / (L - D / 100), "6.12"); true("剪力控制", pV / 2.48 < 2 * 0.9 * Mn / 9)

for n, v, c, s, e in rows:
    print(f"{n:<24}{v:>16.6g}   {c:<14}{s} {e}")
print("MISMATCHES:", bad)
