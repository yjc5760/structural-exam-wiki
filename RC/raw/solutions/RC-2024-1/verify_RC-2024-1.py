#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_RC-2024-1.py — RC-2024-1 解析數值驗算（可重跑）

建立：2026-12-27（對應解析頁尾「修正日期：2026-12-27」；建築物混凝土結構設計規範 112 年版）
用法（知識庫根目錄）：python RC/raw/solutions/RC-2024-1/verify_RC-2024-1.py
由題目給定量重算解析公佈值，並確認數值字串出現在 RC-2024-1.md；最後印 MISMATCHES: n。
"""
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "RC-2024-1.md"), encoding="utf-8").read()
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


B, HF, BW, D = 80.0, 20.0, 40.0, 80.0


def As_of(fc, fy, eu, es):
    c = eu / (eu + es) * D; a = 0.85 * c; return c, a, 0.85 * fc * ((B - BW) * HF + BW * a) / fy


m1 = As_of(280, 4200, 0.003, 0.005); b1 = As_of(280, 4200, 0.003, 4200 / 2.04e6); ey = 6900 / 2.04e6
m2 = As_of(210, 6900, 0.004, ey + 0.003); b2 = As_of(210, 6900, 0.004, ey)
chk("C1 As,max", m1[2], "103.1", 1); chk("C1 cb", b1[0], "47.44"); chk("C1 ab", b1[1], "40.33"); chk("C1 As,b", b1[2], "136.7", 1); chk("C1 比值", m1[2] / b1[2], "0.754", 3)
chk("C2 As,max", m2[2], "47.8", 1); chk("C2 As,b", b2[2], "58.8", 1); chk("C2 比值", m2[2] / b2[2], "0.813", 3); chk("As,min", 14 / 4200 * BW * D, "10.67")
true("兩案例都是 As,max < As,b", m1[2] < b1[2] and m2[2] < b2[2])

for n, v, c, s, e in rows:
    print(f"{n:<24}{v:>16.6g}   {c:<14}{s} {e}")
print("MISMATCHES:", bad)
