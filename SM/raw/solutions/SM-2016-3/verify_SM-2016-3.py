# -*- coding: utf-8 -*-
"""verify_SM-2016-3.py — 由題目正本給定量重算 SM-2016-3.md 的主要數值。
建立：2026-12-26（SM 題解稽核修正用）。執行：python SM/raw/solutions/SM-2016-3/verify_SM-2016-3.py
"""
from math import sin, cos, tan, atan, atan2, asin, sqrt, exp, pi, log10, radians as R, degrees as D
MISMATCH = 0


def chk(name, val, expect, tol=0.001):
    global MISMATCH
    ok = abs(val - expect) <= tol * max(1.0, abs(expect))
    MISMATCH += (not ok)
    print(f"{'OK ' if ok else 'XX '} {name:<34s} = {val:10.4f}   (解析 {expect})")


Ka = 0.3073; H, L, qs = 6.0, 4.5, 60.0
P1, P2 = .5*Ka*18*H*H, Ka*qs*H; Ph = P1 + P2; MO = P1*H/3 + P2*H/2
chk("Ph", Ph, 210.19); chk("MO", MO, 531.01)


def fs(V, full=False):
    """回傳 (FS_OT, FS_SL, FS_BC)；full=True 為全寬 L 配 q_max 的傳統法。"""
    e = L/2 - (V*L/2 - MO)/V; th = D(atan2(Ph, V)); Lp = L if full else L - 2*e
    q = V/L*(1 + 6*e/L) if full else V/Lp
    qu = 20*35.49*(1 - th/90)**2 + .5*18*Lp*30.22*(1 - th/32)**2
    return V*L/2/MO, (12*L + V*tan(R(15)))/Ph, qu/q, qu, q


a = fs(810); chk("FS_OT", a[0], 3.43); chk("FS_SL", a[1], 1.29); chk("FS_BC", a[2], 2.98); chk("q_ult", a[3], 756.97, .002)
b = fs(810, True); chk("全寬 q_ult", b[3], 863.0); chk("全寬 q_max", b[4], 337.3); chk("全寬 FS", b[2], 2.56)
c = fs(540); chk("不計加勁區 qs：FS_OT", c[0], 2.29); chk("不計加勁區 qs：FS_SL", c[1], 0.95, .005); chk("不計加勁區 qs：FS_BC", c[2], 2.31, .002)

print("\nMISMATCHES:", MISMATCH)
