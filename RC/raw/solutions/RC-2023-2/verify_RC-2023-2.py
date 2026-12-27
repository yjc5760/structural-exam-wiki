#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_RC-2023-2.py — RC-2023-2 解析數值驗算（可重跑）

建立：2026-12-27（對應解析頁尾「修正日期：2026-12-27」；建築物混凝土結構設計規範 112 年版）
用法（知識庫根目錄）：python RC/raw/solutions/RC-2023-2/verify_RC-2023-2.py
由題目給定量重算解析公佈值，並確認數值字串出現在 RC-2023-2.md；最後印 MISMATCHES: n。
"""
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "RC-2023-2.md"), encoding="utf-8").read()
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


FC, FY, BE, H, DP, ASP = 280.0, 4200.0, 90.0, 70.0, 6.0, 18.0
AS = 8 * 8.14; y1 = 4 + 1.0 + 3.22 / 2; d = 60.5; dt = H - y1
A_, B_, C_ = 0.85 * FC * BE * 0.85, ASP * (6120 - 0.85 * FC) - AS * FY, -ASP * 6120 * DP
c = (-B_ + math.sqrt(B_ * B_ - 4 * A_ * C_)) / (2 * A_); a = 0.85 * c; fs = 6120 * (c - DP) / c
Mn = 0.85 * FC * BE * a * (d - a / 2) + ASP * (fs - 0.85 * FC) * (d - DP)
chk("c", c, "12.19"); chk("a", a, "10.36"); c2 = round(c, 2)                                         # 解析以 c = 12.19 逐步代入
chk("f's", 6120 * (c2 - DP) / c2, "3,108", 0); chk("dt", dt, "63.39"); chk("εt", 0.003 * (dt - c2) / c2, "0.01260", 5)
chk("φMn", 0.9 * Mn / 1e5, "136", 0); true("拉力控制", 0.003 * (dt - c) / c > 0.005)
same("平衡", 0.85 * FC * BE * a + ASP * (fs - 0.85 * FC), AS * FY)

for n, v, c, s, e in rows:
    print(f"{n:<24}{v:>16.6g}   {c:<14}{s} {e}")
print("MISMATCHES:", bad)
