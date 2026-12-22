#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_RC-2012-4.py — RC-2012-4 解析數值驗算（可重跑）

建立：2026-12-22（依建築物混凝土結構設計規範 112 年版）
用法（知識庫根目錄）：python RC/raw/solutions/RC-2012-4/verify_RC-2012-4.py
由題目給定量重算解析公佈值，並確認數值字串出現在 RC-2012-4.md；最後印 MISMATCHES: n。
"""
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "RC-2012-4.md"), encoding="utf-8").read()
rows, bad = [], 0


def chk(name, val, claim, nd=2):
    """val 四捨五入到 nd 位要等於 claim，且 claim 字串確實出現在解析中。"""
    global bad
    ok = abs(val - float(claim.replace(",", ""))) <= 0.5 * 10 ** (-nd) * 1.02 + 1e-9
    found = claim in MD or claim.replace(",", "{,}") in MD
    bad += not (ok and found)
    rows.append((name, val, claim, "OK" if ok else "數值不符", "" if found else "解析中找不到此字串"))


FC, FY = 280.0, 4200.0
T1 = 1.25 * FY * 30.42; V = 75.52 / 3.0; VJ = T1 / 1e3 - V     # Mpr- = 75.52 tf·m 承 RC-2012-3
chk("T1", T1, "159,705", 0); chk("Vcol", V, "25.17"); chk("Vjh", VJ, "134.5", 1)
bj = min(60, 50 + 2 * min(60 / 4, 5)); Aj = bj * 60; r = math.sqrt(FC)
chk("bj", bj, "60", 0); chk("Aj", Aj, "3,600", 0)
chk("Vn", 3.2 * r * Aj, "192,766", 0); chk("φVn", 0.85 * 3.2 * r * Aj, "163,851", 0)
chk("利用率", VJ / (0.85 * 3.2 * r * Aj / 1e3), "0.821", 3); chk("屋頂 φVn", 0.85 * 2.1 * r * Aj / 1e3, "107.5", 1)
T2 = 1.25 * FY * 15.48 / 1e3; chk("反向 T", T2, "81.27"); chk("反向 Vjh", T2 - 41.11 / 3.0, "67.6", 1)

for n, v, c, s, f in rows:
    print(f"{n:<34}{v:>16.5f}  {c:>12}  {s} {f}")
print(f"MISMATCHES: {bad}")
raise SystemExit(1 if bad else 0)
