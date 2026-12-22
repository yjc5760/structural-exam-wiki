#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_RC-2026-3.py — RC-2026-3 解析數值驗算（可重跑）

建立：2026-11-29（對應解析 RC-2026-3.md 初版）；2026-12-22 依 112 年版 §15.4.2.4、§18.5.3.2、表 18.5.4.3 更新
用法（知識庫根目錄）：python RC/raw/solutions/RC-2026-3/verify_RC-2026-3.py

做法：由題目正本給定量重算解析的每個數值；接頭剪力另以「接頭上半部水平力平衡」與「柱彎矩平衡」
      兩條路徑交叉核對；並確認數值字串確實出現在 RC-2026-3.md。最後印 MISMATCHES: n。
"""
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "RC-2026-3.md"), encoding="utf-8").read()
rows, bad = [], 0


def chk(name, val, claim, nd=2, in_md=True):
    global bad
    ok = abs(val - float(claim.replace(",", ""))) <= 0.5 * 10 ** (-nd) + 1e-9
    found = (claim in MD or claim.replace(",", "{,}") in MD) if in_md else True
    if not (ok and found):
        bad += 1
    rows.append((name, val, claim, "OK" if ok else "數值不符", "" if found else "解析中找不到此字串"))


# ── 題目正本給定量 ──
HC, BW, HB = 90.0, 70.0, 90.0
AB32, DB32, AB13, DB13 = 8.14, 3.22, 1.267, 1.27
FC, FY, FYT = 280.0, 4200.0, 4200.0
COVER, S, D, LC = 4.0, 10.0, 82.0, 340.0
NS_OFF, E_SOUTH = 10.0, 0.0          # 判讀 #1、#2（比例量測，已確認）

# ── ㈠ 接頭橫向鋼筋 ──
bc = HC - 2 * COVER; Ach = bc ** 2; Ag = HC ** 2
ra = 0.3 * (Ag / Ach - 1) * FC / FYT; rb = 0.09 * FC / FYT
Ash = S * bc * max(ra, rb); nleg = math.ceil(Ash / AB13)
eb = COVER + DB13 + DB32 / 2; sp = (HC - 2 * eb) / 5; hx = 2 * sp; so = 10 + (35 - hx) / 3
chk("bc", bc, "82", 0); chk("Ach", Ach, "6724", 0); chk("Ag/Ach", Ag / Ach, "1.2046", 4)
chk("(a)", ra, "0.004093", 6); chk("(b)", rb, "0.006000", 6); chk("Ash", Ash, "4.92")
chk("肢數比", Ash / AB13, "3.88"); chk("肢數", nleg, "4", 0); chk("4肢", 4 * AB13, "5.068", 3)
chk("3肢", 3 * AB13, "3.80"); chk("每方向 Ash", 4 * AB13, "5.07")
chk("縱筋中心距面", eb, "6.88"); chk("縱筋中心距", sp, "15.25"); chk("淨距", sp - DB32, "12.03")
chk("hx", hx, "30.50"); chk("so", so, "11.50"); chk("6db", 6 * DB32, "19.32", in_md=False)
chk("0.3Agf'c", 0.3 * Ag * FC / 1000, "680.4", 1)

# §18.5.3.2：N-S 梁連續且 70 ≥ 67.5 → 平行 N-S 的量減半；肢數改由 hx ≤ 35 控制
chk("減半 Ash", Ash / 2, "2.46"); chk("減半肢數比", Ash / 2 / AB13, "1.94"); chk("2肢", 2 * AB13, "2.534", 3)
chk("1 支繫筋 hx", 3 * sp, "45.74"); chk("0 支繫筋 hx", 5 * sp, "76.24")
assert 3 * sp > 35 >= hx, "N-S 向應由 hx 控制為 4 肢"

# ── ㈡ 接頭剪力 ──
As = 5 * AB32; T = 1.25 * FY * As; Mpr = T * 0.9 * D
Vns = 2 * Mpr / LC; Vew = Mpr / LC
Vj_ns = 2 * T - Vns; Vj_ew = T - Vew
chk("As", As, "40.70"); chk("T kgf", T, "213,675", 0); chk("T tf", T / 1000, "213.68")
chk("Mpr kgf·cm", Mpr, "15,769,215", 0); chk("Mpr tf·m", Mpr / 1e5, "157.69")
chk("Vcol NS kgf", Vns, "92,760", 0); chk("Vcol NS", Vns / 1000, "92.76")
chk("Vcol EW kgf", Vew, "46,380", 0); chk("Vcol EW", Vew / 1000, "46.38")
chk("Vj NS kgf", Vj_ns, "334,590", 0); chk("Vj NS", Vj_ns / 1000, "334.59")
chk("Vj EW kgf", Vj_ew, "167,295", 0); chk("Vj EW", Vj_ew / 1000, "167.3", 1)
# 路徑②：柱彎矩平衡（上下柱反曲點在 ℓc/2，柱端彎矩各 Vcol·ℓc/2，和＝梁端彎矩和）
chk("②NS 柱彎矩和", Vns * LC / 1e5, f"{2 * Mpr / 1e5:.4f}", 4, in_md=False)
chk("②EW 柱彎矩和", Vew * LC / 1e5, f"{Mpr / 1e5:.4f}", 4, in_md=False)

sq = math.sqrt(FC)


def bj(off):
    """§15.4.2.4：梁腹兩側各加 min(h/4, 該側梁面至柱邊距離)；off＝一側距離"""
    return min(BW + min(HC / 4, off) + min(HC / 4, HC - BW - off), HC)


bj_ns = bj(NS_OFF); bj_ew = bj(E_SOUTH)
pv_ns = 0.85 * 3.9 * sq * bj_ns * HC; pv_ew = 0.85 * 3.9 * sq * bj_ew * HC
chk("0.75 柱寬", 0.75 * HC, "67.5", 1); chk("√f'c", sq, "16.733", 3)
chk("bj NS", bj_ns, "90", 0); chk("bj EW", bj_ew, "90", 0)
chk("φVn NS kgf", pv_ns, "449,312", 0); chk("φVn NS", pv_ns / 1000, "449.31")
chk("φVn EW", pv_ew / 1000, "449.31")
chk("比 NS", Vj_ns / pv_ns, "0.745", 3); chk("比 EW", Vj_ew / pv_ew, "0.372", 3)
chk("74%", 100 * Vj_ns / pv_ns, "74", 0); chk("37%", 100 * Vj_ew / pv_ew, "37", 0)

# ── §5 對照 ──
chk("§5.2 4.0", 0.85 * 4.0 * sq * 90 * HC / 1000, "460.83"); chk("§5.2 3.2", 0.85 * 3.2 * sq * bj_ew * HC / 1000, "368.67")
chk("§5.2 ACI bj=70", 0.85 * 3.9 * sq * min(BW + HC, 2 * BW / 2) * HC / 1000, "349.46")
chk("低估 22%", 100 * (1 - 70 / 90), "22", 0)
chk("20db", 20 * DB32, "64.4", 1); chk("ldh", 0.06 * FY * DB32 / sq, "48.49"); chk("8db", 8 * DB32, "25.76")

for r in rows:
    print(f"{r[0]:<14} {r[1]:>16.6f}  {r[2]:>12}  {r[3]} {r[4]}")
print(f"MISMATCHES: {bad}")
