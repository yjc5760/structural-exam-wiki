#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_RC-2009-2.py — RC-2009-2 解析數值驗算（可重跑）

建立：2026-12-25（對應解析頁尾「修正日期：2026-12-25」；建築物混凝土結構設計規範 112 年版，Ec 依 §19.2.2.1(b)，考卷印的 15000√f'c 為舊式，只作對照）
用法（知識庫根目錄）：python RC/raw/solutions/RC-2009-2/verify_RC-2009-2.py
由題目給定量重算解析公佈值，並確認數值字串出現在 RC-2009-2.md；最後印 MISMATCHES: n。
"""
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "RC-2009-2.md"), encoding="utf-8").read()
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


b, h, d, As, L, FC, FY, ES = 35.0, 60.0, 50.0, 10.13, 400.0, 210.0, 2800.0, 2.04e6
IG = b * h ** 3 / 12; MCR = 2 * math.sqrt(FC) * b * h * h / 6; EY = FY / ES


def run(co):
    EC = co * math.sqrt(FC); n = ES / EC; q = n * As
    kd = (-q + math.sqrt(q * q + 2 * b * q * d)) / b
    I = b * kd ** 3 / 3 + q * (d - kd) ** 2; My = As * FY * (d - kd / 3); P = My / L; lc = MCR / P
    d1 = P / EC / I * (L ** 3 - lc ** 3) / 3; d2 = P / EC / IG * lc ** 3 / 3
    return EC, n, q, kd, I, My, P, lc, d1, d2


EC, n, q, kd, I, My, P, lc, d1, d2 = run(12000)
chk("Ec", EC, "173,897", 0); chk("n", n, "11.73"); chk("nAs", q, "118.84"); chk("nAs·d", q * d, "5,942", 0); chk("kd", kd, "15.34"); chk("Icr", I, "184,873", 0)
chk("Icr 混凝土項", b * kd ** 3 / 3, "42,124", 0); chk("Icr 鋼筋項", q * (d - kd) ** 2, "142,749", 0)
chk("My", My, "1,273,153", 0); chk("My tf·m", My / 1e5, "12.73"); chk("Mcr", MCR, "608,638", 0); chk("P", P, "3,183", 0); chk("P tf", P / 1e3, "3.18")
chk("L-xcr", lc, "191.2", 1); chk("xcr", L - lc, "208.8", 1); chk("xcr/L", (L - lc) / L * 100, "52.2", 1)
chk("∫開裂段", (L ** 3 - lc ** 3) / 3, "19,002,596", 0); chk("∫未開裂段", lc ** 3 / 3, "2,330,738", 0)
chk("δ1", d1, "1.881", 3); chk("δ2", d2, "0.068", 3); chk("δ", d1 + d2, "1.95")
chk("εc×1e4", EY * kd / (d - kd) * 1e4, "6.08")
N = 200000; s = 0.0
for i in range(N):
    x = (i + 0.5) * L / N; M = P * x; s += M / EC / (I if M > MCR else IG) * x * L / N
same("δ 數值積分", d1 + d2, s, 1e-4)
w = (MCR / My) ** 3; Ie = w * IG + (1 - w) * I
chk("Branson Ie", Ie, "233,505", 0); chk("δ Branson", P * L ** 3 / 3 / EC / Ie, "1.67")
Ie2 = I / (1 - (2 / 3 * MCR / My) ** 2 * (1 - I / IG)); chk("現行 Ie", Ie2, "199,167", 0); chk("δ 現行 Ie", P * L ** 3 / 3 / EC / Ie2, "1.96")
chk("δ 全開裂", P * L ** 3 / 3 / EC / I, "2.11")
O = run(15000)
chk("舊式 Ec", O[0], "217,371", 0); chk("舊式 n", O[1], "9.38"); chk("舊式 kd", O[3], "14.0", 1); chk("舊式 Icr", O[4], "155,223", 0); chk("舊式 δ", O[8] + O[9], "1.87")

for n, v, c, s, f in rows:
    print(f"{n:<22} {v:>14.6g}  {c:>12}  {s} {f}")
print(f"MISMATCHES: {bad}")
