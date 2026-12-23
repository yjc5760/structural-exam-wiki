#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify_SS-2004-4.py — SS-2004-4 數值與規範敘述驗算（可重跑）
建立：2026-12-23（落實檢查）。用法（知識庫根目錄）：python SS/raw/solutions/SS-2004-4/verify_SS-2004-4.py
規範：容許應力設計法 8.2（式 8.2-1～8.2-5、解說 C8.2）、6.2。
"""
import math, os
MD_ALL = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "SS-2004-4.md"), encoding="utf-8").read()
MD = "\n".join(l for l in MD_ALL.splitlines() if "修正日期" not in l)   # 修正紀錄會引用舊值，略過
bad = 0


def num(name, val, claim, tol):
    """claim 為解析裡的字串；重算值要相符，且字串要出現在解析中"""
    global bad
    ok = abs(val - float(claim.replace("{,}", "").replace(",", ""))) <= tol and claim in MD
    bad += not ok
    print("OK " if ok else "NG ", name, round(val, 4), claim)


def text(name, s, want=True):
    global bad
    ok = (s in MD) == want
    bad += not ok
    print("OK " if ok else "NG ", name)


P, L, Sx, Sy, ry, A, E, Fy, K, Cc = 2.0, 350.0, 451.0, 152.0, 5.13, 59.0, 2100.0, 2.5, 2.1, 127.0
N = V = P * math.cos(math.radians(45)); M = V * L
fa, fb = N / A, M / Sy
lam = K * L / ry
assert lam > Cc
Fa = 12 * math.pi ** 2 * E / (23 * lam ** 2)
Fb = 0.75 * Fy
num("N = V", N, "1.414", 5e-4); num("M", M, "494.97", 5e-3)
num("fa", fa, "0.02397", 5e-6); num("fby", fb, "3.256", 5e-4)
num("KL/ry", lam, "143.3", 0.05); num("Fa", Fa, "0.527", 5e-4); num("Fby", Fb, "1.875", 1e-9)
num("fa/Fa", fa / Fa, "0.0455", 5e-5)
assert fa / Fa <= 0.15                       # → 式 (8.2-3) 取代 (8.2-1)、(8.2-2)
num("簡化互制式", fa / Fa + fb / Fb, "1.782", 6e-4)
num("強度式", fa / (0.6 * Fy) + fb / Fb, "1.753", 6e-4)
num("所需 Sy", M / Fb / (1 - fa / Fa), "277", 0.6)
num("改強軸 fbx", M / Sx, "1.098", 6e-4)
text("M1/M2 正負號：雙曲率正", "構材受彎成雙曲率時為正值、單曲率時為負值")
text("0.4 來歷：梁側向扭轉挫屈", "梁的側向扭轉挫屈")
text("Zandonini (1985)", "Zandonini（1985）")
print(f"MISMATCHES: {bad}")
