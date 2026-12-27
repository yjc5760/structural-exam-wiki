#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_RC-2023-3.py — RC-2023-3 解析數值驗算（可重跑）

建立：2026-12-27（對應解析頁尾「修正日期：2026-12-27」；建築物混凝土結構設計規範 112 年版）
用法（知識庫根目錄）：python RC/raw/solutions/RC-2023-3/verify_RC-2023-3.py
由題目給定量重算解析公佈值，並確認數值字串出現在 RC-2023-3.md；最後印 MISMATCHES: n。
"""
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "RC-2023-3.md"), encoding="utf-8").read()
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


FC, B, H, D, W, L = 280.0, 35.0, 60.0, 53.0, 2500.0, 3.5
V = W * (L - D / 100); Tth = math.sqrt(FC / 10.197) / 12 * 10.197 * (B * H) ** 2 / (2 * (B + H))   # SI 係數 1/12 換算；e 與 0.265 式同為 10.4
e = 0.75 * Tth / V
chk("Vu", V, "7,425", 0); chk("Tth", Tth, "103,354", -2); chk("φTth", 0.75 * Tth, "77,515", -2); chk("emax", e, "10.44"); same("0.265 式", 0.265 * math.sqrt(FC) * (B * H) ** 2 / 190, Tth, 5e-3)
chk("跨中 V", W * L / 2, "4,375", 0); chk("跨中 emax", 0.75 * Tth / (W * L / 2), "17.7", 1)
true("emax(x) 往自由端遞增", all(0.75 * Tth / (W * (L - x)) >= e - 1e-9 for x in (0.53, 1, 2, 3)))

for n, v, c, s, e in rows:
    print(f"{n:<24}{v:>16.6g}   {c:<14}{s} {e}")
print("MISMATCHES:", bad)
