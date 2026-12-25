#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_RC-2005-4.py — RC-2005-4 解析數值驗算（可重跑）

建立：2026-12-25（對應解析頁尾「修正日期：2026-12-25」；建築物混凝土結構設計規範 112 年版，Ec 依 §19.2.2.1(b)）
用法（知識庫根目錄）：python RC/raw/solutions/RC-2005-4/verify_RC-2005-4.py
由題目給定量重算解析公佈值，並確認數值字串出現在 RC-2005-4.md；最後印 MISMATCHES: n。
"""
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "RC-2005-4.md"), encoding="utf-8").read()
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


L, A, FC, P, CC = 150.0, 25 * 35.0, 280.0, 15000.0, 3.0
EC = 12000 * math.sqrt(FC); chk("Ec", EC, "200,798", 0)
de = P * L / (EC * A); dt = de * (1 + CC)
chk("δe", de, "0.01281", 5); chk("δcr", CC * de, "0.03842", 5); chk("δtotal", dt, "0.0512", 4); chk("mm", dt * 10, "0.51")
chk("fc", P / A, "17.1", 1); chk("fc/f'c", P / A / FC, "0.061", 3)
eps = P / A / EC; same("總應變×L", dt, (eps + CC * eps) * L)

for n, v, c, s, f in rows:
    print(f"{n:<22} {v:>14.6g}  {c:>12}  {s} {f}")
print(f"MISMATCHES: {bad}")
