# -*- coding: utf-8 -*-
"""verify_SM-2020-1.py — 由題目正本給定量重算 SM-2020-1.md 的主要數值。
建立：2026-12-26（SM 題解稽核修正用）。執行：python SM/raw/solutions/SM-2020-1/verify_SM-2020-1.py
"""
from math import sin, cos, tan, atan, atan2, asin, sqrt, exp, pi, log10, radians as R, degrees as D
MISMATCH = 0


def chk(name, val, expect, tol=0.001):
    global MISMATCH
    ok = abs(val - expect) <= tol * max(1.0, abs(expect))
    MISMATCH += (not ok)
    print(f"{'OK ' if ok else 'XX '} {name:<34s} = {val:10.4f}   (解析 {expect})")


gw = 9.81; r2 = lambda x: round(x + 1e-9, 2)
gd = r2(2.65/1.5*gw); gm = r2((2.65 + .5*.5)/1.5*gw); e = .42*2.71; gs = (2.71 + e)/(1 + e)*gw
chk("γd", gd, 17.33); chk("γm", gm, 18.97); chk("γsat", gs, 17.66)
sB = r2(gd*2.1); sC = r2(sB + gm*.9); sD = sC + r2(gs)*1.9; uB = -.5*gw*.9; uD = gw*1.9
chk("σB", sB, 36.39); chk("σC", sC, 53.46); chk("σD", sD, 87.01, 1e-4); chk("uB", uB, -4.41, .002); chk("uD", uD, 18.64)
chk("σ'B", sB - uB, 40.80); chk("σ'D", sD - uD, 68.37, 1e-4)

print("\nMISMATCHES:", MISMATCH)
