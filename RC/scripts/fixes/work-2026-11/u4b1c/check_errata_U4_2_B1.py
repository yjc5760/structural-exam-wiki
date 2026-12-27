# -*- coding: utf-8 -*-
"""FIX-RC-U4-2-B1 勘誤重算（2026-11-15）
現行台灣規範：建築物混凝土結構設計規範（內政部 2023 年版，ACI 318-19 世代）；kgf-cm 制。
預力容許應力（kgf 制係數）：傳遞 壓 0.60f'ci（簡支端部 0.70f'ci）、拉 0.8√f'ci（簡支端部 1.6√f'ci）；
使用 壓 0.45f'c（持續）／0.60f'c（全部）；U 類 ft ≤ 2.0√f'c。
本檔獨立於盲解計算程式重寫（RC-2024-4 以「相容法（多項式精確積分）」與「等值載重法」兩條路徑）。
用法：python check_errata_U4_2_B1.py [RC 目錄]   （給 RC 目錄時另掃描正本 §2–§4 主線值存在／舊值殘留）
"""
import math, sys, os, re

sq = math.sqrt
R = {}
def put(k, v): R[k] = v; return v
MISMATCH = []
def expect(k, target, tol):
    v = R[k]
    if abs(v - target) > tol:
        MISMATCH.append(f"{k}: calc {v:.5g} vs expected {target}")

# ---------------------------------------------------------------- RC-2024-4
def p2024_4():
    P, L = 120.0, 12.0                 # tf, m
    # y(x)=a x^2+b x+c (cm，下為正)：y(0)=-25, y(6)=15, y(12)=0
    c = -25.0
    # 36a+6b=40 ; 144a+12b=25
    a = (25 - 2 * 40) / (144 - 72); b = (40 - 36 * a) / 6
    put("24.a", a); put("24.b", b)
    xv = -b / (2 * a); put("24.xv", xv); put("24.yv", a * xv**2 + b * xv + c)
    # 路徑 A：相容法（輥支承贅餘力 R 向上），精確多項式積分
    # ∫0^L y(L-x) dx
    I_y = a * (L**4 / 3 - L**4 / 4) + b * (L**3 / 2 - L**3 / 3) + c * (L**2 - L**2 / 2)   # cm·m^2
    put("24.Iy", I_y)
    # M1 = -P y/100 (tf·m)；R = -3/L^3 ∫ M1 (L-x) dx = 3 P I_y /(100 L^3)
    RA_path = 3 * P * I_y / (100 * L**3)
    put("24.RB_A", RA_path)
    # 路徑 B：等值載重法
    w_up = P * (-2 * a) / 100                    # tf/m（向上）
    VA_anchor = P * b / 100                      # 固定端錨碇垂直分力（向下）
    slopeB = 2 * a * L + b
    VB_anchor = P * abs(slopeB) / 100            # 輥端錨碇垂直分力（向下）
    MA_anchor = P * 0.25                         # 固定端錨碇彎矩
    put("24.w", w_up); put("24.VA", VA_anchor); put("24.VB", VB_anchor); put("24.MA", MA_anchor)
    put("24.sumV", w_up * L - VA_anchor - VB_anchor)
    # 固定端上的錨碇力與彎矩直接由支承吸收（不使梁變形）；輥端的錨碇垂直力直接由輥支承承受
    # 向上均佈 w 在 propped cantilever 輥端引起反力 3wL/8（向下）
    RB_B = VB_anchor - 3 * w_up * L / 8
    put("24.RB_B", RB_B)
    put("24.RB", RA_path)
    put("24.MA2", RA_path * L)                   # 二次彎矩（正彎矩）
    # 固定端總反力（預力自平衡 → 只剩二次反力）
    put("24.VA2", -RA_path)
    # 一次彎矩、二次彎矩、C 線
    def y(x): return a * x * x + b * x + c
    def M2(x): return RA_path * (L - x)
    def yc(x): return y(x) - M2(x) / P * 100
    for x in (0, 3, 6, 9, 12):
        put(f"24.yc{x}", yc(x))
    put("24.Mtot0", -P * y(0) / 100 + M2(0)); put("24.Mtot6", -P * y(6) / 100 + M2(6))
    put("24.M2_6", M2(6))
    # C 線最大下垂
    xs = (b + RA_path / P * 100) / (-2 * a)
    put("24.xcmax", xs); put("24.ycmax", yc(xs))
    # 同位鋼腱：保留 y(6)=15、y(12)=0，求固定端 e0 使 ∫y(L-x)dx=0
    # y = a'x^2+b'x+e0 ；36a'+6b'=15-e0 ；144a'+12b'=-e0
    def Iy_of(e0):
        aa = (-e0 - 2 * (15 - e0)) / 72; bb = (15 - e0 - 36 * aa) / 6
        return aa * (L**4 / 12) + bb * (L**3 / 6) + e0 * (L**2 / 2)
    # 線性 → 兩點求根
    i0, i1 = Iy_of(0.0), Iy_of(1.0)
    put("24.e0conc", -i0 / (i1 - i0))
    # 同位鋼腱（實務）：保留 y(0)=-25、y(12)=0，求梁中央 em
    def Iy_mid(em):
        cc = -25.0; a2 = (25 - 2 * (em - cc)) / 72; b2 = (em - cc - 36 * a2) / 6
        return a2 * (L**4 / 12) + b2 * (L**3 / 6) + cc * (L**2 / 2)
    j0, j1 = Iy_mid(0.0), Iy_mid(1.0)
    put("24.emconc", -j0 / (j1 - j0))
    # 交叉：數值積分版相容法
    n = 120000; h = L / n; s = 0.0
    for i in range(n + 1):
        x = i * h; wgt = 0.5 if i in (0, n) else 1.0
        s += wgt * (-P * y(x) / 100) * (L - x) * h
    put("24.RB_num", -3 / L**3 * s)
