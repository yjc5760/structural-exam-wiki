#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SA-2026-3.py — SA-2026-3 解析數值驗算（可重跑）

建立：2026-11-29（對應解析 SA-2026-3.md 初版，解析日期 2026-11-29）
用法（知識庫根目錄）：python SA/raw/solutions/SA-2026-3/verify_SA-2026-3.py

做法：①傾角變位法（D 鉸修正式，解析 §4）②不用修正式、θ_D 列為未知數 ③通用平面剛架直接勁度法（含側移自由度）
      三條路徑比對，並確認解析寫出的數值字串出現在 SA-2026-3.md；最後印 MISMATCHES: n。
"""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "SA-2026-3.md"), encoding="utf-8").read()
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

L, H1, H2, W1, W2 = 12.0, 5.0, 4.0, 25.0, 20.0     # 題目正本
EI = 1.0                                           # 各桿相同；桿端彎矩與 EI 無關
rows, bad = [], 0
def chk(name, val, claim, nd=2, in_md=True):
    global bad
    ok = abs(val - float(claim.replace(",", ""))) <= 0.5 * 10 ** (-nd) + 1e-9
    found = (claim in MD) if in_md else True
    if not (ok and found): bad += 1
    rows.append((name, val, claim, "OK" if ok else "數值不符", "" if found else "解析中找不到此字串"))

# ① 修正式
FBE, FEB, FAD = -W1 * L**2 / 12, W1 * L**2 / 12, -W2 * L**2 / 8
chk("M^F_BE", FBE, "-300", 0); chk("M^F_EB", FEB, "+300".lstrip("+"), 0); chk("M^F_AD", FAD, "-360", 0)
Kmat = np.array([[3 / L + 4 / H2, 2 / H2], [2 / H2, 4 / H2 + 4 / H1 + 4 / L]])
rhs = np.array([-FAD, -FBE])
tA, tB = np.linalg.solve(Kmat, rhs)
chk("EIθA", tA, "255.72"); chk("EIθB", tB, "80.69"); chk("7416/29", 7416 / 29, "255.72", in_md=False)
chk("節點 B 係數", 4 / H2 + 4 / H1 + 4 / L, str(32 / 15)[:4], 2, in_md=False)
M = dict(AD=3 / L * tA + FAD, AB=2 / H2 * (2 * tA + tB), BA=2 / H2 * (tA + 2 * tB), BC=2 / H1 * 2 * tB,
         CB=2 / H1 * tB, BE=2 / L * 2 * tB + FBE, EB=2 / L * tB + FEB)
claims = dict(AB="+296.07", AD="-296.07", BA="+208.55", BE="-273.10", BC="+64.55", CB="+32.28", EB="+313.45")
for k, c in claims.items(): chk("①M_" + k, M[k], c)
chk("節點 A 和", M["AB"] + M["AD"], "0", 6, in_md=False); chk("節點 B 和", M["BA"] + M["BC"] + M["BE"], "0", 6, in_md=False)
for k, n in (("AB", 8586), ("BA", 6048), ("BC", 1872), ("CB", 936), ("BE", -7920), ("EB", 9090)):
    chk("分數 M_" + k, M[k], "%.4f" % (n / 29), 3, in_md=False)

# ② θ_D 列為未知數（不用修正式）
F0 = W2 * L**2 / 12
K3 = np.array([[4 / L + 4 / H2, 2 / H2, 2 / L], [2 / H2, 4 / H2 + 4 / H1 + 4 / L, 0], [2 / L, 0, 4 / L]])
a, b, d = np.linalg.solve(K3, np.array([F0, -FBE, -F0]))
chk("②M_AD", 2 / L * (2 * a + d) - F0, "-296.07"); chk("②M_DA", 2 / L * (a + 2 * d) + F0, "0", 6, in_md=False)
chk("②M_BE", 2 / L * 2 * b + FBE, "-273.10")

# ③ 直接勁度法（側移自由度保留，EA 極大）
nodes = {"C": (0, 0), "B": (0, H1), "A": (0, H1 + H2), "E": (L, H1), "D": (L, H1 + H2)}
elems = [("C", "B", EI, 1e9, 0.0), ("B", "A", EI, 1e9, 0.0), ("B", "E", EI, 1e9, W1), ("A", "D", EI, 1e9, W2)]
fix = {"C": (1, 1, 1), "E": (1, 1, 1), "D": (1, 1, 0)}
U, out = frame_solve(nodes, elems, fix)
cw = lambda q: (-q[2], -q[5])
mCB, mBC = cw(out[0]); mBA, mAB = cw(out[1]); mBE, mEB = cw(out[2]); mAD, mDA = cw(out[3])
for k, v in dict(AB=mAB, AD=mAD, BA=mBA, BE=mBE, BC=mBC, CB=mCB, EB=mEB).items(): chk("③M_" + k, v, claims[k])
chk("③M_DA", mDA, "0", 6, in_md=False)
ratio = max(abs(U["A"][0]), abs(U["B"][0])) / (abs(U["A"][2]) * H2)        # 水平位移 / 轉角造成的位移尺度
chk("③側移比 < 1e-8", float(ratio < 1e-8), "1", 0, in_md=False)
chk("③EIθA（順時針）", -U["A"][2], "255.72"); chk("③EIθB", -U["B"][2], "80.69")

for r in rows: print("%-18s %14.6f  %-8s %-6s %s" % r)
print("MISMATCHES:", bad)
