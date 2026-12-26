# -*- coding: utf-8 -*-
"""SD-2022-4 獨立驗算（2026-12-26 題解稽核）：SRSS 分配：S_a∝1/T 與平坦譜"""
import numpy as np

bad = 0


def chk(name, val, ref, tol=0.005):
    global bad
    ok = abs(val - ref) <= tol * max(abs(ref), 1e-9)
    bad += not ok
    print(("OK      " if ok else "MISMATCH"), name, f"程式 {val:.6g}  題解 {ref:.6g}")


K = np.array([[2.0, -1, 0], [-1, 2, -1], [0, -1, 1]])
lam, P = np.linalg.eigh(K)


def srss(p):
    """S_a ∝ ω^p；回傳縮放至 V＝600 kN 的 F1～F3"""
    V = []
    for n in range(3):
        f = P[:, n] * P[:, n].sum() * np.sqrt(lam[n])**p
        V.append([f[i:].sum() for i in range(3)])
    V = np.sqrt((np.array(V)**2).sum(0))
    return np.array([V[0] - V[1], V[1] - V[2], V[2]]) / V[0] * 600


for nm, p, ref in (("S_a∝1/T", 1, (121.4, 165.3, 313.3)), ("平坦譜", 0, (119.4, 207.2, 273.3))):
    F = srss(p)
    for i in range(3):
        chk(f"{nm} F{i+1} (kN)", F[i], ref[i], 1e-3)
chk("頂層占比 1/T 譜 %", srss(1)[2] / 6, 52.2, 1e-3)
chk("頂層占比 平坦譜 %", srss(0)[2] / 6, 45.6, 2e-3)

print(f"MISMATCHES: {bad}")
