#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_RC-2023-1.py — RC-2023-1 解析數值驗算（可重跑）

建立：2026-12-25（對應解析頁尾「修正日期：2026-12-25」；建築物混凝土結構設計規範 112 年版，Ec 依 §19.2.2.1(b)）
用法（知識庫根目錄）：python RC/raw/solutions/RC-2023-1/verify_RC-2023-1.py
由題目給定量重算解析公佈值，並確認數值字串出現在 RC-2023-1.md；最後印 MISMATCHES: n。
"""
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "RC-2023-1.md"), encoding="utf-8").read()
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


b, d, AS, FY, ES = 40.0, 53.0, 4 * 5.07, 4200.0, 2.04e6; EY = FY / ES; rho = AS / b / d; chk("ρ×1e3", rho * 1e3, "9.566", 3)


def run(fc, k_ec):
    n = ES / k_ec / math.sqrt(fc); nr = n * rho; k = -nr + math.sqrt(nr * nr + 2 * nr)
    k2 = solve(lambda x: b * x * x / 2 - n * AS * (d - x), 1, 52) / d
    c = AS * FY / (0.85 * fc * b) / 0.85; py = EY / d / (1 - k); return n, k, k2, py, c, 0.003 / c, 0.003 / c / py


r1, r2 = run(210, 12000), run(280, 12000)
for r, w in ((r1, ("11.73", "0.3746", "6.212", "14.03", "2.138", "3.44")), (r2, ("10.16", "0.3543", "6.016", "10.53", "2.850", "4.74"))):
    chk("n", r[0], w[0]); chk("ky", r[1], w[1], 4); same("ky 求根", r[1], r[2]); chk("φy×1e5", r[3] * 1e5, w[2], 3)
    chk("cu", r[4], w[3]); chk("φu×1e4", r[5] * 1e4, w[4], 3); chk("μφ", r[6], w[5])
chk("比值", r2[6] / r1[6], "1.38")
o1, o2 = run(210, 15000), run(280, 15000); chk("舊 μ210", o1[6], "3.61"); chk("舊 μ280", o2[6], "4.96"); chk("舊比值", o2[6] / o1[6], "1.37")

for n, v, c, s, f in rows:
    print(f"{n:<22} {v:>14.6g}  {c:>12}  {s} {f}")
print(f"MISMATCHES: {bad}")
