# -*- coding: utf-8 -*-
"""FIX-RC-U3-3-B2 勘誤重算（2026-11-15）
kgf-cm 制；現行建築物混凝土結構設計規範 2023（ACI 318-19 世代）＋耐震第 18 章。
總控裁定：細長柱 Cm=0.6-0.4M1/M2 無 0.4 下限、δns≥1、M2,min；2004-4 主線 X70/Y50、單曲率、ℓu530、k1.0、1.2D+1.6L、δ·M2；
2019-3、2022-4 依題目正本 #1；2025-2 d76/h85；2018-2 T=1.25fyAs、Vcol=Mpr/H。
用法：python check_errata_U3_3_B2.py [RC 目錄]   （給 RC 目錄時另掃描正本：新值存在、§2–§4 舊值殘留）
"""
import math, sys, os, re
sq = math.sqrt; pi = math.pi
fc = 280.0; sfc = sq(fc); Ec = 15000 * sfc
PUB = []   # (key, computed, published, tol)
def chk(k, v, pub, tol): PUB.append((k, v, pub, tol))

# ---------------- RC-2016-3 ----------------
Ig = 40**4/12; EI = 0.25*Ec*Ig; Pc = pi**2*EI/720**2/1000
r = 130/(0.75*Pc); Cm = 0.6-0.4*(35/40); d_raw = Cm/(1-r); d = max(1, d_raw)
chk("16-3 kl/r", 0.9*800/12, 60, 1e-9)
chk("16-3 lim", min(40, 34+12*35/40), 40, 1e-9)
chk("16-3 Ec", Ec, 250998, 1)
chk("16-3 EI e10", EI/1e10, 1.339, 6e-4)
chk("16-3 Pc", Pc, 254.9, 0.05)
chk("16-3 Pu/.75Pc", r, 0.680, 6e-4)
chk("16-3 Cm", Cm, 0.25, 1e-9)
chk("16-3 d_raw", d_raw, 0.78, 5e-3)
chk("16-3 M2min", 130*(1.5+0.03*40)/100, 3.51, 1e-6)
chk("16-3 Mc", d*40, 40.0, 1e-9)
chk("16-3 old Mc", max(1, 0.4/(1-r))*40, 50.0, 0.05)
chk("16-3 wrong Cm .95 Mc", 0.95/(1-r)*40, 118.8, 0.1)
# 交叉：Pu 臨界 δ=1
chk("16-3 Pu for d=1", 0.75*Pc*(1-Cm), 143.4, 0.1)

# ---------------- RC-2004-4 ----------------
Pu = 1.2*200+1.6*100; bd = 1.2*200/Pu
MX = (1.2*8+1.6*9, 1.2*12+1.6*8); MY = (1.2*10+1.6*12, 1.2*10+1.6*6)
def col(M, h, b, lu, rr=None):
    M2, M1 = max(M), min(M); rat = -M1/M2
    rad = rr if rr else 0.3*h; kl = lu/rad; lim = min(40, 34+12*rat)
    EI = 0.4*Ec*(b*h**3/12)/(1+bd); Pc = pi**2*EI/lu**2/1000
    Cm = 0.6-0.4*rat; dd = max(1, Cm/(1-Pu/(0.75*Pc)))
    return dict(rat=rat, kl=kl, lim=lim, EI=EI, Pc=Pc, Cm=Cm, d=dd, Mc=dd*max(M2, Pu*(1.5+0.03*h)/100), slender=kl > lim, M2=M2)
