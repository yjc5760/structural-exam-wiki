# -*- coding: utf-8 -*-
"""verify_SM-2026-1.py — 由題目正本給定量重算 SM-2026-1.md 的每個數值。
建立：2026-11-29（對應解析初版 2026-11-29）。執行：python SM/raw/solutions/SM-2026-1/verify_SM-2026-1.py
"""
MISMATCH = 0
def chk(name, val, expect, tol=0.01):
    global MISMATCH
    ok = abs(val - expect) <= tol * max(1.0, abs(expect))
    MISMATCH += (not ok)
    print(f"{'OK ' if ok else 'XX '} {name:<28s} = {val:10.4f}   (解析 {expect})")

# L1
M, Ms, V, Gs, rho_w = 185.0, 152.0, 100.0, 2.70, 1.0   # g, g, cm3, -, g/cm3
# L2
Mw = M - Ms                    # 現有水 33 g
Vs = Ms / (Gs * rho_w)         # 56.30 cm3
Vv = V - Vs                    # 43.70 cm3
Vw = Mw / rho_w                # 33.00 cm3
Va = Vv - Vw                   # 10.70 cm3
dM = Va * rho_w                # 增加水量
w  = Mw / Ms
e  = Vv / Vs
S  = Vw / Vv
w_sat = Vv * rho_w / Ms
# 路徑二：e、w_sat 公式 → ΔM = Ms (w_sat - w)
dM2 = Ms * (e / Gs - w)

chk("Mw (g)", Mw, 33.0)
chk("Vs (cm3)", Vs, 56.30)
chk("Vv (cm3)", Vv, 43.70)
chk("Va (cm3)", Va, 10.70)
chk("增加水量 ΔM (g)", dM, 10.70)
chk("路徑二 ΔM (g)", dM2, 10.70)
chk("w (%)", w*100, 21.71)
chk("e", e, 0.776)
chk("S (%)", S*100, 75.5)
chk("w_sat (%)", w_sat*100, 28.75)
chk("ρ_t (g/cm3)", M/V, 1.85)
chk("ρ_sat (g/cm3)", (Ms+Vv)/V, 1.957)
print(f"MISMATCHES: {MISMATCH}")
