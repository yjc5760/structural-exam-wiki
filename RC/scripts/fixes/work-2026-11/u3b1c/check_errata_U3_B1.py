# -*- coding: utf-8 -*-
"""FIX-RC-U3-B1 勘誤重算（2026-11-15）
kgf-cm 制；現行 建築物混凝土結構設計規範 2023（ACI 318-19 世代）。
總控裁定：基腳（一向淺基礎/獨立/聯合/筏基）單向與雙向剪力 λs 取 1.0（13.2.6.2）；樁帽與樓版照計 λs。
用法：python check_errata_U3_B1.py [repo_RC_dir]   （給 RC 目錄時另掃描正本數值與舊值殘留）
"""
import math, sys, os, re

R = {}          # key -> value（主線數值）
def put(k, v): R[k] = v; return v

sq = math.sqrt
def lam_s(d):  # d cm
    return min(1.0, sq(2/(1+0.04*d)))

# ---------------- RC-2006-3 ----------------
def ie_bischoff(Ig, Icr, Mcr, Ma):
    if Ma <= 2/3*Mcr: return Ig
    return Icr/(1-((2/3*Mcr/Ma)**2)*(1-Icr/Ig))
def ie_branson(Ig, Icr, Mcr, Ma):
    if Ma <= Mcr: return Ig
    r = (Mcr/Ma)**3
    return min(Ig, r*Ig+(1-r)*Icr)

def p2006_3():
    b, h, n, Es = 30, 50, 8, 2.04e6
    Ec = Es/n; fr = 2*sq(280)
    A1, d1 = 3*6.47, 42.0   # 下排
    A2, d2 = 2*6.47, 34.0   # 上排
    As = A1+A2; dbar = (A1*d1+A2*d2)/As
    Ig = b*h**3/12; Mcr = fr*Ig/(h/2)
    # kd: b x^2/2 = n A1 (d1-x) + n A2 (d2-x)
    a, bb, c = b/2, n*As, -n*(A1*d1+A2*d2)
    kd = (-bb+sq(bb*bb-4*a*c))/(2*a)
    Icr = b*kd**3/3 + n*A1*(d1-kd)**2 + n*A2*(d2-kd)**2
    # 形心法對照
    kd2 = (-n*As+sq((n*As)**2+2*b*n*As*dbar))/b
    Icr2 = b*kd2**3/3 + n*As*(dbar-kd2)**2
    L, wD, P = 800, 8.0, 5000
    MD = wD*L**2/8; MDL = MD + P*L/4
    out = {}
    for tag, f in (("cur", ie_bischoff), ("br", ie_branson)):
        IeD, IeDL = f(Ig, Icr, Mcr, MD), f(Ig, Icr, Mcr, MDL)
        dD = 5*wD*L**4/(384*Ec*IeD)
        dDL = 5*wD*L**4/(384*Ec*IeDL) + P*L**3/(48*Ec*IeDL)
        out[tag] = (IeD, IeDL, dD, dDL, dDL-dD)
    put("06.dbar", dbar); put("06.Ig", Ig); put("06.Mcr_tfm", Mcr/1e5)
    put("06.kd", kd); put("06.Icr", Icr); put("06.Icr_centroid", Icr2)
    put("06.MD", MD/1e5); put("06.MDL", MDL/1e5); put("06.Ec", Ec)
    IeD, IeDL, dD, dDL, inc = out["cur"]
    put("06.IeD", IeD); put("06.IeDL", IeDL); put("06.dD", dD); put("06.dDL", dDL); put("06.inc", inc)
    IeD, IeDL, dD, dDL, inc = out["br"]
    put("06.br.IeD", IeD); put("06.br.IeDL", IeDL); put("06.br.dD", dD); put("06.br.dDL", dDL); put("06.br.inc", inc)
    put("06.allIcr", P*L**3/(48*Ec*Icr))          # 全用 Icr 時增量（僅 PL 項，均布項相消）
    put("06.PLonly", P*L**3/(48*Ec*out["cur"][1]))
    # 交叉：Ie 公式另寫一次（Bischoff 形式 Icr/(1-γ(Mcr'/Ma)^2)）
    g = 1-Icr/Ig
    x = Icr/(1-g*(2/3*Mcr/MDL)**2)
    assert abs(x-R["06.IeDL"]) < 1e-6
