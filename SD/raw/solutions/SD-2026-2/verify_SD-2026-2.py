#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SD-2026-2.py — SD-2026-2 解析數值驗算（可重跑）

建立：2026-11-29（對應解析 SD-2026-2.md 初版，解析日期 2026-11-29）
用法（知識庫根目錄）：python SD/raw/solutions/SD-2026-2/verify_SD-2026-2.py

做法：取 m = k = F = 1（結果以 F/k、√(k/m) 為單位），兩條獨立路徑：
  ① scipy.linalg.eigh 求特徵值、振態；模態疊加閉合式；
  ② 直接數值積分 [M]ü + [K]u = p（靜止起始），與閉合式逐點比對；
再核對解析中的關鍵數值字串。最後印 MISMATCHES: n。
"""
import os, math
import numpy as np
import scipy.linalg as sl
from scipy.integrate import solve_ivp

HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "SD-2026-2.md"), encoding="utf-8").read()
rows, bad = [], 0
def chk(name, val, ref, tol=1e-9, text=None):
    global bad
    ok = abs(val - ref) <= tol and (text is None or text in MD)
    if not ok: bad += 1
    rows.append((name, val, ref, "OK" if ok else "MISMATCH", text or ""))

m = k = F = 1.0
M = np.diag([2*m, 3*m])                                  # 順序 [u1(自由端 2m), u2(靠牆 3m)]
K = np.array([[2*k, -2*k], [-2*k, 4*k]])
Om = math.sqrt(k/m)

# ── ① 特徵值 ──
lam, V = sl.eigh(K, M)
chk("λ1 = mω1²/k", lam[0], 1/3, 1e-12, "\\lambda_1=\\frac13")
chk("λ2", lam[1], 2.0, 1e-12, "\\lambda_2=2")
chk("ω1 係數", math.sqrt(lam[0]), 0.5774, 5e-5, "0.5774")
chk("ω2 係數", math.sqrt(lam[1]), 1.4142, 5e-5, "1.4142")
ph1 = V[:, 0] / V[0, 0] * 3; ph2 = V[:, 1] / V[0, 1]
chk("φ1 = {3,2}：u2 分量", ph1[1], 2.0, 1e-10, "\\{3,\\ 2\\}^T")
chk("φ2 = {1,−1}：u2 分量", ph2[1], -1.0, 1e-10, "\\{1,\\ -1\\}^T")
p1, p2 = np.array([3, 2.0]), np.array([1, -1.0])
chk("正交 φ1ᵀMφ2", p1 @ M @ p2, 0.0)
Mn = [p1 @ M @ p1, p2 @ M @ p2]; Kn = [p1 @ K @ p1, p2 @ K @ p2]
chk("M1 = 30m", Mn[0], 30, text="30m"); chk("M2 = 5m", Mn[1], 5, text="5m")
chk("K1 = 10k", Kn[0], 10, text="10k"); chk("K2 = 10k", Kn[1], 10)
chk("K1 = ω1² M1", lam[0]*Mn[0], Kn[0]); chk("K2 = ω2² M2", lam[1]*Mn[1], Kn[1])
P0 = [p1 @ np.array([0, F]), p2 @ np.array([0, F])]
chk("P10 = 2F", P0[0], 2); chk("P20 = −F", P0[1], -1)
r2 = [Om**2/lam[0], Om**2/lam[1]]
chk("r1² = 3", r2[0], 3, 1e-12); chk("r2² = 1/2", r2[1], 0.5, 1e-12)

# 閉合式（解析 Step 6）
w1, w2 = math.sqrt(lam[0]), math.sqrt(lam[1])
c1, c2, c3 = 3*math.sqrt(3)/10, math.sqrt(2)/10, math.sqrt(3)/5
chk("3√3/10", c1, 0.5196, 5e-5, "0.5196"); chk("√2/10", c2, 0.1414, 5e-5, "0.1414"); chk("√3/5", c3, 0.3464, 5e-5, "0.3464")
u1c = lambda t: F/k*(-0.5*np.sin(Om*t) + c1*np.sin(w1*t) + c2*np.sin(w2*t))
u2c = lambda t: F/k*(c3*np.sin(w1*t) - c2*np.sin(w2*t))
# 模態疊加（不經化簡）
q = lambda n, t: P0[n]/Kn[n]/(1 - r2[n])*(np.sin(Om*t) - math.sqrt(r2[n])*np.sin([w1, w2][n]*t))
t = np.linspace(0, 60, 3001)
uq = np.outer(p1, q(0, t)) + np.outer(p2, q(1, t))
chk("①疊加 vs 化簡式 u1", np.abs(uq[0] - u1c(t)).max(), 0, 1e-12)
chk("①疊加 vs 化簡式 u2", np.abs(uq[1] - u2c(t)).max(), 0, 1e-12)

# ── ② 直接積分 ──
f = lambda tt, y: np.concatenate([y[2:], np.linalg.solve(M, np.array([0, F*math.sin(Om*tt)]) - K @ y[:2])])
s = solve_ivp(f, (0, 60), [0, 0, 0, 0], t_eval=t, rtol=1e-11, atol=1e-13, method="DOP853")
chk("②積分 vs 閉合 u1", np.abs(s.y[0] - u1c(t)).max(), 0, 1e-8)
chk("②積分 vs 閉合 u2", np.abs(s.y[1] - u2c(t)).max(), 0, 1e-8)

# 初始速度、穩態振幅、u2 上界
chk("u̇1(0)", -0.5*Om + c1*w1 + c2*w2, 0, 1e-12); chk("u̇2(0)", c3*w1 - c2*w2, 0, 1e-12)
U = np.linalg.solve(K - Om**2*M, np.array([0, F]))
chk("穩態 U1 = −F/2k", U[0], -0.5, 1e-12, "U_1=-\\frac{F}{2k}"); chk("穩態 U2 = 0", U[1], 0, 1e-12, "U_2=0")
chk("u2 上界 ≈ 0.49", c3 + c2, 0.49, 0.005, "0.49F/k")
chk("中間彈簧力抵銷外力", 2*k*(U[0] - U[1]) + F, 0, 1e-12)

for r in rows: print("%-24s %14.8f %14.8f  %-8s %s" % r)
print("MISMATCHES:", bad)
