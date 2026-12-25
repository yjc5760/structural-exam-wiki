#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_RC-2019-4.py — RC-2019-4 解析數值驗算（可重跑）

建立：2026-12-25（對應解析頁尾「修正日期：2026-12-25」；建築物混凝土結構設計規範 112 年版，Ec 依 §19.2.2.1(b)，考卷印的 15000√f'c 為舊式，只作對照）
用法（知識庫根目錄）：python RC/raw/solutions/RC-2019-4/verify_RC-2019-4.py
由題目給定量重算解析公佈值，並確認數值字串出現在 RC-2019-4.md；最後印 MISMATCHES: n。
"""
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "RC-2019-4.md"), encoding="utf-8").read()
rows, bad = [], 0


def chk(name, val, claim, nd=2):
    """val 四捨五入到 nd 位要等於 claim，且 claim 字串確實出現在解析中。"""
    global bad
    ok = abs(val - float(claim.replace(",", ""))) <= 0.5 * 10 ** (-nd) * 1.02 + 1e-9
    found = claim in MD or claim.replace(",", "{,}") in MD
    bad += not (ok and found)
    rows.append((name, val, claim, "OK" if ok else "數值不符", "" if found else "解析中找不到此字串"))


def same(name, a, b, tol=1e-6):
    """第二路徑交叉驗算：兩種算法相對差要小於 tol。"""
    global bad
    ok = abs(a - b) <= tol * max(abs(a), abs(b), 1e-30)
    bad += not ok
    rows.append((name + "（交叉）", a, f"{b:.6g}", "OK" if ok else "交叉不符", ""))


def solve(f, lo, hi):
    flo = f(lo)
    for _ in range(200):
        m = (lo + hi) / 2
        if (f(m) > 0) == (flo > 0):
            lo = m
        else:
            hi = m
    return (lo + hi) / 2


L, b, h, FC, EPS, APS, FPJ, KF, MU = 36.0, 40.0, 180.0, 350.0, 1.97e6, 30.0, 12300.0, 0.0049, 0.25
A, I, PJ = b * h, b * h ** 3 / 12, FPJ * APS
D1, D2 = 45 - 15, 135 - 30; a1, a2 = 4 * D1 / 100 / L, 4 * D2 / 100 / L
w1, w2 = KF * 18 + MU * a1, KF * 18 + MU * a2; P1, P2 = PJ * math.exp(-w1), PJ * math.exp(-w2)
EC = 12000 * math.sqrt(FC); n = EPS / EC
chk("Ec", EC, "224,499", 0); chk("n", n, "8.775", 3); chk("ω1", w1, "0.09653", 5); chk("ω2", w2, "0.11737", 5)
chk("P1 摩擦後", P1 / 1e3, "335.04"); chk("P2 跨中", P2 / 1e3, "328.14"); chk("P2 跨中答案", P2 / 1e3, "328.1", 1)
fc = P2 / A + P2 * 60 * 75 / I; fe = PJ / A - PJ * 45 * 45 / I
chk("Δfc 跨中", fc, "121.53"); chk("Δfc 梁端", fe, "12.81"); chk("ΔfpES 跨中", n * fc, "1,066.5", 1); chk("ΔfpES 梁端", n * fe, "112.4", 1)
dc, de = n * fc * APS / 1e3, n * fe * APS / 1e3
chk("ΔP1 跨中", dc, "31.99"); chk("ΔP1 梁端", de, "3.37"); chk("P1 跨中", P1 / 1e3 - dc, "303.1", 1); chk("P1 梁端", PJ / 1e3 - de, "365.6", 1)
chk("損失% 跨中", (1 - (P1 / 1e3 - dc) / 369) * 100, "17.9", 1); chk("損失% 梁端", de / 369 * 100, "0.9", 1)
N, s = 20000, 0.0
for i in range(N):
    x = (i + 0.5) / N * 18; u = 1 - x / 18; P = PJ * math.exp(-(KF * x + MU * a2 * x / 18))
    s += P / A + P * (60 - 105 * u * u) * (75 - 30 * u * u) / I
s /= N; da = n * s * APS / 1e3
chk("平均 Δfc", s, "81.22"); chk("平均 ΔP1", da, "21.38"); chk("平均法 跨中", P1 / 1e3 - da, "313.7", 1); chk("平均法 梁端", 369 - da, "347.6", 1)
same("P1 跨中 應變法", P1 / 1e3 - dc, P1 / 1e3 - EPS * (fc / EC) * APS / 1e3)
n0 = EPS / (15000 * math.sqrt(FC)); chk("舊式 n", n0, "7.020", 3); chk("舊式 ΔP1 跨中", n0 * fc * APS / 1e3, "25.59"); chk("舊式 ΔP1 梁端", n0 * fe * APS / 1e3, "2.70")
chk("舊式 P1 跨中", P1 / 1e3 - n0 * fc * APS / 1e3, "309.4", 1); chk("舊式 P1 梁端", 369 - n0 * fe * APS / 1e3, "366.3", 1)

for n, v, c, s, f in rows:
    print(f"{n:<22} {v:>14.6g}  {c:>12}  {s} {f}")
print(f"MISMATCHES: {bad}")