p2024_4()

# ---------------------------------------------------------------- RC-2019-4
def p2019_4():
    fc = 350; Ec = 15000 * sq(fc); Eps = 1.97e6; n = Eps / Ec
    K, mu = 0.0049, 0.25; Pj = 12300 * 30.0
    Lt = 36.0; l = Lt / 2
    A = 40 * 180; I = 40 * 180**3 / 12
    put("19.Ec", Ec); put("19.n", n); put("19.Pj", Pj / 1e3); put("19.A", A); put("19.I", I)
    out = {}
    for t, f in ((1, 0.30), (2, 1.05)):
        alpha = 4 * f / Lt                       # 端→跨中 角變（拋物線）
        om = K * l + mu * alpha
        put(f"19.alpha{t}", alpha); put(f"19.om{t}", om); put(f"19.ex{t}", math.exp(-om))
        out[t] = put(f"19.Pfr{t}", Pj * math.exp(-om) / 1e3)
    # 交叉：角變由拋物線斜率數值差分（y=4f u(1-u)，端斜率）
    for f in (0.30, 1.05):
        hh = 1e-6; y = lambda x: 4 * f * (x / Lt) * (1 - x / Lt)
        assert abs((y(hh) - y(0)) / hh - 4 * f / Lt) < 1e-5
    e1c, e2c, e1e, e2e = 75, 60, 45, -45
    dfc_c = out[2] * 1e3 / A + out[2] * 1e3 * e2c * e1c / I
    dfc_e = Pj / A + Pj * e2e * e1e / I
    put("19.dfc_c", dfc_c); put("19.dfc_e", dfc_e)
    dPc = n * dfc_c * 30 / 1e3; dPe = n * dfc_e * 30 / 1e3
    put("19.dPc", dPc); put("19.dPe", dPe)
    put("19.P1c", out[1] - dPc); put("19.P2c", out[2]); put("19.P1e", Pj / 1e3 - dPe); put("19.P2e", Pj / 1e3)
    # 對照：平均應變法（鋼腱 1 位置沿全長平均應力，鋼腱 2 摩擦分佈、兩腱拋物線）
    N = 36000; s = 0.0
    for i in range(N + 1):
        x = -l + 2 * l * i / N; wgt = 0.5 if i in (0, N) else 1.0
        u = abs(x) / l
        e1 = e1e + (e1c - e1e) * (1 - u * u); e2 = e2e + (e2c - e2e) * (1 - u * u)
        alpha = (4 * 1.05 / Lt) * (1 - u)
        P2 = Pj * math.exp(-(K * (l - abs(x)) + mu * alpha))
        s += wgt * (P2 / A + P2 * e2 * e1 / I) * (2 * l / N)
    avg = s / Lt; put("19.avg", avg)
    dPavg = n * avg * 30 / 1e3; put("19.dPavg", dPavg)
    put("19.P1c_avg", out[1] - dPavg); put("19.P1e_avg", Pj / 1e3 - dPavg)
