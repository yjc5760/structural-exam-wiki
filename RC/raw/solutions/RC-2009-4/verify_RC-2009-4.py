#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_RC-2009-4.py — RC-2009-4 解析數值驗算（可重跑）

建立：2026-12-25（對應解析頁尾「修正日期：2026-12-25」；建築物混凝土結構設計規範 112 年版，Ec 依 §19.2.2.1(b)）
用法（知識庫根目錄）：python RC/raw/solutions/RC-2009-4/verify_RC-2009-4.py
由題目給定量重算解析公佈值，並確認數值字串出現在 RC-2009-4.md；最後印 MISMATCHES: n。
"""
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "RC-2009-4.md"), encoding="utf-8").read()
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


FC, ES = 350.0, 2.04e6; AP, AS = 4 * 1.77, 4 * 6.47; AC = 900 - AP - AS; FPE, FPY = 13200.0, 16330.0
EC = 12000 * math.sqrt(FC); FR = 2 * math.sqrt(FC)
chk("Ec", EC, "224,499", 0); chk("fr", FR, "37.42"); chk("Ac", AC, "867.0", 1)
S = AC * EC + AS * ES; e0 = AP * FPE / S
chk("|εc0|×1e4", e0 * 1e4, "3.777", 3); chk("σc0", EC * e0, "84.8", 1); chk("σs0", ES * e0, "770", 0)
fs = 0.03 / (1.08e-6 * (3 * 112.5) ** (1 / 3)); es = fs / ES
chk("fs", fs, "3,990", 0); chk("εs×1e3", es * 1e3, "1.956", 3); chk("Δε×1e3", (es + e0) * 1e3, "2.333", 3)
fp = FPE + ES * (es + e0); chk("fp 彈性", fp, "17,960", 0)
ey = (FPY - FPE) / ES - e0; chk("棒降伏 εs×1e3", ey * 1e3, "1.157", 3); chk("棒降伏 fs", ey * ES, "2,360", 0)
fct = FR / (1 + math.sqrt(500 * es)); chk("fct", fct, "18.81")
N = AS * fs + AP * min(fp, FPY) + AC * fct; chk("N", N / 1e3, "235", 0)
T = S + AP * ES; chk("N0", e0 * T / 1e3, "99", 0); chk("Ncr", (e0 + FR / EC) * T / 1e3, "143", 0)

for n, v, c, s, f in rows:
    print(f"{n:<22} {v:>14.6g}  {c:>12}  {s} {f}")
print(f"MISMATCHES: {bad}")