X = col(MX, 50, 70, 530); Y = col(MY, 70, 50, 530)
chk("04-4 Pu", Pu, 400, 1e-9); chk("04-4 bdns", bd, 0.6, 1e-9)
chk("04-4 MuxTop", MX[0], 24.0, 1e-9); chk("04-4 MuxBot", MX[1], 27.2, 1e-9)
chk("04-4 MuyTop", MY[0], 31.2, 1e-9); chk("04-4 MuyBot", MY[1], 21.6, 1e-9)
chk("04-4 X rat", X["rat"], -0.882, 5e-4); chk("04-4 Y rat", Y["rat"], -0.692, 5e-4)
chk("04-4 X kl", X["kl"], 35.33, 5e-3); chk("04-4 X lim", X["lim"], 23.41, 5e-3)
chk("04-4 Y kl", Y["kl"], 25.24, 5e-3); chk("04-4 Y lim", Y["lim"], 25.69, 5e-3)
chk("04-4 X EI e10", X["EI"]/1e10, 4.576, 6e-4); chk("04-4 X Pc", X["Pc"], 1607.6, 0.05)
chk("04-4 X Cm", X["Cm"], 0.953, 5e-4); chk("04-4 X d", X["d"], 1.426, 5e-4)
chk("04-4 Mux", X["Mc"], 38.8, 0.05); chk("04-4 Muy", Y["M2"] if not Y["slender"] else -1, 31.2, 1e-9)
chk("04-4 M2min", Pu*3/100, 12.0, 1e-9)
X6 = col(MX, 50, 70, 600); Y6 = col(MY, 70, 50, 600)
chk("04-4 lu600 X kl", X6["kl"], 40.0, 1e-9); chk("04-4 lu600 X Pc", X6["Pc"], 1254.4, 0.05)
chk("04-4 lu600 X d", X6["d"], 1.658, 5e-4); chk("04-4 lu600 X Mc", X6["Mc"], 45.1, 0.05)
chk("04-4 lu600 Y kl", Y6["kl"], 28.57, 5e-3); chk("04-4 lu600 Y Pc", Y6["Pc"], 2458.6, 0.05)
chk("04-4 lu600 Y d", Y6["d"], 1.120, 5e-4); chk("04-4 lu600 Y Mc", Y6["Mc"], 34.9, 0.05)
Ye = col(MY, 70, 50, 530, rr=70/sq(12))
chk("04-4 Y exact r kl", Ye["kl"], 26.23, 5e-3); chk("04-4 Y exact d", Ye["d"], 1.056, 5e-4); chk("04-4 Y exact Mc", Ye["Mc"], 32.9, 0.05)
# 交叉：k 使 Y 剛好細長
chk("04-4 k crit", Y["lim"]*21/530, 1.018, 5e-3)

# ---------------- RC-2018-2 ----------------
As = 8*6.47; T = 1.25*4200*As; a = T/(0.85*fc*50); Mpr = T*(43-a/2); Vcol = Mpr/380; Vj = T-Vcol
pV = 0.85*3.2*sfc*2500
chk("18-2 T", T/1e3, 271.74, 0.005); chk("18-2 a", a, 22.84, 0.005)
chk("18-2 Mpr", Mpr/1e5, 85.82, 0.005); chk("18-2 Vcol", Vcol/1e3, 22.58, 0.006)
chk("18-2 Vj", Vj/1e3, 249.2, 0.05); chk("18-2 phiVn", pV/1e3, 113.8, 0.05)
chk("18-2 ratio", Vj/pV, 2.19, 0.005)
chk("18-2 ln330 Vcol", Mpr/330/1e3, 26.01, 0.005); chk("18-2 ln330 Vj", (T-Mpr/330)/1e3, 245.7, 0.05)
chk("18-2 ln330 ratio", (T-Mpr/330)/pV, 2.16, 0.005)
T0 = 4200*As; Mn = T0*(43-T0/11900/2)
chk("18-2 Mn/H", Mn/380/1e3, 19.37, 0.005); chk("18-2 Vj fy Mn/H", (T0-Mn/380)/1e3, 198.0, 0.05)
chk("18-2 old Vj", (T0-2*Mn/380)/1e3, 178.6, 0.05); chk("18-2 old ratio", (T0-2*Mn/380)/pV, 1.57, 0.005)
chk("18-2 Aj req", Vj/(0.85*3.2*sfc), 5474, 1); chk("18-2 bc req", sq(Vj/(0.85*3.2*sfc)), 74.0, 0.05)
chk("18-2 ldh", 4200*2.87/(17.2*sfc), 41.9, 0.05)
# 交叉：接頭上半部自由體（彎矩平衡另寫）
assert abs((T - Vj) * 380 - Mpr) < 1e-3

