#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SS-2026-3.py — SS-2026-3 解析數值驗算（可重跑）

建立：2026-11-29（對應解析 SS-2026-3.md 初版，解析完成日 2026-11-29）
用法（知識庫根目錄）：python SS/raw/solutions/SS-2026-3/verify_SS-2026-3.py

由題目正本給定量（斷面性質表照用）重算解析裡的每個數值，並確認字串出現在 SS-2026-3.md；最後印 MISMATCHES: n。
規範：鋼結構極限設計法規範（99 年版）表 4.5-1、6.2、7.2、7.3、8.2。
"""
import math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "SS-2026-3.md"), encoding="utf-8").read()

# ── 題目正本給定 ──
d, bf, tw, tf = 48.8, 30.0, 1.1, 1.8
FY, E, G = 3.3, 2040.0, 785.0
L, QU, PU = 600.0, 10.0, 120.0
rx, ry, A = 20.8, 7.14, 159.0
Sx, Ix, Zx = 2820.0, 68900.0, 3130.0
X1, X2 = 155.0, 1.30
KX = KY = 1.0
FR = 0.7
PHI_C, PHI_B, PHI_V = 0.85, 0.90, 0.90

rows, bad = [], 0
def chk(name, val, claim, nd=2, in_md=True):
    global bad
    ok = abs(val - float(claim.replace("{,}", "").replace(",", ""))) <= 0.5 * 10 ** (-nd) + 1e-9
    found = (claim in MD) if in_md else True
    if not (ok and found):
        bad += 1
    rows.append((name, val, claim, "OK" if ok else "數值不符", "" if found else "解析中找不到此字串"))

sq = math.sqrt(FY)
# 1. 需求
Mnt = QU * (L / 100) ** 2 / 8                    # tf·m
chk("Mnt", Mnt, "45", 0); chk("Vu", QU * L / 100 / 2, "30", 0)
# 2. 柱強度
KLx, KLy = KX * L / rx, KY * L / ry
chk("KxL/rx", KLx, "28.85"); chk("KyL/ry", KLy, "84.03")
lc = KLy / math.pi * math.sqrt(FY / E)
Fcr = FY * 0.658 ** (lc ** 2)
Pn = A * Fcr; phiPn = PHI_C * Pn
chk("λc", lc, "1.0758", 4); chk("λc²", lc ** 2, "1.1574", 4); chk("0.658^", 0.658 ** (lc ** 2), "0.6160", 4)
chk("Fcr", Fcr, "2.033", 3); chk("Pn", Pn, "323.24"); chk("φcPn", phiPn, "274.75")
r1 = PU / phiPn
chk("Pu/φcPn", r1, "0.4368", 4)
# 3. 寬厚比
Py = A * FY; phiPy = PHI_B * Py; rr = PU / phiPy
chk("b/t", bf / 2 / tf, "8.33"); chk("翼板 λp", 17 / sq, "9.36"); chk("翼板 λr", 37 / math.sqrt(FY - FR), "22.95")
chk("Py", Py, "524.70"); chk("φbPy", phiPy, "472.23"); chk("Pu/φbPy", rr, "0.2541", 4)
lpw = max(51 / sq * (2.33 - rr), 68 / sq)
chk("51/√Fy(2.33-r)", 51 / sq * (2.33 - rr), "58.28"); chk("68/√Fy", 68 / sq, "37.43"); chk("腹板 λp", lpw, "58.28")
h = d - 2 * tf
chk("h", h, "45.2", 1); chk("h/tw", h / tw, "41.09")
# 4. 撓曲強度（7.2）
Lp = 80 * ry / sq; FL = FY - FR
Lr = ry * X1 / FL * math.sqrt(1 + math.sqrt(1 + X2 * FL ** 2))
chk("Lp", Lp, "314.44"); chk("FL", FL, "2.6", 1); chk("Lr", Lr, "864.88")
chk("√(1+X2FL²)", math.sqrt(1 + X2 * FL ** 2), "3.1286", 4)
Mp = FY * Zx; Mr = FL * Sx
chk("Mp", Mp, "10{,}329", 0); chk("Mr", Mr, "7{,}332", 0)
frac = (L - Lp) / (Lr - Lp)
chk("(Lb-Lp)/(Lr-Lp)", frac, "0.5188", 4); chk("(Mp-Mr)·frac", (Mp - Mr) * frac, "1{,}554.8", 1)
Cb = 1.0
Mn = min(Cb * (Mp - (Mp - Mr) * frac), Mp)
phiMn = PHI_B * Mn
chk("Mn", Mn, "8{,}774.2", 1); chk("φbMn", phiMn, "7{,}896.8", 1); chk("φbMn tf·m", phiMn / 100, "78.97")
# 5. 二階放大（8.2）
lcx = KLx / math.pi * math.sqrt(FY / E)
Pe1 = A * FY / lcx ** 2
chk("λcx", lcx, "0.3693", 4); chk("Pe1", Pe1, "3{,}847.3", 1)
Cm = 1.0
B1 = max(Cm / (1 - PU / Pe1), 1.0)
Mux = B1 * Mnt * 100
chk("Pu/Pe1", PU / Pe1, "0.0312", 4); chk("B1", B1, "1.032", 3); chk("Mux", Mux, "4{,}644.9", 1); chk("Mux tf·m", Mux / 100, "46.45")
# 6. 互制（8.2-1a）
r2 = Mux / phiMn
chk("Mux/φbMn", r2, "0.5882", 4); chk("8/9·", 8 / 9 * r2, "0.5228", 4)
IR = r1 + 8 / 9 * r2
chk("互制比", IR, "0.960", 3)
# 7. 剪力（7.3）
Aw = d * tw; lim = 50 * math.sqrt(5 / FY)
chk("Aw", Aw, "53.68"); chk("50√(kv/Fy)", lim, "61.55")
Vn = 0.6 * FY * Aw
chk("Vn", Vn, "106.29"); chk("φvVn", PHI_V * Vn, "95.66")
# 8. §5 對照：考卷 Cb 式
MA = QU * 1.5 * 4.5 / 2
CbE = 12.5 * Mnt / (2.5 * Mnt + 3 * MA + 4 * Mnt + 3 * MA)
chk("MA=MC", MA, "33.75"); chk("Cb 考卷式", CbE, "1.136", 3)
MnE = min(CbE * (Mp - (Mp - Mr) * frac), Mp); phiMnE = PHI_B * MnE
chk("Mn(Cb 1.136)", MnE, "9,970.7", 1); chk("φbMn(Cb)", phiMnE, "8,973.6", 1)
IRE = r1 + 8 / 9 * Mux / phiMnE
chk("互制比(Cb)", IRE, "0.897", 3)
Pe1E = math.pi ** 2 * E * Ix / (KX * L) ** 2
chk("Pe1 π²EI/L²", Pe1E, "3,853.4", 1); chk("B1(π²EI)", 1 / (1 - PU / Pe1E), "1.032", 3)
# 9. §5 對照：腹板均勻受壓（有效寬度觀念）
chk("68/√Fcr", 68 / math.sqrt(Fcr), "47.69")
# 2026-12-23：附錄 1 第 2 款，f = φcFcr
chk("f = φcFcr", PHI_C * Fcr, "1.728", 3); chk("68/√f", 68 / math.sqrt(PHI_C * Fcr), "51.73"); chk("翼板受壓 λr", 25 / sq, "13.76")
assert h / tw < 68 / math.sqrt(PHI_C * Fcr) and bf / 2 / tf < 25 / sq
chk("Mp/My", Zx / Sx, "1.11")

# 10. 陷阱段的數字
lcx_ = KLx / math.pi * math.sqrt(FY / E)
PnX = A * FY * 0.658 ** (lcx_ ** 2)
chk("強軸 Pn（誤用）", PnX, "495.59"); chk("高估 %", (PnX / Pn - 1) * 100, "53", 0, in_md=False)
Pe1y = A * FY / lc ** 2
chk("弱軸 Pe1（誤用）", Pe1y, "453.34"); chk("弱軸 B1（誤用）", 1 / (1 - PU / Pe1y), "1.360", 3)
chk("Mn/Mp %", Mn / Mp * 100, "84.95")

print(f"{'項目':<22}{'重算':>12}  解析值      結果")
for n, v, c, r, f in rows:
    print(f"{n:<22}{v:>12.4f}  {c:<10}  {r} {f}")
print(f"\n互制比 = {IR:.4f}（Cb = 1.0）；考卷 Cb 式 {IRE:.4f}")
print(f"MISMATCHES: {bad}")
sys.exit(1 if bad else 0)
