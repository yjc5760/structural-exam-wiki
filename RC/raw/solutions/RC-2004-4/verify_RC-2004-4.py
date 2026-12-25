#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_RC-2004-4.py — RC-2004-4 解析數值驗算（可重跑）

建立：2026-12-25（對應解析頁尾「修正日期：2026-12-25」；建築物混凝土結構設計規範 112 年版，Ec 依 §19.2.2.1(b)，考卷印的 15000√f'c 為舊式，只作對照）
用法（知識庫根目錄）：python RC/raw/solutions/RC-2004-4/verify_RC-2004-4.py
由題目給定量重算解析公佈值，並確認數值字串出現在 RC-2004-4.md；最後印 MISMATCHES: n。
"""
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "RC-2004-4.md"), encoding="utf-8").read()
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


FC, PU, BD = 280.0, 400e3, 0.6


def axis(co, Mt, Mb, h, b, lu, r=None):
    """單曲率：現行慣例 M1/M2 取負。"""
    EC = co * math.sqrt(FC); M2, M1 = max(Mt, Mb), min(Mt, Mb); r = r or 0.3 * h
    EI = 0.4 * EC * b * h ** 3 / 12 / (1 + BD); Pc = math.pi ** 2 * EI / lu ** 2
    Cm = 0.6 + 0.4 * M1 / M2; q = PU / 0.75 / Pc; d = max(1.0, Cm / (1 - q))
    return EC, EI, Pc, Cm, q, d, d * M2, lu / r


EC, EI, Pc, Cm, q, d, M, sl = axis(12000, 24, 27.2, 50, 70, 530)
chk("Ec", EC, "200,798", 0); chk("EI/1e10", EI / 1e10, "3.660", 3); chk("Pc,x", Pc / 1e3, "1286.1", 1); chk("Cm", Cm, "0.953", 3)
chk("Pu/0.75Pc", q, "0.4147", 4); chk("δns,x", d, "1.628", 3); chk("Mux", M, "44.3", 1)
same("Mux 閉合式", M, Cm * 27.2 / (1 - PU * 530 ** 2 * 1.6 / (0.75 * math.pi ** 2 * 0.4 * EC * 70 * 50 ** 3 / 12)))
X6 = axis(12000, 24, 27.2, 50, 70, 600); Y6 = axis(12000, 31.2, 21.6, 70, 50, 600)
chk("ℓu600 X Pc", X6[2] / 1e3, "1003.5", 1); chk("ℓu600 X δ", X6[5], "2.034", 3); chk("ℓu600 X M", X6[6], "55.3", 1)
chk("ℓu600 Y Pc", Y6[2] / 1e3, "1966.9", 1); chk("ℓu600 Y δ", Y6[5], "1.203", 3); chk("ℓu600 Y M", Y6[6], "37.5", 1)
Yr = axis(12000, 31.2, 21.6, 70, 50, 530, 70 / math.sqrt(12)); chk("精確 r Y δ", Yr[5], "1.112", 3); chk("精確 r Y M", Yr[6], "34.7", 1)
if not d > 1.4: bad += 1; print("§6.2.5.3 結論不符")
O = axis(15000, 24, 27.2, 50, 70, 530)
chk("舊式 Ec", O[0], "250,998", 0); chk("舊式 Pc", O[2] / 1e3, "1607.6", 1); chk("舊式 δ", O[5], "1.426", 3); chk("舊式 M", O[6], "38.8", 1)

for n, v, c, s, f in rows:
    print(f"{n:<22} {v:>14.6g}  {c:>12}  {s} {f}")
print(f"MISMATCHES: {bad}")
