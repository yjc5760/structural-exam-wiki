#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_RC-2008-4.py — RC-2008-4 解析數值驗算（可重跑）

建立：2026-12-27（對應解析頁尾「修正日期：2026-12-27」；建築物混凝土結構設計規範 112 年版）
用法（知識庫根目錄）：python RC/raw/solutions/RC-2008-4/verify_RC-2008-4.py
由題目給定量重算解析公佈值，並確認數值字串出現在 RC-2008-4.md；最後印 MISMATCHES: n。
"""
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "RC-2008-4.md"), encoding="utf-8").read()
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


B, H, BS, T, L = 30.0, 70.0, 90.0, 15.0, 1500.0; P, e = 200e3, 15.0
A1, S1 = B * H, B * H ** 2 / 6; MG = (2400 * 0.21 + 2400 * 0.135) / 100 * L ** 2 / 8; rn = math.sqrt(280 / 350)
fb, ft = -P / A1 - P * e / S1 + MG / S1, -P / A1 + P * e / S1 - MG / S1
chk("f1,bot", fb, "-122.64"); chk("f1,top", ft, "-67.84")
As = BS * rn * T; yb = (A1 * H / 2 + As * (H + T / 2)) / (A1 + As)
I = B * H ** 3 / 12 + A1 * (yb - H / 2) ** 2 + BS * rn * T ** 3 / 12 + As * (H + T / 2 - yb) ** 2
M = -fb * I / yb
chk("ȳ", yb, "50.52"); chk("wLL", 8 * M / L ** 2 / 10, "1.955", 3)
chk("版頂模數", 2264931 / 34.48, "65,688", 0); chk("換算應力", 5498200 / 65688, "83.7", 1); chk("版頂應力", -5498200 / 65688 * rn, "-74.9", 1)
same("版頂應力（全精度）", M * (H + T - yb) / I * rn, 74.9, 2e-3); true("版頂 ≤ 0.45f'c2", 74.9 < 126)

for n, v, c, s, e in rows:
    print(f"{n:<24}{v:>16.6g}   {c:<14}{s} {e}")
print("MISMATCHES:", bad)
