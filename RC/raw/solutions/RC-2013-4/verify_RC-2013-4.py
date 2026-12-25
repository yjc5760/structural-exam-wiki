#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_RC-2013-4.py — RC-2013-4 解析數值驗算（可重跑）

建立：2026-12-25（對應解析頁尾「修正日期：2026-12-25」；建築物混凝土結構設計規範 112 年版，Ec 依 §19.2.2.1(b)）
用法（知識庫根目錄）：python RC/raw/solutions/RC-2013-4/verify_RC-2013-4.py
由題目給定量重算解析公佈值，並確認數值字串出現在 RC-2013-4.md；最後印 MISMATCHES: n。
"""
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "RC-2013-4.md"), encoding="utf-8").read()
rows, bad = [], 0


def chk(name, val, claim, nd=2):
    """val 四捨五入到 nd 位要等於 claim，且 claim 字串確實出現在解析中。"""
    global bad
    ok = abs(val - float(claim.replace(",", ""))) <= 0.5 * 10 ** (-nd) * 1.02 + 1e-9
    found = claim in MD or claim.replace(",", "{,}") in MD
    bad += not (ok and found)
    rows.append((name, val, claim, "OK" if ok else "數值不符", "" if found else "解析中找不到此字串"))


def same(name, a, b, tol=1e-6):
    """第二路徑交叉驗算：兩種算法相對差要小於 tol。"""
    global bad
    ok = abs(a - b) <= tol * max(abs(a), abs(b), 1e-30)
    bad += not ok
    rows.append((name + "（交叉）", a, f"{b:.6g}", "OK" if ok else "交叉不符", ""))


def solve(f, lo, hi):
    flo = f(lo)
    for _ in range(200):
        m = (lo + hi) / 2
        if (f(m) > 0) == (flo > 0):
            lo = m
        else:
            hi = m
    return (lo + hi) / 2


b, h, e, FE = 30.0, 60.0, 20.0, 65e3; FC, FPU, APS, EP = 350.0, 17100.0, 6.5, 2.04e6
A, I = b * h, b * h ** 3 / 12; S = I / 30; dp = 50.0; FR = 2 * math.sqrt(FC)
fb = FE / A + FE * e / S; chk("fb,pre", fb, "108.33"); chk("Mcr", S * (fb + FR) / 1e5, "26.24")
same("Mcr 快算式", S * (fb + FR), FE * (h / 6 + e) + FR * S)
fps = FPU * (1 - 0.5 * APS / b / dp * FPU / FC); c = APS * fps / (0.85 * FC * 0.8 * b); chk("fps", fps, "15,290", 0); chk("c", c, "13.92")
EC = 12000 * math.sqrt(FC); chk("Ec", EC, "224,499", 0); fce = FE / A + FE * e * e / I; chk("fce", fce, "84.26")
e1, e2, e3 = FE / APS / EP, fce / EC, 0.003 * (dp - c) / c
chk("εpe×1e3", e1 * 1e3, "4.902", 3); chk("εce×1e4", e2 * 1e4, "3.753", 3); chk("Δε×1e3", e3 * 1e3, "7.776", 3); chk("εps,u×1e3", (e1 + e2 + e3) * 1e3, "13.05")
chk("舊 εps,u×1e3", (e1 + fce / 15000 / math.sqrt(FC) + e3) * 1e3, "12.98")

for n, v, c, s, f in rows:
    print(f"{n:<22} {v:>14.6g}  {c:>12}  {s} {f}")
print(f"MISMATCHES: {bad}")