p2006_3()

# ---------------- RC-2007-2 ----------------
def p2007_2():
    b, h, L = 30, 60, 800
    Es = 2.04e6; Ec = 15000*sq(280); n = Es/Ec; fr = 2*sq(280)
    As, Asp, dp = 40.56, 8.55, 6.5
    y1 = 4+1.27+2.54/2; y2 = y1+2.54+2.5      # 淨保護層4、D13箍、排淨距2.5
    d1, d2 = h-y1, h-y2; d = (d1+d2)/2
    Ig = b*h**3/12; Mcr = fr*Ig/(h/2)
    # kd 以兩排分算
    A1 = A2 = As/2
    a = b/2; bb = n*As+(n-1)*Asp; c = -(n*A1*d1+n*A2*d2+(n-1)*Asp*dp)
    kd = (-bb+sq(bb*bb-4*a*c))/(2*a)
    Icr = b*kd**3/3+(n-1)*Asp*(kd-dp)**2+n*A1*(d1-kd)**2+n*A2*(d2-kd)**2
    wD = 2.4*0.3*0.6*10+1.0     # kgf/cm : 4.32+1.0
    wsus = wD+0.2*20; wDL = wD+20
    k = 5*L**4/384
    res = {}
    for tag, f in (("cur", ie_bischoff), ("br", ie_branson)):
        I = [f(Ig, Icr, Mcr, w*L**2/8) for w in (wD, wsus, wDL)]
        dl = [w*k/(Ec*Ii) for w, Ii in zip((wD, wsus, wDL), I)]
        rho = Asp/(b*d); l1 = 1.4/(1+50*rho); l5 = 2.0/(1+50*rho)
        dDv, dsus_tot, dDL = dl
        r = dict(I=I, dD=dDv, dsus_tot=dsus_tot, dsus_inc=dsus_tot-dDv, dl=dDL-dDv, dDL=dDL,
                 t1=dDL+l1*dsus_tot, t5=dDL+l5*dsus_tot, l1=l1, l5=l5, rho=rho)
        res[tag] = r
    put("07-2.n", n); put("07-2.d1", d1); put("07-2.d2", d2); put("07-2.d", d)
    put("07-2.Mcr", Mcr/1e5); put("07-2.kd", kd); put("07-2.Icr", Icr)
    put("07-2.MD", wD*L**2/8/1e5); put("07-2.Msus", wsus*L**2/8/1e5); put("07-2.MDL", wDL*L**2/8/1e5)
    c_ = res["cur"]
    for i, nm in enumerate(("IeD", "Iesus", "IeDL")): put("07-2."+nm, c_["I"][i])
    for nm in ("dD", "dsus_tot", "dsus_inc", "dl", "dDL", "t1", "t5", "l1", "l5", "rho"): put("07-2."+nm, c_[nm])
    for nm in ("dD", "dsus_tot", "dsus_inc", "dl", "dDL", "t1", "t5"): put("07-2.br."+nm, res["br"][nm])
    for i, nm in enumerate(("IeD", "Iesus", "IeDL")): put("07-2.br."+nm, res["br"]["I"][i])
    # 舊直接法（Branson，0.4 tf/m 配 Ie_sus）對照
    put("07-2.direct.sus", 4.0*k/(Ec*res["br"]["I"][1]))
    # 交叉驗算：總撓度 = 持續×(1+λ) + 非持續
    t1b = (c_["dsus_tot"])*(1+c_["l1"]) + (c_["dDL"]-c_["dsus_tot"])
    assert abs(t1b-c_["t1"]) < 1e-9
p2007_2()

