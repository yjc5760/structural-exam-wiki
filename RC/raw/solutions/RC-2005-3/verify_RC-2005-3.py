#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_RC-2005-3.py — RC-2005-3 解析數值驗算（可重跑）

建立：2026-12-22（依建築物混凝土結構設計規範 112 年版）
用法（知識庫根目錄）：python RC/raw/solutions/RC-2005-3/verify_RC-2005-3.py
由題目給定量重算解析公佈值，並確認數值字串出現在 RC-2005-3.md；最後印 MISMATCHES: n。
"""
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "RC-2005-3.md"), encoding="utf-8").read()
rows, bad = [], 0


def chk(name, val, claim, nd=2):
    """val 四捨五入到 nd 位要等於 claim，且 claim 字串確實出現在解析中。"""
    global bad
    ok = abs(val - float(claim.replace(",", ""))) <= 0.5 * 10 ** (-nd) * 1.02 + 1e-9
    found = claim in MD or claim.replace(",", "{,}") in MD
    bad += not (ok and found)
    rows.append((name, val, claim, "OK" if ok else "數值不符", "" if found else "解析中找不到此字串"))


FC, FY, AS, BW, D, H = 280.0, 4200.0, 30.42, 60.0, 70.0, 365.0
T = 1.25 * AS * FY; a = T / (0.85 * FC * BW); MPR = T * (D - a / 2)
chk("T", T, "159,705", 0); chk("a", a, "11.18"); chk("Mpr", MPR / 1e5, "102.86")
V = MPR / H; VJ = T - V
chk("Vcol", V / 1e3, "28.18"); chk("Vjh", VJ / 1e3, "131.5", 1)
Aj = (60 + 2 * min(60 / 4, 0)) * 60; r = math.sqrt(FC)
chk("Aj", Aj, "3,600", 0)
for g, c in ((3.2, "163,851"),): chk(f"φVn γ{g}", 0.85 * g * r * Aj, c, 0)
chk("φVn 屋頂 γ2.1", 0.85 * 2.1 * r * Aj / 1e3, "107.5", 1)
chk("φVn 四面 γ5.3", 0.85 * 5.3 * r * Aj / 1e3, "271.4", 1); chk("φVn 三面 γ3.9", 0.85 * 3.9 * r * Aj / 1e3, "199.7", 1)
chk("利用率", VJ / (0.85 * 3.2 * r * Aj), "0.80")
# 對照：不計超強
T0 = AS * FY; m0 = T0 * (D - T0 / (0.85 * FC * BW) / 2)
chk("Mn(fy)", m0 / 1e5, "83.72"); chk("Vjh(fy)", (T0 - m0 / H) / 1e3, "104.8", 1)

for n, v, c, s, f in rows:
    print(f"{n:<34}{v:>16.5f}  {c:>12}  {s} {f}")
print(f"MISMATCHES: {bad}")
raise SystemExit(1 if bad else 0)
