#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SD-2026-3.py — SD-2026-3 解析數值驗算（可重跑）

建立：2026-11-29（對應解析 SD-2026-3.md 初版，解析日期 2026-11-29）
用法（知識庫根目錄）：python SD/raw/solutions/SD-2026-3/verify_SD-2026-3.py

本題為規範論述題，可驗算者：
  ① 設計譜四段式在 0.2T0、T0、2.5T0 三個分界點連續（多組示意 SDS、SD1），且 T0 = SD1/SDS 是平台與 1/T 段的交點；
  ② 阻尼修正後 T0 = (SD1/B1)/(SDS/BS) = T0D·BS/B1；10% 阻尼的 BS/B1 = 1.064；
  ③ 解析中表 3-1 數值字串、地盤分類門檻字串存在。最後印 MISMATCHES: n。
"""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "SD-2026-3.md"), encoding="utf-8").read()
rows, bad = [], 0
def chk(name, val, ref, tol=1e-12, text=None):
    global bad
    ok = abs(val - ref) <= tol and (text is None or text in MD)
    if not ok: bad += 1
    rows.append((name, val, ref, "OK" if ok else "MISMATCH", text or ""))

def SaD(T, SDS, SD1):
    T0 = SD1 / SDS
    if T <= 0.2*T0: return SDS*(0.4 + 3*T/T0)
    if T <= T0:     return SDS
    if T <= 2.5*T0: return SD1 / T
    return 0.4*SDS

for SDS, SD1 in ((0.8, 0.45), (0.6, 0.35), (0.5, 0.5), (1.0, 0.6)):
    T0 = SD1 / SDS; e = 1e-9
    chk(f"0.2T0 連續 ({SDS},{SD1})", SaD(0.2*T0 - e, SDS, SD1), SaD(0.2*T0 + e, SDS, SD1), 1e-6)
    chk(f"T0 連續", SaD(T0 - e, SDS, SD1), SaD(T0 + e, SDS, SD1), 1e-6)
    chk(f"2.5T0 連續", SaD(2.5*T0 - e, SDS, SD1), SaD(2.5*T0 + e, SDS, SD1), 1e-6)
    chk(f"T=0 時 0.4SDS", SaD(0, SDS, SD1), 0.4*SDS)
    # 平台與 1/T 段交點（二分法，與 SD1/SDS 比對）
    lo, hi = 1e-3, 10.0
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if SD1 / mid > SDS else (lo, mid)
    chk(f"交點 = SD1/SDS", lo, T0, 1e-9)

# ② 阻尼修正
BS = {2: 0.80, 5: 1.00, 10: 1.33, 20: 1.60, 30: 1.79, 40: 1.87, 50: 1.93}
B1 = {2: 0.80, 5: 1.00, 10: 1.25, 20: 1.50, 30: 1.63, 40: 1.70, 50: 1.75}
for z in BS:
    chk(f"表 3-1 BS({z}%)", BS[z], BS[z], 0, f"{BS[z]:.2f}"); chk(f"表 3-1 B1({z}%)", B1[z], B1[z], 0, f"{B1[z]:.2f}")
SDS, SD1 = 0.8, 0.45
T0d = (SD1 / B1[10]) / (SDS / BS[10])
chk("T0(10%) = T0D·BS/B1", T0d, SD1 / SDS * BS[10] / B1[10])
chk("BS/B1 (10%) = 1.064", round(BS[10] / B1[10], 3), 1.064, 1e-12, "1.064\\,T_0^D")
chk("阻尼>5% 時 T0 右移", float(all(BS[z] / B1[z] >= 1 for z in BS if z >= 5)), 1.0)

# ③ 條文關鍵字串
for s in ("V_{S30}\\ge270", "180\\le V_{S30}<270", "V_{S30}<180", "T_0^D=\\frac{S_{D1}}{S_{DS}}",
          "50 公尺或 15 層以上", "超過 20 公尺或 5 層以上", "超過 5 層或 20 公尺"):
    chk("字串 " + s, 1, 1, 0, s)

for r in rows: print("%-26s %12.6f %12.6f  %-8s %s" % r)
print("MISMATCHES:", bad)
