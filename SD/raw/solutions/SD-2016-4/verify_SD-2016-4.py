# -*- coding: utf-8 -*-
"""SD-2016-4 獨立驗算（2026-12-26 題解稽核）：反應譜線性內插與 SRSS 位移、層剪力"""
import numpy as np

bad = 0


def chk(name, val, ref, tol=0.005):
    global bad
    ok = abs(val - ref) <= tol * max(abs(ref), 1e-9)
    bad += not ok
    print(("OK      " if ok else "MISMATCH"), name, f"程式 {val:.6g}  題解 {ref:.6g}")


g, m, km = 9.81, 5000.0, 230.0
T_tab = [0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50, 0.60, 0.70, 0.80, 0.90, 1.00]
S_tab = [0.61, 0.62, 0.65, 0.70, 0.80, 1.00, 1.13, 1.21, 1.25, 1.27, 1.20, 1.02, 0.80, 0.63, 0.50]   # 題目正本數位化表
M = np.diag([1, 1, 0.5]) * m
K = np.array([[2.0, -1, 0], [-1, 2, -1], [0, -1, 1]]) * km * m
s = np.diag(1 / np.sqrt(np.diag(M)))
w2, Q = np.linalg.eigh(s @ K @ s)
P = s @ Q
T = 2 * np.pi / np.sqrt(w2)
Sa = np.interp(T, T_tab, S_tab)
chk("S_a1 (g)", Sa[0], 0.80); chk("S_a2 (g)", Sa[1], 0.972, 1e-3); chk("S_a3 (g)", Sa[2], 0.72, 0.02)
for lab, sa3 in (("S_a3＝0.72", 0.72), ("S_a3 內插值", Sa[2])):
    U, V = [], []
    for n, sa in enumerate((Sa[0], Sa[1], sa3)):
        G = P[:, n] @ M @ np.ones(3)
        U.append(G * sa * g / w2[n] * P[:, n])
        f = G * sa * g * M @ P[:, n]
        V.append([f[i:].sum() for i in range(3)])
    U = np.sqrt((np.array(U)**2).sum(0)) * 100
    V = np.sqrt((np.array(V)**2).sum(0)) / 1000
    for i, (u, v) in enumerate(((7.95, 91.4), (13.72, 67.2), (15.86, 25.7))):
        chk(f"{lab} v{i+1} (cm)", U[i], u, 1e-3)
        chk(f"{lab} Story{i+1} 剪力 (kN)", V[i], v, 2e-3)

print(f"MISMATCHES: {bad}")
