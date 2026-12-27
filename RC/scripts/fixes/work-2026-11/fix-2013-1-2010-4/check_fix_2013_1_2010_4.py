"""獨立重算：RC-2013-1（版厚改 ℓ=480）與 RC-2010-4（直線鋼腱改一般位置拉應力限值）
kgf-cm 制；壓為正、拉為負。最後印 MISMATCHES。"""
import math
from scipy.optimize import linprog

sq = math.sqrt
R = {}
def put(k, v): R[k] = v

# ============================================================ RC-2013-1
Lcc, bw = 480.0, 30.0
ln = Lcc - bw
put("13.ln", ln)
put("13.hmin_cc", Lcc / 24)          # 現行 Table 7.3.1.1：ℓ＝跨度（一體澆置＝中心距）
put("13.hmin_ln", ln / 24)           # 舊解（淨跨）對照
h = 20.0
put("13.h", h)
put("13.hint", Lcc / 28)             # 內跨兩端連續
wsw = 2.4 * h / 100                  # tf/m2
wD = wsw + 0.1
wu = 1.2 * wD + 1.6 * 0.6
put("13.wsw", wsw); put("13.wD", wD); put("13.wu", wu)
put("13.wLwD", 0.6 / wD)
wu_kgcm = wu * 10                    # tf/m2 × 1 m 帶 → kgf/cm
Mu = wu_kgcm * ln**2 / 24
put("13.Mu", Mu)
db = 0.96
d = h - 2 - db / 2
put("13.d", d)
Rn = Mu / (0.9 * 100 * d**2)
put("13.Rn", Rn)
m = 0.85 * 280 / 4200
rho = m * (1 - sq(1 - 2 * Rn / (0.85 * 280)))
put("13.rho", rho)
As_f = rho * 100 * d
put("13.Asf", As_f)
# 交叉：由 a 反解
a = As_f * 4200 / (0.85 * 280 * 100)
put("13.Mu_chk", 0.9 * As_f * 4200 * (d - a / 2))
As_min = 0.0018 * 100 * h
put("13.Asmin", As_min)
s = 0.71 * 100 / As_min
put("13.s", s)
put("13.Asprov", 0.71 * 100 / 19)
put("13.Asprov20", 0.71 * 100 / 20)
put("13.smax", min(3 * h, 45))
put("13.smax_ts", min(5 * h, 45))
# 各斷面彎矩（tf·m/m）
for k, c in (("ext", 24), ("pos_end", 14), ("int1", 10), ("pos_int", 16), ("int", 11)):
    put("13.M_" + k, wu * (ln / 100)**2 / c)
# 舊解（h=19）對照
h0 = 19.0; wu0 = 1.2 * (2.4 * h0 / 100 + 0.1) + 1.6 * 0.6
put("13.old_wu", wu0); put("13.old_Mu", wu0 * 10 * ln**2 / 24)

# ============================================================ RC-2010-4
b, H, Lm = 50.0, 90.0, 15.0
A = b * H; S = b * H**2 / 6
Pi = 200e3; Pe = 0.85 * Pi
wG = 2.4 * b * H / 1e4
MG = wG * Lm**2 / 8 * 1e5; ML_given = 1.5 * Lm**2 / 8 * 1e5
fci, fc = 280.0, 350.0
fti = 0.8 * sq(fci); fti_end = 1.6 * sq(fci)
fts = 2.0 * sq(fc)
put("10.MG", MG / 1e5); put("10.fti", fti); put("10.fti_end", fti_end); put("10.fts", fts)
# ㈡ 跨中範圍（不變，複核）
e_hi = (Pi / A + fti) * S / Pi + MG / Pi
e_lo = -(fts + Pe / A) * S / Pe + (MG + ML_given) / Pe
put("10.hi", e_hi); put("10.lo", e_lo)

def ML_of(e):
    M1 = (Pe / A + Pe * e / S + fts) * S - MG
    M2 = (0.60 * fc - Pe / A + Pe * e / S) * S - MG
    return min(M1, M2) / 1e5

# 直線鋼腱：新主線＝一般位置限值（梁端截面即須滿足）
e_st = (Pi / A + fti) * S / Pi
put("10.e_st", e_st)
put("10.e_st_endbot", Pi / A + Pi * e_st / S)        # 梁端底壓 ≤ 168
put("10.e_st_midtop", Pi / A - Pi * e_st / S + MG / S)
put("10.ML_st", ML_of(e_st)); put("10.ML_cv", ML_of(e_hi))
put("10.dM", R["10.ML_cv"] - R["10.ML_st"])
put("10.dw", 8 * R["10.dM"] / Lm**2)
put("10.w_st", 8 * R["10.ML_st"] / Lm**2); put("10.w_cv", 8 * R["10.ML_cv"] / Lm**2)
put("10.pct", R["10.dM"] / R["10.ML_st"] * 100)
put("10.etaMG", 0.85 * MG / 1e5)
# 交叉：ΔM 閉合解 = η·Pi·(e_hi−e_st)·... ＝ Pe·ΔE，ΔE = MG/Pi
put("10.dM_closed", Pe * (e_hi - e_st) / 1e5)
put("10.dE", e_hi - e_st)
# 端部限值字面套用（降為 §5 對照）
e_st_end = (Pi / A + fti_end) * S / Pi
put("10.e_st_end", e_st_end); put("10.ML_st_end", ML_of(e_st_end))
put("10.dM_end", R["10.ML_cv"] - R["10.ML_st_end"])
# 端部限值讀法下，頂纖維何處才回到一般限值（x 以 m 計）
def top_tr(x, e):  # 直線鋼腱、傳遞
    M = wG / 2 * x * (Lm - x) * 1e5
    return Pi / A - Pi * e / S + M / S
