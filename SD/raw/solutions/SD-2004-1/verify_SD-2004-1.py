# -*- coding: utf-8 -*-
"""SD-2004-1 獨立驗算（2026-12-26 題解稽核）：半正弦脈衝（t_d＝T_n）的最大位移比 R_d 對阻尼比的敏感度"""
import numpy as np

bad = 0


def chk(name, val, ref, tol=0.005):
    global bad
    ok = abs(val - ref) <= tol * max(abs(ref), 1e-9)
    bad += not ok
    print(("OK      " if ok else "MISMATCH"), name, f"程式 {val:.6g}  題解 {ref:.6g}")


def rd(xi, td=1.0, dt=2e-4):
    """T_n＝1，kx＝F_0 正規化；四階 Runge-Kutta"""
    w = 2 * np.pi
    f = lambda t, y: np.array([y[1], w * w * ((np.sin(np.pi * t / td) if t < td else 0.0) - y[0]) - 2 * xi * w * y[1]])
    y = np.zeros(2); m = tm = 0.0
    for i in range(int(2 / dt)):
        t = i * dt
        k1 = f(t, y); k2 = f(t + dt / 2, y + dt / 2 * k1); k3 = f(t + dt / 2, y + dt / 2 * k2); k4 = f(t + dt, y + dt * k3)
        y = y + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        if abs(y[0]) > m:
            m, tm = abs(y[0]), t + dt
    return m, tm


r0, t0 = rd(0.0)
chk("無阻尼峰值時刻 t/T_n", t0, 2 / 3)
R = {}
for xi, ref in ((0.0, 1.73), (0.02, 1.69), (0.05, 1.62), (0.10, 1.52), (0.20, 1.37)):
    R[xi] = rd(xi)[0]
    chk(f"R_d(ξ={xi:.2f})", R[xi], ref)
chk("5%→20% 降幅", 1 - R[0.20] / R[0.05], 0.16, 0.03)
chk("B_1 折減降幅（1.00→1.50）", 1 - 1 / 1.5, 0.33, 0.02)
chk("共振反應降幅", 1 - 0.05 / 0.20, 0.75)

print(f"MISMATCHES: {bad}")
