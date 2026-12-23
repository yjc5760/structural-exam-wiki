#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SS-2026-2.py — SS-2026-2 解析數值驗算（可重跑）

建立：2026-11-29（對應解析 SS-2026-2.md 初版，解析完成日 2026-11-29）
用法（知識庫根目錄）：python SS/raw/solutions/SS-2026-2/verify_SS-2026-2.py

由題目正本給定量重算解析裡的每個數值，與解析寫出的數值比對，並確認字串出現在 SS-2026-2.md；最後印 MISMATCHES: n。
規範：鋼結構極限設計法規範（99 年版）4.4、4.5（表 4.5-1）、4.8、6.2。
"""
import math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "SS-2026-2.md"), encoding="utf-8").read()

d, bf, tw, tf = 25.0, 25.0, 0.9, 1.4        # cm
FY, E = 3.3, 2040.0                         # tf/cm²
L = 400.0                                   # cm
PHI_C = 0.85

rows, bad = [], 0
def chk(name, val, claim, nd=2, in_md=True):
    global bad
    ok = abs(val - float(claim.replace("{,}", "").replace(",", ""))) <= 0.5 * 10 ** (-nd) + 1e-9
    found = (claim in MD) if in_md else True
    if not (ok and found):
        bad += 1
    rows.append((name, val, claim, "OK" if ok else "數值不符", "" if found else "解析中找不到此字串"))

def bisect(f, a, b):
    fa = f(a)
    for _ in range(200):
        m = (a + b) / 2; fm = f(m)
        if (fm < 0) == (fa < 0): a, fa = m, fm
        else: b = m
    return (a + b) / 2

def column(KLr):
    lc = KLr / math.pi * math.sqrt(FY / E)
    Fcr = FY * 0.658 ** (lc ** 2) if lc <= 1.5 else 0.877 / lc ** 2 * FY
    return lc, Fcr, A * Fcr, PHI_C * A * Fcr

# 1. 斷面性質（板件計算，不計圓角）
A = 2 * bf * tf + (d - 2 * tf) * tw
Ix = (bf * d ** 3 - (bf - tw) * (d - 2 * tf) ** 3) / 12
Iy = (2 * tf * bf ** 3 + (d - 2 * tf) * tw ** 3) / 12
rx, ry = math.sqrt(Ix / A), math.sqrt(Iy / A)
chk("A", A, "89.98"); chk("Ix", Ix, "10{,}578.8", 1); chk("Iy", Iy, "3{,}647.2", 1)
chk("rx", rx, "10.84"); chk("ry", ry, "6.37"); chk("rx 3 位", rx, "10.843", 3); chk("ry 3 位", ry, "6.367", 3)
chk("Iy 翼板項", 2 * tf * bf ** 3 / 12, "3{,}645.8", 1); chk("Iy 腹板項", (d - 2 * tf) * tw ** 3 / 12, "1.3", 1)
# 2. 寬厚比
sq = math.sqrt(FY)
chk("b/t", bf / 2 / tf, "8.93"); chk("翼板 λr", 25 / sq, "13.76"); chk("翼板 λp", 16 / sq, "8.81")
chk("h/tw", (d - 2 * tf) / tw, "24.67"); chk("腹板 λr", 68 / sq, "37.43"); chk("h 扣圓角 h/tw", 19.6 / tw, "21.78")
chk("h", d - 2 * tf, "22.2", 1)
# 3. 主線：SSRC 建議值 Ky = 0.65（弱軸、有斜撐）、Kx = 1.2（強軸、可側移）
KLy, KLx = 0.65 * L / ry, 1.2 * L / rx
chk("Ky L", 0.65 * L, "260", 0); chk("Kx L", 1.2 * L, "480", 0)
chk("KyL/ry", KLy, "40.84"); chk("KxL/rx", KLx, "44.27")
lc, Fcr, Pn, phiPn = column(max(KLy, KLx))
chk("√(Fy/E)", math.sqrt(FY / E), "0.04022", 5)
chk("λc", lc, "0.5667", 4); chk("λc²", lc ** 2, "0.3212", 4); chk("0.658^λc²", 0.658 ** (lc ** 2), "0.8742", 4)
chk("Fcr", Fcr, "2.885", 3); chk("Pn", Pn, "259.58"); chk("φcPn", phiPn, "220.64")
chk("exp 形式 Fcr", FY * math.exp(-0.419 * lc ** 2), "2.884", 3)
chk("弱軸 λc（對照）", column(KLy)[0], "0.5228", 4); chk("弱軸 φcPn（對照）", column(KLy)[3], "225.11")
# 4. 對照：理論值 0.5 / 1.0
a, b = 0.5 * L / ry, 1.0 * L / rx
chk("理論 弱軸", a, "31.41"); chk("理論 強軸", b, "36.89")
chk("理論 λc", column(max(a, b))[0], "0.4723", 4); chk("理論 φcPn", column(max(a, b))[3], "229.90")
# 5. 對照：對位圖（柱頂 G = 0、柱底 G = 1.0）
xs = bisect(lambda x: -6 / 1.0 - x / math.tan(x), 1.6, 3.1); Ks = math.pi / xs
xb = bisect(lambda x: 0.5 * (1 - x / math.tan(x)) + 2 * math.tan(x / 2) / x - 1, 3.2, 6.2); Kb = math.pi / xb
chk("對位圖 有側移 K", Ks, "1.16"); chk("對位圖 無側移 K", Kb, "0.63")
a, b = Kb * L / ry, Ks * L / rx
chk("對位圖 弱軸", a, "39.33"); chk("對位圖 強軸", b, "42.66")
chk("對位圖 φcPn", column(max(a, b))[3], "222.77")
# 6. 對照：規範 4.8(1) 有斜撐取 K = 1.0（未做分析）
a = 1.0 * L / ry
chk("K=1.0 弱軸", a, "62.83"); chk("K=1.0 λc", column(a)[0], "0.8044", 4)
chk("K=1.0 Fcr", column(a)[1], "2.517", 3); chk("K=1.0 φcPn", column(a)[3], "192.52")
# 7. 交界：Ky 多大時弱軸開始控制
chk("Ky 臨界", KLx * ry / L, "0.70")
chk("KL/r 上限", 200, "200", 0)
# 8. 2026-12-23 勘誤：表 4.5-1 其他列的翼板界限；型鋼表值路徑（CNS 1490／JIS G 3192，r = 13 mm）
chk("受撓翼板 λp", 17 / sq, "9.36"); chk("耐震翼板 λpd", 14 / sq, "7.71")
assert 14 / sq < 16 / sq < bf / 2 / tf < 17 / sq < 25 / sq
chk("表值 KxL/rx", 1.2 * L / 10.8, "44.44")
_l = 1.2 * L / 10.8 / math.pi * math.sqrt(FY / E)
chk("表值 φcPn", PHI_C * 91.43 * FY * 0.658 ** (_l ** 2), "223.96")
assert 1.2 * L / 10.8 > 0.65 * L / 6.32

print(f"{'項目':<22}{'重算':>12}  解析值      結果")
for n, v, c, r, f in rows:
    print(f"{n:<22}{v:>12.4f}  {c:<10}  {r} {f}")
print(f"\n主線：KxL/rx = {KLx:.2f} 控制；φcPn = {phiPn:.2f} tf")
print(f"MISMATCHES: {bad}")
sys.exit(1 if bad else 0)
