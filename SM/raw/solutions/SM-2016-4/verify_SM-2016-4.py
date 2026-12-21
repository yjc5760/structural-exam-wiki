# -*- coding: utf-8 -*-
"""verify_SM-2016-4.py — 由題目正本給定量重算 SM-2016-4.md 的主要數值（每公尺牆長）。
建立：2026-12-22（落實檢查 2026-11-22 勘誤用）。執行：python SM/raw/solutions/SM-2016-4/verify_SM-2016-4.py
"""
from math import sin, cos, tan, atan, atan2, sqrt, radians as R, degrees as D
MISMATCH = 0


def chk(name, val, expect, tol=0.005):
    global MISMATCH
    ok = abs(val - expect) <= tol * max(1.0, abs(expect))
    MISMATCH += (not ok)
    print(f"{'OK ' if ok else 'XX '} {name:<30s} = {val:10.4f}   (解析 {expect})")


# 題目正本 §1、§2、§4
H, bt, B, gc = 8.0, 3.0, 5.0, 23.5
g, phi, dB = 18.0, R(30), R(15)
ca, dF = 15.0, R(18)
c, Nc, Ng = 20.0, 30.14, 22.4
Kh, Kv = 0.15, 0.05
beta = atan2(H, B - bt)


def K(th=0.0):      # 考卷第 4 頁註式；th = 0 即庫倫，α = 0
    r = sin(phi + dB) * sin(phi - th) / (sin(beta - dB - th) * sin(beta))
    return sin(phi + beta - th)**2 / (cos(th) * sin(beta)**2 * sin(beta - dB - th) * (1 + sqrt(r))**2)


# ㈠
Ka = K(); Pa = 0.5 * g * H**2 * Ka
inc = R(90) - beta + dB
Ph, Pv = Pa * cos(inc), Pa * sin(inc)
W1, W2 = bt * H * gc, 0.5 * (B - bt) * H * gc
xp = B - (B - bt) / 3
V = W1 + W2 + Pv
MR = W1 * bt / 2 + W2 * (bt + (B - bt) / 3) + Pv * xp
MO = Ph * H / 3
chk("β (deg)", D(beta), 75.964); chk("Ka", Ka, 0.4148); chk("Pa", Pa, 238.92)
chk("Pah", Ph, 208.89); chk("Pav", Pv, 115.97); chk("ΣV", V, 867.97)
chk("ΣMR", MR, 2037.9); chk("ΣMO", MO, 557.1)
chk("FS 傾倒", MR / MO, 3.66); chk("FS 滑動", (ca * B + V * tan(dF)) / Ph, 1.71)
# ㈡
x = (MR - MO) / V; e = B / 2 - x; Be = B - 2 * e
qmax, qmin = V / B * (1 + 6 * e / B), V / B * (1 - 6 * e / B)
psi = atan(Ph / V)
ic, ig = (1 - D(psi) / 90)**2, (1 - psi / phi)**2
qu = c * Nc * ic + 0.5 * g * Be * Ng * ig
chk("x̄", x, 1.706); chk("e", e, 0.794); chk("q_max", qmax, 339.0); chk("q_min", qmin, 8.2)
chk("B'", Be, 3.412); chk("q' = ΣV/B'", V / Be, 254.4); chk("ψ (deg)", D(psi), 13.53)
chk("F_ci", ic, 0.722); chk("F_γi", ig, 0.301); chk("q_u", qu, 642.2)
chk("FS 承載 (q_u/q')", qu / (V / Be), 2.52); chk("FS 承載 (q_u·B'/ΣV)", qu * Be / V, 2.52)
chk("勘誤前誤值 q_u/q_max", qu / qmax, 1.89)
# ㈢
th = atan(Kh / (1 - Kv)); Kae = K(th); Pae = 0.5 * g * H**2 * (1 - Kv) * Kae
chk("θ' (deg)", D(th), 8.973); chk("Kae", Kae, 0.5414); chk("Pae", Pae, 296.26)
chk("ΔPae", Pae - Pa, 57.34); chk("z̄", (Pa * H / 3 + (Pae - Pa) * 0.6 * H) / Pae, 3.08)
print(f"MISMATCHES: {MISMATCH}")
