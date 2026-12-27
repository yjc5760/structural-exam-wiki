#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_RC-2016-1.py — RC-2016-1 解析數值驗算（可重跑）

建立：2026-12-27（對應解析頁尾「修正日期：2026-12-27」；建築物混凝土結構設計規範 112 年版）
用法（知識庫根目錄）：python RC/raw/solutions/RC-2016-1/verify_RC-2016-1.py
由題目給定量重算解析公佈值，並確認數值字串出現在 RC-2016-1.md；最後印 MISMATCHES: n。
"""
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "RC-2016-1.md"), encoding="utf-8").read()
rows, bad = [], 0


def chk(name, val, claim, nd=2):
    """val 四捨五入到 nd 位要等於 claim，且 claim 字串確實出現在解析中。"""
    global bad
    num = claim.replace(",", "").replace("−", "-")
    ok = abs(val - float(num)) <= 0.5 * 10 ** (-nd) * 1.02 + 1e-9
    found = claim in MD or claim.replace(",", "{,}") in MD
    bad += not (ok and found)
    rows.append((name, val, claim, "OK" if ok else "數值不符", "" if found else "解析中找不到此字串"))


def same(name, a, b, tol=1e-6):
    """第二路徑交叉驗算：兩種算法相對差要小於 tol。"""
    global bad
    ok = abs(a - b) <= tol * max(abs(a), abs(b), 1e-30)
    bad += not ok
    rows.append((name + "（交叉）", a, f"{b:.6g}", "OK" if ok else "交叉不符", ""))


def true(name, cond):
    """關係式檢核（大小、合格與否）。"""
    global bad
    bad += not cond
    rows.append((name, float("nan"), "成立" if cond else "不成立", "OK" if cond else "不符", ""))


def solve(f, lo, hi):
    flo = f(lo)
    for _ in range(200):
        m = (lo + hi) / 2
        if (f(m) > 0) == (flo > 0):
            lo = m
        else:
            hi = m
    return (lo + hi) / 2


B, D, L, WD, WL, ME, FC, FY = 35.0, 63.0, 7.5, 2.0, 1.0, 16.5, 280.0, 4200.0


def M(w, kE, x):
    return -w * L ** 2 / 12 + w * L * x / 2 - w * x ** 2 / 2 + kE * ME * (1 - 2 * x / L)


def As_for(m):
    k = FY / (0.85 * FC * B); q = 0.9 * FY
    return (q * D - math.sqrt((q * D) ** 2 - 2 * q * k * m * 1e5)) / (q * k)


w2, w3 = 1.2 * WD + WL, 0.9 * WD
chk("固端負", -M(w2, 1, L), "32.44"); chk("純重力跨中", M(1.2 * WD + 1.6 * WL, 0, L / 2), "9.375", 3); chk("梁端正", M(w3, 1, 0), "8.06")
x2, x3 = L / 2 - 2 * ME / (w2 * L), L / 2 - 2 * ME / (w3 * L)
chk("x0 組合二", x2, "2.456", 3); chk("最大正彎矩", M(w2, 1, x2), "10.82"); chk("x0 組合三", x3, "1.31"); chk("組合三最大正", M(w3, 1, x3), "9.60")
same("逐點掃描", M(w2, 1, x2), max(M(w2, 1, L * i / 20000) for i in range(20001)), 1e-6)
chk("As 頂", As_for(-M(w2, 1, L)), "14.46"); chk("As 底", As_for(M(w2, 1, x2)), "4.63"); chk("As,min", 14 / FY * B * D, "7.35"); chk("0.8√f'c/fy", 0.8 * math.sqrt(FC) / FY, "0.003187", 6)

for n, v, c, s, e in rows:
    print(f"{n:<24}{v:>16.6g}   {c:<14}{s} {e}")
print("MISMATCHES:", bad)
