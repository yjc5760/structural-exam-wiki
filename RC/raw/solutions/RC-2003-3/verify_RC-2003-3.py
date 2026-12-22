#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_RC-2003-3.py — RC-2003-3 解析數值驗算（可重跑）

建立：2026-12-22（依建築物混凝土結構設計規範 112 年版）
用法（知識庫根目錄）：python RC/raw/solutions/RC-2003-3/verify_RC-2003-3.py
由題目給定量重算解析公佈值，並確認數值字串出現在 RC-2003-3.md；最後印 MISMATCHES: n。
"""
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "RC-2003-3.md"), encoding="utf-8").read()
rows, bad = [], 0


def chk(name, val, claim, nd=2):
    """val 四捨五入到 nd 位要等於 claim，且 claim 字串確實出現在解析中。"""
    global bad
    ok = abs(val - float(claim.replace(",", ""))) <= 0.5 * 10 ** (-nd) * 1.02 + 1e-9
    found = claim in MD or claim.replace(",", "{,}") in MD
    bad += not (ok and found)
    rows.append((name, val, claim, "OK" if ok else "數值不符", "" if found else "解析中找不到此字串"))


FC, FY = 280.0, 4200.0
T1, T2 = 1.25 * 11.48 * FY / 1e3, 1.25 * 5.74 * FY / 1e3
VCOL = 1.25 * (24 + 12) / 3.5
VU = T1 + T2 - VCOL
chk("T1", T1, "60.27"); chk("T2", T2, "30.14"); chk("Vcol", VCOL, "12.86"); chk("Vu", VU, "77.55")
# 第二路徑：d 由 Mn 反推，再算 Mpr
def mpr(As, Mn):
    a = As * FY / (0.85 * FC * 24); d = Mn * 1e5 / (As * FY) + a / 2
    T = 1.25 * As * FY; return T * (d - T / (0.85 * FC * 24) / 2) / 1e5, d
m1, d1 = mpr(11.48, 24); m2, _ = mpr(5.74, 12)
chk("d 反推", d1, "54.0", 1); chk("Mpr-", m1, "29.36"); chk("Mpr+", m2, "14.84")
chk("Vcol 精算", (m1 + m2) / 3.5, "12.63"); chk("Vu 精算", T1 + T2 - (m1 + m2) / 3.5, "77.78")
# §15.4.2.4 有效寬：兩側分開取小
h, bw, bc = 40.0, 24.0, 50.0
bj = min(bc, bw + min(h / 4, 0) + min(h / 4, bc - bw)); Aj = bj * h
chk("bj", bj, "34", 0); chk("Aj", Aj, "1,360", 0)
r = math.sqrt(FC)
chk("Vn γ5.3", 5.3 * r * Aj, "120,613", 0); chk("φVn", 0.85 * 5.3 * r * Aj / 1e3, "102.5", 1)
chk("Vu/φVn", VU / (0.85 * 5.3 * r * Aj / 1e3), "0.76"); chk("φVn γ3.9", 0.85 * 3.9 * r * Aj / 1e3, "75.4", 1)

for n, v, c, s, f in rows:
    print(f"{n:<34}{v:>16.5f}  {c:>12}  {s} {f}")
print(f"MISMATCHES: {bad}")
raise SystemExit(1 if bad else 0)
