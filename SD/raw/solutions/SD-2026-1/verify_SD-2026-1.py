#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SD-2026-1.py — SD-2026-1 解析數值驗算（可重跑）

建立：2026-11-29（對應解析 SD-2026-1.md 初版，解析日期 2026-11-29）
用法（知識庫根目錄）：python SD/raw/solutions/SD-2026-1/verify_SD-2026-1.py

做法：題目全為符號，以多組 (ξ, β) 由兩條獨立路徑驗證公式：
  ① 解析式（TR、θ1−θ2、tanφ 合併式）；
  ② 直接數值積分運動方程式 m ü + c u̇ + k u = k ug + c u̇g（scipy），等暫態衰減後量測穩態振幅與相位落後；
再核對解析 §4 表格與 §5.3 的數值字串確實出現在 SD-2026-1.md。最後印 MISMATCHES: n。
"""
import os, math
import numpy as np
from scipy.integrate import solve_ivp

HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "SD-2026-1.md"), encoding="utf-8").read()
rows, bad = [], 0

def chk(name, val, ref, tol=None, text=None):
    """val 與 ref 比對；text 給定時再確認字串出現在解析中"""
    global bad
    ok = abs(val - ref) <= (tol if tol is not None else 1e-9 * max(1, abs(ref)))
    if text is not None and text not in MD:
        ok = False
    if not ok: bad += 1
    rows.append((name, val, ref, "OK" if ok else "MISMATCH", text or ""))

TR = lambda b, x: math.sqrt((1 + (2*x*b)**2) / ((1 - b*b)**2 + (2*x*b)**2))
def phi_split(b, x):
    th1 = math.atan2(2*x*b, 1 - b*b); th2 = math.atan(2*x*b); return th1 - th2
def phi_merged(b, x):
    return math.atan2(2*x*b**3, 1 - b*b + 4*x*x*b*b)

# ── ② 數值積分：m = 1、k = ωn² = 1（無因次），ug = sin(β t) ──
def simulate(b, x):
    wn = 1.0; Om = b*wn; c = 2*x*wn
    f = lambda t, y: [y[1], -c*y[1] - wn**2*y[0] + wn**2*math.sin(Om*t) + c*Om*math.cos(Om*t)]
    T = 2*math.pi/Om; t_end = max(60/x, 40*T)            # 暫態 e^{-ξωn t} 衰減到 ~e^-60
    t = np.linspace(t_end - 4*T, t_end, 4001)
    s = solve_ivp(f, (0, t_end), [0, 0], t_eval=t, rtol=1e-10, atol=1e-12, method="DOP853")
    u = s.y[0]
    A = np.vstack([np.sin(Om*t), np.cos(Om*t)]).T          # u = a sinΩt + b cosΩt = U sin(Ωt − φ)
    a_, b_ = np.linalg.lstsq(A, u, rcond=None)[0]
    return math.hypot(a_, b_), math.atan2(-b_, a_)

for x in (0.05, 0.2, 0.5, 1.0):
    for b in (0.5, 1.0, math.sqrt(2), 2.5):
        U, ph = simulate(b, x)
        chk(f"②TR ξ={x} β={b:.3f}", U, TR(b, x), 2e-5)
        chk(f"②φ  ξ={x} β={b:.3f}", ph, phi_split(b, x), 2e-5)
        chk(f"合併式 ξ={x} β={b:.3f}", phi_merged(b, x), phi_split(b, x), 1e-12)
    chk(f"TR(√2)=1 ξ={x}", TR(math.sqrt(2), x), 1.0, 1e-12)

# ── §4 Step 5 表格：β = 1 ──
for x, sphi, sTR in ((0.05, "84.3", "10.05"), (0.10, "78.7", "5.10"), (0.20, "68.2", "2.69"),
                     (0.50, "45.0", "1.41"), (1.00, "26.6", "1.12")):
    p = math.degrees(phi_split(1.0, x))
    chk(f"β=1 φ ξ={x}", p, math.degrees(math.atan(1/(2*x))), 1e-9)
    chk(f"β=1 φ 表值 ξ={x}", round(p, 1), float(sphi), 1e-9, sphi + "^\\circ")
    chk(f"β=1 TR 表值 ξ={x}", round(TR(1.0, x), 2), float(sTR), 1e-9, sTR)
    chk(f"β=1 TR 式 ξ={x}", TR(1.0, x), math.sqrt(1 + 4*x*x)/(2*x), 1e-12)

# ── §5.3 TR 峰值位置 ──
for x, s in ((0.05, "0.998"), (0.2, "0.965"), (0.5, "0.856")):
    bs = np.linspace(0.5, 1.2, 700001); tr = np.sqrt((1 + (2*x*bs)**2) / ((1 - bs**2)**2 + (2*x*bs)**2))
    bp_num = bs[tr.argmax()]; bp = math.sqrt(math.sqrt(1 + 8*x*x) - 1) / (2*x)
    chk(f"峰值 βp ξ={x}", bp, bp_num, 2e-6)
    chk(f"峰值 βp 表值 ξ={x}", round(bp, 3), float(s), 1e-9, s)

for r in rows: print("%-26s %14.8f %14.8f  %-8s %s" % r)
print("MISMATCHES:", bad)
