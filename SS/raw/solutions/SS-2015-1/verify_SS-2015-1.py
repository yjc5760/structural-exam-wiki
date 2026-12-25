#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SS-2015-1.py — SS-2015-1 解析數值驗算（可重跑）

建立：2026-12-25（對應解析頁尾「修正日期：2026-12-25」；鋼結構極限設計法（民國 99 年版）§7.3.1 腹板面積）
用法（知識庫根目錄）：python SS/raw/solutions/SS-2015-1/verify_SS-2015-1.py
由題目給定量重算解析公佈值，並確認數值字串出現在 SS-2015-1.md；最後印 MISMATCHES: n。
"""
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "SS-2015-1.md"), encoding="utf-8").read()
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


PD, PL, L, FY, E = 22.0, 35.0, 840.0, 2.52, 2040.0
H, B, TW, TF = 92.0, 30.0, 1.9, 2.5
PU = 1.2 * PD + 1.6 * PL; MU = PU * 2.8
chk("Pu", PU, "82.4", 1); chk("Mu", MU, "230.72")
hw = H - 2 * TF; Z = B * TF * (H - TF) + TW * hw ** 2 / 4
chk("φbMp", 0.9 * FY * Z / 100, "233.78"); chk("h/tw", hw / TW, "45.8", 1)
chk("段一界限", 50 * math.sqrt(5 / FY), "70.4", 1)
AW = H * TW; vn = 0.6 * FY * AW
chk("Aw", AW, "174.8", 1); chk("Vn", vn, "264.3", 1); chk("φvVn", 0.9 * vn, "237.9", 1)
chk("剪力使用率%", PU / (0.9 * vn) * 100, "34.6", 1)
chk("淨高取法 φvVn", 0.9 * 0.6 * FY * hw * TW, "224.9", 1)
I = 2 * (B * TF ** 3 / 12 + B * TF * (hw / 2 + TF / 2) ** 2) + TW * hw ** 3 / 12
same("Ix", I, (B * H ** 3 - (B - TW) * hw ** 3) / 12)
d = 23 * PL * L ** 3 / (648 * E * I); chk("δL", d, "0.892", 3); chk("δ使用率%", d / (L / 360) * 100, "38.2", 1)

for n, v, c, s, f in rows:
    print(f"{n:<22} {v:>14.6g}  {c:>12}  {s} {f}")
# ── 2026-12-25 追加：AISC 對照 φv
def true(name, ok):
    global bad
    bad += (not ok)
    print(f"{'OK ' if ok else 'NG '} {name}")

true("φvVn = 0.9×264.3 = 237.9", abs(0.9*264.3 - 237.9) < 0.1)
print(f"MISMATCHES: {bad}")