# ---------------- RC-2008-1 ----------------
def p2008_1():
    b, h, d, dp, As, Asp = 40, 70, 60, 10, 50, 20
    Ec = 2.04e6/8; n = 8; fr = 2*sq(280); L = 500; P = 2000
    w = 2.4*0.4*0.7*10   # kgf/cm
    Ig = b*h**3/12; Mcr = fr*Ig/(h/2)
    Ma = P*L+w*L**2/2
    a = b/2; bb = n*As+(n-1)*Asp; c = -(n*As*d+(n-1)*Asp*dp)
    kd = (-bb+sq(bb*bb-4*a*c))/(2*a)
    Icr = b*kd**3/3+(n-1)*Asp*(kd-dp)**2+n*As*(d-kd)**2
    rho = Asp/(b*d); lam = 1.4/(1+50*rho)
    out = {}
    for tag, f in (("cur", ie_bischoff), ("br", ie_branson)):
        Ie = f(Ig, Icr, Mcr, Ma)
        dP = P*L**3/(3*Ec*Ie); dw = w*L**4/(8*Ec*Ie); di = dP+dw
        out[tag] = (Ie, dP, dw, di, lam*di, di*(1+lam))
    put("08.w", w); put("08.Ig", Ig); put("08.Mcr", Mcr/1e5); put("08.Ma", Ma/1e5)
    put("08.kd", kd); put("08.Icr", Icr); put("08.rho", rho); put("08.lam", lam)
    for i, nm in enumerate(("Ie", "dP", "dw", "di", "dlt", "tot")):
        put("08."+nm, out["cur"][i]); put("08.br."+nm, out["br"][i])
    # 交叉：曲率積分（全段用 Ie 的懸臂端撓度 = ∫M x dx/EI）
    N = 20000; s = 0.0
    for i in range(N):
        x = (i+0.5)*L/N   # 自由端量起
        M = P*x + w*x*x/2
        s += M*x*(L/N)
    assert abs(s/(Ec*out["cur"][0]) - out["cur"][3]) < 1e-4
p2008_1()

# ---------------- RC-2018-3 ----------------
def p2018_3():
    fs = 2/3*4200
    def smax(cc): return min(38*(2800/fs)-2.5*cc, 30*(2800/fs))
    cc = 4+1.27
    put("18.cc", cc); put("18.smax", smax(cc)); put("18.smax_cc4", smax(4.0))
    # MPa 換算版（舊解作法）對照
    fsM = fs/10.197
    put("18.smaxMPa_cc", min(380*280/fsM-2.5*cc*10, 300*280/fsM)/10)
    put("18.smaxMPa_cc4", min(380*280/fsM-2.5*40, 300*280/fsM)/10)
    hf, bw, sw, ln = 15, 40, 300-40, 1200
    ov = min(8*hf, sw/2, ln/8); be = bw+2*ov
    put("18.ov", ov); put("18.be", be); put("18.width", min(be, ln/10))
    put("18.sbar", min(be, ln/10)/12)
    put("18.clear", min(be, ln/10)/12-2.54)
    put("18.skin_range", 120/2); put("18.d_over6", 113/6)
    # d 反推：h-d = 7 ≈ 4+1.27+1.27=6.54（保護層量到肋筋外緣）；若量到主筋 4+1.27=5.27 → d=114.7
    put("18.d_check_stirrup", 120-(4+1.27+1.27)); put("18.d_check_main", 120-(4+1.27))
p2018_3()

