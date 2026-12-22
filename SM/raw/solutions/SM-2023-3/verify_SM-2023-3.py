# -*- coding: utf-8 -*-
"""verify_SM-2023-3.py — 由題目正本給定量重算 SM-2023-3.md 的主要數值。
建立：2026-12-23（對應 2026-12-23 勘誤：樁底 Nq* 改依規範表-解 5.3-3）。執行：python SM/raw/solutions/SM-2023-3/verify_SM-2023-3.py
"""
from math import pi, tan, exp, radians as R
MISMATCH = 0


def chk(name, val, expect, tol=0.001):
    global MISMATCH
    ok = abs(val - expect) <= tol * max(1.0, abs(expect))
    MISMATCH += (not ok)
    print(f"{'OK ' if ok else 'XX '} {name:<34s} = {val:10.4f}   (解析 {expect})")


# 題目正本 §1：D、L、水位、三層（頂、底、γ、N60）
D, L, ZW, GW = 0.5, 25.0, 10.0, 9.81
LAY = [(0, 5, 18, 12), (5, 15, 20, 15), (15, 30, 20, 30)]
# 規範 112 年版表-解 5.3-3（打入式大位移基樁）
NQ_TAB = {26: 10, 28: 15, 30: 21, 31: 24, 32: 29, 33: 35, 34: 42, 35: 50, 36: 62, 37: 77, 38: 96, 39: 120, 40: 145}
p, Ap, Zc = pi * D, pi * D**2 / 4, 20 * D
phi = [27 + 0.3 * n for *_, n in LAY]
s5 = 18 * 5; s10 = s5 + 20 * 5
chk("Zc", Zc, 10); chk("σ'v(5)", s5, 90); chk("σ'vc", s10, 190); chk("Ap", Ap, 0.19635)
for i, e in enumerate((30.6, 31.5, 36.0)):
    chk(f"φ{i+1}", phi[i], e)
# ㈠ 樁身：K = 1.0、δ = φ
seg = [(45, 0, 5, 26.61, 209.0), (140, 1, 5, 85.79, 673.8), (190, 1, 5, 116.43, 914.4), (190, 2, 10, 138.04, 2168.3)]
Qs = 0
for s, i, h, fe, qe in seg:
    f = 1.0 * s * tan(R(phi[i])); q = f * p * h; Qs += q
    chk(f"fs ({s} kPa, φ{i+1})", f, fe); chk("  Qs 段", q, qe)
chk("Qs", Qs, 3965.5)
# 交叉驗算：σ'v 沿深度數值積分
n = 50000; dz = L / n; Qn = 0
for k in range(n):
    z = (k + .5) * dz
    s = min(18 * z if z < 5 else 90 + 20 * (z - 5), 190)
    Qn += s * tan(R(phi[0 if z < 5 else 1 if z < 15 else 2])) * p * dz
chk("Qs（數值積分）", Qn, 3965.5)
# ㈡ 樁底：規範 Nq*
Nq = NQ_TAB[round(phi[2])]
chk("Nq*（表-解 5.3-3，φ=36°）", Nq, 62); chk("qb", s10 * Nq, 11780); chk("Qp", s10 * Nq * Ap, 2313.0)
chk("Qs/Qp", Qs / (s10 * Nq * Ap), 1.71, 0.004); chk("摩擦占比 %", 100 * Qs / (Qs + s10 * Nq * Ap), 63.2)
# §5 對照值
Nq0 = exp(pi * tan(R(36))) * tan(R(63))**2
chk("淺基礎 Nq（勘誤前）", Nq0, 37.73); chk("Qp（勘誤前）", s10 * 37.73 * Ap, 1407.6)
chk("Qs，K = 1.5", 1.5 * Qs, 5948.3)
chk("Qs，δ = 0.75φ", sum(s * tan(R(.75 * phi[i])) * p * h for s, i, h, *_ in seg), 2804)
chk("Qs，δ = 0.8φ", sum(s * tan(R(.8 * phi[i])) * p * h for s, i, h, *_ in seg), 3021)
# 規範表 5.3-2 N 值法（tf/m² → kN 用 9.81）
chk("N 法 Qs", 9.81 * p * (12 / 3 * 5 + 15 / 3 * 10 + 30 / 3 * 10), 2619.6)
chk("N 法 Qp", 9.81 * 30 * 30 * Ap, 1733.6)
print(f"MISMATCHES: {MISMATCH}")
