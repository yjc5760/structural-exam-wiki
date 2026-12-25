#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_RC-2014-2.py — RC-2014-2 解析數值驗算（可重跑）

建立：2026-12-25（對應解析頁尾「修正日期：2026-12-25」；建築物混凝土結構設計規範 112 年版，Ec 依 §19.2.2.1(b)，考卷印的 15000√f'c 為舊式，只作對照）
用法（知識庫根目錄）：python RC/raw/solutions/RC-2014-2/verify_RC-2014-2.py
由題目給定量重算解析公佈值，並確認數值字串出現在 RC-2014-2.md；最後印 MISMATCHES: n。
"""
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "RC-2014-2.md"), encoding="utf-8").read()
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


b, h, d, As, FC, FY, ES, EEL = 30.0, 60.0, 53.5, 30.4, 210.0, 4200.0, 2.04e6, 0.00055
FR = 2 * math.sqrt(FC)


def run(co):
    EC = co * math.sqrt(FC); n = ES / EC; m = (n - 1) * As; y = (b * h * h / 2 + m * d) / (b * h + m); yb = h - y
    It = b * h ** 3 / 12 + b * h * (h / 2 - y) ** 2 + m * (d - y) ** 2; q = n * As
    kd = (-q + math.sqrt(q * q + 2 * b * q * d)) / b; I = b * kd ** 3 / 3 + q * (d - kd) ** 2
    return dict(EC=EC, n=n, m=m, y=y, yb=yb, It=It, Mcr=FR * It / yb, pcr=FR / EC / yb, q=q, kd=kd, I=I, pel=EEL / kd, Mel=EC * EEL * I / kd)


R = run(12000); a = As * FY / (0.85 * FC * b); pu = 0.003 / (a / 0.85); Mn = As * FY * (d - a / 2)
chk("Ec", R["EC"], "173,897", 0); chk("n", R["n"], "11.731", 3); chk("(n-1)As", R["m"], "326.2", 1); chk("ȳ", R["y"], "33.61"); chk("yb", R["yb"], "26.39")
chk("It", R["It"], "692,517", 0); chk("Mcr", R["Mcr"], "760,428", 0); chk("Mcr tf·m", R["Mcr"] / 1e5, "7.604", 3); chk("φcr×1e6", R["pcr"] * 1e6, "6.314", 3)
same("φcr = Mcr/EcIt", R["pcr"], R["Mcr"] / R["EC"] / R["It"])
chk("nAs", R["q"], "356.6", 1); chk("nAs·d", R["q"] * d, "19,079.5", 1); chk("kd", R["kd"], "25.71"); chk("Icr", R["I"], "445,361", 0)
chk("φel×1e5", R["pel"] * 1e5, "2.140", 3); chk("σel", R["EC"] * EEL, "95.64"); chk("Mel", R["Mel"], "1,657,027", 0); chk("Mel tf·m", R["Mel"] / 1e5, "16.57")
es = EEL * (d - R["kd"]) / R["kd"]; chk("εs", es, "0.000595", 6); chk("fs", ES * es, "1,213", 0)
same("Mel 力偶", R["Mel"], As * ES * es * (d - R["kd"] / 3)); chk("Mn", Mn / 1e5, "53.10", 1); chk("φu×1e4", pu * 1e4, "1.070", 3)
chk("φu/φcr", pu / R["pcr"], "16.9", 1); chk("Mn/Mcr", Mn / R["Mcr"], "6.98"); chk("Icr/It", R["I"] / R["It"], "0.643", 3)
chk("EcIt/1e11", R["EC"] * R["It"] / 1e11, "1.20"); chk("EcIcr/1e10", R["EC"] * R["I"] / 1e10, "7.74")
O = run(15000)
chk("舊式 Ec", O["EC"], "217,371", 0); chk("舊式 n", O["n"], "9.385", 3); chk("舊式 φcr", O["pcr"] * 1e6, "4.923", 3); chk("舊式 Mcr", O["Mcr"] / 1e5, "7.098", 3)
chk("舊式 φel", O["pel"] * 1e5, "2.313", 3); chk("舊式 Mel", O["Mel"] / 1e5, "19.43"); chk("舊式 φu/φcr", pu / O["pcr"], "21.7", 1); chk("舊式 Mn/Mcr", Mn / O["Mcr"], "7.48")

for n, v, c, s, f in rows:
    print(f"{n:<22} {v:>14.6g}  {c:>12}  {s} {f}")
print(f"MISMATCHES: {bad}")
