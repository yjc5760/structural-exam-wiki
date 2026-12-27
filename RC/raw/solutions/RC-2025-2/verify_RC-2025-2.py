#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_RC-2025-2.py — RC-2025-2 解析數值驗算（可重跑）

建立：2026-12-27（對應解析頁尾「修正日期：2026-12-27」；建築物混凝土結構設計規範 112 年版）
用法（知識庫根目錄）：python RC/raw/solutions/RC-2025-2/verify_RC-2025-2.py
由題目給定量重算解析公佈值，並確認數值字串出現在 RC-2025-2.md；最後印 MISMATCHES: n。
"""
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "RC-2025-2.md"), encoding="utf-8").read()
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


FC, BW, D, DP = 280.0, 60.0, 76.0, 9.0
AT, AB = 8 * 8.14, 6 * 8.14                              # 頂、底筋


def mpr(As, Asp):
    def res(c):
        return 0.85 * FC * BW * 0.85 * c + Asp * (6120 * (c - DP) / c - 0.85 * FC) - As * 5250
    c = solve(res, DP / 0.85, 40); a = 0.85 * c; f = 6120 * (c - DP) / c
    return c, a, f, (0.85 * FC * BW * a * (D - a / 2) + Asp * (f - 0.85 * FC) * (D - DP)) / 1e5


c1, a1, f1, M1 = mpr(AT, AB); c2, a2, f2, M2 = mpr(AB, AT)
for n, v, s, k in (("c−", c1, "17.31", 2), ("a−", a1, "14.71", 2), ("f's−", f1, "2,937", 0), ("Mpr−", M1, "232.52", 2),
                   ("c+", c2, "12.75", 2), ("a+", a2, "10.84", 2), ("f's+", f2, "1,799", 0), ("Mpr+", M2, "177.34", 2)):
    chk(n, v, s, k)
VS = (M1 + M2) / 9; VE = VS + 9
chk("Vseis", VS, "45.54"); chk("Ve", VE, "54.54"); chk("比值", VS / VE * 100, "83.5", 1); chk("Vs", VE / 0.75, "72.72")
AV5 = 5 * 1.27; chk("s_req", AV5 * 2800 * D / (VE / 0.75 * 1e3), "18.58"); chk("φVs", 0.75 * AV5 * 2800 * D / 15 / 1e3, "67.56")
V17 = VE - 2 * 1.70; VC = 0.53 * math.sqrt(FC) * BW * D / 1e3; Vsn = V17 / 0.75 - VC
chk("V(1.70)", V17, "51.14"); chk("Vs 一般區", Vsn, "27.75", 1); chk("s 一般區", 2.54 * 2800 * D / (Vsn * 1e3), "19.5", 1)
chk("φ(Vc+Vs)", 0.75 * (VC + 2.54 * 2800 * D / 18 / 1e3), "52.85"); chk("4 腳間距", 5.08 * 2800 * D / (VE / 0.75 * 1e3), "14.87")
s1 = lambda As: As * 5250 * (D - As * 5250 / (0.85 * FC * BW) / 2) / 1e5
chk("單筋 Mpr−", s1(AT), "218.90"); chk("單筋 Mpr+", s1(AB), "171.85"); chk("單筋 Ve", (s1(AT) + s1(AB)) / 9 + 9, "52.42")

for n, v, c, s, e in rows:
    print(f"{n:<24}{v:>16.6g}   {c:<14}{s} {e}")
print("MISMATCHES:", bad)
