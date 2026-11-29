#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SA-2026-2.py — SA-2026-2 解析數值驗算（可重跑）

建立：2026-11-29（對應解析 SA-2026-2.md 初版，解析日期 2026-11-29）
用法（知識庫根目錄）：python SA/raw/solutions/SA-2026-2/verify_SA-2026-2.py

做法：①Müller-Breslau 影響線方程式（解析 §4.3）②三彎矩方程式 ③通用平面剛架直接勁度法逐點放單位載重
      三條路徑互相比對，並確認解析寫出的數值字串出現在 SA-2026-2.md；最後印 MISMATCHES: n。
"""
import os, math
HERE = os.path.dirname(os.path.abspath(__file__))
MD = open(os.path.join(HERE, "SA-2026-2.md"), encoding="utf-8").read().replace("\u2212", "-")   # 表格用 Unicode 減號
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

A_, B_ = 12.0, 16.0                       # 題目正本：AB、BC 跨長
rows, bad = [], 0
def chk(name, val, claim, nd=2, in_md=True):
    global bad
    ok = abs(val - float(claim.replace(",", ""))) <= 0.5 * 10 ** (-nd) + 1e-9
    found = (claim in MD) if in_md else True
    if not (ok and found): bad += 1
    rows.append((name, val, claim, "OK" if ok else "數值不符", "" if found else "解析中找不到此字串"))

# ① 影響線方程式（x 自 A；距 B 為 d）
def il(d):
    """d < 0：AB 跨距 B |d|；d > 0：BC 跨距 B d"""
    if d <= 0: x = A_ + d; return -x * (A_**2 - x**2) / (2 * A_ * (A_ + B_))
    u = B_ - d; return -u * (B_**2 - u**2) / (2 * B_ * (A_ + B_))
chk("θBA", A_ / (A_ + B_), "0.4286", 4); chk("θBC", B_ / (A_ + B_), "0.5714", 4)
xs = A_ / math.sqrt(3); us = B_ / math.sqrt(3)
chk("x* 距 A", xs, "6.928", 3); chk("AB 極值距 B", A_ - xs, "5.07"); chk("AB 極值", il(-(A_ - xs)), "-0.990", 3)
chk("u* 距 C", us, "9.238", 3); chk("BC 極值距 B", B_ - us, "6.76"); chk("BC 極值", il(B_ - us), "-1.760", 3)
for d, c in ((-9, "-0.603"), (-6, "-0.964"), (-3, "-0.844"), (4, "-1.500"), (8, "-1.714"), (12, "-1.071")):
    chk("縱距 d=%g" % d, il(d), c, 3)
# B 點斜率跳躍 = −1 rad（數值微分）
h = 1e-6
sl, sr = (il(0) - il(-h)) / h, (il(h) - il(0)) / h
chk("左斜率", sl, "0.4286", 4, in_md=False); chk("右斜率", sr, "-0.5714", 4, in_md=False)
chk("相對轉角", sl - sr, "1", 6, in_md=False)

# ② 三彎矩方程式（A、C 端彎矩為 0）
def tm(d):
    if d <= 0: x = A_ + d; return -x * (A_**2 - x**2) / A_ / (2 * (A_ + B_))
    u = B_ - d; return -u * (B_**2 - u**2) / B_ / (2 * (A_ + B_))
# ③ 直接勁度法：單位載重以極短均布（等效）近似 → 改用節點載重，於載重點設節點
def stiff(d):
    xp = A_ + d
    pts = sorted(set([0.0, A_, A_ + B_, xp]))
    nodes = {"n%d" % i: (p, 0.0) for i, p in enumerate(pts)}
    names = list(nodes)
    elems = [(names[i], names[i + 1], 1.0, 1e9, 0.0) for i in range(len(names) - 1)]
    fix = {}
    for n, (x, _) in nodes.items():
        if abs(x) < 1e-12: fix[n] = (1, 1, 0)
        elif abs(x - A_) < 1e-12 or abs(x - A_ - B_) < 1e-12: fix[n] = (0, 1, 0)
    nl = {n: (0.0, -1.0, 0.0) for n, (x, _) in nodes.items() if abs(x - xp) < 1e-12}
    U, out = frame_solve(nodes, elems, fix, nodal=nl)
    iB = [i for i, n in enumerate(names) if abs(nodes[n][0] - A_) < 1e-12][0]
    return out[iB][2] * -1                 # B 右側元素 i 端：M_sag = −M_i(ccw)
dev12 = dev13 = 0.0
for k in range(1, 58):
    d = -A_ + (A_ + B_) * k / 58
    if abs(d) < 1e-9: continue
    dev12 = max(dev12, abs(il(d) - tm(d))); dev13 = max(dev13, abs(il(d) - stiff(d)))
chk("①②最大差", dev12, "0", 6, in_md=False); chk("①③最大差", dev13, "0", 6, in_md=False)
# 數值搜尋極值
grid = [(-A_ + A_ * i / 12000) for i in range(1, 12000)]
dmin = min(grid, key=il); chk("搜尋 AB 極值距 B", -dmin, "5.07"); chk("搜尋 AB 極值", il(dmin), "-0.990", 3)
grid = [B_ * i / 16000 for i in range(1, 16000)]
dmin = min(grid, key=il); chk("搜尋 BC 極值距 B", dmin, "6.76"); chk("搜尋 BC 極值", il(dmin), "-1.760", 3)

for r in rows: print("%-18s %14.6f  %-8s %-6s %s" % r)
print("MISMATCHES:", bad)