p2019_4()

# ---------------------------------------------------------------- RC-2022-3
def p2022_3():
    L = 20.0; fc = 420; fyt = 2800; Fe = 200e3; bw = 17.5; h = 90; dp = 90 - 12
    A = 45 * 20 * 2 + 17.5 * 50
    I = 2 * (45 * 20**3 / 12 + 45 * 20 * 35**2) + 17.5 * 50**3 / 12
    WG = A / 1e4 * 2.4; WD = 1.1; WE = 0.25 * (WG + WD); PL = 25.0
    put("22.A", A); put("22.I", I); put("22.WG", WG); put("22.WE", WE); put("22.dp", dp)
    fpc = Fe / A; put("22.fpc", fpc)
    Vcw = (0.93 * sq(fc) + 0.3 * fpc) * bw * dp / 1e3; put("22.Vcw", Vcw)
    Av = 2 * 0.7133; put("22.Av", Av)
    wu1 = 1.2 * (WG + WD); wuE = wu1 + 1.0 * WE
    put("22.wu1", wu1); put("22.wuE", wuE)
    for tag, x in (("h2", h / 2 / 100), ("dp", dp / 100)):
        Vu = wu1 * (L / 2 - x) + 1.6 * PL; VuE = wuE * (L / 2 - x) + 1.0 * PL
        Vs = Vu / 0.75 - Vcw; s = Av * fyt * dp / (Vs * 1e3)
        put(f"22.Vu_{tag}", Vu); put(f"22.VuE_{tag}", VuE); put(f"22.Vs_{tag}", Vs); put(f"22.s_{tag}", s)
        VsE = VuE / 0.75 - Vcw; put(f"22.sE_{tag}", Av * fyt * dp / (VsE * 1e3))
        # 舊解組合（對照）
        Vuo = 1.2 * (WG + WD + WE) * (L / 2 - x) + 1.6 * PL
        put(f"22.Vuold_{tag}", Vuo); put(f"22.sold_{tag}", Av * fyt * dp / ((Vuo / 0.75 - Vcw) * 1e3))
    put("22.R1", wu1 * L / 2 + 1.6 * PL)
    put("22.Vslim", 1.06 * sq(fc) * bw * dp / 1e3); put("22.Vsmax", 2.12 * sq(fc) * bw * dp / 1e3)
    put("22.smin_Av", Av * fyt / (max(0.2 * sq(fc), 3.5) * bw))
    for s in (13, 15):
        Vs = Av * fyt * dp / s / 1e3
        put(f"22.Vs@{s}", Vs); put(f"22.phiVn@{s}", 0.75 * (Vcw + Vs))
    # Vci（h/2 處，說明不控制）
    x = 0.45; yb = 45; e = 45 - 12
    fpe = Fe / A + Fe * e * yb / I
    D = WG + WD
    Md = D * (L / 2 * x - x * x / 2); Vd = D * (L / 2 - x)
    fd = Md * 1e5 * yb / I
    Mcre = I / yb * (1.6 * sq(fc) + fpe - fd) / 1e5
    Vu = R["22.Vu_h2"]; Mu = R["22.R1"] * x - wu1 * x * x / 2
    Vi = Vu - Vd; Mmax = Mu - Md
    Vci = 0.16 * sq(fc) * bw * dp / 1e3 + Vd + Vi * Mcre / Mmax
    put("22.Mcre", Mcre); put("22.Vci", Vci)
p2022_3()

