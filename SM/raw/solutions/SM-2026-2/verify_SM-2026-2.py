# -*- coding: utf-8 -*-
"""verify_SM-2026-2.py — 由題目正本給定量重算 SM-2026-2.md 的每個數值。
建立：2026-11-29（對應解析初版 2026-11-29）。執行：python SM/raw/solutions/SM-2026-2/verify_SM-2026-2.py
"""
import math
MISMATCH = 0
def chk(name, val, expect, tol=0.005):
    global MISMATCH
    ok = abs(val - expect) <= tol * max(1e-9, abs(expect))
    MISMATCH += (not ok)
    print(f"{'OK ' if ok else 'XX '} {name:<30s} = {val:14.6g}   (解析 {expect})")

# L1
H, e0, Cc, Cs = 8.0, 0.85, 0.38, 0.07
sp, s0, ds = 130.0, 80.0, 90.0
cv_cm2s = 2.0e-3
U = 0.50
# L2
Hdr = H                                   # 單向排水（頂面排水、底面岩盤不透水）
cv = cv_cm2s * 1e-4 * 86400               # m2/day
Tv = math.pi / 4 * U**2                   # U ≤ 0.6
# 級數解交叉驗算 U(Tv)
def U_of_T(T, n=200):
    s = 0.0
    for m in range(n):
        M = math.pi / 2 * (2*m + 1)
        s += 2 / M**2 * math.exp(-M**2 * T)
    return 1 - s
t_day = Tv * Hdr**2 / cv
t_s = Tv * (Hdr*100)**2 / cv_cm2s

chk("cv (m2/day)", cv, 0.01728)
chk("T50", Tv, 0.1963)
chk("級數解 U(T50)", U_of_T(Tv), 0.500, tol=0.002)
chk("t50 (s)", t_s, 6.283e7)
chk("t50 (day)", t_day, 727.2)
chk("t50 (year)", t_day/365, 1.99)
chk("查表 T50=0.197 t50 (day)", 0.197*Hdr**2/cv, 729.6)
# §5：雙向排水對照
chk("雙向排水 t50 (day)", Tv*(H/2)**2/cv, 181.8)
# §5：最終壓密沉陷（過壓密跨越 σ'p）
sf = s0 + ds
S1 = Cs*H/(1+e0)*math.log10(sp/s0)
S2 = Cc*H/(1+e0)*math.log10(sf/sp)
chk("σ'f (kPa)", sf, 170.0)
chk("OCR", sp/s0, 1.625)
chk("再壓縮段 (m)", S1, 0.0638)
chk("初壓縮段 (m)", S2, 0.1915)
chk("Sc (m)", S1+S2, 0.2553)
chk("50% 時沉陷 (m)", 0.5*(S1+S2), 0.1277)
print(f"MISMATCHES: {MISMATCH}")
