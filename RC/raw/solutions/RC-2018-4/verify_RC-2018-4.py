#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_RC-2018-4.py — RC-2018-4 解析數值驗算（可重跑）

建立：2026-12-27（對應解析頁尾「修正日期：2026-12-27」；建築物混凝土結構設計規範 112 年版）
用法（知識庫根目錄）：python RC/raw/solutions/RC-2018-4/verify_RC-2018-4.py
由題目給定量重算解析公佈值，並確認數值字串出現在 RC-2018-4.md；最後印 MISMATCHES: n。
"""
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "RC-2018-4.md"), encoding="utf-8").read()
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


A, FC, B, DP, H = 14.0, 420.0, 35.0, 55.0, 70.0
ES, EC, FE = 2.0e6, 3.07e5, 100e3
e12 = FE / A / ES + FE / (B * H * EC) * (1 + 20 ** 2 / (H ** 2 / 12))
c = solve(lambda c: 0.85 * FC * 0.75 * B * c - A * ES * (e12 + 0.003 * (DP - c) / c), 10, 40)
fps = ES * (e12 + 0.003 * (DP - c) / c); et = 0.003 * (DP - c) / c; phi = 0.65 + 0.25 * (et - 0.002) / 0.003
Mn = A * fps * (DP - 0.375 * c) / 1e5
chk("c", c, "23.5", 1); chk("fps", fps, "15,721", -1); chk("εt 相容", et, "0.00403", 5); chk("φ 相容", phi, "0.8188", 4)
chk("Mn", Mn, "101.66"); chk("φMn", phi * Mn, "83.2", 1)
c0 = A * 15875 / (0.85 * FC * B * 0.75); e0 = 0.003 * (DP - c0) / c0
chk("c 主線", c0, "23.72"); chk("c/dp", c0 / DP, "0.431", 3); chk("εt 主線", e0, "0.00396", 5); chk("φ 主線", 0.65 + 0.25 * (e0 - 0.002) / 0.003, "0.813", 3)
true("φMn ≥ 1.2Mcr", phi * Mn >= 1.2 * 43.4)

for n, v, c, s, e in rows:
    print(f"{n:<24}{v:>16.6g}   {c:<14}{s} {e}")
print("MISMATCHES:", bad)
