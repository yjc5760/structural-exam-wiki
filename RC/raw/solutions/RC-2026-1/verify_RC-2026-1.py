#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_RC-2026-1.py — RC-2026-1 解析數值驗算（可重跑）

建立：2026-11-29（對應解析 RC-2026-1.md 初版，解析日期 2026-11-29）
用法（知識庫根目錄）：python RC/raw/solutions/RC-2026-1/verify_RC-2026-1.py

做法：由題目正本給定量重算解析的每個數值：①手算公式路徑 ②通用纖維／應變相容求解器（給 A's 反求 c，
      檢查 εt 恰為 0.005、內力矩與 ①一致）；並確認數值字串確實出現在 RC-2026-1.md。最後印 MISMATCHES: n。
"""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "RC-2026-1.md"), encoding="utf-8").read()
rows, bad = [], 0


def chk(name, val, claim, nd=2, in_md=True):
    global bad
    ok = abs(val - float(claim.replace(",", ""))) <= 0.5 * 10 ** (-nd) + 1e-9
    found = (claim in MD or claim.replace(",", "{,}") in MD) if in_md else True
    if not (ok and found):
        bad += 1
    rows.append((name, val, claim, "OK" if ok else "數值不符", "" if found else "解析中找不到此字串"))


# ── 題目正本給定量 ──
B, H, TW, TT = 60.0, 60.0, 15.0, 15.0
DT, D2, DP = 52.5, 45.0, 7.5
AB, FY, FC = 8.14, 4200.0, 280.0
ES, ECU, B1, ETY = 2.04e6, 0.003, 0.85, 0.002
EY = FY / ES

# ── ① 手算路徑 ──
As = 8 * AB; T = As * FY; T1 = 6 * AB * FY; T2 = 2 * AB * FY
dbar = (6 * DT + 2 * D2) / 8
c = ECU / (ECU + ETY + 0.003) * DT; a = B1 * c
e2 = ECU * (D2 - c) / c; esp = ECU * (c - DP) / c; fsp = min(ES * esp, FY); fnet = fsp - 0.85 * FC
Acc = B * TT + 2 * TW * (a - TT); Cc = 0.85 * FC * Acc
Asp = (T - Cc) / fnet
Cf = 0.85 * FC * B * TT; Cw = 0.85 * FC * 2 * TW * (a - TT); zw = TT + (a - TT) / 2; Cs = Asp * fnet
Mn = T1 * DT + T2 * D2 - Cf * DP - Cw * zw - Cs * DP
zc = (Cf * DP + Cw * zw + Cs * DP) / T

chk("As", As, "65.12"); chk("T", T, "273,504", 0); chk("εy", EY, "0.002059", 6)
chk("c", c, "19.6875", 4); chk("a", a, "16.734", 3); chk("a-15", a - TT, "1.734", 3)
chk("εs2", e2, "0.003857", 6); chk("ε's", esp, "0.001857", 6); chk("f's", fsp, "3,788.6", 1)
chk("f's-0.85f'c", fnet, "3,550.6", 1); chk("Acc", Acc, "952.03"); chk("Cc", Cc, "226,583", 0)
chk("A's,min", Asp, "13.21"); chk("d'/c", DP / c, "0.381", 3); chk("1-εy/0.003", 1 - EY / ECU, "0.314", 3)
chk("T1", T1, "205,128", 0); chk("T2", T2, "68,376", 0); chk("Cf", Cf, "214,200", 0)
chk("Cw", Cw, "12,383", 0); chk("zw", zw, "15.867", 3); chk("Cs", Cs, "46,921", 0)
chk("T1·dt", T1 * DT, "10,769,220", 0); chk("T2·d2", T2 * D2, "3,076,920", 0)
chk("Cf·7.5", Cf * DP, "1,606,500", 0); chk("Cw·zw", Cw * zw, "196,490", 0); chk("Cs·7.5", Cs * DP, "351,904", 0)
chk("Mn kgf·cm", Mn, "11,691,245", 0); chk("Mn tf·m", Mn / 1e5, "116.91"); chk("φMn", 0.9 * Mn / 1e5, "105.22")
chk("d 形心", dbar, "50.625", 3); chk("壓力合力深", zc, "7.879", 3); chk("力臂", dbar - zc, "42.746", 3)

# 不配壓力筋（應變相容，二分法）
def resid_noAsp(cc):
    aa = B1 * cc
    A = B * aa if aa <= TT else B * TT + 2 * TW * (min(aa, H - TT) - TT)
    f1 = min(FY, ES * ECU * (DT - cc) / cc); f2 = max(-FY, min(FY, ES * ECU * (D2 - cc) / cc))
    return 0.85 * FC * A - 6 * AB * f1 - 2 * AB * f2
lo, hi = 5.0, 50.0
for _ in range(200):
    m = (lo + hi) / 2
    lo, hi = (m, hi) if resid_noAsp(m) < 0 else (lo, m)
c0 = lo
chk("無A's c", c0, "27.05"); chk("無A's a", B1 * c0, "22.99"); chk("無A's εt", ECU * (DT - c0) / c0, "0.00282", 5)
chk("無A's εs2", ECU * (D2 - c0) / c0, "0.00199", 5)

# ── ② 通用纖維求解器：給 A's＝①結果，反求 c，核對 εt 與 Mn ──
def section(cc, asp, n=6000):
    P = M = 0.0; dz = H / n
    for i in range(n):
        z = (i + 0.5) * dz
        w = B if (z < TT or z > H - TT) else 2 * TW
        if z <= B1 * cc:
            P += 0.85 * FC * w * dz; M += 0.85 * FC * w * dz * z
    for (A, d) in ((6 * AB, DT), (2 * AB, D2), (asp, DP)):
        eps = ECU * (cc - d) / cc; f = max(-FY, min(FY, ES * eps))
        if d < B1 * cc and eps > 0:
            f -= 0.85 * FC
        P += A * f; M += A * f * d
    return P, -M   # 對頂面取矩：拉力正
lo, hi = 5.0, 50.0
for _ in range(100):
    m = (lo + hi) / 2
    lo, hi = (m, hi) if section(m, Asp)[0] < 0 else (lo, m)
c2 = lo; Mn2 = section(c2, Asp)[1]
chk("路徑②εt", ECU * (DT - c2) / c2, "0.005", 3, in_md=False)
chk("路徑② Mn", Mn2 / 1e5, "116.91", 1, in_md=False)

# ── §5 對照 ──
ety2 = EY; c3 = ECU / (ECU + ety2 + 0.003) * DT; a3 = B1 * c3
f3 = min(ES * ECU * (c3 - DP) / c3, FY) - 0.85 * FC
Cc3 = 0.85 * FC * (B * TT + 2 * TW * (a3 - TT)); Asp3 = (T - Cc3) / f3
Mn3 = T1 * DT + T2 * D2 - Cf * DP - 0.85 * FC * 2 * TW * (a3 - TT) * (TT + (a3 - TT) / 2) - Asp3 * f3 * DP
chk("§5.1 界限", ety2 + 0.003, "0.005059", 6); chk("§5.1 c", c3, "19.544", 3)
chk("§5.1 A's", Asp3, "13.53"); chk("§5.1 φMn", 0.9 * Mn3 / 1e5, "105.29")
chk("§5.2 不扣", (T - Cc) / fsp, "12.38")
chk("2-D32", 2 * AB, "16.28"); chk("3-D25", 3 * 5.07, "15.21")

for r in rows:
    print(f"{r[0]:<14} {r[1]:>16.6f}  {r[2]:>12}  {r[3]} {r[4]}")
print(f"MISMATCHES: {bad}")
