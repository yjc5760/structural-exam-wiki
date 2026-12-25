#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_RC-2011-2.py — RC-2011-2 解析數值驗算（可重跑）

建立：2026-12-25（對應解析頁尾「修正日期：2026-12-25」；建築物混凝土結構設計規範 112 年版，Ec 依 §19.2.2.1(b)）
用法（知識庫根目錄）：python RC/raw/solutions/RC-2011-2/verify_RC-2011-2.py
由題目給定量重算解析公佈值，並確認數值字串出現在 RC-2011-2.md；最後印 MISMATCHES: n。
"""
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "RC-2011-2.md"), encoding="utf-8").read()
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


FC, FY, ES = 350.0, 4200.0, 2.04e6; bf, hf, bw = 80.0, 10.0, 40.0; b1, EY = 0.80, FY / ES
EC = 12000 * math.sqrt(FC); chk("Ec", EC, "224,499", 0); chk("n", ES / EC, "9.087", 3)


def run(d, k_ec):
    n = ES / (k_ec * math.sqrt(FC)); cb = 6120 / (6120 + FY) * d; ab = b1 * cb
    Asb = 0.85 * FC * (bf * hf + bw * (ab - hf)) / FY; As = 0.9 * Asb
    a = round(hf + (As * FY / (0.85 * FC) - bf * hf) / bw, 2); cu = round(a / b1 + 1e-6, 2)  # 解析逐步取兩位小數
    et = 0.003 * (d - cu) / cu
    phi = 0.65 + 0.25 * (et - 0.002) / 0.003
    Mn = 0.85 * FC * (bw * a * (d - a / 2) + (bf - bw) * hf * (d - hf / 2)) / 1e5
    B = (n * As + (bf - bw) * hf) / bw; C = (n * As * d + (bf - bw) * hf * hf / 2) / bw
    x = -B + math.sqrt(B * B + 2 * C); py = EY / (d - x)
    x2 = solve(lambda z: bf * hf * (z - hf / 2) + bw * (z - hf) ** 2 / 2 - n * As * (d - z), hf, d)
    return cb, ab, Asb, As, a, cu, et, phi, Mn, x, x2, py, 0.003 / cu, 0.003 / cu / py


cb, ab, Asb, As, a, cu, et, phi, Mn, x, x2, py, pu, mu = run(100, 12000)
for nm, v, c, k in (("cb", cb, "59.30", 2), ("ab", ab, "47.44", 2), ("Asb", Asb, "162.75", 2), ("As", As, "146.48", 2), ("a", a, "41.70", 2),
                    ("εt", et, "0.002755", 6), ("φ", phi, "0.7129", 4), ("Mn", Mn, "505.8", 1), ("φMn", phi * Mn, "360.6", 1),
                    ("kyd", x, "49.61", 2), ("φy×1e5", py * 1e5, "4.086", 3), ("φu×1e5", pu * 1e5, "5.755", 3), ("μφ", mu, "1.41", 2)): chk(nm, v, c, k)
same("kyd 求根", x, x2)
o = run(100, 15000); chk("舊 kyd", o[9], "45.63"); chk("舊 μφ", o[13], "1.52")
w = run(90, 12000); chk("誤讀 d=90 kyd", w[9], "44.55"); chk("誤讀 d=90 μφ", w[13], "1.42")

for n, v, c, s, f in rows:
    print(f"{n:<22} {v:>14.6g}  {c:>12}  {s} {f}")
print(f"MISMATCHES: {bad}")
