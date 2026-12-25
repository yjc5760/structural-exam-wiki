#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_RC-2011-3.py — RC-2011-3 解析數值驗算（可重跑）

建立：2026-12-25（對應解析頁尾「修正日期：2026-12-25」；建築物混凝土結構設計規範 112 年版，Ec 依 §19.2.2.1(b)）
用法（知識庫根目錄）：python RC/raw/solutions/RC-2011-3/verify_RC-2011-3.py
由題目給定量重算解析公佈值，並確認數值字串出現在 RC-2011-3.md；最後印 MISMATCHES: n。
"""
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "RC-2011-3.md"), encoding="utf-8").read()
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


FC, FY, ES = 350.0, 4200.0, 2.04e6; b, h, dp, d = 40.0, 60.0, 6.0, 54.0; AS = 3 * 8.143; EY = FY / ES; b1 = 0.80
CS = AS * (FY - 0.85 * FC); T = AS * FY; q = 0.85 * FC * b1 * b
cb = 0.003 / (0.003 + EY) * d; Pb = q * cb + CS - T; chk("cb", cb, "32.02"); chk("Pb", Pb / 1e3, "297.6", 1)
P = 0.9 * Pb; c = (P - CS + T) / q; a = b1 * c; et = 0.003 * (d - c) / c; phi = 0.65 + 0.25 * (et - 0.002) / 0.003
Mn = (q * c * (h / 2 - a / 2) + CS * 24 + T * 24) / 1e5
chk("c", c, "28.90"); chk("εt", et, "0.002606", 6); chk("φ", phi, "0.7005", 4); chk("Mn", Mn, "98.24"); chk("φMn", phi * Mn, "68.82")
N = P / 1.3; cu = (N - CS + T) / q; pu = 0.003 / cu; chk("N", N / 1e3, "206.0", 1); chk("c*", cu, "22.40", 2); chk("φu×1e4", pu * 1e4, "1.339", 3)


def kd(k_ec, sub=True):
    EC = k_ec * math.sqrt(FC); s = EC if sub else 0
    A = 0.5 * EC * EY * b; B = AS * (ES - s) * EY; R = N + T
    k = (-(B + R) + math.sqrt((B + R) ** 2 + 4 * A * (B * dp + R * d))) / 2 / A
    return EC, A, B, k, solve(lambda x: A * x * x + B * (x - dp) - R * (d - x), 7, 53)


EC, A, B, k, k2 = kd(12000); py = EY / (d - k)
chk("Ec", EC, "224,499", 0); chk("係數1", A, "9,244", 0); chk("係數2", B, "91,311", 0); chk("k", k, "26.64"); same("k 求根", k, k2)
chk("φy×1e5", py * 1e5, "7.525", 3); chk("μφ", pu / py, "1.78"); chk("εc", py * k, "0.00200", 5)
Cc, C1 = 0.5 * b * k * k * EC * py, AS * (ES - EC) * py * (k - dp)
chk("Cc^y", Cc, "239,751", 0); chk("Cs^y", C1, "68,877", 0); chk("合力", Cc + C1 - T, "206,026", 0)
chk("μφ 不扣", pu * (d - kd(12000, False)[3]) / EY, "1.80"); chk("μφ 混用軸力", 0.003 / c / py, "1.38")
k0 = kd(15000)[3]; chk("舊 k", k0, "25.05"); chk("舊 μφ", pu * (d - k0) / EY, "1.88")

for n, v, c, s, f in rows:
    print(f"{n:<22} {v:>14.6g}  {c:>12}  {s} {f}")
print(f"MISMATCHES: {bad}")