# ---------------------------------------------------------------- 矩形簡支梁偏心限制（2010-4、2025-4）
def limits(b, h, Lm, Pi_t, eta, fci_, fc_, wL, ft_s=None, fti=None, gamma=2.4):
    A = b * h; S = b * h * h / 6
    MG = b * h / 1e4 * gamma * Lm**2 / 8 * 1e5; ML = wL * Lm**2 / 8 * 1e5
    Pi = Pi_t * 1e3; Pe = eta * Pi
    fti = 0.8 * sq(fci_) if fti is None else fti
    fts = 2.0 * sq(fc_) if ft_s is None else ft_s
    e1 = (Pi / A + fti) * S / Pi + MG / Pi                   # 傳遞頂拉
    e2 = (0.60 * fci_ - Pi / A) * S / Pi + MG / Pi           # 傳遞底壓
    e3 = (Pe / A - 0.60 * fc_) * S / Pe + (MG + ML) / Pe     # 使用頂壓（全）
    e3s = (Pe / A - 0.45 * fc_) * S / Pe + MG / Pe           # 使用頂壓（持續＝自重）
    e4 = -(fts + Pe / A) * S / Pe + (MG + ML) / Pe           # 使用底拉
    return dict(A=A, S=S, MG=MG / 1e5, ML=ML / 1e5, e1=e1, e2=e2, e3=e3, e3s=e3s, e4=e4,
                lo=max(e3, e3s, e4), hi=min(e1, e2), fti=fti, fts=fts)

def p2010_4():
    r = limits(50, 90, 15, 200, 0.85, 280, 350, 1.5)
    for k in ("MG", "ML", "e1", "e2", "e3", "e3s", "e4", "lo", "hi", "fti", "fts"):
        put("10." + k, r[k])
    put("10.fti_end", 1.6 * sq(280))
    r0 = limits(50, 90, 15, 200, 0.85, 280, 350, 1.5, ft_s=0, fti=0)
    put("10.old_lo", r0["lo"]); put("10.old_hi", r0["hi"])
    # ㈠ 固定 Pi=200：直線（等偏心，梁端 M=0 控制）vs 曲線（端部 e=0）
    A, S = r["A"], r["S"]; Pi = 200e3; Pe = 0.85 * Pi; MG = r["MG"] * 1e5
    e_st = (Pi / A + 1.6 * sq(280)) * S / Pi
    e_st = min(e_st, (0.70 * 280 - Pi / A) * S / Pi, r["hi"])
    put("10.e_st", e_st)
    def ML_of(e):  # 使用階段底拉控制；同時檢查頂壓
        M1 = (Pe / A + Pe * e / S + r["fts"]) * S - MG
        M2 = (0.60 * 350 - Pe / A + Pe * e / S) * S - MG
        return min(M1, M2) / 1e5
    put("10.ML_st", ML_of(e_st)); put("10.ML_cv", ML_of(r["hi"]))
    put("10.dM", R["10.ML_cv"] - R["10.ML_st"]); put("10.dw", 8 * R["10.dM"] / 15**2)
    put("10.w_st", 8 * R["10.ML_st"] / 225); put("10.w_cv", 8 * R["10.ML_cv"] / 225)
    put("10.pct", R["10.dM"] / R["10.ML_st"] * 100)
    put("10.etaMG", 0.85 * r["MG"]); put("10.etaMG_w", 8 * 0.85 * r["MG"] / 225)
    put("10.dE", MG / Pi)
p2010_4()

def p2025_4():
    r = limits(40, 120, 12, 200, 0.85, 320, 420, 1.5)
    for k in ("MG", "ML", "e1", "e2", "e3", "e3s", "e4", "lo", "hi", "fti", "fts"):
        put("25." + k, r[k])
    r0 = limits(40, 120, 12, 200, 0.85, 320, 420, 1.5, ft_s=0)
    put("25.ft0_lo", r0["lo"])
    r1 = limits(40, 120, 12, 200, 0.85, 320, 420, 1.5, ft_s=0, fti=0.5 * sq(320))
    put("25.old_hi", r1["hi"]); put("25.old_lo", r1["lo"])
    put("25.fti_old", 0.5 * sq(320))
p2025_4()

# ---------------------------------------------------------------- RC-2002-5
def p2002_5():
    mu, k = 0.4, 0.0026
    pts = (("B", 5.35, 0.0), ("C", 12.95, 0.169), ("D", 18.30, 0.169), ("E", 21.50, 0.276))
    for nm, x, a in pts:
        om = k * x + mu * a
        put(f"02.om{nm}", om); put(f"02.F{nm}", math.exp(-om))
    put("02.loss", (1 - R["02.FE"]) * 100); put("02.loss_lin", R["02.omE"] * 100)
    # 交叉：逐段連乘
    f = 1.0
    for l, a in ((5.35, 0), (7.60, 0.169), (5.35, 0), (3.20, 0.107)):
        f *= math.exp(-(k * l + mu * a))
    put("02.FE_chain", f)
p2002_5()

