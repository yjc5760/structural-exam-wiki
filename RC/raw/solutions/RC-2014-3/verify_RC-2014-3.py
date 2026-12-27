#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_RC-2014-3.py — RC-2014-3 解析數值驗算（可重跑）

建立：2026-12-27（對應解析頁尾「修正日期：2026-12-27」；建築物混凝土結構設計規範 112 年版）
用法（知識庫根目錄）：python RC/raw/solutions/RC-2014-3/verify_RC-2014-3.py
由題目給定量重算解析公佈值，並確認數值字串出現在 RC-2014-3.md；最後印 MISMATCHES: n。
"""
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "RC-2014-3.md"), encoding="utf-8").read()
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


FC, B, D, AG, AS = 280.0, 30.0, 60.0, 2100.0, 24.42; sf = math.sqrt(FC)
a, b = 0.53 * sf, 2.12 * (AS / (B * D)) ** (1 / 3) * sf
chk("式(a)", a, "8.868", 2); chk("式(b)", b, "8.461", 3)
for nm, N, sa, sb in (("無軸力", 0, "15,963", "15,229"), ("壓", 25e3, "19,534", "18,801"), ("拉", -25e3, "12,391", "11,658")):
    k = N / (6 * AG); chk(nm + " Vc,a", (a + k) * B * D, sa, -1); chk(nm + " Vc,b", (b + k) * B * D, sb, 0)
true("式(a) 控制", a > b)

for n, v, c, s, e in rows:
    print(f"{n:<24}{v:>16.6g}   {c:<14}{s} {e}")
print("MISMATCHES:", bad)
