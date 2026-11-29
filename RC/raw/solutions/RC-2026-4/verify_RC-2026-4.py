#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_RC-2026-4.py — RC-2026-4 解析數值驗算（可重跑）

建立：2026-11-29（對應解析 RC-2026-4.md 初版，解析日期 2026-11-29）
用法（知識庫根目錄）：python RC/raw/solutions/RC-2026-4/verify_RC-2026-4.py

做法：由題目正本給定量重算解析的每個數值；Mcr 另以「下緣應力＝fr」直接疊加與「核心距式
      Pe(e + kt) + fr·S」兩條路徑交叉核對；Mn 另以力平衡 C = T 核對；並確認數值字串確實出現
      在 RC-2026-4.md。最後印 MISMATCHES: n。
"""
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "RC-2026-4.md"), encoding="utf-8").read()
rows, bad = [], 0


def chk(name, val, claim, nd=2, in_md=True):
    global bad
    ok = abs(val - float(claim.replace(",", ""))) <= 0.5 * 10 ** (-nd) + 1e-9
    found = (claim in MD or claim.replace(",", "{,}") in MD) if in_md else True
    if not (ok and found):
        bad += 1
    rows.append((name, val, claim, "OK" if ok else "數值不符", "" if found else "解析中找不到此字串"))


# ── 題目正本給定量 ──
B, H, APS, YB = 50.0, 100.0, 14.0, 20.0
FPU, PE, FC = 19000.0, 140000.0, 350.0
GP = 0.28                             # 低鬆弛（規範表 20.3.2.3.1）

# ── 開裂彎矩 ──
A = B * H; I = B * H ** 3 / 12; S = I / (H / 2)
DP = H - YB; E = DP - H / 2
FR = 2.0 * math.sqrt(FC)
fax, fec = PE / A, PE * E / S
fbP = -fax - fec
Mcr = S * (FR + fax + fec)
chk("A", A, "5000", 0); chk("I", I, "4,166,667", 0); chk("S", S, "83,333", 0)
chk("dp", DP, "80", 0); chk("e", E, "30", 0); chk("Pe/A", fax, "28.0", 1); chk("Pe·e/S", fec, "50.4", 1)
chk("下緣預力應力", fbP, "-78.4", 1, in_md=False); chk("|下緣|", -fbP, "78.4", 1)
chk("fr", FR, "37.42"); chk("和", FR + fax + fec, "115.82"); chk("Mcr kgf·cm", Mcr, "9,651,381", 0)
chk("Mcr", Mcr / 1e5, "96.51"); chk("fr·S", FR * S / 1e5, "31.18"); chk("倍數", Mcr / (FR * S), "3.1", 1)
# 路徑②：核心距
kt = S / A
chk("②Mcr", (PE * (E + kt) + FR * S) / 1e5, "96.51", 2, in_md=False)
# 上緣
chk("上緣合計", -fax + fec - Mcr / S, "-93.42", 2, in_md=False); chk("|上緣|", fax - fec + Mcr / S, "93.42")

# ── 標稱彎矩強度 ──
fpe = PE / APS
B1 = 0.85 - 0.05 * (FC - 280) / 70
rho = APS / (B * DP)
term = GP / B1 * rho * FPU / FC
fps = FPU * (1 - term)
Tp = APS * fps
a = Tp / (0.85 * FC * B); c = a / B1
Mn = Tp * (DP - a / 2)
et = 0.003 * (DP - c) / c
chk("fpe", fpe, "10,000", 0); chk("0.5fpu", 0.5 * FPU, "9,500", 0); chk("β1", B1, "0.80")
chk("ρp", rho, "0.0035", 4); chk("項", term, "0.0665", 4); chk("1-項", 1 - term, "0.9335", 4, in_md=False)
chk("fps", fps, "17,736.5", 1); chk("Tp", Tp, "248,311", 0); chk("0.85f'cb", 0.85 * FC * B, "14,875", 0)
chk("a", a, "16.69"); chk("dp-a/2", DP - a / 2, "71.65"); chk("Mn kgf·cm", Mn, "17,792,330", 0)
chk("Mn", Mn / 1e5, "177.92"); chk("c", c, "20.87"); chk("εt", et, "0.0085", 4)
chk("C tf", 0.85 * FC * B * a / 1000, "248.3", 1)
# 路徑②：力平衡
chk("②C=T", 0.85 * FC * a * B - Tp, "0", 3, in_md=False)

# ── §5 對照 ──
fr2 = 0.62 * math.sqrt(FC / 10.197) * 10.197
chk("§5.1 fr SI", fr2, "37.04"); chk("§5.1 Mcr", S * (fr2 + fax + fec) / 1e5, "96.20")
fps4 = FPU * (1 - 0.40 / B1 * rho * FPU / FC); a4 = APS * fps4 / (0.85 * FC * B)
Mn4 = APS * fps4 * (DP - a4 / 2)
chk("§5.3 fps", fps4, "17,195.0", 1); chk("§5.3 Mn", Mn4 / 1e5, "173.10"); chk("§5.3 低估%", 100 * (1 - Mn4 / Mn), "2.7", 1)
chk("φMn", 0.9 * Mn / 1e5, "160.13"); chk("1.2Mcr", 1.2 * Mcr / 1e5, "115.82")

for r in rows:
    print(f"{r[0]:<14} {r[1]:>16.6f}  {r[2]:>12}  {r[3]} {r[4]}")
print(f"MISMATCHES: {bad}")