# ---------------- 基腳共用 ----------------
def footing(B, c, d, PD, PL, As, fc, fy=4200, h=None, qa=None, gc=2.4, gs=2.0, depth=None, soil_h=None):
    Pu = 1.2*PD+1.6*PL; qu = Pu/(B/100)**2           # tf/m2
    Lc = (B-c)/2
    Mu = qu*(B/100)*(Lc/100)**2/2
    a = As*fy/(0.85*fc*B); Mn = As*fy*(d-a/2)/1e5
    beta1 = 0.85 if fc <= 280 else max(0.65, 0.85-0.05*(fc-280)/70)
    eps = 0.003*(d-a/beta1)/(a/beta1) if As else 0.0
    Vu1 = qu*(B/100)*((Lc-d)/100)
    rho = As/(B*d)
    sf = sq(fc)
    Vc1 = lambda ls: 2.12*ls*rho**(1/3)*sf*B*d/1000
    Vc1cap = 1.33*sf*B*d/1000
    bo = 4*(c+d); Vu2 = qu*((B/100)**2-((c+d)/100)**2)
    coef = min(1.06, 0.53*(1+2/1), 0.265*(2+40*d/bo))
    Vc2 = lambda ls: coef*ls*sf*bo*d/1000
    return dict(Pu=Pu, qu=qu, Lc=Lc, Mu=Mu, a=a, phiMn=0.9*Mn, eps=eps, Vu1=Vu1, rho=rho,
                phiVc1=0.75*min(Vc1(1.0), Vc1cap), phiVc1_ls=0.75*min(Vc1(lam_s(d)), Vc1cap),
                phiVc1_old=0.75*0.53*sf*B*d/1000, bo=bo, Vu2=Vu2, coef=coef,
                phiVc2=0.75*Vc2(1.0), phiVc2_ls=0.75*Vc2(lam_s(d)), ls=lam_s(d))

# ---------------- RC-2007-3 ----------------
F = footing(300, 45, 50, 100, 80, 50, 280)
for k, v in F.items(): put("07-3."+k, v)
put("07-3.Asmin", 0.0018*300*60)
put("07-3.q_service", (180+2.4*9*0.6+2.0*9*0.9)/9)
# 一向剪力所需 ρw（λs=1）使 φVc=Vu
put("07-3.rho_req", (F["Vu1"]*1000/(0.75*2.12*sq(280)*300*50))**3)
# 交叉：一向剪力另一路（以每公尺寬）
v_alt = 0.75*2.12*(50/(300*50))**(1/3)*sq(280)*100*50/1000*3
assert abs(v_alt-F["phiVc1"]) < 1e-6

# ---------------- RC-2025-1 ----------------
G = footing(300, 40, 50, 80, 75, 50, 280)
for k, v in G.items(): put("25."+k, v)
put("25.Asmin", 0.0018*300*60)
put("25.q_service", (155+2.4*9*0.6+2.0*9*0.9)/9)
put("25.phiVc2_SI", 0.75*0.33*sq(280/10.197)*3600*500/9806.65)
put("25.ratio", G["Vu2"]/G["phiVc2"]); put("25.ratio_ls", G["Vu2"]/G["phiVc2_ls"])

# ---------------- RC-2017-3 ----------------
d17 = 80-7.5-2.54   # 兩向平均（下層 71.23、上層 68.69）
H = footing(400, 45, d17, 180, 120, 0, 210)
put("17.d", d17)
for k in ("Pu", "qu", "Lc", "Mu", "Vu1", "bo", "Vu2", "coef", "ls"): put("17."+k, H[k])
# 彎矩所需 As（解二次式）
def As_req(Mu_tfm, b, d, fc, fy=4200, phi=0.9):
    Mu = Mu_tfm*1e5
    # Mu = phi As fy (d - As fy/(1.7 fc b))
    A = phi*fy**2/(1.7*fc*b); Bq = -phi*fy*d; C = Mu
    return (-Bq-sq(Bq*Bq-4*A*C))/(2*A)
As17 = put("17.As", As_req(H["Mu"], 400, d17, 210))
put("17.Asmin", 0.0018*400*80)
nbar = math.ceil(As17/5.067); put("17.nbar", nbar); put("17.Asprov", nbar*5.067)
put("17.sbar", (400-2*7.5-2.54)/(nbar-1))
a17 = nbar*5.067*4200/(0.85*210*400); put("17.eps", 0.003*(d17-a17/0.85)/(a17/0.85))
rho17 = nbar*5.067/(400*d17); put("17.rho", rho17)
sf = sq(210)
put("17.phiVc1", 0.75*2.12*rho17**(1/3)*sf*400*d17/1000)
put("17.phiVc1_ls", 0.75*2.12*H["ls"]*rho17**(1/3)*sf*400*d17/1000)
put("17.phiVc1_old", 0.75*0.53*sf*400*d17/1000)
put("17.phiVc2", 0.75*1.06*sf*H["bo"]*d17/1000)
put("17.phiVc2_ls", 0.75*1.06*H["ls"]*sf*H["bo"]*d17/1000)
put("17.q_service", (300+2.4*16*0.8+1.9*16*1.0)/16)
put("17.qnet", 30-(0.8*2.4+1.0*1.9)); put("17.Areq", 300/R["17.qnet"])
# d 敏感度（雙向，λs=1 即舊式 1.06）
def punch(dd):
    bo = 4*(45+dd); Vu = 25.5*(16-((45+dd)/100)**2); return Vu, 0.75*1.06*sf*bo*dd/1000
