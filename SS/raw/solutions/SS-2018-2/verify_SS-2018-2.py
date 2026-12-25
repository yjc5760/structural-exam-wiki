#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SS-2018-2.py — SS-2018-2 解析數值驗算（可重跑）

建立：2026-12-25（對應解析頁尾「修正日期：2026-12-25」；鋼結構極限設計法（民國 99 年版）§6.6 銲接箱型受壓構材）
用法（知識庫根目錄）：python SS/raw/solutions/SS-2018-2/verify_SS-2018-2.py
由題目給定量重算解析公佈值，並確認數值字串出現在 SS-2018-2.md；最後印 MISMATCHES: n。
"""
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "SS-2018-2.md"), encoding="utf-8").read()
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


BO, T, L, PU, K1, K2, FY, E = 80.0, 3.2, 400.0, 1119.0, 2.284, 2.397, 3.3, 2040.0
BI = BO - 2 * T; A = BO ** 2 - BI ** 2
r = math.sqrt((BO ** 2 + BI ** 2) / 12)
same("r", r, math.sqrt((BO ** 4 - BI ** 4) / 12 / A))
chk("A", A, "983.04"); chk("r", r, "31.38"); chk("b/t", BI / T, "23.0", 1)
chk("λr", 63 / math.sqrt(FY), "34.7", 1); chk("KL/r", K2 * L / r, "30.55")
lc = K2 * L / r / math.pi * math.sqrt(FY / E); chk("λc", lc, "0.391", 3); lc = round(lc, 3)  # 解析逐步取 3 位
f66 = 0.211 * lc ** 3 - 0.57 * lc ** 2 - 0.06 * lc + 1
chk("Fcr/Fy §6.6", f66, "0.9020", 4); chk("Fcr", f66 * FY, "2.977", 3)
pn = f66 * FY * A
chk("Pn", pn, "2,926", 0); chk("φcPn", 0.85 * f66 * FY * A, "2,487", 0)
chk("DCR", PU / (0.85 * f66 * FY * A), "0.450", 3)
lc = K2 * L / r / math.pi * math.sqrt(FY / E); f62 = 0.658 ** (lc ** 2); same("考卷式＝0.658^λc²", f62, math.exp(-0.419 * lc ** 2), 1e-3)
chk("考卷式 φcPn", 0.85 * f62 * FY * A, "2,586", 0); chk("考卷式 DCR", PU / (0.85 * f62 * FY * A), "0.433", 3)
chk("AISC DCR", PU / (0.90 * f62 * FY * A), "0.409", 3)

for n, v, c, s, f in rows:
    print(f"{n:<22} {v:>14.6g}  {c:>12}  {s} {f}")
print(f"MISMATCHES: {bad}")
