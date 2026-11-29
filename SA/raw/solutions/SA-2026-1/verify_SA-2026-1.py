#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SA-2026-1.py — SA-2026-1 解析數值驗算（可重跑）

建立：2026-11-29（對應解析 SA-2026-1.md 初版，解析日期 2026-11-29）
用法（知識庫根目錄）：python SA/raw/solutions/SA-2026-1/verify_SA-2026-1.py

做法：由題目正本的給定量，以①手算公式（諧合變位）②通用平面剛架直接勁度法 兩條獨立路徑重算，
      與解析寫出的數值逐一比對，並確認該數值字串確實出現在 SA-2026-1.md；最後印 MISMATCHES: n。
"""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "SA-2026-1.md"), encoding="utf-8").read()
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

# ── 題目正本給定量 ──
L1, L2, K_SP, E, I, W = 12.0, 4.0, 10000.0, 200e6, 1200e-6, 5.0   # m, kN/m, kN/m², m⁴, kN/m
rows, bad = [], 0
def chk(name, val, claim, nd=2, in_md=True):
    global bad
    ok = abs(val - float(claim.replace(",", ""))) <= 0.5 * 10 ** (-nd) + 1e-9
    found = (claim in MD) if in_md else True
    if not (ok and found): bad += 1
    rows.append((name, val, claim, "OK" if ok else "數值不符", "" if found else "解析中找不到此字串"))

# ① 手算路徑
EI = E * I
vB0, vC0 = W * L1**4 / (8 * EI), W * L2**4 / (8 * EI)
fB, fC = L1**3 / (3 * EI), L2**3 / (3 * EI)
F = (vC0 - vB0) / (fB + fC + 1 / K_SP)
P = -F
MA, MD_ = -W * L1**2 / 2 + P * L1, -W * L2**2 / 2 - P * L2
s_star = P / W; Mmax = P**2 / (2 * W)
vB, vC = vB0 + F * fB, vC0 - F * fC
F_rigid = (vC0 - vB0) / (fB + fC)
chk("EI/1e5", EI / 1e5, "2.4", 1)
chk("vB0 mm", vB0 * 1e3, "54.0", 1); chk("vC0 mm", vC0 * 1e3, "0.667", 3)
chk("fB 1e-3", fB * 1e3, "2.400", 3); chk("fC 1e-5", fC * 1e5, "8.889", 3)
chk("F 剛性連桿", F_rigid, "-21.43")
chk("vB mm", vB * 1e3, "4.558", 3); chk("vC mm", vC * 1e3, "2.498", 3); chk("縮短 mm", (vB - vC) * 1e3, "2.060", 3)
chk("|F|/k mm", P / K_SP * 1e3, "2.060", 3)
chk("PL1", P * L1, "247.21"); chk("MA", MA, "-112.79"); chk("s*", s_star, "4.12"); chk("x*", L1 - s_star, "7.88")
chk("Mmax", Mmax, "+42.44".lstrip("+")); chk("反曲 s", 2 * P / W, "8.24"); chk("反曲 x", L1 - 2 * P / W, "3.76")
chk("RA", W * L1 - P, "39.40"); chk("PL2", P * L2, "82.40"); chk("MD", MD_, "-122.40"); chk("RD", W * L2 + P, "40.60")
chk("RA+RD", W * L1 - P + W * L2 + P, "80", 0)

# ② 直接勁度法路徑（兩懸臂梁＋B、C 垂直自由度間的彈簧）
nodes = {"A": (0, 0), "B": (L1, 0), "C": (L1, -2.0), "D": (L1 + L2, -2.0)}
elems = [("A", "B", EI, 1e12, W), ("C", "D", EI, 1e12, W)]
fix = {"A": (1, 1, 1), "D": (1, 1, 1), "B": (1, 0, 0), "C": (1, 0, 0)}
U, out = frame_solve(nodes, elems, fix, springs=[("B", 1, "C", 1, K_SP)])
F2 = K_SP * (U["B"][1] - U["C"][1])          # 伸長量 = 上端 B 的 uy − 下端 C 的 uy（uy 向上為正）
chk("②F", F2, "-20.60"); chk("②MA（下緣受拉正）", -out[0][2], "-112.79"); chk("②MD", out[1][5], "-122.40")
chk("②vB mm（向下）", -U["B"][1] * 1e3, "4.558", 3); chk("②vC mm", -U["C"][1] * 1e3, "2.498", 3)

for r in rows: print("%-22s %14.6f  %-10s %-6s %s" % r)
print("MISMATCHES:", bad)