# ---------------- RC-2022-4 ----------------
L = 3.2; Lp = max(0.08*L+0.0022*0.0322*4200, 0.0044*0.0322*4200)
phy, My, phu, Mu, M = 0.005, 220, 0.020, 245, 232.5
phd = phy+(M-My)/(Mu-My)*(phu-phy); dy = phy*L**2/3; arm = L-0.5*Lp
dd = M/My*dy+(phd-phy)*Lp*arm; du = Mu/My*dy+(phu-phy)*Lp*arm
lam = 3*Lp/L*(1-0.5*Lp/L)
chk("22-4 phid", phd, 0.0125, 1e-12); chk("22-4 Lp", Lp, 0.595, 6e-4)
chk("22-4 dy cm", dy*100, 1.707, 5e-4); chk("22-4 thy", dy/L, 0.005333, 5e-7)
chk("22-4 dd cm", dd*100, 3.099, 5e-4); chk("22-4 thd", dd/L, 0.009684, 5e-7)
chk("22-4 muphi", phd/phy, 2.50, 1e-9); chk("22-4 mu", dd/dy, 1.82, 5e-3); chk("22-4 mutheta", (dd/L)/(dy/L), 1.82, 5e-3)
chk("22-4 term1", M/My*dy*100, 1.804, 5e-4); chk("22-4 term2", (phd-phy)*Lp*arm*100, 1.295, 5e-4)
chk("22-4 cap mu", du/dy, 2.63, 5e-3); chk("22-4 cap du", du*100, 4.491, 5e-4)
chk("22-4 approx", 1+(phd/phy-1)*lam, 1.759, 5e-4); chk("22-4 nohard", (dy+(phd-phy)*Lp*arm)/dy, 1.759, 5e-4)
chk("22-4 cap/dem", (du/dy)/(dd/dy), 1.449, 5e-4)

# ---------------- RC-2019-3 ----------------
vc = 0.53*sfc; Acv = 9000; rho = (100000/0.6/Acv-vc)/2800
sh = rho*Acv/500; fl = 2*1.27/25; tot = fl+sh; s = 2.54/tot
chk("19-3 vc", vc, 8.868, 1e-3); chk("19-3 rho", rho, 0.003446, 5e-7)
chk("19-3 Ash", rho*Acv, 31.02, 0.005); chk("19-3 sh", sh, 0.0620, 5e-5)
chk("19-3 fl", fl, 0.1016, 1e-9); chk("19-3 tot", tot, 0.1636, 5e-5)
chk("19-3 s", s, 15.5, 0.05); chk("19-3 s adopt", 15 if s >= 15 else -1, 15, 0)
rs = (2.54/15-fl)/18
chk("19-3 rho prov", rs, 0.003763, 5e-7); chk("19-3 phiVn", 0.6*(vc+rs*2800)*Acv/1e3, 104.8, 0.05)
chk("19-3 Vnmax", 2.12*sfc*Acv/1e3, 319.3, 0.05)
r75 = (100000/0.75/Acv-vc)/2800
chk("19-3 phi.75 rho", r75, 0.002124, 5e-7); chk("19-3 phi.75 s", 2.54/(fl+r75*Acv/500), 18.2, 0.05)
chk("19-3 shear-only s", 2.54/sh, 40.9, 0.05); chk("19-3 old check", 0.6*(vc+2.54/450*2800)*Acv/1e3, 133.2, 0.05)

# ---------------- RC-2025-2 ----------------
def beam(h, dbot=76):
    dtop = h-9
    at = 65.12*5250/(0.85*fc*60); ab = 48.84*5250/(0.85*fc*60)
    Mn_ = 65.12*5250*(dtop-at/2); Mp_ = 48.84*5250*(dbot-ab/2)
    Ve = (Mn_+Mp_)/900+9000
    return at, ab, Mn_, Mp_, Ve, dtop
at, ab, Mn_, Mp_, Ve, D = beam(85)
Vsw = Ve-9000; Vs = Ve/0.75; sreq = 5.08*2800*D/Vs
Vc = 0.53*sfc*60*D; Vo = Ve-20*170; Vm = Vsw; Vsg = Vo/0.75-Vc
chk("25-2 a_top", at, 23.94, 0.005); chk("25-2 a_bot", ab, 17.96, 0.005)
chk("25-2 Mpr-", Mn_/1e5, 218.90, 0.005); chk("25-2 Mpr+", Mp_/1e5, 171.85, 0.005)
chk("25-2 Vseis", Vsw/1e3, 43.42, 0.005); chk("25-2 Ve", Ve/1e3, 52.42, 0.005)
chk("25-2 Ve other", (Vsw-9000)/1e3, 34.42, 0.005); chk("25-2 ratio", Vsw/Ve, 0.828, 5e-4)
chk("25-2 Vs", Vs/1e3, 69.89, 0.005); chk("25-2 sreq", sreq, 15.47, 0.005)
chk("25-2 smax", min(D/4, 6*3.22, 15), 15, 0); chk("25-2 2h", 170, 170, 0)
chk("25-2 Vsmax", 2.12*sfc*60*D/1e3, 161.8, 0.05); chk("25-2 phiVs15", 0.75*5.08*2800*D/15/1e3, 54.05, 0.005)
chk("25-2 Vc", Vc/1e3, 40.44, 0.005); chk("25-2 phiVc", 0.75*Vc/1e3, 30.33, 0.005)
chk("25-2 Ve170", Vo/1e3, 49.02, 0.005); chk("25-2 Vmid", Vm/1e3, 43.42, 0.005)
chk("25-2 Vs gen", Vsg/1e3, 24.92, 0.005); chk("25-2 s gen", 2.54*2800*D/Vsg, 21.7, 0.05)
chk("25-2 cap gen", 0.75*(Vc+2.54*2800*D/20)/1e3, 50.60, 0.005); chk("25-2 mid/phiVc", Vm/(0.75*Vc), 1.43, 0.005)
for h, mp, ve, sp in ((82.88, 211.66, 51.61, 15.3), (90, 236.00, 54.32, 15.9)):
    at2, ab2, Mn2, Mp2, Ve2, dt = beam(h)
    chk(f"25-2 h{h} Mpr-", Mn2/1e5, mp, 0.005); chk(f"25-2 h{h} Ve", Ve2/1e3, ve, 0.005)
    chk(f"25-2 h{h} s", 5.08*2800*dt/(Ve2/0.75), sp, 0.05)
