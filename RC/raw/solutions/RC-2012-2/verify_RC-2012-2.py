#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_RC-2012-2.py — RC-2012-2 解析數值驗算（可重跑）

建立：2026-12-27（對應解析頁尾「修正日期：2026-12-27」；建築物混凝土結構設計規範 112 年版）
用法（知識庫根目錄）：python RC/raw/solutions/RC-2012-2/verify_RC-2012-2.py
由題目給定量重算解析公佈值，並確認數值字串出現在 RC-2012-2.md；最後印 MISMATCHES: n。
"""
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "RC-2012-2.md"), encoding="utf-8").read()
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


FC, B, D, DP, FPS = 280.0, 50.0, 54.0, 6.0, 5250.0
AT, AB = 6 * 5.07, 4 * 3.87


def single(As):
    a = As * FPS / (0.85 * FC * B); return a, As * FPS * (D - a / 2) / 1e5


def double(As, Asp):
    def res(c):
        f = max(-FPS, min(FPS, 6120 * (c - DP) / c)); return 0.85 * FC * B * 0.85 * c + Asp * (f - (0.85 * FC if 0.85 * c > DP else 0)) - As * FPS
    c = solve(res, 1, 40); a = 0.85 * c; f = 6120 * (c - DP) / c
    return c, a, f, (0.85 * FC * B * a * (D - a / 2) + Asp * (f - (0.85 * FC if a > DP else 0)) * (D - DP)) / 1e5


a1, M1 = single(AT); a2, M2 = single(AB)
chk("a−", a1, "13.42"); chk("Mpr−", M1, "75.5", 1); chk("a+", a2, "6.83"); chk("Mpr+", M2, "41.1", 1)
c, a, f, M = double(AT, AB); chk("雙筋 c", c, "11.62"); chk("雙筋 a", a, "9.88"); chk("雙筋 f's", f, "2,961", 0); chk("雙筋 Mpr−", M, "77.9", 1)
chk("差 %", (M / M1 - 1) * 100, "3.2", 1); chk("雙筋 Mpr+", double(AB, AT)[3], "41.1", 1)

for n, v, c, s, e in rows:
    print(f"{n:<24}{v:>16.6g}   {c:<14}{s} {e}")
print("MISMATCHES:", bad)
