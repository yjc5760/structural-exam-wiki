# -*- coding: utf-8 -*-
"""SD-2003-5 獨立驗算（2026-12-26 題解稽核）：精確第一振態週期與 Rayleigh 值、側力"""
import numpy as np

bad = 0


def chk(name, val, ref, tol=0.005):
    global bad
    ok = abs(val - ref) <= tol * max(abs(ref), 1e-9)
    bad += not ok
    print(("OK      " if ok else "MISMATCH"), name, f"程式 {val:.6g}  題解 {ref:.6g}")


m = 5000.0
k = np.array([5e6, 5e6, 3e6, 3e6, 3e6])
K = np.zeros((5, 5))
for i in range(5):
    K[i, i] += k[i]
    if i < 4:
        K[i, i] += k[i + 1]
        K[i, i + 1] = K[i + 1, i] = -k[i + 1]
w2, P = np.linalg.eigh(K / m)
chk("精確 ω1²", w2[0], 65.45, 5e-4)
chk("精確 T1", 2 * np.pi / np.sqrt(w2[0]), 0.7766, 1e-4)
u = np.cumsum([6.0, 5.6, 8.0, 6.0, 10 / 3]) / 1000
F = K @ u
for i in range(5):
    chk(f"F{i+1} (kN)", F[i] / 1000, 2.0 * (i + 1))
r = u @ F / (m * u @ u)
chk("Rayleigh ω1²", r, 65.47, 5e-4)
chk("Rayleigh T1", 2 * np.pi / np.sqrt(r), 0.7765, 1e-4)
assert r > w2[0]

print(f"MISMATCHES: {bad}")
