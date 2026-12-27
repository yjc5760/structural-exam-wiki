#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_RC-2007-1.py — RC-2007-1 解析數值驗算（可重跑）

建立：2026-12-22（依建築物混凝土結構設計規範 112 年版）
用法（知識庫根目錄）：python RC/raw/solutions/RC-2007-1/verify_RC-2007-1.py
由題目給定量重算解析公佈值，並確認數值字串出現在 RC-2007-1.md；最後印 MISMATCHES: n。
"""
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "RC-2007-1.md"), encoding="utf-8").read()
rows, bad = [], 0


def chk(name, val, claim, nd=2):
    """val 四捨五入到 nd 位要等於 claim，且 claim 字串確實出現在解析中。"""
    global bad
    ok = abs(val - float(claim.replace(",", ""))) <= 0.5 * 10 ** (-nd) * 1.02 + 1e-9
    found = claim in MD or claim.replace(",", "{,}") in MD
    bad += not (ok and found)
    rows.append((name, val, claim, "OK" if ok else "數值不符", "" if found else "解析中找不到此字串"))


FC, FY, MU, BW, HF, L, D = 280.0, 4200.0, 70.4e5, 30.0, 12.0, 600.0, 53.5
AB, DB = 6.469, 2.87
B = BW + 2 * min(8 * HF, (L - BW) / 2, L / 8)                  # 表 6.3.2.1
def req(b, d=D):
    q = 0.85 * FC * b; a = d - math.sqrt(d * d - 2 * MU / 0.9 / q); return a, q * a / FY
def cap(As, d, b=B):
    a = As * FY / (0.85 * FC * b); return a, 0.9 * As * FY * (d - a / 2) / 1e5
a, As = req(B); c = a / 0.85
chk("b", B, "180", 0); chk("a", a, "3.53"); chk("As", As, "36.0", 1); chk("c", c, "4.15"); chk("εt", 0.003 * (D - c) / c, "0.0357", 4)
chk("根數", As / AB, "5.56")
chk("舊式 As（b=150）", req(150)[1], "36.3", 1)
dact = lambda g: 60 - (4 + 1.0 + DB / 2 + (DB + g) / 2)     # 兩排 3+3 重心
A6 = 6 * AB
chk("d（層距 db）", dact(DB), "50.70"); chk("As 實配", A6, "38.81")
aa, pm = cap(A6, 50.69); chk("a 實配", aa, "3.805", 3); chk("φMn", pm, "71.6", 1)
for g, cl in ((2.5, "71.86"), (DB, "71.59"), (3.5, "71.12"), (4.0, "70.76"), (4.5, "70.39")): chk(f"φMn 層距 {g}", cap(A6, dact(g))[1], cl)
chk("7-D29 φMn", cap(7 * AB, 49.47)[1], "80.9", 1); chk("εt 實配（dt）", 0.003 * (53.56 * 0.85 / aa - 1), "0.0329", 4); chk("As,min", 14 / 4200 * 30 * 50.69, "5.07")

for n, v, c, s, f in rows:
    print(f"{n:<34}{v:>16.5f}  {c:>12}  {s} {f}")
print(f"MISMATCHES: {bad}")
raise SystemExit(1 if bad else 0)
