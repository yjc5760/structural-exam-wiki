#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SS-2022-1.py — SS-2022-1 解析數值驗算（可重跑）

建立：2026-12-25（對應解析頁尾「修正日期：2026-12-25」；鋼結構極限設計法（民國 99 年版）§6.6 銲接箱型受壓構材、§8.2 互制式）
用法（知識庫根目錄）：python SS/raw/solutions/SS-2022-1/verify_SS-2022-1.py
由題目給定量重算解析公佈值，並確認數值字串出現在 SS-2022-1.md；最後印 MISMATCHES: n。
"""
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "SS-2022-1.md"), encoding="utf-8").read()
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


BO, T, KLR, FY, E = 80.0, 3.2, 30.54, 3.3, 2040.0
PU, M2, M3, V2, V3 = 1119.0, 179.0, 19.4, 86.77, 9.14
BI = BO - 2 * T; A = BO ** 2 - BI ** 2; I = (BO ** 4 - BI ** 4) / 12; Z = (BO ** 3 - BI ** 3) / 4
chk("A", A, "983.04"); chk("Z", Z, "28,328", 0); chk("r", math.sqrt(I / A), "31.38")
chk("b/t", BI / T, "23.0", 1); chk("λp", 50 / math.sqrt(FY), "27.52")
lc = KLR / math.pi * math.sqrt(FY / E); chk("λc", lc, "0.391", 3)
f66 = 0.211 * lc ** 3 - 0.57 * lc ** 2 - 0.06 * lc + 1
chk("Fcr/Fy §6.6", f66, "0.9020", 4); chk("Fcr", f66 * FY, "2.977", 3)
pn = f66 * FY * A; chk("Pn", pn, "2926", 0); chk("φcPn", 0.85 * pn, "2487", 0)
mn = 0.9 * FY * Z / 100; chk("φbMn", mn, "841.3", 1)
r1 = PU / (0.85 * pn); r2 = 8 / 9 * (M2 + M3) / mn
chk("Pu/φcPn", r1, "0.450", 3); chk("互制比", r1 + r2, "0.660", 3)
pg = 0.658 ** (lc ** 2) * FY * A
chk("考卷式 互制比", PU / (0.85 * pg) + r2, "0.642", 3); chk("AISC 互制比", PU / (0.90 * pg) + r2, "0.618", 3)
vn = 0.9 * 0.6 * FY * 2 * BI * T; chk("φvVn", vn, "839.4", 1); chk("V2 比", V2 / vn, "0.103", 3); chk("V3 比", V3 / vn, "0.011", 3)
chk("φvVn（全高）", 0.9 * 0.6 * FY * 2 * BO * T, "912", 0)

for n, v, c, s, f in rows:
    print(f"{n:<22} {v:>14.6g}  {c:>12}  {s} {f}")
# ── 2026-12-25 追加：箱形 φv = 0.90
def true(name, ok):
    global bad
    bad += (not ok)
    print(f"{'OK ' if ok else 'NG '} {name}")

_v = 0.6*3.3*471.04
true("Vn 932.7、φVn 839.4", abs(_v - 932.7) < 0.1 and abs(0.9*_v - 839.4) < 0.1)
true("63/√3.3 = 34.68", abs(63/3.3**0.5 - 34.68) < 0.01)
print(f"MISMATCHES: {bad}")
