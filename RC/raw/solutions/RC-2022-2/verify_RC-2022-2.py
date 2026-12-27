#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_RC-2022-2.py — RC-2022-2 解析數值驗算（可重跑）

建立：2026-12-27（對應解析頁尾「修正日期：2026-12-27」；建築物混凝土結構設計規範 112 年版）
用法（知識庫根目錄）：python RC/raw/solutions/RC-2022-2/verify_RC-2022-2.py
由題目給定量重算解析公佈值，並確認數值字串出現在 RC-2022-2.md；最後印 MISMATCHES: n。
"""
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "RC-2022-2.md"), encoding="utf-8").read()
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


B, D, MU, AB = 30.0, 43.5, 19.5e5, 5.067
for n, fc, fy, N, sE, sM in ((1, 210., 4200., 3, "0.00631", "21.57"), (2, 210., 5600., 2, "0.00747", "19.51"), (3, 280., 4200., 3, "0.00940", "22.43"), (4, 280., 5600., 2, "0.01096", "20.19")):
    As = N * AB; a = As * fy / (0.85 * fc * B); c = round(round(a, 2) / 0.85, 2); et = 0.003 * (D - c) / c; lim = (0.002 if fy == 4200 else fy / 2.04e6) + 0.003
    chk(f"組合{n} εt", et, sE, 5); chk(f"組合{n} φMn", 0.9 * As * fy * (D - a / 2) / 1e5, sM); true(f"組合{n} 拉力控制", et >= lim)
chk("5600 界限", 5600 / 2.04e6 + 0.003, "0.00575", 5)

for n, v, c, s, e in rows:
    print(f"{n:<24}{v:>16.6g}   {c:<14}{s} {e}")
print("MISMATCHES:", bad)
