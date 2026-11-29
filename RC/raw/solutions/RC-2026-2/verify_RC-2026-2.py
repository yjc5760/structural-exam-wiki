#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_RC-2026-2.py — RC-2026-2 解析數值驗算（可重跑）

建立：2026-11-29（對應解析 RC-2026-2.md 初版，解析日期 2026-11-29）
用法（知識庫根目錄）：python RC/raw/solutions/RC-2026-2/verify_RC-2026-2.py

做法：由題目正本給定量重算解析的每個數值：①二次方程閉合解 ②通用應變相容二分法（含 a 與 d 的
      判斷）兩條路徑求 c 與 Mn；並確認數值字串確實出現在 RC-2026-2.md。最後印 MISMATCHES: n。
"""
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "RC-2026-2.md"), encoding="utf-8").read()
rows, bad = [], 0


def chk(name, val, claim, nd=2, in_md=True):
    global bad
    ok = abs(val - float(claim.replace(",", ""))) <= 0.5 * 10 ** (-nd) + 1e-9
    found = (claim in MD or claim.replace(",", "{,}") in MD) if in_md else True
    if not (ok and found):
        bad += 1
    rows.append((name, val, claim, "OK" if ok else "數值不符", "" if found else "解析中找不到此字串"))


# ── 題目正本給定量 ──
B, H, DP, D = 40.0, 50.0, 6.5, 43.5
AB, FC, FY = 5.07, 280.0, 4200.0
ES, ECU, B1, ETY = 2.04e6, 0.003, 0.85, 0.002
EY = FY / ES
AS = 4 * AB; AST = 8 * AB; AG = B * H

# ── 軸壓上限 ──
P0c = 0.85 * FC * (AG - AST); P0s = FY * AST; P0 = P0c + P0s
PNMAX = 0.80 * P0; PHIPN = 0.65 * PNMAX
chk("Ast", AST, "40.56"); chk("Ag-Ast", AG - AST, "1959.44"); chk("P0 混凝土", P0c, "466,347", 0)
chk("P0 鋼筋", P0s, "170,352", 0); chk("P0 kgf", P0, "636,699", 0); chk("P0 tf", P0 / 1000, "636.70")
chk("Pn,max kgf", PNMAX, "509,359", 0); chk("Pn,max tf", PNMAX / 1000, "509.36"); chk("φPn,max", PHIPN / 1000, "331.08")

# ── ① 二次方程 ──
k1 = 0.85 * FC * B * B1; Csp = AS * (FY - 0.85 * FC); k3 = AS * ES * ECU
qa, qb, qc = k1, Csp + k3 - PNMAX, -k3 * D
c = (-qb + math.sqrt(qb * qb - 4 * qa * qc)) / (2 * qa)
a = B1 * c; esp = ECU * (c - DP) / c; es = ECU * (c - D) / c; fs = ES * es
Cc = k1 * c; Cs = AS * fs
Mn = Cc * (H / 2 - a / 2) + Csp * (H / 2 - DP) - Cs * (D - H / 2)
chk("8092", k1, "8092", 0); chk("C's", Csp, "80,349", 0); chk("AsEsεcu", k3, "124,114", 0)
chk("二次 b", -qb, "304,896", 0); chk("二次 c", -qc, "5,398,942", 0)
chk("c", c, "50.81"); chk("a", a, "43.19"); chk("ε's", esp, "0.002616", 6); chk("εy", EY, "0.002059", 6)
chk("εs", es, "0.000432", 6); chk("fs", fs, "880.5", 1); chk("Cc", Cc, "411,154", 0); chk("Cs", Cs, "17,856", 0)
chk("合計", Cc + Csp + Cs, "509,359", 0); chk("Cc 力臂", H / 2 - a / 2, "3.406", 3)
chk("Cc·臂", Cc * (H / 2 - a / 2), "1,400,305", 0); chk("C's·18.5", Csp * 18.5, "1,486,463", 0)
chk("Cs·18.5", Cs * 18.5, "330,335", 0); chk("Mn kgf·cm", Mn, "2,556,433", 0)
chk("Mn tf·m", Mn / 1e5, "25.56"); chk("Mu,max", 0.65 * Mn / 1e5, "16.62")
chk("偏心 e", 0.65 * Mn / PHIPN, "5.02")

# ── ② 通用應變相容（a > d 時遠側鋼筋扣混凝土）──
def pn_mn(cc, far_deduct=None):
    """far_deduct：遠側鋼筋是否扣混凝土；None＝依 a 與 d 自動判斷"""
    aa = min(B1 * cc, H); P = 0.85 * FC * B * aa; M = P * (H / 2 - aa / 2)
    for d_ in (DP, D):
        e = ECU * (cc - d_) / cc; f = max(-FY, min(FY, ES * e))
        ded = (d_ < aa) if (d_ == DP or far_deduct is None) else far_deduct
        if e > 0 and ded:
            f -= 0.85 * FC
        P += AS * f; M += AS * f * (H / 2 - d_)
    return P, M
def solve(target, ded=None):
    lo, hi = 1.0, 200.0
    for _ in range(200):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if pn_mn(m, ded)[0] < target else (lo, m)
    return lo
c1 = solve(PNMAX, False)   # 路徑②：遠側不扣 → 應與 ① 相同，且 a < d 自洽
chk("路徑② c", c1, f"{c:.4f}", 4, in_md=False); chk("路徑② Mn", pn_mn(c1, False)[1] / 1e5, "25.56", 2, in_md=False)
chk("路徑② 自洽 a<d", float(B1 * c1 < D), "1", 0, in_md=False)
c2 = solve(PNMAX, True)    # §5.2：遠側扣混凝土的另一組解，須 a > d 自洽
chk("§5.2 c", c2, "51.28"); chk("§5.2 a", B1 * c2, "43.59"); chk("§5.2 自洽 a>d", float(B1 * c2 > D), "1", 0, in_md=False)
chk("§5.2 Mn", pn_mn(c2, True)[1] / 1e5, "25.57"); chk("§5.2 Mu", 0.65 * pn_mn(c2, True)[1] / 1e5, "16.62")

# ── §5 對照 ──
PNMAXs = 0.85 * P0; cs = solve(PNMAXs); Ms = pn_mn(cs)[1]
chk("螺箍 φPn,max", 0.75 * PNMAXs / 1000, "405.90"); chk("螺箍 Mn", Ms / 1e5, "19.31"); chk("螺箍 Mu", 0.75 * Ms / 1e5, "14.48")
cb = ECU / (ECU + ETY) * D; Pb, Mb = pn_mn(cb)
chk("cb", cb, "26.10"); chk("Pb", Pb / 1000, "208.8", 1); chk("Mb", Mb / 1e5, "59.54")

for r in rows:
    print(f"{r[0]:<14} {r[1]:>16.6f}  {r[2]:>12}  {r[3]} {r[4]}")
print(f"MISMATCHES: {bad}")
