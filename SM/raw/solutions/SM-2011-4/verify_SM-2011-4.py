# -*- coding: utf-8 -*-
"""verify_SM-2011-4.py — 由題目正本給定量重算 SM-2011-4.md 的主要數值。
建立：2026-12-26（SM 題解稽核修正用）。執行：python SM/raw/solutions/SM-2011-4/verify_SM-2011-4.py
"""
from math import sin, cos, tan, atan, atan2, asin, sqrt, exp, pi, log10, radians as R, degrees as D
MISMATCH = 0


def chk(name, val, expect, tol=0.001):
    global MISMATCH
    ok = abs(val - expect) <= tol * max(1.0, abs(expect))
    MISMATCH += (not ok)
    print(f"{'OK ' if ok else 'XX '} {name:<34s} = {val:10.4f}   (解析 {expect})")


H, c, s, w = 7.0, 30.0, 5.0, .3*17.5*7
chk("N", 17.5*H/c, 4.083); chk("p_a", w, 36.75)
soft = lambda z: w*min(z/1.75, 1.0)
stiff = lambda z: w*min(z/1.75, 1.0, max((H - z)/1.75, 0.0))      # 誤用硬黏土型：0.75H 起遞減


def integ(f, a, b, n=20000):
    h = (b - a)/n
    return sum(f(a + (i + .5)*h) for i in range(n))*h


def braces(p):      # 鉸接法：B（4 m）、C（6 m）設鉸，開挖底當支點
    a = integ(lambda z: p(z)*(4 - z), 0, 4)/3; b1 = integ(p, 0, 4) - a
    b2 = integ(lambda z: p(z)*(6 - z), 4, 6)/2; c1 = integ(p, 4, 6) - b2
    c2 = integ(lambda z: p(z)*(7 - z), 6, 7)
    return a*s, (b1 + b2)*s, (c1 + c2)*s, a


A, Bb, Cc, a = braces(soft); chk("PA", A, 306.9); chk("PB", Bb, 451.1); chk("PC", Cc, 275.6)
M = max(a*(z - 1) - integ(lambda t: soft(t)*(z - t), 0, z, 800) for z in [1 + i/200 for i in range(601)]); chk("Mmax", M, 38.91)
chk("截面模數 cm³/m", M/170000*1e6, 228.9)
A2, B2, C2, _ = braces(stiff); chk("硬黏土型 PA", A2, 306.9); chk("硬黏土型 PB", B2, 447.5); chk("硬黏土型 PC", C2, 192.9)

print("\nMISMATCHES:", MISMATCH)