for dd, tag in ((71.23, "d71"), (72.0, "d72"), (68.69, "d6869")):
    Vu, ph = punch(dd); put("17.%s.Vu" % tag, Vu); put("17.%s.phiVc2" % tag, ph)
# 需加厚：雙向（λs=1）與單向（λs=1）同時過所需 d、h
def need_d():
    for dd10 in range(int(d17*10), 2000):
        dd = dd10/10
        Vu2 = 25.5*(16-((45+dd)/100)**2); p2 = 0.75*1.06*sf*4*(45+dd)*dd/1000
        Mu = 25.5*4*1.775**2/2; As_ = max(As_req(Mu, 400, dd, 210), 0.0018*400*(dd+10.04))
        rr = As_/(400*dd)
        Vu1 = 25.5*4*(1.775-dd/100); p1 = 0.75*2.12*rr**(1/3)*sf*400*dd/1000
        if p2 >= Vu2 and p1 >= Vu1: return dd
put("17.d_need", need_d()); put("17.h_need", R["17.d_need"]+10.04)
# 承壓
put("17.bearing", 0.65*0.85*210*45*45*2/1000)

# ---------------- RC-2020-3 ----------------
def p2020_3():
    c, d, wu = 100, 35, 4.6
    bo = 4*(c+d); Vu = wu*(8*9-((c+d)/100)**2)
    ls = lam_s(d); sf = sq(280)
    coefs = (0.53*(1+2/1), 0.265*(2+40*d/bo), 1.06)
    put("20.bo", bo); put("20.Vu", Vu); put("20.ls", ls)
    put("20.c1", coefs[0]); put("20.c2", coefs[1])
    put("20.phiVc", 0.75*1.06*ls*sf*bo*d/1000)
    put("20.phiVc_exam", 0.75*1.06*sf*bo*d/1000)
    Vc = 0.53*ls*sf*bo*d/1000; Vs = Vu/0.75-Vc
    Av = 4*2*1.267
    s = Av*4200*d/(Vs*1000)
    put("20.Vc_w", Vc); put("20.Vs", Vs); put("20.Av", Av); put("20.s", s)
    put("20.phiVnmax", 0.75*1.59*sf*bo*d/1000)
    Vc_e = 0.53*sf*bo*d/1000; put("20.s_exam", Av*4200*d/((Vu/0.75-Vc_e)*1000))
    # s=5 cm 採用後
    put("20.phiVn_s5", 0.75*(Vc+Av*4200*d/5/1000))
    # 舊解 d/2=17.5 時實際 φVn
    put("20.phiVn_s175", 0.75*(Vc+Av*4200*d/17.5/1000))
    # 舊讀法（800×800）對照
    put("20.Vu_800", wu*(8*8-1.35**2))
    # 剪力筋延伸：外圍臨界斷面 vu ≤ φ0.53λs√f'c（現行 22.6.6.1 外側 0.53λs）→ 所需延伸（無筋外圍周長，十字形帶，取八角形近似）
    put("20.d2", d/2)
p2020_3()

