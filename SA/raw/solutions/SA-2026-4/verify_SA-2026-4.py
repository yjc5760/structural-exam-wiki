#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SA-2026-4.py — SA-2026-4 解析數值驗算（可重跑）

建立：2026-11-29（對應解析 SA-2026-4.md 初版，解析日期 2026-11-29）
用法（知識庫根目錄）：python SA/raw/solutions/SA-2026-4/verify_SA-2026-4.py

做法：①傾角變位式組 [K]、{f}（解析 §4）②直接勁度法鎖住三個自由度求約束力，取負得 {f}（與①獨立）
      ③通用平面剛架直接勁度法（全自由度）求解，代回 [K]{d} = {f}；並確認數值字串出現在 SA-2026-4.md；最後印 MISMATCHES: n。
"""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "SA-2026-4.md"), encoding="utf-8").read()
# ── 獨立雙路徑：通用平面剛架直接勁度法（numpy；與手算路徑無共用程式）──
import numpy as np
def frame_solve(nodes, elems, fix, springs=(), nodal=None):
    """nodes: {name:(x,y)}；elems: [(i,j,EI,EA,w_perp)]，w_perp 為垂直桿軸的均布載重（局部 −y 向為正，即
    由 i 看向 j 時指向右手側）；fix: {name:(ux,uy,rz) 布林}；springs: [(ni,dofi,nj,dofj,k)]；
    回傳 (位移 dict, 桿端內力 list：局部 [N_i,V_i,M_i,N_j,V_j,M_j]，M 逆時針為正)"""
    names = list(nodes); idx = {n: 3*i for i, n in enumerate(names)}; nd = 3*len(names)
    K = np.zeros((nd, nd)); Fv = np.zeros(nd); cache = []
    for (i, j, EI, EA, w) in elems:
        (xi, yi), (xj, yj) = nodes[i], nodes[j]; L = np.hypot(xj-xi, yj-yi); c, s = (xj-xi)/L, (yj-yi)/L
        k = np.array([[EA/L,0,0,-EA/L,0,0],[0,12*EI/L**3,6*EI/L**2,0,-12*EI/L**3,6*EI/L**2],
                      [0,6*EI/L**2,4*EI/L,0,-6*EI/L**2,2*EI/L],[-EA/L,0,0,EA/L,0,0],
                      [0,-12*EI/L**3,-6*EI/L**2,0,12*EI/L**3,-6*EI/L**2],[0,6*EI/L**2,2*EI/L,0,-6*EI/L**2,4*EI/L]])
        T = np.zeros((6, 6)); R = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]); T[:3,:3] = R; T[3:,3:] = R
        fef = np.array([0, w*L/2, w*L**2/12, 0, w*L/2, -w*L**2/12])   # 固端反力（局部；載重沿 −y）
        dofs = list(range(idx[i], idx[i]+3)) + list(range(idx[j], idx[j]+3))
        K[np.ix_(dofs, dofs)] += T.T @ k @ T; Fv[dofs] -= T.T @ fef; cache.append((k, T, fef, dofs))
    for (a, da, b, db, ks) in springs:
        p, q = idx[a]+da, idx[b]+db
        K[p, p] += ks; K[q, q] += ks; K[p, q] -= ks; K[q, p] -= ks
    if nodal:
        for n, f in nodal.items(): Fv[idx[n]:idx[n]+3] += f
    free = [d for n in names for d in range(idx[n], idx[n]+3) if not fix.get(n, (0, 0, 0))[d-idx[n]]]
    U = np.zeros(nd); U[free] = np.linalg.solve(K[np.ix_(free, free)], Fv[free])
    out = [k @ (T @ U[dofs]) + fef for (k, T, fef, dofs) in cache]
    return {n: U[idx[n]:idx[n]+3] for n in names}, out

H1, H2, L, E = 6.0, 4.0, 12.0, 200e6                    # 題目正本（m, kN/m²）
IAB, IBC, IDC = 800e-6, 600e-6, 500e-6                  # m⁴
W, Q = 10.0, 5.0                                        # kN/m
rows, bad = [], 0
def chk(name, val, claim, nd=2, in_md=True):
    global bad
    ok = abs(val - float(claim.replace(",", ""))) <= 0.5 * 10 ** (-nd) + 1e-9
    found = (claim in MD) if in_md else True
    if not (ok and found): bad += 1
    rows.append((name, val, claim, "OK" if ok else "數值不符", "" if found else "解析中找不到此字串"))

e1, eb, e2 = E * IAB, E * IBC, E * IDC
chk("EI_AB/1e5", e1 / 1e5, "1.6", 1); chk("EI_BC/1e5", eb / 1e5, "1.2", 1); chk("EI_DC/1e5", e2 / 1e5, "1.0", 1)
for nm, v, c in (("4EI/L AB", 4*e1/H1, "106666.67"), ("2EI/L AB", 2*e1/H1, "53333.33"), ("6EI/L2 AB", 6*e1/H1**2, "26666.67"),
                 ("12EI/L3 AB", 12*e1/H1**3, "8888.89"), ("4EI/L BC", 4*eb/L, "40000"), ("2EI/L BC", 2*eb/L, "20000"),
                 ("4EI/L DC", 4*e2/H2, "100000"), ("2EI/L DC", 2*e2/H2, "50000"), ("6EI/L2 DC", 6*e2/H2**2, "37500"),
                 ("12EI/L3 DC", 12*e2/H2**3, "18750")):
    chk(nm, v, c)
FAB, FBA, FBC, FCB = -W*H1**2/12, W*H1**2/12, -Q*L**2/12, Q*L**2/12
chk("M^F_AB", FAB, "-30", 0); chk("M^F_BC", FBC, "-60", 0)

# ① 傾角變位式 → 係數（以 d = (θB, θC, Δ) 的線性函數表示各桿端彎矩）
def moments(d):
    tB, tC, D = d
    MAB = 2*e1/H1*(tB - 3*D/H1) + FAB; MBA = 2*e1/H1*(2*tB - 3*D/H1) + FBA
    MBC = 2*eb/L*(2*tB + tC) + FBC;     MCB = 2*eb/L*(tB + 2*tC) + FCB
    MDC = 2*e2/H2*(tC - 3*D/H2);        MCD = 2*e2/H2*(2*tC - 3*D/H2)
    return MAB, MBA, MBC, MCB, MDC, MCD
def residual(d):
    MAB, MBA, MBC, MCB, MDC, MCD = moments(d)
    return np.array([MBA + MBC, MCB + MCD, -((MAB + MBA + W*H1**2/2)/H1 + (MDC + MCD)/H2)])
r0 = residual((0, 0, 0)); f = -r0
K = np.column_stack([residual(np.eye(3)[j]) - r0 for j in range(3)])
claimK = [["146666.67", "20000", "-26666.67"], ["20000", "140000", "-37500"], ["-26666.67", "-37500", "27638.89"]]
for i in range(3):
    for j in range(3): chk("K%d%d" % (i+1, j+1), K[i, j], claimK[i][j])
for i, c in enumerate(("30", "-60", "30")): chk("f%d" % (i+1), f[i], c, 0, in_md=False)
chk("K11 分數", K[0, 0], "%.4f" % (440000/3), 3, in_md=False); chk("K13 分數", K[0, 2], "%.4f" % (-80000/3), 3, in_md=False)
chk("K33 分數", K[2, 2], "%.4f" % (248750/9), 3, in_md=False)
chk("對稱性 max|K-K^T|", np.abs(K - K.T).max(), "0", 6, in_md=False)
chk("K33 比", 12*e2/H2**3 / (12*e1/H1**3), "2.1", 1)

# ② 直接勁度法：鎖住 B、C 全部自由度，約束力取負即等效節點載重
nodes = {"A": (0, 0), "B": (0, H1), "C": (L, H1), "D": (L, H1 - H2)}
def model(w1, q, extra_fix=None, nodal=None):
    elems = [("A", "B", e1, 1e12, w1), ("B", "C", eb, 1e12, q), ("D", "C", e2, 1e12, 0.0)]
    fix = {"A": (1, 1, 1), "D": (1, 1, 1)}
    if extra_fix: fix.update(extra_fix)
    return frame_solve(nodes, elems, fix, nodal=nodal)
# 柱 AB：i→j＝A→B 時局部 y 指向左，frame_solve 的 w 正值沿局部 −y＝向右，故向右載重取 w = +W
U, out = model(W, Q, extra_fix={"B": (1, 1, 1), "C": (1, 1, 1)})
qAB, qBC, qDC = out
# 節點 B：柱 AB j 端＋梁 BC i 端；彎矩（逆時針）與水平力（整體 x）
def glob(q, c, s): return np.array([c*q[0] - s*q[1], s*q[0] + c*q[1], q[2]])
fB = glob(qAB[3:], 0, 1) + glob(qBC[:3], 1, 0); fC = glob(qBC[3:], 1, 0) + glob(qDC[3:], 0, 1)
f2 = np.array([fB[2], fC[2], -(fB[0] + fC[0])])        # 約束力＝桿端力和；順時針約束力＝−z 分量，取負後即 +fB[2]
for i, c in enumerate(("30", "-60", "30")): chk("②f%d" % (i+1), f2[i], c, 6, in_md=False)

# ③ 全自由度直接勁度法求解，代回 [K]{d} = {f}
U, out = model(W, Q, extra_fix={"B": (0, 1, 0), "C": (0, 1, 0)})
d = np.array([-U["B"][2], -U["C"][2], U["B"][0]])
chk("③θB×1e4", d[0]*1e4, "4.698", 3); chk("③θC×1e4", d[1]*1e4, "-1.312", 3); chk("③Δ×1e3", d[2]*1e3, "1.361", 3)
chk("③B、C 同 Δ（相對差 < 1e-6）", float(abs(U["B"][0] - U["C"][0]) < 1e-6 * abs(U["B"][0])), "1", 0, in_md=False)
chk("③max|Kd−f|", np.abs(K @ d - f).max(), "0", 4, in_md=False)

for r in rows: print("%-22s %16.6f  %-10s %-6s %s" % r)
print("MISMATCHES:", bad)
