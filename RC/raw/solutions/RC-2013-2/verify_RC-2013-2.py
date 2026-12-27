#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_RC-2013-2.py — RC-2013-2 解析數值驗算（可重跑）

建立：2026-12-27（對應解析頁尾「修正日期：2026-12-27」；建築物混凝土結構設計規範 112 年版）
用法（知識庫根目錄）：python RC/raw/solutions/RC-2013-2/verify_RC-2013-2.py
由題目給定量重算解析公佈值，並確認數值字串出現在 RC-2013-2.md；最後印 MISMATCHES: n。
"""
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "RC-2013-2.md"), encoding="utf-8").read()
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


s = (42 - 2 * 1.27 - 3.22) / 4
chk("相鄰心距", s, "9.06"); chk("未支撐淨距", s - 3.22, "5.84"); chk("跳過 3 的 hx", 2 * s, "18.12")
chk("5 腳 D13", 5 * 1.27, "6.35"); true("淨距 ≤ 15（§25.7.2.3）", s - 3.22 <= 15); true("hx ≤ 35（§18.4.5.2）", 2 * s <= 35)
Ash = 0.3 * 12 * 42 * 280 / 2800 * (2500 / 42 ** 2 - 1); chk("Ash 需求", Ash, "6.31"); true("4 腳不足、5 腳足夠", 4 * 1.27 < Ash <= 5 * 1.27)

for n, v, c, s, e in rows:
    print(f"{n:<24}{v:>16.6g}   {c:<14}{s} {e}")
print("MISMATCHES:", bad)