# ---------------- RC-2021-3（小筆誤） ----------------
def p2021_3():
    d = 45; sf = sq(280); ls = lam_s(d)
    bo_col = 4*(50+d); put("21.ls", ls)
    put("21.phiVc_col", 0.75*1.06*ls*sf*bo_col*d/1000)
    put("21.phiVc_col_nols", 0.75*1.06*sf*bo_col*d/1000)
    bo_corner = 2*40 + math.pi*37.5/2; put("21.bo_corner", bo_corner)
    put("21.bo_full", 2*math.pi*37.5); put("21.bo_34", 0.75*2*math.pi*37.5)
    put("21.c2_corner", 0.265*(2+20*d/bo_corner))
    put("21.phiVc_corner", 0.75*1.06*ls*sf*bo_corner*d/1000)
    put("21.e_oneway", ((0.75*0.53*sf*260*d/1000)/2-25)/(100*90/(4*90**2)))
    put("21.phiVc_oneway_old", 0.75*0.53*sf*260*d/1000)
p2021_3()

# ---------------- 期望值（寫入正本的主線數值，四捨五入後） ----------------
EXPECT = {
 "06.Icr": 173923, "06.Mcr_tfm": 4.18, "06.IeD": 189914, "06.IeDL": 176182, "06.dD": 0.881, "06.dDL": 2.137,
 "06.inc": 1.26, "06.br.inc": 1.35, "06.kd": 18.65, "06.dbar": 38.8,
 "07-2.d": 50.94, "07-2.Icr": 397629, "07-2.dD": 0.218, "07-2.dsus_tot": 0.460, "07-2.dsus_inc": 0.242,
 "07-2.dl": 1.121, "07-2.dDL": 1.339, "07-2.t1": 1.84, "07-2.t5": 2.06, "07-2.l1": 1.094, "07-2.l5": 1.563,
 "07-2.br.t1": 1.80, "07-2.br.t5": 2.00, "07-2.kd": 23.25,
 "08.Ma": 18.40, "08.Icr": 729599, "08.Ie": 773515, "08.di": 0.689, "08.lam": 0.988, "08.tot": 1.37,
 "08.br.tot": 1.30, "08.kd": 24.61, "08.Mcr": 10.93,
 "18.smax": 24.8, "18.width": 120, "18.smax_cc4": 28.0, "18.sbar": 10.0,
 "07-3.Mu": 67.19, "07-3.phiMn": 91.72, "07-3.Vu1": 64.07, "07-3.phiVc1": 59.62, "07-3.phiVc1_ls": 48.68,
 "07-3.Vu2": 223.13, "07-3.phiVc2": 252.75, "07-3.phiVc2_ls": 206.37, "07-3.phiVc1_old": 99.77,
 "25.Mu": 60.84, "25.Vu2": 196.56, "25.phiVc2": 239.45, "25.phiVc2_ls": 195.51, "25.phiMn": 91.72,
 "17.d": 69.96, "17.Mu": 160.68, "17.As": 62.40, "17.Vu1": 109.69, "17.Vu2": 374.30, "17.phiVc1": 85.8,
 "17.phiVc2": 370.6, "17.phiVc1_ls": 62.2, "17.phiVc2_ls": 268.9, "17.phiVc1_old": 161.2,
 "20.Vu": 322.82, "20.phiVc": 229.5, "20.phiVc_exam": 251.4, "20.s": 5.37, "20.s_exam": 5.67,
 "20.Vs": 277.4, "20.Vc_w": 153.0, "20.phiVnmax": 377.1,
 "21.bo_corner": 138.9, "17.h_need": 92.94, "17.sbar": 31.9, "07-3.rho_req": 0.00414, "25.ratio_ls": 1.005, "20.phiVn_s5": 338.3, "21.phiVc_corner": 70.3, "21.phiVc_col": 192.3, "21.e_oneway": 50.1,
}
def rnd_ok(key, exp):
    v = R[key]
    s = str(exp); dec = len(s.split(".")[1]) if "." in s else 0
    tol = 0.5*10**(-dec) + 1e-9
    if dec == 0 and abs(exp) > 1000: tol = max(tol, abs(exp)*2e-5)
    return abs(v-exp) <= tol

if __name__ == "__main__":
    for k in sorted(R): print(f"{k:24s} {R[k]:.6g}")
    mism = [(k, R[k], e) for k, e in EXPECT.items() if not rnd_ok(k, e)]
    for m in mism: print("MISMATCH", m)
    print("CALC-MISMATCHES:", len(mism))

