#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SS-2026-1.py — SS-2026-1 解析數值驗算（可重跑）

建立：2026-11-29（對應解析 SS-2026-1.md 初版，解析完成日 2026-11-29）
用法（知識庫根目錄）：python SS/raw/solutions/SS-2026-1/verify_SS-2026-1.py

做法：由題目正本 SS-2026-1-problem.md 的給定量重算解析裡的每個數值，
      與解析寫出的數值逐一比對，並確認該數值字串確實出現在 SS-2026-1.md；最後印 MISMATCHES: n。
規範：鋼結構極限設計法規範（99 年版）2.2、4.2、4.3、5.2、10.3.8（表 10.3-5）、10.3.11、10.4。
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "SS-2026-1.md"), encoding="utf-8").read()

# ── 題目正本給定量 ──
D_, BF, TW, TF = 25.0, 25.0, 0.9, 1.4      # cm，RH250×250×9×14
FY, FU = 3.3, 5.0                          # tf/cm²
DL, LL, EQ = 100.0, 60.0, 120.0            # tf
E_END, PITCH, NSP = 4.0, 6.0, 3            # cm：40、3@60
E_TIP, GAGE = 6.0, 13.0                    # cm：60、130
# ── 本解取值（考卷未給）──
D_HOLE = 2.15                              # M20 標準孔（表 10.3-5）
W_HOLE = D_HOLE + 0.15                     # 4.2：標稱孔徑 + 1.5 mm
N_HOLE = 4                                 # 一個橫斷面上的孔數（每片翼板 2 個）
U_TAB = 0.90                               # 4.3(1)
PHI_Y, PHI_U, PHI_BS = 0.90, 0.75, 0.75

rows, bad = [], 0
def chk(name, val, claim, nd=2, in_md=True):
    """val：程式重算值；claim：解析寫出的字串"""
    global bad
    ok = abs(val - float(claim.replace(",", ""))) <= 0.5 * 10 ** (-nd) + 1e-9
    found = (claim in MD) if in_md else True
    if not (ok and found):
        bad += 1
    rows.append((name, val, claim, "OK" if ok else "數值不符", "" if found else "解析中找不到此字串"))

