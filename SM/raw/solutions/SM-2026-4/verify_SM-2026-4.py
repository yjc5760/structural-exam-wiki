# -*- coding: utf-8 -*-
"""verify_SM-2026-4.py — 由題目正本給定量重算 SM-2026-4.md 的每個數值（每公尺牆長）。
建立：2026-11-29（對應解析初版 2026-11-29）。執行：python SM/raw/solutions/SM-2026-4/verify_SM-2026-4.py
"""
import math
MISMATCH = 0
def chk(name, val, expect, tol=0.005):
    global MISMATCH
    ok = abs(val - expect) <= tol * max(1.0, abs(expect))
    MISMATCH += (not ok)
    print(f"{'OK ' if ok else 'XX '} {name:<30s} = {val:10.4f}   (解析 {expect})")

# L1（題目正本 §1、§4）
b1, H_stem, t, toe, B = 1.2, 5.5, 0.5, 0.2, 2.8
phi, gam, gc = 30.0, 18.0, 24.0
phif, cf, mu = 25.0, 15.0, 0.30
# L2
H = H_stem + t
run = B - toe - b1                       # 斜面水平投影 1.4
Ka = math.tan(math.radians(45 - phi/2))**2
sa = Ka*gam*H
Pa = 0.5*Ka*gam*H**2
# 牆重分塊（x 自牆趾左緣量起）
blocks = [  # (name, area, xbar)
    ("底板", B*t, B/2),
    ("牆身矩形", b1*H_stem, B - b1/2),
    ("牆身三角形", 0.5*run*H_stem, toe + 2*run/3),
]
W = [a*gc for _, a, _ in blocks]
SV = sum(W)
ca = 2/3*cf
F_fric = mu*SV
F_adh = ca*B
FS = (F_fric + F_adh)/Pa
chk("H (m)", H, 6.0)
chk("斜面投影 (m)", run, 1.4)
chk("Ka", Ka, 1/3)
chk("σa 底 (kPa)", sa, 36.0)
chk("Pa (kN/m)", Pa, 108.0)
chk("W1 底板", W[0], 33.6)
chk("W2 矩形", W[1], 158.4)
chk("W3 三角形", W[2], 92.4)
chk("ΣV", SV, 284.4)
chk("μΣV", F_fric, 85.32)
chk("ca (kPa)", ca, 10.0)
chk("caB", F_adh, 28.0)
chk("FS 主解 (ca=2/3cf)", FS, 1.049)
# §1／§3 誤讀對照：土壓高度只用 5.5 m
chk("誤讀 Pa (H=5.5)", 0.5*Ka*gam*H_stem**2, 90.75)
chk("誤讀 FS (H=5.5)", (F_fric + F_adh)/(0.5*Ka*gam*H_stem**2), 1.249)
# §5 對照
chk("FS ca=cf", (F_fric + cf*B)/Pa, 1.179)
chk("FS 不計附著力", F_fric/Pa, 0.790)
chk("tan(2φf/3) 未四捨五入", math.tan(math.radians(2*phif/3)), 0.2994)
chk("FS μ=0.2994", (math.tan(math.radians(2*phif/3))*SV + F_adh)/Pa, 1.048)
chk("FS=1.5 所需 ΣV (ca=2/3cf)", (1.5*Pa - F_adh)/mu, 446.7)
# §5 延伸：傾覆、偏心
MR = sum(w*x for w, (_, _, x) in zip(W, blocks))
MO = Pa*H/3
xbar = MR/SV
chk("牆重形心 x̄ (m)", xbar, 1.759)
chk("MR (kN·m/m)", MR, 500.2)
chk("MO (kN·m/m)", MO, 216.0)
chk("FS 傾覆", MR/MO, 2.316)
xr = (MR - MO)/SV
e = B/2 - xr
chk("合力距牆趾 (m)", xr, 0.999)
chk("偏心 e (m)", e, 0.401)
chk("B/6 (m)", B/6, 0.467)
chk("q_max (kPa)", SV/B*(1 + 6*e/B), 188.8)
chk("q_min (kPa)", SV/B*(1 - 6*e/B), 14.4)
print(f"MISMATCHES: {MISMATCH}")
