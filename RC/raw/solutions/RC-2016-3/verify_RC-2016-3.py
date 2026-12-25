#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_RC-2016-3.py — RC-2016-3 解析數值驗算（可重跑）

建立：2026-12-25（對應解析頁尾「修正日期：2026-12-25」；建築物混凝土結構設計規範 112 年版，Ec 依 §19.2.2.1(b)，考卷印的 15000√f'c 為舊式，只作對照）
用法（知識庫根目錄）：python RC/raw/solutions/RC-2016-3/verify_RC-2016-3.py
由題目給定量重算解析公佈值，並確認數值字串出現在 RC-2016-3.md；最後印 MISMATCHES: n。
"""
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "RC-2016-3.md"), encoding="utf-8").read()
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


b = h = 40.0; LU, K, FC, PU, M1, M2 = 800.0, 0.9, 280.0, 130e3, 35.0, 40.0
IG = b * h ** 3 / 12; kl = K * LU; r = 0.3 * h; CM = 0.6 - 0.4 * M1 / M2


def run(co, cm):
    EC = co * math.sqrt(FC); EI = 0.25 * EC * IG; Pc = math.pi ** 2 * EI / kl ** 2; q = PU / 0.75 / Pc; d0 = cm / (1 - q)
    return EC, EI, Pc, q, d0, max(1.0, d0) * M2


EC, EI, Pc, q, d, M = run(12000, CM)
chk("kl/r", kl / r, "60", 0); chk("界限（未套上限）", 34 + 12 * M1 / M2, "44.5", 1); chk("Cm", CM, "0.25"); chk("M2min", PU * (1.5 + 0.03 * h) / 1e5, "3.51")
chk("Ec", EC, "200,798", 0); chk("Ig", IG, "213,333", 0); chk("EI/1e10", EI / 1e10, "1.0709", 4); chk("Pc", Pc / 1e3, "203.9", 1); chk("0.75Pc", 0.75 * Pc / 1e3, "152.9", 1)
chk("Pu/0.75Pc", q, "0.8501", 4); chk("1-q", 1 - q, "0.1499", 4); chk("δns", d, "1.668", 3); chk("Mc", M, "66.7", 1)
same("Mc 閉合式", M, CM * M2 / (1 - PU * kl ** 2 / (0.75 * math.pi ** 2 * 0.25 * EC * IG)))
chk("δns=1 時 Pu", (1 - CM) * 0.75 * Pc / 1e3, "114.7", 1)
A = run(12000, 0.4); chk("Cm=0.4 δ", A[4], "2.669", 3); chk("Cm=0.4 M", A[5], "106.8", 1)
W = run(12000, 0.95); chk("Cm=0.95 δ", W[4], "6.34"); chk("Cm=0.95 M", W[5], "253.6", 1)
O = run(15000, CM); chk("舊式 Ec", O[0], "250,998", 0); chk("舊式 Pc", O[2] / 1e3, "254.9", 1); chk("舊式 q", O[3], "0.680", 3); chk("舊式 δ", O[4], "0.78"); chk("舊式 M", O[5], "40.0", 1)
P = run(15000, 0.4); chk("全照考卷 δ", P[4], "1.250", 3); chk("全照考卷 M", P[5], "50.0", 1)
if not d > 1.4: bad += 1; print("§6.2.5.3 結論不符")

for n, v, c, s, f in rows:
    print(f"{n:<22} {v:>14.6g}  {c:>12}  {s} {f}")
print(f"MISMATCHES: {bad}")