# 1. 斷面積（板件計算，不計圓角）＋雙路徑
Ag = 2 * BF * TF + (D_ - 2 * TF) * TW
Ag2 = BF * D_ - (BF - TW) * (D_ - 2 * TF)          # 外框減兩側空腔
chk("Ag 板件", Ag, "89.98"); chk("Ag 雙路徑", Ag2, "89.98")
chk("翼板面積 2bf tf", 2 * BF * TF, "70.00"); chk("腹板面積", (D_ - 2 * TF) * TW, "19.98")
chk("bf/d", BF / D_, "1.00")
# 2. 載重組合（2.2）
c1, c2, c3, c4 = 1.4 * DL, 1.2 * DL + 1.6 * LL, 1.2 * DL + 0.5 * LL + EQ, 0.9 * DL + EQ
chk("1.4D", c1, "140", 0); chk("1.2D+1.6L", c2, "216", 0); chk("1.2D+0.5L+E", c3, "270", 0); chk("0.9D+E", c4, "210", 0)
Tu = max(c1, c2, c3, c4)
chk("1.2D+0.5L-E", 1.2 * DL + 0.5 * LL - EQ, "30", 0); chk("0.9D-E", 0.9 * DL - EQ, "-30", 0, in_md=False)
# 3. 全斷面降伏
GSY = PHI_Y * FY * Ag
chk("φFyAg", GSY, "267.24")
# 4. 淨斷面斷裂
chk("孔寬", W_HOLE, "2.30"); ded = N_HOLE * W_HOLE * TF
chk("扣孔面積", ded, "12.88")
An = Ag - ded; Ae = U_TAB * An; NSF = PHI_U * FU * Ae
chk("An", An, "77.10"); chk("Ae", Ae, "69.39"); chk("φFuAe", NSF, "260.21")
phiTn = min(GSY, NSF)
chk("φtTn", phiTn, "260.21"); chk("Tu/φtTn", Tu / phiTn, "1.038", 3)
# 5. 塊狀撕裂（10.4），每片翼板 2 條邊緣板條、共 4 條
Lv = E_END + NSP * PITCH
chk("Lv", Lv, "22.0", 1)
Agv = Lv * TF; Anv = (Lv - (NSP + 0.5) * W_HOLE) * TF
Agt = E_TIP * TF; Ant = (E_TIP - 0.5 * W_HOLE) * TF
chk("Agv", Agv, "30.80"); chk("Anv", Anv, "19.53"); chk("Agt", Agt, "8.40"); chk("Ant", Ant, "6.79")
tU, sU = FU * Ant, 0.6 * FU * Anv
chk("FuAnt", tU, "33.95"); chk("0.6FuAnv", sU, "58.59")
assert sU > tU                                           # → 式 (10.4-4)
Rn = sU + FY * Agt; cap = sU + tU
chk("FyAgt", FY * Agt, "27.72"); chk("Rn 單條", Rn, "86.31"); chk("上限", cap, "92.54")
Rn = min(Rn, cap); BS1 = PHI_BS * Rn; BS = 4 * BS1
chk("φRn 單條", BS1, "64.73"); chk("φRn 4 條", BS, "258.93"); chk("Tu/φRn", Tu / BS, "1.043", 3)
# 6. §5 對照值
AgT = 91.43                                              # 型鋼表值（含圓角 r = 13 mm，CNS 1490／JIS G 3192；2026-12-23 更正，原誤為 r = 16、92.18）
chk("圓角面積 4(1-π/4)r²", 4 * (1 - 3.141592653589793 / 4) * 1.3 ** 2, "1.45")
chk("Ag 表值路徑", Ag + 4 * (1 - 3.141592653589793 / 4) * 1.3 ** 2, "91.43")
chk("表值 φFyAg", PHI_Y * FY * AgT, "271.55"); chk("表值 An", AgT - ded, "78.55")
chk("表值 Ae", U_TAB * (AgT - ded), "70.70"); chk("表值 φFuAe", PHI_U * FU * U_TAB * (AgT - ded), "265.11")
chk("表值 Tu/φ", Tu / (PHI_U * FU * U_TAB * (AgT - ded)), "1.018", 3)
Ae_req = Tu / (PHI_U * FU); An_req = Ae_req / U_TAB
chk("需要 Ae", Ae_req, "72.00"); chk("需要 An", An_req, "80.00"); chk("需要 Ag(斷裂)", An_req + ded, "92.88")
chk("需要 Ag(降伏)", Tu / (PHI_Y * FY), "90.91")
A_T = BF * TF + (D_ / 2 - TF) * TW                        # 半個斷面（T 形）
xbar = (BF * TF * TF / 2 + (D_ / 2 - TF) * TW * (TF + (D_ / 2 - TF) / 2)) / A_T
Lc = NSP * PITCH; U2 = 1 - xbar / Lc
chk("T 形面積", A_T, "44.99"); chk("x̄", xbar, "2.09"); chk("L 接合長", Lc, "18.0", 1); chk("U 公式", U2, "0.884", 3)
chk("U 公式 φFuAe", PHI_U * FU * U2 * An, "255.6", 1)
An25 = Ag - N_HOLE * 2.5 * TF
chk("誤用 25 mm An", An25, "75.98"); chk("誤用 25 mm φFuAe", PHI_U * FU * U_TAB * An25, "256.43")
chk("最小間距 3d", 3 * 20, "60", 0); chk("端距/螺栓直徑", E_END * 10 / 20, "2", 0, in_md=False)

print(f"{'項目':<22}{'重算':>12}  解析值      結果")
for n, v, c, r, f in rows:
    print(f"{n:<22}{v:>12.4f}  {c:<10}  {r} {f}")
print(f"\n控制：Tu = {Tu:.0f} tf；φtTn = {phiTn:.2f} tf；塊狀撕裂 = {BS:.2f} tf")
print(f"MISMATCHES: {bad}")
sys.exit(1 if bad else 0)
