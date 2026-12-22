#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_RC-2020-1.py — RC-2020-1 解析數值驗算（可重跑）

建立：2026-12-22（依建築物混凝土結構設計規範 112 年版）
用法（知識庫根目錄）：python RC/raw/solutions/RC-2020-1/verify_RC-2020-1.py
由題目給定量重算解析公佈值，並確認數值字串出現在 RC-2020-1.md；最後印 MISMATCHES: n。
"""
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "RC-2020-1.md"), encoding="utf-8").read()
rows, bad = [], 0


def chk(name, val, claim, nd=2):
    """val 四捨五入到 nd 位要等於 claim，且 claim 字串確實出現在解析中。"""
    global bad
    ok = abs(val - float(claim.replace(",", ""))) <= 0.5 * 10 ** (-nd) * 1.02 + 1e-9
    found = claim in MD or claim.replace(",", "{,}") in MD
    bad += not (ok and found)
    rows.append((name, val, claim, "OK" if ok else "數值不符", "" if found else "解析中找不到此字串"))


FC, FY, MU, BW, HF, D, L, S = 210.0, 4200.0, 130e5, 50.0, 10.0, 64.0, 500.0, 400.0
def rect(b, d=D):
    k = FY / (0.85 * FC * b); As = (d - math.sqrt(d * d - 2 * k * MU / 0.9 / FY)) / k; return As, k * As
B = BW + 2 * min(8 * HF, (S - BW) / 2, L / 8)                  # 表 6.3.2.1
As, a = rect(B); c = a / 0.85
chk("be", B, "175", 0); chk("As", As, "57.17"); chk("a", a, "7.69"); chk("c", c, "9.04"); chk("εt", 0.003 * (D - c) / c, "0.01823", 5)
# 第二路徑：由 As 正向反算 φMn，中性軸以力平衡二分搜尋
lo, hi = 0.0, D
for _ in range(80):
    m = (lo + hi) / 2; x = 0.85 * m
    C = 0.85 * FC * (B * min(x, HF) + BW * max(0, x - HF)); lo, hi = (m, hi) if C < As * FY else (lo, m)
chk("c（二分搜尋）", m, "9.04"); chk("φMn", 0.9 * As * FY * (D - 0.85 * m / 2) / 1e5, "130", 0)
chk("As,min", max(0.8 * math.sqrt(FC), 14) / FY * BW * D, "10.67")
# §5 對照：考卷舊式 be = 125
r0, a0 = rect(125); chk("矩形試算 As", r0, "58.83"); chk("矩形試算 a", a0, "11.07")
CF = 0.85 * FC * 75 * HF; MNW = MU / 0.9 - CF * 59; k = FY / (0.85 * FC * BW)
ASW = (D - math.sqrt(D * D - 2 * k * MNW / FY)) / k
chk("Asf", CF / FY, "31.88"); chk("Asw", ASW, "27.04"); chk("As（舊式）", CF / FY + ASW, "58.92"); chk("a（舊式）", k * ASW, "12.72")
chk("誤讀 d=74", rect(B, 74)[0], "48.6", 1)

for n, v, c, s, f in rows:
    print(f"{n:<34}{v:>16.5f}  {c:>12}  {s} {f}")
print(f"MISMATCHES: {bad}")
raise SystemExit(1 if bad else 0)
