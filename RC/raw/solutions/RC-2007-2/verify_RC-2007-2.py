#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_RC-2007-2.py — RC-2007-2 解析數值驗算（可重跑）

建立：2026-12-25（對應解析頁尾「修正日期：2026-12-25」；建築物混凝土結構設計規範 112 年版，Ec 依 §19.2.2.1(b)）
用法（知識庫根目錄）：python RC/raw/solutions/RC-2007-2/verify_RC-2007-2.py
由題目給定量重算解析公佈值，並確認數值字串出現在 RC-2007-2.md；最後印 MISMATCHES: n。
"""
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "RC-2007-2.md"), encoding="utf-8").read()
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


FC, ES = 280.0, 2.04e6; b, h, L = 30.0, 60.0, 800.0; A1 = A2 = 20.28; AP, DP = 8.55, 6.5
d1 = 60 - (4 + 1.27 + 1.27); d2 = d1 - (2.54 + 2.5); D = (d1 + d2) / 2
chk("d1", d1, "53.46"); chk("d2", d2, "48.42"); chk("d", D, "50.94")
WD = 2.4 * .3 * .6 * 10 + 1; W = (WD, WD + 4, WD + 20)
IG = b * h ** 3 / 12; MCR = 2 * math.sqrt(FC) * IG / 30; chk("Mcr", MCR / 1e5, "6.024", 3); chk("2/3Mcr", MCR / 1.5e5, "4.016", 3)


def run(k_ec, d1=d1, d2=d2, branson=False):
    EC = k_ec * math.sqrt(FC); n = ES / EC
    B = (n - 1) * AP + n * (A1 + A2); C = (n - 1) * AP * DP + n * (A1 * d1 + A2 * d2)
    kd = (-B + math.sqrt(B * B + 60 * C)) / 30
    I = b * kd ** 3 / 3 + (n - 1) * AP * (kd - DP) ** 2 + n * (A1 * (d1 - kd) ** 2 + A2 * (d2 - kd) ** 2)

    def ie(M):
        if branson: return IG if M <= MCR else (MCR / M) ** 3 * IG + (1 - (MCR / M) ** 3) * I
        return min(IG, I / (1 - (MCR / 1.5 / M) ** 2 * (1 - I / IG)))
    Ie = [ie(w * L * L / 8) for w in W]
    return EC, n, B, C, kd, I, Ie, [5 * w * L ** 4 / 384 / EC / i for w, i in zip(W, Ie)]


EC, n, B, C, kd, I, Ie, dl = run(12000)
chk("Ec", EC, "200,798", 0); chk("n", n, "10.159", 3); chk("一次項", B, "490.38"); chk("常數項", C, "21,499.7", 1)
chk("kd", kd, "24.89"); chk("Icr", I, "462,928", 0); chk("1-Icr/Ig", 1 - I / IG, "0.1427", 4)
for nm, v, c in zip(("IeD", "Ie0.2L", "IeL"), Ie, ("530,322", "482,924", "465,540")): chk(nm, v, c, 0)
for nm, v, c in zip(("㈠", "㈡總", "Δ(D+L)"), dl, ("0.266", "0.513", "1.445")): chk(nm, v, c, 3)
chk("㈡增", dl[1] - dl[0], "0.246", 3); chk("㈢", dl[2] - dl[0], "1.178", 3)
rp = AP / b / D; l1, l5 = 1.4 / (1 + 50 * rp), 2.0 / (1 + 50 * rp); chk("λ1", l1, "1.094", 3); chk("λ5", l5, "1.563", 3)
t1, t5 = dl[2] + l1 * dl[1], dl[2] + l5 * dl[1]; chk("㈣", t1, "2.01"); chk("㈤", t5, "2.25")
same("㈤ 另一寫法", t5, dl[1] * (1 + l5) + (dl[2] - dl[1]))
chk("直接法㈢", 5 * 20 * L ** 4 / 384 / EC / Ie[2], "1.141", 3)
br = run(12000, branson=True)[7]
for nm, v, c in (("B㈠", br[0], "0.262"), ("B㈡", br[1], "0.492"), ("B㈡增", br[1] - br[0], "0.230"), ("B㈢", br[2] - br[0], "1.185")): chk(nm, v, c, 3)
chk("B㈣", br[2] + l1 * br[1], "1.98"); chk("B㈤", br[2] + l5 * br[1], "2.21")
o = run(15000); od = o[7]
for nm, v, c in (("舊㈠", od[0], "0.218"), ("舊㈡", od[1], "0.460"), ("舊㈡增", od[1] - od[0], "0.242"), ("舊㈢", od[2] - od[0], "1.121")): chk(nm, v, c, 3)
chk("舊㈣", od[2] + l1 * od[1], "1.84"); chk("舊㈤", od[2] + l5 * od[1], "2.06")
chk("d=50", run(12000, 52.52, 47.48)[7][2], "1.51"); chk("d=52", run(12000, 54.52, 49.48)[7][2], "1.38")

for n, v, c, s, f in rows:
    print(f"{n:<22} {v:>14.6g}  {c:>12}  {s} {f}")
print(f"MISMATCHES: {bad}")
