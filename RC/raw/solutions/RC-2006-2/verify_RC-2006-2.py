#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_RC-2006-2.py — RC-2006-2 解析數值驗算（可重跑）

建立：2026-12-25（對應解析頁尾「修正日期：2026-12-25」；建築物混凝土結構設計規範 112 年版，Ec 依 §19.2.2.1(b)）
用法（知識庫根目錄）：python RC/raw/solutions/RC-2006-2/verify_RC-2006-2.py
由題目給定量重算解析公佈值，並確認數值字串出現在 RC-2006-2.md；最後印 MISMATCHES: n。
"""
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "RC-2006-2.md"), encoding="utf-8").read()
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


b = h = 50.0; LU, K = 600.0, 0.9; FC, ES = 280.0, 2.04e6; PU, BD = 400e3, 0.3; M1, M2 = 15.0, 27.0
EC = 12000 * math.sqrt(FC); IG = b * h ** 3 / 12; r = 0.3 * h; kl = K * LU
chk("Ec", EC, "200,798", 0); chk("Ig", IG, "520,833", 0); chk("kl/r", kl / r, "36", 0); chk("界限", 34 + 12 * (-M1 / M2), "27.33")
CM = 0.6 - 0.4 * (-M1 / M2); chk("Cm", CM, "0.822", 3); chk("M2min", PU * (1.5 + 0.03 * h) / 1e5, "12.0", 1)


def mag(EI):
    Pc = math.pi ** 2 * EI / kl ** 2; return Pc, max(1.0, CM / (1 - PU / (0.75 * Pc)))


EI = 0.4 * EC * IG / (1 + BD); Pc, d = mag(EI)
chk("EI/1e10", EI / 1e10, "3.218", 3); chk("Pc", Pc / 1e3, "1,089", 0); chk("0.75Pc", 0.75 * Pc / 1e3, "816.9", 1)
chk("Pu/0.75Pc", PU / 0.75 / Pc, "0.4897", 4); chk("δns", d, "1.611", 3); chk("Mc", d * M2, "43.5", 1)
same("Mc 閉合式", d * M2, CM * M2 / (1 - PU * kl ** 2 * (1 + BD) / (0.75 * math.pi ** 2 * 0.4 * EC * IG)))
ISE = 6 * 8.14 * 18 ** 2; EI2 = (0.2 * EC * IG + ES * ISE) / (1 + BD); Pc2, d2 = mag(EI2)
chk("Ise", ISE, "15,824", 0); chk("EI 精確/1e10", EI2 / 1e10, "4.092", 3); chk("Pc 精確", Pc2 / 1e3, "1,385", 0)
chk("δns 精確", d2, "1.337", 3); chk("Mc 精確", d2 * M2, "36.1", 1)
if not (d > 1.4 > d2): bad += 1; print("§6.2.5.3 結論不符")
EC = 15000 * math.sqrt(FC); Pc0, d0 = mag(0.4 * EC * IG / (1 + BD))
chk("舊 Pc", Pc0 / 1e3, "1,361", 0); chk("舊 δns", d0, "1.352", 3); chk("舊 Mc", d0 * M2, "36.5", 1)

for n, v, c, s, f in rows:
    print(f"{n:<22} {v:>14.6g}  {c:>12}  {s} {f}")
print(f"MISMATCHES: {bad}")
