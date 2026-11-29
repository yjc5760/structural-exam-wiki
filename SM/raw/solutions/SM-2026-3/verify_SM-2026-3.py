# -*- coding: utf-8 -*-
"""verify_SM-2026-3.py — 由題目正本給定量重算 SM-2026-3.md 的每個數值。
建立：2026-11-29（對應解析初版 2026-11-29）。執行：python SM/raw/solutions/SM-2026-3/verify_SM-2026-3.py
"""
MISMATCH = 0
def chk(name, val, expect, tol=0.005):
    global MISMATCH
    ok = abs(val - expect) <= tol * max(1.0, abs(expect))
    MISMATCH += (not ok)
    print(f"{'OK ' if ok else 'XX '} {name:<30s} = {val:10.4f}   (解析 {expect})")

Gs, w, S, z, gw = 2.68, 0.24, 0.70, 2.0, 9.81
e = w*Gs/S
gt = (Gs + S*e)*gw/(1+e)
gt2 = Gs*(1+w)*gw/(1+e)            # 路徑二
gsat = (Gs + e)*gw/(1+e)
gsub = gsat - gw
gd = Gs*gw/(1+e)
w_sat = e/Gs
sv0 = gt*z; u0 = 0.0; sp0 = sv0 - u0
sv1 = gsat*z; u1 = gw*z; sp1 = sv1 - u1
d = sp1 - sp0
chk("e", e, 0.9189)
chk("γt (kN/m3)", gt, 16.99)
chk("γt 路徑二", gt2, 16.99)
chk("γd (kN/m3)", gd, 13.70)
chk("γsat (kN/m3)", gsat, 18.40)
chk("γ' (kN/m3)", gsub, 8.59)
chk("w_sat (%)", w_sat*100, 34.29)
chk("σ'v 上升前 (kPa)", sp0, 33.98)
chk("σv 上升後 (kPa)", sv1, 36.80)
chk("u 上升後 (kPa)", u1, 19.62)
chk("σ'v 上升後 (kPa)", sp1, 17.18)
chk("γ' z 路徑二", gsub*z, 17.18)
chk("Δσ'v (kPa)", d, -16.80)
chk("Δσ'v (%)", d/sp0*100, -49.4)
# §5 對照：單位重維持 γt
sp1b = gt*z - gw*z
chk("對照 σ'v (γt 不變)", sp1b, 14.36)
chk("對照 Δσ'v", sp1b - sp0, -19.62)
# γw = 10 對照
gw2 = 10.0
gt10 = (Gs+S*e)*gw2/(1+e); gs10 = (Gs+e)*gw2/(1+e)
chk("γw=10 σ'0", gt10*z, 34.64)
chk("γw=10 σ'1", (gs10-gw2)*z, 17.51)
print(f"MISMATCHES: {MISMATCH}")
