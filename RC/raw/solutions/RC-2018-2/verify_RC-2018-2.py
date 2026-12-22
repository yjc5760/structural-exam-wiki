#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_RC-2018-2.py — RC-2018-2 解析數值驗算（可重跑）

建立：2026-12-22（依建築物混凝土結構設計規範 112 年版）
用法（知識庫根目錄）：python RC/raw/solutions/RC-2018-2/verify_RC-2018-2.py
由題目給定量重算解析公佈值，並確認數值字串出現在 RC-2018-2.md；最後印 MISMATCHES: n。
"""
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "RC-2018-2.md"), encoding="utf-8").read()
rows, bad = [], 0


def chk(name, val, claim, nd=2):
    """val 四捨五入到 nd 位要等於 claim，且 claim 字串確實出現在解析中。"""
    global bad
    ok = abs(val - float(claim.replace(",", ""))) <= 0.5 * 10 ** (-nd) * 1.02 + 1e-9
    found = claim in MD or claim.replace(",", "{,}") in MD
    bad += not (ok and found)
    rows.append((name, val, claim, "OK" if ok else "數值不符", "" if found else "解析中找不到此字串"))


FC, FY = 280.0, 4200.0
AS = 8 * 6.47; T = 1.25 * FY * AS; a = T / (0.85 * FC * 50); M = T * (43 - a / 2); V = M / 380; r = math.sqrt(FC)
chk("As", AS, "51.76"); chk("T", T, "271,740", 0); chk("a", a, "22.84"); chk("Mpr", M / 1e5, "85.82")
chk("Vj", (T - V) / 1e3, "249.2", 1); chk("φVn γ3.2", 0.85 * 3.2 * r * 2500 / 1e3, "113.8", 1)
chk("比值", (T - V) / (0.85 * 3.2 * r * 2500), "2.19"); chk("屋頂 γ2.1", 0.85 * 2.1 * r * 2500 / 1e3, "74.7", 1)

for n, v, c, s, f in rows:
    print(f"{n:<34}{v:>16.5f}  {c:>12}  {s} {f}")
print(f"MISMATCHES: {bad}")
raise SystemExit(1 if bad else 0)