# ---------------------------------------------------------------- RC-2016-4
def p2016_4():
    A, I, S = 1200, 20 * 60**3 / 12, 20 * 60**2 / 6; e = 15; Aps = 3.95; n = 6
    fpi = 0.7 * 19000; Pi = fpi * Aps; fci = 0.7 * 350
    fcgs = Pi / A + Pi * e * e / I; d = n * fcgs
    put("16.fcgs", fcgs); put("16.dES", d); put("16.dES_pct", d / fpi * 100)
    put("16.dES_x", n * fcgs / (1 + n * Aps * (1 / A + e * e / I)))
    P0 = (fpi - d) * Aps
    top = P0 / A - P0 * e / S; bot = P0 / A + P0 * e / S
    put("16.P0", P0); put("16.top", top); put("16.bot", bot)
    put("16.fr", 2 * sq(fci)); put("16.fti", 0.8 * sq(fci)); put("16.fti_end", 1.6 * sq(fci))
    put("16.fci", 0.6 * fci); put("16.fci_end", 0.7 * fci)
    zt = -top / (bot - top) * 60; put("16.zt", zt)
    T = 0.5 * (-top) * zt * 20; put("16.T", T)
    put("16.As_aux", T / 2100)
p2016_4()

# ---------------------------------------------------------------- RC-2005-5 / RC-2017-4（論述題，僅數例）
put("05.Klo", (1 - math.exp(-0.0016 * 30)) * 100); put("05.Khi", (1 - math.exp(-0.0066 * 30)) * 100)
put("17.k35", 35 * 70.307); put("17.k25", 25 * 70.307)
put("17.vs_cm", 0.06 / 2.54)

# ---------------------------------------------------------------- 預期值（盲解／總控裁定）
EXP = {
 "24.RB_A": (0.25, 1e-6), "24.RB_B": (0.25, 1e-6), "24.RB_num": (0.25, 1e-4), "24.Iy": (120, 1e-6),
 "24.w": (1.8333, 1e-4), "24.VA": (13.5, 1e-9), "24.VB": (8.5, 1e-9), "24.sumV": (0, 1e-9),
 "24.MA2": (3.0, 1e-9), "24.yc0": (-27.5, 1e-6), "24.yc6": (13.75, 1e-6), "24.yc12": (0, 1e-9),
 "24.yc3": (0.0, 1e-6), "24.yc9": (13.75, 1e-6), "24.Mtot0": (33.0, 1e-6), "24.Mtot6": (-16.5, 1e-6),
 "24.e0conc": (-30.0, 1e-6), "24.emconc": (12.5, 1e-6), "24.ycmax": (15.47, 0.01), "24.xcmax": (7.5, 1e-6),
 "19.Pfr1": (335.04, 0.01), "19.Pfr2": (328.14, 0.01), "19.dPc": (25.60, 0.01), "19.dPe": (2.70, 0.01),
 "19.P1c": (309.45, 0.01), "19.P2c": (328.14, 0.01), "19.P1e": (366.30, 0.01), "19.P2e": (369.0, 1e-9),
 "19.n": (7.020, 0.001), "19.dfc_c": (121.53, 0.01), "19.dfc_e": (12.81, 0.01),
 "19.P1c_avg": (317.94, 0.02), "19.P1e_avg": (351.90, 0.02),
 "22.A": (2675, 1e-9), "22.fpc": (74.77, 0.005), "22.Vcw": (56.63, 0.005), "22.Vu_h2": (59.96, 0.005),
 "22.s_h2": (13.36, 0.005), "22.Vu_dp": (59.27, 0.005), "22.s_dp": (13.91, 0.005), "22.VuE_dp": (48.29, 0.005),
 "22.Vslim": (29.65, 0.005), "22.phiVn@15": (58.05, 0.005),
 "10.hi": (34.71, 0.005), "10.lo": (12.83, 0.005), "10.e_st": (24.04, 0.005), "10.ML_st": (61.24, 0.01),
 "10.ML_cv": (79.38, 0.01), "10.dM": (18.14, 0.01), "10.etaMG": (25.82, 0.01),
 "10.old_lo": (27.68, 0.01), "10.old_hi": (30.18, 0.01),
 "25.hi": (37.24, 0.005), "25.lo": (-15.07, 0.005), "25.ft0_lo": (8.08, 0.005), "25.old_hi": (34.66, 0.005),
 "02.FB": (0.9862, 1e-4), "02.FC": (0.9037, 1e-4), "02.FD": (0.8912, 1e-4), "02.FE": (0.8468, 1e-4),
 "02.loss": (15.32, 0.005), "02.FE_chain": (0.8468, 1e-4),
 "16.dES": (459.7, 0.05), "16.top": (-21.13, 0.005), "16.bot": (105.67, 0.005), "16.fti": (12.52, 0.005),
 "16.dES_x": (444.3, 0.05),
}
for k, (t, tol) in EXP.items():
    expect(k, t, tol)
