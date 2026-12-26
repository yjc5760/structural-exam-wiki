# -*- coding: utf-8 -*-
"""verify_SM-2025-3.py — 由題目正本給定量重算 SM-2025-3.md 的主要數值。
建立：2026-12-26（SM 題解稽核修正用）。執行：python SM/raw/solutions/SM-2025-3/verify_SM-2025-3.py
"""
from math import sin, cos, tan, atan, atan2, asin, sqrt, exp, pi, log10, radians as R, degrees as D
MISMATCH = 0


def chk(name, val, expect, tol=0.001):
    global MISMATCH
    ok = abs(val - expect) <= tol * max(1.0, abs(expect))
    MISMATCH += (not ok)
    print(f"{'OK ' if ok else 'XX '} {name:<34s} = {val:10.4f}   (解析 {expect})")


H, B, Ka, g, Su = 7.0, 6.0, 1/3, 17.0, 30.0
Pa = .5*Ka*g*H*H; chk("PA", Pa, 138.83); chk("FS 抗滑", Su*B/Pa, 1.297)
chk("誤讀 H=8、B=7", Su*7/(.5*Ka*g*64), 1.158)
MR, W = 2467.5, 634.5; MO = Pa*H/3; chk("MO", MO, 323.9)
x = (MR - MO)/W; chk("合力位置", x, 3.378); e = x - B/2; chk("e", e, 0.378)
b = D(atan2(Pa, W)); F = (1 - b/90)**2; chk("β", b, 12.34); chk("Fci", F, 0.745)
q = W/(B - 2*e); chk("q_ult", 5.14*Su*F, 114.8); chk("FS_BC", 5.14*Su*F/q, 0.95, .003); chk("FS_BC（漏傾斜因數）", 5.14*Su/q, 1.27, .004); chk("FS_BC（Nc=5.3）", 5.3*Su*F/q, 0.98, .003)

print("\nMISMATCHES:", MISMATCH)