n = 0
while 5+15*n <= 170: n += 1
chk("25-2 dense count", n, 12, 0)

# ---------------- RC-2016-2 ----------------
ft = 1.25*4200
a1 = 19.41*ft/(0.85*fc*35); a2 = 11.61*ft/(0.85*fc*35)
M1 = 19.41*ft*(63-a1/2); M2 = 11.61*ft*(63-a2/2)
Vsw = (M1+M2)/1e5/7.5; Ve = Vsw+3.4*7.5/2; Vc = 0.53*sfc*35*63
Vs = Ve/0.75-Vc/1e3; sst = 2.13*4200*63/(Vs*1e3)
smax = min(63/4, 6*2.22, 15)
chk("16-2 Mpr-", M1/1e5, 57.97, 0.005); chk("16-2 Mpr+", M2/1e5, 36.17, 0.005)
chk("16-2 Ve", Ve, 25.30, 0.005); chk("16-2 ratio", Vsw/Ve, 0.496, 5e-4)
chk("16-2 Vc", Vc/1e3, 19.56, 0.005); chk("16-2 s strength", sst, 39.75, 0.01)
chk("16-2 smax", smax, 13.32, 1e-9); chk("16-2 s", math.floor(smax), 13, 0)
Vs13 = 2.13*4200*63/13
chk("16-2 Vs13", Vs13/1e3, 43.35, 0.006); chk("16-2 Vsmax", 2.12*sfc*35*63/1e3, 78.2, 0.05)
chk("16-2 phiVn", 0.75*(Vc+Vs13)/1e3, 47.18, 0.005); chk("16-2 Avmin13", 3.5*35*13/4200, 0.379, 5e-4)
chk("16-2 Avmin15", 3.5*35*15/4200, 0.4375, 1e-9); chk("16-2 2h", 140, 140, 0)
chk("16-2 Vc0 s", 2.13*4200*63/(Ve/0.75*1e3), 16.71, 0.005)
Ve2 = Vsw+2.9*7.5/2
chk("16-2 0.5L ratio", Vsw/Ve2, 0.536, 5e-4); chk("16-2 0.5L s", 2.13*4200*63/(Ve2/0.75*1e3), 18.04, 0.005)
chk("16-2 old smax", min(63/4, 8*2.22, 24*0.95, 30), 15.75, 1e-9)

# ---------------- RC-2003-2 ----------------
db = 2.87; cc = 4+1.27+db/2; sp = (60-2*cc)/4; cb = min(cc, sp/2)
K3 = 40*3*1.27/(10*5); K2 = 40*2*1.27/(10*5)
ld = 4200/(3.5*sfc)*db/min(2.5, (cb+K3)/db); ls = 1.3*ld
old = 0.28*db*4200/sfc/2.5
chk("03-2 cc", cc, 6.705, 1e-9); chk("03-2 scc", sp, 11.65, 5e-3); chk("03-2 cb", cb, 5.824, 5e-4)
chk("03-2 K3", K3, 3.05, 5e-3); chk("03-2 K2", K2, 2.03, 5e-3)
chk("03-2 ratio3", (cb+K3)/db, 3.09, 5e-3); chk("03-2 ratio2", (cb+K2)/db, 2.74, 5e-3)
chk("03-2 K 105 form", 3*1.27*4200/(105*10*5), 3.05, 5e-3)
chk("03-2 ld", ld, 82.3, 0.05); chk("03-2 ls", ls, 107.0, 0.05); chk("03-2 ls adopt", math.ceil(ls/10)*10, 110, 0)
chk("03-2 old ld", old, 80.7, 0.05); chk("03-2 old ls", 1.3*old, 104.9, 0.05)
chk("03-2 comp lap", 0.0071*4200*db, 85.6, 0.05); chk("03-2 ldc", max(0.075*4200/sfc, 0.0044*4200)*db, 54.0, 0.05)
chk("03-2 splice", (150-55, 150+55), (95, 205), 0)
chk("03-2 old Ktr wrong", 2.54*4200/(10*10*5), 21.3, 0.05)
chk("03-2 diff%", (ls-1.3*old)/(1.3*old)*100, 2.0, 0.05)

