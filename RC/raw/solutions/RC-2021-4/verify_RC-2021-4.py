#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_RC-2021-4.py — RC-2021-4 解析數值驗算（可重跑）

建立：2026-12-27（對應解析頁尾「修正日期：2026-12-27」；建築物混凝土結構設計規範 112 年版）
用法（知識庫根目錄）：python RC/raw/solutions/RC-2021-4/verify_RC-2021-4.py
由題目給定量重算解析公佈值，並確認數值字串出現在 RC-2021-4.md；最後印 MISMATCHES: n。
"""
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "RC-2021-4.md"), encoding="utf-8").read()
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


Fe, L, hs, eg = 210.0, 12.0, 0.25 - 0.10, 0.3483
wp = 8 * Fe * hs / L ** 2
chk("wp", wp, "1.75"); chk("誤代 e", 8 * Fe * eg / L ** 2, "4.06"); chk("端部偏心", 44.83 - 25, "19.83"); chk("端彎矩", Fe * 0.1983, "41.6", 1)
same("跨中預力彎矩", Fe * 0.1983 + wp * L ** 2 / 8, Fe * eg, 1e-3); chk("跨中預力彎矩", Fe * eg, "73.1", 1)
A = 1500 + 222 * 12.0; yb = (1500 * 25 + 2664 * 56) / A; I = 30 * 50 ** 3 / 12 + 1500 * (yb - 25) ** 2 + 222 * 12 ** 3 / 12 + 2664 * (56 - yb) ** 2
f = 210e3 / A + 210e3 * (yb - 10) * yb / I - 28.8e5 * yb / I
chk("梁底（預力＋靜載）", f, "207.4", 0); chk("wL", (f + 1.6 * math.sqrt(350)) / (18e5 * yb / I), "3.73")

for n, v, c, s, e in rows:
    print(f"{n:<24}{v:>16.6g}   {c:<14}{s} {e}")
print("MISMATCHES:", bad)