lo_x, hi_x = 0.0, 7.5
for _ in range(80):
    mid = (lo_x + hi_x) / 2
    if top_tr(mid, e_st_end) < -fti: lo_x = mid
    else: hi_x = mid
put("10.x_gen", hi_x)
for x in (0.5, 1.0): put(f"10.top_x{x}", top_tr(x, e_st_end))
# 曲線鋼腱全長複核：傳遞頂纖維最小值（拋物線 e 與 M_G 同形，最小在跨中）
put("10.cv_top_min", min(Pi / A + (-Pi * e_hi / S + MG / S) * 4 * (x / Lm) * (1 - x / Lm)
                          for x in [i * Lm / 300 for i in range(301)]))

# 自由最佳化（變數 P、Q=P·e；皆線性），e ≤ 35
def lp(straight, end_limit):
    ftie = fti_end if end_limit else fti
    fcie = 0.70 * fci if end_limit else 0.60 * fci
    # 目標：max ML，由使用底拉：0.85(P/A + Q/S) + fts − (MG+ML)/S ≥ 0 → ML ≤ S(0.85P/A+0.85Q/S+fts) − MG
    # 改寫成變數 [P, Q, ML]，最大化 ML
    rows, rhs = [], []
    def le(cP, cQ, cM, r): rows.append([cP, cQ, cM]); rhs.append(r)
    # 使用跨中底拉
    le(-0.85 / A, -0.85 / S, 1 / S, fts - MG / S)
    # 使用跨中頂壓（全部）
    le(0.85 / A, -0.85 / S, 1 / S, 0.60 * fc - MG / S)
    # 持續載重（自重）頂壓 0.45 f'c
    le(0.85 / A, -0.85 / S, 0, 0.45 * fc - MG / S)
    # 傳遞跨中頂拉、底壓
    le(-1 / A, 1 / S, 0, fti + MG / S)
    le(1 / A, 1 / S, 0, 0.60 * fci + MG / S)
    if straight:  # 梁端同偏心、M=0
        le(-1 / A, 1 / S, 0, ftie)
        le(1 / A, 1 / S, 0, fcie)
    else:         # 曲線：梁端 e=0
        le(1 / A, 0, 0, fcie)
    le(-35, 1, 0, 0)  # e ≤ 35
    res = linprog([0, 0, -1], A_ub=rows, b_ub=rhs, bounds=[(0, None), (None, None), (None, None)],
                  method="highs")
    P, Q, M = res.x
    return P / 1e3, Q / P, M / 1e5

for tag, st, end in (("st", True, False), ("cv", False, False), ("st_end", True, True), ("cv_end", False, True)):
    P, e, M = lp(st, end)
    put(f"10.lp_{tag}_P", P); put(f"10.lp_{tag}_e", e); put(f"10.lp_{tag}_ML", M)
put("10.lp_dM", R["10.lp_cv_ML"] - R["10.lp_st_ML"])
put("10.lp_dM_end", R["10.lp_cv_end_ML"] - R["10.lp_st_end_ML"])

# ============================================================ 期望值（新正本要寫的數）
EXP = {
    "13.hmin_cc": (20.0, 1e-9), "13.hmin_ln": (18.75, 1e-9), "13.wsw": (0.48, 1e-9), "13.wD": (0.58, 1e-9),
    "13.wu": (1.656, 1e-9), "13.Mu": (139725, 1), "13.d": (17.52, 1e-9), "13.Rn": (5.06, 0.005),
    "13.Asf": (2.13, 0.005), "13.Asmin": (3.60, 1e-9), "13.s": (19.72, 0.005), "13.Asprov": (3.737, 0.0005), "13.Asprov20": (3.55, 1e-9), "13.M_int1": (3.35, 0.005), "13.M_pos_end": (2.40, 0.005), "13.M_pos_int": (2.10, 0.005), "13.M_int": (3.05, 0.005), "13.M_ext": (1.40, 0.005), "13.wLwD": (1.03, 0.005), "10.lp_st_P": (347.9, 0.05), "10.lp_st_e": (17.60, 0.005), "10.lp_st_ML": (91.27, 0.005), "10.lp_dM": (25.82, 0.005), "10.lp_dM_end": (9.75, 0.005), "10.w_st": (1.904, 0.0005), "10.w_cv": (2.822, 0.0005), "10.pct": (48.2, 0.05), "10.cv_top_min": (-13.39, 0.005),
    "13.smax": (45, 0), "13.hint": (17.14, 0.005),
    "10.e_st": (19.52, 0.005), "10.ML_st": (53.56, 0.005), "10.ML_cv": (79.38, 0.005),
    "10.dM": (25.82, 0.005), "10.dw": (0.918, 0.0005), "10.etaMG": (25.82, 0.005),
    "10.e_st_end": (24.04, 0.005), "10.ML_st_end": (61.24, 0.005), "10.dM_end": (18.14, 0.005),
    "10.hi": (34.71, 0.005), "10.lo": (12.83, 0.005), "10.x_gen": (1.21, 0.005),
    "10.lp_st_end_P": (380.8, 0.05), "10.lp_st_end_e": (19.75, 0.005), "10.lp_st_end_ML": (107.34, 0.005),
    "10.lp_cv_end_P": (347.9, 0.05), "10.lp_cv_end_e": (26.33, 0.005), "10.lp_cv_end_ML": (117.09, 0.005),
}
for k in sorted(R):
    print(f"{k:18s} {R[k]:14.5f}")
mis = [k for k, (v, tol) in EXP.items() if abs(R[k] - v) > tol]
for k in mis:
    print("MISMATCH", k, R[k], "expected", EXP[k][0])
print("MISMATCHES:", len(mis))
