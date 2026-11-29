#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SD-2026-4.py — SD-2026-4 解析數值驗算（可重跑）

建立：2026-11-29（對應解析 SD-2026-4.md 初版，解析日期 2026-11-29）
用法（知識庫根目錄）：python SD/raw/solutions/SD-2026-4/verify_SD-2026-4.py

題目全為符號，取數組示意參數 (M, m, L, k, g) 以三條獨立路徑驗證：
  ① Newton 法（方塊＋擺錘自由體，每步解出 ẍ、θ̈、張力 T）的非線性積分；
  ② 解析 Step 3–4 的非線性 Lagrange 方程式積分 → 與 ① 逐點比對（驗證推導）；
  ③ Step 5 線性方程式：小振幅時與 ① 比對；[M]、[K] 的特徵值與 §5.3 頻率方程式的根比對；
     另驗 Newton 線性式（§5.1）與 Lagrange 線性式為線性組合（同特徵值）。
最後印 MISMATCHES: n。
"""
import os, math
import numpy as np
import scipy.linalg as sl
from scipy.integrate import solve_ivp

HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "SD-2026-4.md"), encoding="utf-8").read()
rows, bad = [], 0
def chk(name, val, ref, tol, text=None):
    global bad
    ok = abs(val - ref) <= tol and (text is None or text in MD)
    if not ok: bad += 1
    rows.append((name, val, ref, "OK" if ok else "MISMATCH", text or ""))

def newton_rhs(M, m, L, k, g):
    def f(t, y):
        x, th, xd, thd = y; s, c = math.sin(th), math.cos(th)
        # 未知 [ẍ, θ̈, T]：方塊 Mẍ = −2kx + T s；擺錘水平 m(ẍ + Lθ̈c − Lθ̇²s) = −T s；鉛垂 mL(θ̈ s + θ̇² c) = T c − m g
        A = np.array([[M, 0, -s], [m, m*L*c, s], [0, m*L*s, -c]])
        b = np.array([-2*k*x, m*L*thd**2*s, -m*g - m*L*thd**2*c])
        xdd, thdd, _ = np.linalg.solve(A, b); return [xd, thd, xdd, thdd]
    return f
def lagrange_rhs(M, m, L, k, g):
    def f(t, y):
        x, th, xd, thd = y; s, c = math.sin(th), math.cos(th)
        A = np.array([[M + m, m*L*c], [m*L*c, m*L*L]])          # Step 3、Step 4
        b = np.array([m*L*thd**2*s - 2*k*x, -m*g*L*s])
        xdd, thdd = np.linalg.solve(A, b); return [xd, thd, xdd, thdd]
    return f
def mats(M, m, L, k, g):
    return np.array([[M + m, m*L], [m*L, m*L*L]]), np.array([[2*k, 0], [0, m*g*L]])

for (M, m, L, k, g) in ((2.0, 1.0, 1.5, 10.0, 9.81), (5.0, 0.5, 0.8, 30.0, 9.81), (1.0, 3.0, 2.0, 4.0, 9.81)):
    tag = f"M={M},m={m},L={L},k={k}"
    t = np.linspace(0, 10, 2001)
    y0 = [0.3, 0.6, 0.0, -0.4]                                   # 大振幅（非線性）
    a = solve_ivp(newton_rhs(M, m, L, k, g), (0, 10), y0, t_eval=t, rtol=1e-11, atol=1e-12, method="DOP853")
    b = solve_ivp(lagrange_rhs(M, m, L, k, g), (0, 10), y0, t_eval=t, rtol=1e-11, atol=1e-12, method="DOP853")
    chk(f"①Newton vs ②Lagrange x  {tag}", np.abs(a.y[0] - b.y[0]).max(), 0, 1e-7)
    chk(f"①Newton vs ②Lagrange θ  {tag}", np.abs(a.y[1] - b.y[1]).max(), 0, 1e-7)
    # ③ 小振幅：非線性 vs 線性
    Mm, Kk = mats(M, m, L, k, g); eps = 1e-4; y0s = [eps, -eps, 0, 0]
    lin = lambda tt, y: np.concatenate([y[2:], np.linalg.solve(Mm, -Kk @ y[:2])])
    c = solve_ivp(lin, (0, 10), y0s, t_eval=t, rtol=1e-12, atol=1e-16, method="DOP853")
    d = solve_ivp(newton_rhs(M, m, L, k, g), (0, 10), y0s, t_eval=t, rtol=1e-12, atol=1e-16, method="DOP853")
    chk(f"③線性 vs 非線性（相對）{tag}", np.abs(c.y[:2] - d.y[:2]).max() / eps, 0, 1e-5)
    # 頻率方程式 ML ω⁴ − [2kL + (M+m)g] ω² + 2kg = 0
    w2 = np.sort(sl.eigh(Kk, Mm, eigvals_only=True))
    r = np.sort(np.roots([M*L, -(2*k*L + (M + m)*g), 2*k*g]).real)
    chk(f"§5.3 根 ω1²  {tag}", w2[0], r[0], 1e-9*max(1, r[0])); chk(f"§5.3 根 ω2²  {tag}", w2[1], r[1], 1e-9*max(1, r[1]))
    chk(f"§5.3 根積  {tag}", w2[0]*w2[1], 2*k*g/(M*L), 1e-9*2*k*g/(M*L))
    # Newton 線性式（§5.1）：[[M,0],[1,L]]ẍ + [[2k,−mg],[0,g]]q = 0 → 同特徵值
    Mn, Kn = np.array([[M, 0], [1, L]]), np.array([[2*k, -m*g], [0, g]])
    w2n = np.sort(np.linalg.eigvals(np.linalg.solve(Mn, Kn)).real)
    chk(f"§5.1 Newton 式同頻率  {tag}", np.abs(w2n - w2).max(), 0, 1e-9)

# 解析中關鍵式子的字串
for s in ("(M+m)\\,\\ddot x+mL\\,\\ddot\\theta+2k\\,x=0", "mL\\,\\ddot x+mL^2\\,\\ddot\\theta+mgL\\,\\theta=0",
          "ML\\,\\omega^4-\\left[2kL+(M+m)g\\right]\\omega^2+2kg=0", "M\\ddot x+2kx-mg\\theta=0"):
    chk("字串 " + s[:30], 1, 1, 0, s)

for r_ in rows: print("%-44s %14.3e %14.3e  %-8s %s" % r_)
print("MISMATCHES:", bad)
