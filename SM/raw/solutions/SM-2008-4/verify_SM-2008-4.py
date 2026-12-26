# -*- coding: utf-8 -*-
"""verify_SM-2008-4.py — 由題目正本給定量重算 SM-2008-4.md 的主要數值。
建立：2026-12-26（SM 題解稽核修正用）。執行：python SM/raw/solutions/SM-2008-4/verify_SM-2008-4.py
"""
from math import sin, cos, tan, atan, atan2, asin, sqrt, exp, pi, log10, radians as R, degrees as D
MISMATCH = 0


def chk(name, val, expect, tol=0.001):
    global MISMATCH
    ok = abs(val - expect) <= tol * max(1.0, abs(expect))
    MISMATCH += (not ok)
    print(f"{'OK ' if ok else 'XX '} {name:<34s} = {val:10.4f}   (解析 {expect})")


LAB = 7.5/sin(R(70)); LAC = LAB*sin(R(115))/sin(R(35)); A = .5*LAB*LAC*sin(R(30)); W = 20*A; F = .2*W
Td = W*sin(R(40)) + F*cos(R(40)); N = W*cos(R(40)) - F*sin(R(40)); t = tan(R(28)); Tr = 10*LAC + N*t
chk("L_AC", LAC, 12.611); chk("面積", A, 25.164); chk("W", W, 503.27); chk("Td", Td, 400.61); chk("N", N, 320.83)
chk("Tr", Tr, 296.70); chk("FS", Tr/Td, 0.7406)
need = 1.2*Td - Tr
P = need/t; chk("P（垂直滑動面）", P, 346.1); chk("T（間距 2 m）", 2*P, 692.2)
f = lambda th: need/(1.2*cos(R(th)) + sin(R(th))*t)          # th：地錨與滑動面夾角
best = min((f(i/100), i/100) for i in range(0, 9001))
chk("最佳夾角 θ", best[1], 23.9); chk("P 最小", best[0], 140.2); chk("P（下傾 15°，θ=55°）", f(55), 163.7)

print("\nMISMATCHES:", MISMATCH)