# 兩條獨立路徑一致性（RC-2024-4）
if abs(R["24.RB_A"] - R["24.RB_B"]) > 1e-9:
    MISMATCH.append("RC-2024-4 兩路徑不一致")

for k in sorted(R):
    print(f"{k:14s} = {R[k]:.6g}")

# ---------------------------------------------------------------- 正本掃描（§2–§4）
NEW = {
 "RC-2024-4": ["0.25", "13.5", "8.5", "27.5", "13.75", "3.0", "-30", "8.25", "12.5", "0.2083"],
 "RC-2019-4": ["335.04", "328.14", "309.4", "366.3", "25.60", "2.70", "0.11667", "121.53", "7.020"],
 "RC-2022-3": ["2675", "74.77", "56.63", "59.96", "13.4", "@13", "29.65", "48.29"],
 "RC-2010-4": ["34.71", "12.83", "24.04", "61.24", "79.38", "18.1", "13.39", "37.42"],
 "RC-2025-4": ["37.24", "15.07", "14.31", "40.99"],
 "RC-2002-5": ["0.986", "0.904", "0.891", "0.847", "15.3", "0.276"],
 "RC-2016-4": ["12.52", "25.04", "459.7", "21.13", "105.67", "輔助", "444.3", "2{,}113"],
 "RC-2005-5": ["\\eta M_G", "梁端"],
 "RC-2017-4": ["t^{0.6}", "35+t", "\\log", "35 ksi", "25 ksi", "尚未發生"],
}
OLD = {
 "RC-2024-4": ["4.5", "17.5", "54", "37.5", "+20", "−1.05", "-1.05", "-48", "1,080"],
 "RC-2019-4": ["0.03429", "0.06857", "0.13714", "0.09432", "0.10289", "0.18864", "335,790", "332,880",
               "305,600", "306 tf", "336 tf", "333 tf", "一端張拉"],
 "RC-2022-3": ["2015", "99.25", "68.38", "61.86", "22.7", "D10@20", "0.484", "56.46", "\\frac{1}{3}\\sqrt"],
 "RC-2010-4": ["27.68", "30.18", "1.75 tf/m", "偏心距為零"],
 "RC-2025-4": ["8.08", "34.66", "8.94", "0.5\\sqrt"],
 "RC-2002-5": ["0.940", "0.900", "0.850", "0.808", "19.2", "0.1189", "0.3944", "0.21368"],
 "RC-2016-4": ["斷面安全"],
 "RC-2005-5": ["跨中淨彎矩相同", "（**相同**）", "0.003 \\sim 0.010", "0.003～0.010"],
 "RC-2017-4": ["依 ACI 318 及土木401-100 規範", "放張前已有部分乾縮", "放張前已乾縮"],
}
if len(sys.argv) > 1:
    base = sys.argv[1]
    for qid in NEW:
        t = open(os.path.join(base, "raw/solutions", qid, qid + ".md"), encoding="utf-8").read()
        m = re.search(r"\n## 2\.(.*?)\n## 5\.", t, re.S)
        body = m.group(1) if m else ""
        if not body:
            MISMATCH.append(f"{qid}: 找不到 §2–§4"); continue
        whole = t
        for s in NEW[qid]:
            if s not in whole:
                MISMATCH.append(f"{qid}: 缺新值 {s}")
        for s in OLD[qid]:
            if s in body:
                MISMATCH.append(f"{qid}: §2–§4 殘留舊值 {s}")
        if "⚠️ **待勘誤" in t:
            MISMATCH.append(f"{qid}: 仍有待勘誤題頭")
        if "2026-11-15（" not in t or "改依現行台灣規範" not in t:
            MISMATCH.append(f"{qid}: 頁尾修正日期缺")
print("\n".join(MISMATCH))
print("MISMATCHES:", len(MISMATCH))
