# -*- coding: utf-8 -*-
"""verify_SM-2020-2.py — 由題目正本給定量重算 SM-2020-2.md 的主要數值。
建立：2026-12-26（SM 題解稽核修正用）。執行：python SM/raw/solutions/SM-2020-2/verify_SM-2020-2.py
"""
from math import sin, cos, tan, atan, atan2, asin, sqrt, exp, pi, log10, radians as R, degrees as D
MISMATCH = 0


def chk(name, val, expect, tol=0.001):
    global MISMATCH
    ok = abs(val - expect) <= tol * max(1.0, abs(expect))
    MISMATCH += (not ok)
    print(f"{'OK ' if ok else 'XX '} {name:<34s} = {val:10.4f}   (解析 {expect})")


# 主動側七塊（解析 §4 表列土壓與水壓；y 為對 O 點力臂）
T = [(.5*.5*3.12, 9.5 + .5/3, 7.54), (3.5*3.12, 7.75, 84.63), (.5*3.5*(18.41 - 3.12), 6 + 3.5/3, 191.83), (6*15.74, 3, 283.32),
     (.5*6*(39.75 - 15.74), 2, 144.06), (.5*3.5*26.58, 6 + 3.5/3, 333.41), (.5*6*26.58, 4, 318.96)]
for i, (P, y, m) in enumerate(T, 1): chk("第 %d 塊力矩" % i, P*y, m, .002)
MO = sum(P*y for P, y, _ in T); chk("ΣMO", MO, 1363.75)
MR = .5*6*136.35*2; chk("ΣMR", MR, 818.10); chk("FS", MR/MO, 0.60)

print("\nMISMATCHES:", MISMATCH)