mm = 0
for k, v, p, t in PUB:
    ok = (v == p) if t == 0 else abs(v-p) <= t
    if not ok:
        mm += 1; print("MISMATCH", k, v, p)
print(f"主線數值 {len(PUB)} 項")

# ---------------- 正本掃描 ----------------
NEW = {
 "RC-2016-3": ["40.0 tf-m", "0.25", "254.9", "3.51", "250{,}998"],
 "RC-2004-4": ["400", "38.8", "31.2", "1.426", "1607.6", "35.33", "25.24", "25.69", "23.41"],
 "RC-2018-2": ["271.74", "85.82", "22.58", "249.2", "113.8", "2.19"],
 "RC-2022-4": ["0.0125", "3.099", "0.009684", "2.50", "1.82", "0.595"],
 "RC-2019-3": ["0.1636", "0.0620", "0.1016", "15.5", "s = 15", "104.8"],
 "RC-2025-2": ["218.90", "171.85", "52.42", "69.89", "15.47", "170", "161.8", "54.05", "40.44", "49.02", "50.60"],
 "RC-2016-2": ["13.32", "s = 13", "47.18", "78.2", "0.379", "39.75"],
 "RC-2003-2": ["82.3", "107.0", "110", "3.05", "95", "205"],
}
OLD = {   # §2–§4 不得殘留（§1 常見誤讀、§5、頁尾除外）
 "RC-2016-3": ["50.0 tf-m", "1.250", "取 C_m = 0.4", "C_m = 0.4"],
 "RC-2004-4": ["450", "26.5", "34.4", "30.4", "1.4D", "1.4 \\times", "雙曲度（S 形）", "l_u = 600"],
 "RC-2018-2": ["178.7", "38.7", "1.57", "217.4", "2M_n", "\\gamma = 3.2"],
 "RC-2022-4": ["\\mu_\\phi = 4", "2.63", "0.044913", "0.014035", "讀法 A（本解主線）"],
 "RC-2019-3": ["min(25", "\\min(25,\\ 40.9)", "撓曲控制，最終"],
 "RC-2025-2": ["188.1", "148.8", "46.43", "37.43", "142.6", "35.65", "43.39", "44.6", "26.7", "d = 67", "h = 76\\text", "2h = 152", "152\\text"],
 "RC-2016-2": ["15.75 \\text{ cm} \\Rightarrow", "s = 15", "42.85", "39.10", "0.0438", "8 \\times d_{b"],
 "RC-2003-2": ["80.7", "104.9", "21.3", "75 + 105", "180"],
}
if len(sys.argv) > 1:
    base = sys.argv[1]; nscan = 0
    for pid in NEW:
        txt = open(os.path.join(base, "raw/solutions", pid, pid + ".md"), encoding="utf-8").read()
        body = txt[txt.index("## 2."):txt.index("## 5.")]
        for sstr in NEW[pid]:
            nscan += 1
            if sstr not in body: mm += 1; print("MISSING", pid, sstr)
        for sstr in OLD[pid]:
            nscan += 1
            if sstr in body: mm += 1; print("RESIDUE", pid, sstr)
        if "**待勘誤：**" in txt: mm += 1; print("待勘誤殘留", pid)
    for pid in ("RC-2013-2", "RC-2006-2"):
        txt = open(os.path.join(base, "raw/solutions", pid, pid + ".md"), encoding="utf-8").read(); nscan += 1
        if "**待勘誤：**" in txt: mm += 1; print("待勘誤殘留", pid)
    print(f"正本掃描 {nscan} 項")
print("MISMATCHES:", mm)