# ---------------- 正本掃描：主線數值必須出現、舊值不得殘留（§2–§4 範圍；§1 常見誤讀、§5 對照、頁尾允許） ----------------
SCAN = {
 "RC-2007-3": (["59.62", "252.75", "64.07", "223.13", "67.19", "91.72", "單向剪力不足"],
               ["99.8", "單向剪力合適", "0.002 \\times"]),
 "RC-2017-3": (["69.96", "62.40", "13\\text{-D25}", "85.77", "370.62", "374.30", "109.69", "160.68", "22.57"],
               ["388.5", "166.0", "60.6\\text{ cm}^2", "= 60.6", "12-D25", "373.1", "107.6", "468", "0.000863", "71.23\\text{ cm} \\approx 72"]),
 "RC-2025-1": (["239.45", "196.56", "60.84", "32.4", "13.2.6.2"],
               ["0.000996", "238.0\\text{ tf}}", "27.46", "0.33\\times", "地表至基腳頂面"]),
 "RC-2020-3": (["322.82", "229.52", "5.37", "10.136", "277.41", "153.01", "377.1"],
               ["286", "26.9", "2.534", "213", "f_y \\cdot b_o", "待勘誤", "640{,}000"]),
 "RC-2006-3": (["173{,}923", "189{,}914", "176{,}182", "0.881", "2.137", "1.26", "312{,}500"],
               ["98{,}260", "64{,}668", "3.27", "5.819", "2.551", "14.24", "待勘誤"]),
 "RC-2008-1": (["729{,}599", "773{,}515", "0.689", "0.988", "1.37", "18.40", "6.72"],
               ["279{,}18", "285{,}1", "3.09", "0.862", "1.662", "4.8 \\text{ kgf/cm}", "416{,}667", "待勘誤"]),
 "RC-2007-2": (["519{,}606", "430{,}562", "401{,}793", "0.218", "0.460", "0.242", "1.121", "1.84", "2.06", "50.94"],
               ["0.178", "1.055", "1.68", "1.86", "392{,}5", "470{,}2", "396{,}4", "255{,}000", "直接法（"]),
 "RC-2018-3": (["24.8", "120 cm", "5.27", "24.3.4", "9.7.2.3"],
               ["28.75", "160", "18.8", "13.6", "待勘誤", "10.6.6"]),
 "RC-2002-1": (["長跨", "\\alpha_f>1.0", "8.7.3"],
               ["較短跨度", "\\ell_n / 5", "\\ell_n/5", "CNS 1480"]),
 "RC-2021-3": (["138.9", "70.3", "192.3", "54 \\text{ cm}"],
               ["105.7", "176.7 \\text{ cm}", "227.4 \\text{ tf}}", "140{,}986"]),
}
def scan(base):
    bad = []
    for pid, (need, forbid) in SCAN.items():
        f = os.path.join(base, pid+".md")
        if not os.path.exists(f):
            f = os.path.join(base, "raw", "solutions", pid, pid+".md")
        t = open(f, encoding="utf-8").read()
        i = t.index("## 2."); j = t.index("## 5.")
        mid = t[i:j]
        for n_ in need:
            if n_ not in mid: bad.append((pid, "缺主線值", n_))
        for o in forbid:
            if o in mid: bad.append((pid, "舊值殘留", o))
        if "改依現行台灣規範（建築物混凝土結構設計規範 2023）" not in t and pid != "RC-2021-3":
            bad.append((pid, "頁尾修正日期", ""))
        if "FIX-RC-U3-B1" not in t: bad.append((pid, "頁尾 FIX 標記", ""))
    return bad

if __name__ == "__main__" and len(sys.argv) > 1:
    b = scan(sys.argv[1])
    for x in b: print("SCAN", x)
    print("SCAN-MISMATCHES:", len(b))
    n_calc = len([(k) for k, e in EXPECT.items() if not rnd_ok(k, e)])
    print("MISMATCHES:", n_calc + len(b))
