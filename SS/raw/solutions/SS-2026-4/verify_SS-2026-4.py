#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SS-2026-4.py — SS-2026-4 解析數值驗算（可重跑）

建立：2026-11-29（對應解析 SS-2026-4.md 初版，解析完成日 2026-11-29）
用法（知識庫根目錄）：python SS/raw/solutions/SS-2026-4/verify_SS-2026-4.py

由題目正本給定量重算解析裡的每個數值（柱力用兩條路徑：整體切斷面法、節點逐層累加），
並確認字串出現在 SS-2026-4.md；最後印 MISMATCHES: n。
規範：鋼結構極限設計法規範（99 年版）表 4.5-1、4.8、5.2、6.2、13.4.1；BRB 容量用題給 ω、β。
"""
import math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "SS-2026-4.md"), encoding="utf-8").read()

# ── 題目正本給定 ──
ASC = [42.0, 28.0, 14.0]          # 第 1～3 層每支核心面積 cm²
FYSC = 3.3                         # SN490B
OMEGA, BETA = 1.3, 1.15
L, H = 800.0, 400.0                # cm
FYC = 2.5                          # 柱 SN400B
A, rx, ry = 159.0, 20.8, 7.14      # 第三題所印同一斷面（判讀 #5）
d, bf, tw, tf = 48.8, 30.0, 1.1, 1.8
E = 2040.0
PHI_C, PHI_T = 0.85, 0.90

rows, bad = [], 0
def chk(name, val, claim, nd=2, in_md=True):
    global bad
    ok = abs(val - float(claim.replace("{,}", "").replace(",", ""))) <= 0.5 * 10 ** (-nd) + 1e-9
    found = (claim in MD or claim.replace("-", "−") in MD) if in_md else True
    if not (ok and found):
        bad += 1
    rows.append((name, val, claim, "OK" if ok else "數值不符", "" if found else "解析中找不到此字串"))

s = math.sin(math.atan2(H, L / 2))
chk("sin θ", s, "0.7071", 4); chk("θ", math.degrees(math.atan2(H, L / 2)), "45", 0)
# 1. BRB 最大強度
T = [OMEGA * FYSC * a for a in ASC]
Cc = [BETA * OMEGA * FYSC * a for a in ASC]
chk("ωFysc", OMEGA * FYSC, "4.29"); chk("βωFysc", BETA * OMEGA * FYSC, "4.9335", 4)
for i, (t, c) in enumerate(zip(T, Cc), 1):
    chk(f"T{i}", t, f"{t:.2f}"); chk(f"C{i}", c, f"{c:.2f}")
    chk(f"T{i} sinθ", t * s, f"{t * s:.2f}"); chk(f"C{i} sinθ", c * s, f"{c * s:.2f}")
V = [(t + c) * s for t, c in zip(T, Cc)]
for i, v in enumerate(V, 1):
    chk(f"V{i}", v, f"{v:.2f}")
U = [(c - t) * s for t, c in zip(T, Cc)]
for i, u in enumerate(U, 1):
    chk(f"不平衡 {i}", u, f"{u:.2f}"); chk(f"不平衡/2 {i}", u / 2, f"{u / 2:.2f}")
# 2. 路徑一：切斷面（第 j 層，切在該層柱腳上方）
N_L, N_R, OTM = {}, {}, {}
for j in (1, 2, 3):
    otm = sum(V[k - 1] for k in range(j, 4)) * H / 100   # tf·m
    OTM[j] = otm
    NR = s * Cc[j - 1] - otm * 100 / L
    NL = otm * 100 / L - s * T[j - 1]
    N_L[j], N_R[j] = NL, NR
    chk(f"OTM{j}", otm, f"{otm:,.2f}"); chk(f"OTM{j}/L", otm * 100 / L, f"{otm * 100 / L:.2f}")
    chk(f"N_R{j}", NR, f"{NR:.2f}"); chk(f"N_L{j}", NL, f"{NL:.2f}")
# 3. 路徑二：右柱節點逐層累加（向右側移：右側斜撐受壓；拉力為正）
NR2, n = {}, 0.0
for j in (3, 2, 1):
    # 第 j+1 層受壓斜撐下端壓在第 j 層右柱頂節點（向下）；第 j 層梁不平衡力的一半向上
    n += U[j - 1] / 2                                   # 第 j 層頂梁傳來（向上，柱受拉）
    if j < 3:
        n -= s * Cc[j]                                  # 上一層受壓斜撐下端（向下）
    NR2[j] = n
for j in (1, 2, 3):
    chk(f"雙路徑 N_R{j}", NR2[j], f"{N_R[j]:.2f}", in_md=False)
# 4. 需求（兩向取包絡）
Pc = max(-min(N_L[j], N_R[j]) for j in (1, 2, 3))
Pt = max(max(N_L[j], N_R[j]) for j in (1, 2, 3))
chk("最大壓力", Pc, "127.41"); chk("最大拉力", Pt, "146.52")
# 5. 柱強度（K = 1.0，L = H，取 r_y）
KLy, KLx = H / ry, H / rx
chk("KL/ry", KLy, "56.02"); chk("KL/rx", KLx, "19.23")
lc = KLy / math.pi * math.sqrt(FYC / E)
Fcr = FYC * 0.658 ** (lc ** 2)
Pn = A * Fcr; phiPn = PHI_C * Pn
chk("λc", lc, "0.6243", 4); chk("λc²", lc ** 2, "0.3897", 4); chk("0.658^", 0.658 ** (lc ** 2), "0.8495", 4)
chk("Fcr", Fcr, "2.124", 3); chk("Pn", Pn, "337.68"); chk("φcPn", phiPn, "287.02")
phiTn = PHI_T * FYC * A
chk("φtPn", phiTn, "357.75")
for j in (1, 2, 3):
    pc = max(0.0, -min(N_L[j], N_R[j])); pt = max(N_L[j], N_R[j])
    if pc > 0:
        chk(f"壓 DCR{j}", pc / phiPn, f"{pc / phiPn:.3f}", 3)
    chk(f"拉 DCR{j}", pt / phiTn, f"{pt / phiTn:.3f}", 3)
# 6. 寬厚比（Fy = 2.5）
sq = math.sqrt(FYC)
chk("b/t", bf / 2 / tf, "8.33"); chk("翼板 λr", 25 / sq, "15.81")
chk("h/tw", (d - 2 * tf) / tw, "41.09"); chk("腹板 λr", 68 / sq, "43.01")
# 7. §5：Ry 與其他對照
chk("Ry 臨界", phiPn / Pc, "2.25")
chk("壓力側不採 β（β=1）", s * T[0], "127.41", in_md=False)
Pc_noB = s * (OMEGA * FYSC * ASC[0])                 # 第一層壓柱 = sT1，與 β 無關
chk("不計 ω、β 名目", s * FYSC * ASC[0], "98.0", 1)
chk("一層斜撐水平和 V1", V[0], "273.92")

print(f"{'項目':<22}{'重算':>12}  解析值      結果")
for nme, v, c, r, f in rows:
    print(f"{nme:<22}{v:>12.4f}  {c:<10}  {r} {f}")
print(f"\n柱最大壓力 {Pc:.2f} tf ≤ φcPn {phiPn:.2f}；最大拉力 {Pt:.2f} ≤ φtPn {phiTn:.2f}")
print(f"MISMATCHES: {bad}")
sys.exit(1 if bad else 0)
