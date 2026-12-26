# -*- coding: utf-8 -*-
"""SD-2013-3 獨立驗算（2026-12-26 題解稽核）：集中力形函數（外半段 φ″＝0）在只有均布質量時的頻率高估量"""
import numpy as np

bad = 0


def chk(name, val, ref, tol=0.005):
    global bad
    ok = abs(val - ref) <= tol * max(abs(ref), 1e-9)
    bad += not ok
    print(("OK      " if ok else "MISMATCH"), name, f"程式 {val:.6g}  題解 {ref:.6g}")


x = np.linspace(0, 1, 200001)
trap = lambda y: float(np.sum((y[1:] + y[:-1]) / 2) * (x[1] - x[0]))
a = 0.5
phi = np.where(x <= a, x**2 * (3 * a - x), a**2 * (3 * x - a))
d2 = np.where(x <= a, 6 * a - 6 * x, 0.0)
ex = 1.8751040687**4                       # 懸臂梁精確 ω²·mL⁴/EI
r = trap(d2**2) / trap(phi**2)
chk("集中力形函數 ω² 高估 %", (r / ex - 1) * 100, 11.4)
chk("集中力形函數 ω 高估 %", (np.sqrt(r / ex) - 1) * 100, 5.5, 0.01)
phi = x**2 * (6 - 4 * x + x**2); d2 = 12 * (1 - x)**2
r = trap(d2**2) / trap(phi**2)
print(f"UDL 形函數 ω 高估 {(np.sqrt(r/ex)-1)*100:.2f}%（題解：< 1%）")
bad += not (0 < np.sqrt(r / ex) - 1 < 0.01)

print(f"MISMATCHES: {bad}")
