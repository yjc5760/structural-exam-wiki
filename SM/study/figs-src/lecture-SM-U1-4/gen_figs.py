"""lecture-SM-U1-4 圖解。數值取自 calcs.py（與題解對帳）。
用法：python3 gen_figs.py <lecture.html>"""
import sys, os, re, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'lecture-SM-U1-1')); sys.path.insert(0, HERE)
from svglib import *
from calcs import N, Icorner, newmark_radii, GW
FIG = {}
BRN, BLU, RED, GRN, ORG, PUR = "#6d4c41", "#1565c0", "#c62828", "#2e7d32", "#ef6c00", "#6a1b9a"
SAND, CLAY = "#fff3d6", "#d7ccc8"
def arr(x1, y1, x2, y2, c, mk, sw=2, dash=None):
    return L(x1, y1, x2, y2, c, sw, dash, f' marker-end="url(#{mk})"')
def box(x, y, w, h, lines, fill="#e3f2fd", stroke=BLU):
    s = [R(x - w/2, y - h/2, w, h, fill, stroke, 1.4, ' rx="8"')]
    for i, t_ in enumerate(lines): s.append(T(x, y - (len(lines) - 1)*9 + i*18 + 4, t_, 12.5))
    return "".join(s)
def dia(x, y, w, h, lines):
    s = [PG([(x, y - h/2), (x + w/2, y), (x, y + h/2), (x - w/2, y)], "#fff3e0", ORG, 1.4)]
    for i, t_ in enumerate(lines): s.append(T(x, y - (len(lines) - 1)*9 + i*18 + 4, t_, 12))
    return "".join(s)

def g0():
    """同一黏土層（厚 6 m、頂面在水位下 2 m）四種水況的 u 分布"""
    b = [arrow_defs((("g0r", RED),))]
    cases = [("① 靜水", 2, 8, "h 上下相同，沒有流動", "σ′ 為基準"),
             ("② 下方湧泉", 2, 10, "底部 h 高 2 m → 向上流", "σ′ 變小"),
             ("③ 上方抽降", 0, 8, "頂部 h 低 2 m → 向上流", "u 變小，σ′ 變大"),
             ("④ 下方抽水", 2, 6, "底部 h 低 2 m → 向下流", "u 變小，σ′ 變大")]
    for i, (nm, ut, ub, l1, l2) in enumerate(cases):
        ox = 18 + i*196; top, bot = 66, 246; X = lambda v: ox + 14 + v*14
        b.append(T(ox + 84, 34, nm, 13.5, "#0d47a1", weight=700))
        b.append(R(ox + 4, top, 160, bot - top, "#f3ece6", BRN, 1))
        b.append(L(X(0), top, X(0), bot, "#455a64", 1.3))
        b.append(PL([(X(2), top), (X(8), bot)], MUT, 1.4, "5,4"))
        b.append(PL([(X(ut), top), (X(ub), bot)], BLU, 2.8))
        b.append(T(X(ut), top - 7, f"{ut}γ_{{w}}" if ut else "0", 11.5, BLU, "middle", 700))
        b.append(T(X(ub), bot + 17, f"{ub}γ_{{w}}", 11.5, BLU, weight=700))
        if i:
            up = i < 3
            b.append(arr(ox + 148, 200 if up else 110, ox + 148, 130 if up else 180, RED, "g0r", 2.4))
        b.append(T(ox + 84, bot + 40, l1, 11.5, INK)); b.append(T(ox + 84, bot + 58, l2, 12, RED if i == 1 else GRN if i else MUT, weight=700))
    b.append(T(400, 330, "藍實線＝實際 u，灰虛線＝靜水 u，紅箭頭＝流向。層頂、層底的 h 決定兩個端點，中間連直線（穩定滲流、均質）", 11.5, MUT))
    return svg(800, 342, b)

def profile(b, ox, w, top, H, zmax, vmax, layers, series, title, xt):
    X = lambda v: ox + v/vmax*w; Y = lambda z: top + z/zmax*H
    for z0, z1, c, nm in layers:
        b.append(R(ox, Y(z0), w, Y(z1) - Y(z0), c, "#bcaaa4", .8))
    b.append(L(ox, top, ox, top + H, "#455a64", 1.4)); b.append(L(ox, top, ox + w, top, "#455a64", 1.4))
    for v in xt: b.append(T(X(v), top - 8, f"{v}", 10.5, MUT)); b.append(L(X(v), top, X(v), top + H, "#fff", 1))
    b.append(T(ox + w/2, top - 28, title, 12.5, "#0d47a1", weight=700))
    for pts, c, sw, d in series: b.append(PL([(X(v), Y(z)) for v, z in pts], c, sw, d))
    return X, Y

def g1():
    r = N['21_1']; b = []
    top, H = 76, 250; Y = lambda z: top + z/9*H
    # 左：剖面與兩支豎管
    b.append(R(20, Y(0), 230, Y(1) - Y(0), "#fff8e1", "#bcaaa4", .8)); b.append(R(20, Y(1), 230, Y(3) - Y(1), SAND, "#bcaaa4", .8))
    b.append(R(20, Y(3), 230, Y(9) - Y(3), CLAY, "#8d6e63", .8)); b.append(R(20, Y(9), 230, 34, SAND, "#bcaaa4", .8))
    b.append(T(30, Y(.5) + 4, "乾砂 18", 11, INK, "start")); b.append(T(30, Y(2) + 4, "飽和砂 20", 11, INK, "start"))
    b.append(T(30, Y(6) + 4, "飽和黏土 19", 11, INK, "start")); b.append(T(30, Y(9) + 22, "砂（湧泉壓力）", 11, INK, "start"))
    for x, zt, zb, lab in ((150, 1, 3, "h_{A} = −1"), (205, -1, 9, "h_{C} = +1")):
        b.append(R(x, Y(zt) - 6, 9, Y(zb) - Y(zt) + 6, "#fff", "#546e7a", 1)); b.append(R(x + 1, Y(zt), 7, Y(zb) - Y(zt), "#4fc3f7"))
        b.append(T(x + 5, Y(zt) - 12, lab, 11, BLU, weight=700))
    for z, n in zip(r['z'], "ABC"): b.append(C(120, Y(z), 3.6, PUR)); b.append(T(110, Y(z) - 5, n, 12, PUR, weight=700))
    # 右：σ、u、σ'
    lay = [(0, 1, "#fffdf5", ""), (1, 3, "#fffaf0", ""), (3, 9, "#f3ece6", "")]
    s, u, us, e, es = (r[k] for k in ('s', 'u', 'us', 'e', 'es'))
    X, Y2 = profile(b, 290, 150, top, H, 9, 200, lay, [([(0, 0), (18, 1), (s[0], 3), (s[2], 9)], INK, 2.6, None)], "σ (kPa)", (0, 100, 200))
    for v, z in zip(s, r['z']): b.append(C(X(v), Y2(z), 3.4, INK)); b.append(T(X(v) - (7 if z < 9 else 14), Y2(z) + 14 if z < 9 else Y2(z) - 8, f"{v:g}", 11.5, INK, "end", 700))
    X, Y2 = profile(b, 460, 150, top, H, 9, 125, lay, [([(us[0], 3), (us[2], 9)], MUT, 1.6, "5,4"), ([(0, 0), (0, 1), (u[0], 3), (u[2], 9)], BLU, 2.8, None)], "u (kPa)", (0, 50, 100))
    for v, z in zip(u, r['z']): b.append(C(X(v), Y2(z), 3.4, BLU)); b.append(T(X(v) + 6, Y2(z) - 7, f"{v:.2f}", 11.5, BLU, "start", 700))
    b.append(T(X(us[2]) - 22, Y2(9) - 24, "靜水", 11, MUT, "end")); b.append(T(X(us[2]) - 22, Y2(9) - 9, f"{us[2]:.1f}", 11, MUT, "end"))
    X, Y2 = profile(b, 630, 150, top, H, 9, 110, lay, [([(es[0], 3), (es[2], 9)], MUT, 1.6, "5,4"), ([(0, 0), (18, 1), (e[0], 3), (e[2], 9)], GRN, 2.8, None)], "σ′ (kPa)", (0, 50, 100))
    for v, z in zip(e, r['z']): b.append(C(X(v), Y2(z), 3.4, GRN)); b.append(T(X(v) - 7, Y2(z) + (14 if z < 9 else -8), f"{v:.2f}", 11.5, GRN, "end", 700))
    b.append(T(400, 384, "灰虛線＝誤用靜水壓（水位以下深度 × γ_{w}）：B 點 u 少算 9.8、C 點少算 19.6 kPa，σ′ 就多算同樣的數", 11.5, RED))
    return svg(800, 396, b)

def g2():
    r = N['20_1']; s = r['s']; b = []
    top, H = 66, 280; zm = 4.9
    lay = [(0, 2.1, "#fffdf5", ""), (2.1, 3.0, "#e1f5fe", ""), (3.0, 4.9, "#f3ece6", "")]
    Y = lambda z: top + z/zm*H
    for z0, z1, c, _ in lay: b.append(R(20, Y(z0), 130, Y(z1) - Y(z0), {"#fffdf5": SAND, "#e1f5fe": "#cfe8f3", "#f3ece6": CLAY}[c], "#8d6e63", .8))
    for z, t_ in ((1.05, "乾砂 γ_{d} 17.33"), (2.55, "毛細 S = 50%"), (3.95, "飽和黏土 17.66")): b.append(T(85, Y(z) + 4, t_, 11.5, INK))
    for z, n in ((0, "A"), (2.1, "B"), (3.0, "C"), (4.9, "D")): b.append(T(160, Y(z) + 4, n, 12.5, PUR, "start", 700))
    b.append(T(85, Y(3.0) - 6, "▽", 12, BLU))
    X, _ = profile(b, 200, 170, top, H, zm, 100, lay, [([(s[0], 0), (s[1], 2.1), (s[2], 3), (s[3], 4.9)], INK, 2.6, None)], "σ (kPa)", (0, 50, 100))
    for v, z in ((s[1], 2.1), (s[2], 3.0), (s[3], 4.9)): b.append(C(X(v), Y(z), 3.4, INK)); b.append(T(X(v) - (7 if z < 4 else 14), Y(z) + (15 if z < 4 else -8), f"{v:.2f}", 11.5, INK, "end", 700))
    # u 軸含負值
    ox, w = 400, 170; Xu = lambda v: ox + (v + 10)/35*w
    for z0, z1, c, _ in lay: b.append(R(ox, Y(z0), w, Y(z1) - Y(z0), c, "#bcaaa4", .8))
    b.append(L(Xu(0), top, Xu(0), top + H, "#455a64", 1.4)); b.append(L(ox, top, ox + w, top, "#455a64", 1.4))
    for v in (-10, 0, 10, 20): b.append(T(Xu(v), top - 8, f"{v}".replace("-", "−"), 10.5, MUT))
    b.append(T(ox + w/2, top - 28, "u (kPa)", 12.5, "#0d47a1", weight=700))
    b.append(PL([(Xu(0), Y(0)), (Xu(0), Y(2.1)), (Xu(r['uB']), Y(2.1)), (Xu(0), Y(3)), (Xu(r['uD']), Y(4.9))], BLU, 2.8))
    b.append(T(Xu(r['uB']) + 2, Y(2.1) - 8, "−4.41", 11.5, RED, "middle", 700)); b.append(T(Xu(r['uD']) - 16, Y(4.9) - 8, "18.64", 11.5, BLU, "end", 700))
    b.append(T(Xu(3), Y(2.6) + 4, "吸力", 11.5, RED, "start"))
    e = (s[1], s[1] - r['uB'], s[2], s[3] - r['uD'])
    X, _ = profile(b, 600, 170, top, H, zm, 100, lay, [([(0, 0), (e[0], 2.1), (e[1], 2.1), (e[2], 3), (e[3], 4.9)], GRN, 2.8, None)], "σ′ (kPa)", (0, 50, 100))
    b.append(T(X(e[0]) - 7, Y(2.1) - 4, f"{e[0]:.2f}", 11.5, GRN, "end", 700)); b.append(T(X(e[1]) + 8, Y(2.1) + 16, f"{e[1]:.2f}", 11.5, RED, "start", 700))
    b.append(T(X(e[2]) - 7, Y(3) + 14, f"{e[2]:.2f}", 11.5, GRN, "end", 700)); b.append(T(X(e[3]) - 7, Y(4.9) - 8, f"{e[3]:.2f}", 11.5, GRN, "end", 700))
    b.append(T(400, 372, "σ 是連續折線；u 在 B 點（乾砂／毛細交界）跳到負值，σ′ 就在同一點往右跳 4.41 kPa", 11.5, MUT))
    return svg(800, 384, b)

def g3():
    r = N['26_3']; b = [T(400, 24, "SM-2026-3：2 m 深處，水位由下方升到地表（長條按比例）", 13.5, "#0d47a1", weight=700)]
    base, sc = 250, 4.6
    for g, (nm, k, f, c, note) in enumerate((("總應力 σ", 's', "#b0bec5", "#546e7a", "＋2.82：孔隙的空氣換成水，土變重"), ("孔隙水壓 u", 'u', "#90caf9", BLU, "＋19.62：由 0 變成 2 m 水頭"), ("有效應力 σ′", 'e', "#a5d6a7", GRN, "−16.80：少了近一半"))):
        a, d = r[k]; ox = 70 + g*245
        b.append(R(ox, base - a*sc, 58, a*sc, f, c, 1, ' opacity="0.5"')); b.append(R(ox + 72, base - d*sc, 58, d*sc, f, c, 1.4))
        b.append(T(ox + 29, base - a*sc - 7, f"{a:.2f}", 12, INK)); b.append(T(ox + 101, base - d*sc - 7, f"{d:.2f}", 12, INK, weight=700))
        b.append(T(ox + 29, base + 16, "前", 11, MUT)); b.append(T(ox + 101, base + 16, "後", 11, MUT))
        b.append(T(ox + 65, base + 38, nm, 13, INK, weight=700)); b.append(T(ox + 65, base + 57, note, 11.5, c))
    b.append(L(40, base, 760, base, "#455a64", 1.3))
    return svg(800, 322, b)

def g4():
    b = [arrow_defs((("g4a", "#455a64"),))]
    U = 2.3; ox, oy = 40, 60; X = lambda x: ox + x*U; Y = lambda y: oy + (80 - y)*U
    # 平面：下方 120×40 (y 0–40)、上方 40×40 (x 40–80, y 40–80)，A(40,40)
    for x0, x1, y0, y1, c, t1, t2 in ((40, 80, 40, 80, "#ffe0b2", "① 40 × 40", "I = 0.1752"), (0, 40, 0, 40, "#c8e6c9", "② 40 × 40", "I = 0.1752"), (40, 120, 0, 40, "#bbdefb", "③ 80 × 40", "I = 0.1999")):
        b.append(R(X(x0), Y(y1), (x1 - x0)*U, (y1 - y0)*U, c, "#455a64", 1.4))
        b.append(T(X((x0 + x1)/2), Y((y0 + y1)/2) - 2, t1, 12.5, INK, weight=700)); b.append(T(X((x0 + x1)/2), Y((y0 + y1)/2) + 16, t2, 12, INK))
    b.append(C(X(40), Y(40), 5.5, RED)); b.append(T(X(40) - 9, Y(40) - 9, "A", 14, RED, "end", 700))
    b.append(T(X(60), 34, "平面：A 是三塊共同的角", 13, "#0d47a1", weight=700))
    b.append(hdim(Y(0) + 18, X(0), X(40), MUT)); b.append(hdim(Y(0) + 18, X(40), X(120), MUT))
    b.append(T(X(20), Y(0) + 36, "40 m", 11, MUT)); b.append(T(X(80), Y(0) + 36, "80 m", 11, MUT))
    # 右：Newmark 圖疊上 T 形，1 Unit = 40 m
    cx, cy, s = 590, 178, 58/40; rr = newmark_radii()
    b.append(T(cx, 34, "影響圖：1 Unit＝40 m，A 放圓心", 13, "#0d47a1", weight=700))
    P = lambda x, y: (cx + x*s, cy - y*s)
    b.append(PG([P(0, 0), P(0, 40), P(40, 40), P(40, 0), P(80, 0), P(80, -40), P(-40, -40), P(-40, 0)], "#ffcc80", ORG, 2, ' opacity="0.65"'))
    for r in rr: b.append(f'<circle cx="{cx}" cy="{cy}" r="{r*58:.1f}" fill="none" stroke="#90a4ae" stroke-width="0.8"/>')
    R9 = rr[-1]*58
    for i in range(20):
        a = 2*math.pi*i/20; b.append(L(cx, cy, cx + (R9 + 12)*math.cos(a), cy + (R9 + 12)*math.sin(a), "#b0bec5", .7))
    b.append(C(cx, cy, 5, RED))
    b.append(hdim(326, cx - 29, cx + 29, INK)); b.append(T(cx + 40, 330, "1 Unit", 11.5, INK, "start"))
    b.append(T(400, 362, f"切塊：200 ×（0.1752＋0.1752＋0.1999）＝110.06 kPa　｜　數格：約 {N['nm']:.0f} 格 × 0.005 × 200 ≈ {N['nm']:.0f} kPa", 12.5, INK, weight=700))
    return svg(800, 376, b)

def g5():
    """方形基礎 B×B：中心、角點、2:1 沿深度"""
    b = []; ox, top, w, H = 90, 60, 420, 290; X = lambda v: ox + v*w; Y = lambda z: top + z/3*H
    b.append(R(ox, top, w, H, "#fbfaf7", "#cfd8dc", 1))
    for v in (0, .25, .5, .75, 1): b.append(L(X(v), top, X(v), top + H, "#eceff1", 1)); b.append(T(X(v), top - 8, f"{v:g}", 11, MUT))
    for z in (0, 1, 2, 3): b.append(L(ox, Y(z), ox + w, Y(z), "#eceff1", 1)); b.append(T(ox - 8, Y(z) + 4, f"{z}B", 11, MUT, "end"))
    b.append(T(ox + w/2, 32, "方形均布荷重下的 Δσ_{z} / q", 13.5, "#0d47a1", weight=700)); b.append(T(ox - 40, top - 8, "深度", 11, MUT))
    zs = [i/60 for i in range(1, 181)]
    cen = [(X(4*Icorner(.5/z, .5/z)), Y(z)) for z in zs]; cor = [(X(Icorner(1/z, 1/z)), Y(z)) for z in zs]; two = [(X(1/(1 + z)**2), Y(z)) for z in [0] + zs]
    b += [PL([(X(1), Y(0))] + cen, RED, 2.8), PL([(X(.25), Y(0))] + cor, BLU, 2.8), PL(two, ORG, 2.4, "7,4")]
    ic, ik = 4*Icorner(.5, .5), Icorner(1, 1)
    b += [C(X(ic), Y(1), 4, RED), C(X(ik), Y(1), 4, BLU), C(X(.25), Y(1), 4, ORG)]
    for i, (c, h, l1, l2) in enumerate(((RED, "中心點（切成四塊角隅）", f"z = B：{ic:.3f}", "4 × I(0.5, 0.5)"), (ORG, "2:1 法（該深度的平均）", "z = B：0.250", "1/(1+1)²"), (BLU, "角點（一塊角隅）", f"z = B：{ik:.3f}", "地表處為 0.25"))):
        y = 96 + i*88; b.append(L(536, y - 4, 562, y - 4, c, 3, "7,4" if c == ORG else None)); b.append(T(570, y, h, 12.5, c, "start", 700))
        b.append(T(570, y + 20, l1, 12, INK, "start")); b.append(T(570, y + 38, l2, 11.5, MUT, "start"))
    return svg(800, 366, b)

def g6():
    r = N['04_2']; Cc, Rr, P = r['C'], r['R'], r['P']; b = [arrow_defs((("g6a", BLU), ("g6b", GRN), ("g6r", RED)))]
    # 左：土壤單元
    ax, ay = 40, 250; w = 230; th1, th2 = math.radians(20), math.radians(51)
    xt = w*math.tan(th2)/(math.tan(th1) + math.tan(th2)); yt = xt*math.tan(th1)
    b.append(PG([(ax, ay), (ax + xt, ay - yt), (ax + w, ay)], "#f3ece6", BRN, 1.8)); b.append(T(150, 34, "土壤單元（角度按比例）", 13, "#0d47a1", weight=700))
    mx, my = ax + xt*.5, ay - yt*.5; n = (-math.sin(th1), -math.cos(th1))
    b.append(arr(mx + n[0]*52, my + n[1]*52, mx + n[0]*4, my + n[1]*4, BLU, "g6a")); b.append(T(mx + n[0]*52 - 4, my + n[1]*52 - 8, "2", 13, BLU, weight=700))
    b.append(arr(mx - 40*math.cos(th1) + n[0]*10, my + 40*math.sin(th1) + n[1]*10, mx - 8*math.cos(th1) + n[0]*10, my + 8*math.sin(th1) + n[1]*10, BLU, "g6a")); b.append(T(mx - 48, my - 6, "τ 2", 12, BLU, "end"))
    qx, qy = ax + (xt + w)/2, ay - yt/2; m = (math.sin(th2), -math.cos(th2))
    b.append(arr(qx + m[0]*56, qy + m[1]*56, qx + m[0]*4, qy + m[1]*4, GRN, "g6b")); b.append(T(qx + m[0]*56 + 4, qy + m[1]*56 - 6, "5", 13, GRN, "start", 700))
    b.append(arr(qx + 27 + m[0]*9, qy + 33 + m[1]*9, qx + 9 + m[0]*9, qy + 11 + m[1]*9, GRN, "g6b")); b.append(T(qx + 38, qy + 22, "τ 3", 12, GRN, "start"))
    b.append(T(ax + 52, ay - 5, "20°", 11, MUT)); b.append(T(ax + w - 27, ay - 8, "51°", 11, MUT)); b.append(T(ax + w/2, ay + 20, "水平面（待求 σ_{h}、τ_{h}）", 12, INK))
    # 右：圓
    U = 46; ox, oy = 330, 190; X = lambda v: ox + v*U; Y = lambda v: oy - v*U
    b.append(L(X(0) - 6, Y(0), X(9), Y(0), "#455a64", 1.4)); b.append(L(X(0), Y(3.6), X(0), Y(-3.6), "#455a64", 1.4))
    b.append(T(X(9) + 4, Y(0) + 4, "σ", 13, INK, "start")); b.append(T(X(0) + 4, Y(3.6) + 2, "τ", 13, INK, "start"))
    b.append(f'<circle cx="{X(Cc):.1f}" cy="{Y(0):.1f}" r="{Rr*U:.1f}" fill="#f3e5f5" fill-opacity="0.5" stroke="{PUR}" stroke-width="2.2"/>')
    b.append(L(X(2), Y(-2), X(P[0]), Y(P[1]), BLU, 1.8, "6,4")); b.append(L(X(5), Y(3), X(P[0]), Y(P[1]), GRN, 1.8, "6,4")); b.append(L(X(P[0]), Y(0), X(Cc), Y(Rr), ORG, 1.8, "6,4"))
    b.append(C(X(Cc), Y(0), 3.5, PUR)); b.append(T(X(Cc), Y(0) + 18, "C 4.333", 11.5, PUR))
    b.append(C(X(2), Y(-2), 5, BLU)); b.append(T(X(2) - 8, Y(-2) + 16, "左斜面 (2, −2)", 12, BLU, "end", 700))
    b.append(C(X(5), Y(3), 5, GRN)); b.append(T(X(5) + 8, Y(3) - 8, "右斜面 (5, 3)", 12, GRN, "start", 700))
    b.append(C(X(Cc - Rr), Y(0), 5, RED)); b.append(T(X(Cc - Rr) - 6, Y(0) - 10, "σ_{3} 1.26", 12, RED, "end", 700))
    b.append(C(X(P[0]), Y(0), 6, RED)); b.append(T(X(P[0]) + 8, Y(0) - 10, "σ_{1} 7.41", 12, RED, "start", 700)); b.append(T(X(P[0]) + 8, Y(0) + 20, "極點 P", 12, RED, "start", 700))
    b.append(C(X(Cc), Y(Rr), 4.5, ORG)); b.append(T(X(Cc) - 8, Y(Rr) - 8, "τ_{max} 3.07", 12, ORG, "end", 700))
    b.append(T(X(4.4), Y(-1.35) + 16, "平行左斜面 20°", 11.5, BLU, "start")); b.append(T(X(6.95), Y(1.95), "平行右斜面 51°", 11.5, GRN, "start"))
    b.append(T(400, 372, "過 (2, −2) 畫 20° 線、過 (5, 3) 畫 51° 線，兩線交在圓上同一點 P；從 P 畫水平線碰到 (1.26, 0) → 水平面就是最小主應力面", 11.5, INK))
    return svg(800, 384, b)

def g7():
    b = [arrow_defs((("g7k", "#455a64"),))]; k = lambda *a: arr(*a, "#455a64", "g7k", 1.6); ln = lambda p: PL(p, "#455a64", 1.6)
    cx = 400
    b.append(box(cx, 32, 420, 38, ["① 問的是「剖面上的應力」、「增量」還是「某方向的面」？"]))
    b.append(k(cx, 51, cx, 74)); b.append(dia(cx, 108, 220, 66, ["題目類型？"]))
    b.append(k(cx - 110, 108, 232, 108)); b.append(T(262, 98, "剖面", 11.5, MUT)); b.append(box(130, 108, 200, 46, ["單位重有給嗎？", "沒給 → 三相圖推 γ_{t}、γ_{sat}"], "#e8f5e9", GRN))
    b.append(k(cx + 110, 108, 568, 108)); b.append(T(538, 98, "斜面", 11.5, MUT)); b.append(box(670, 108, 200, 46, ["莫爾圓：兩點定圓心", "（到圓心等距）"], "#ede7f6", PUR))
    b.append(k(670, 131, 670, 170)); b.append(box(670, 196, 200, 50, ["轉 2θ 或極點法", "先宣告正負號"], "#ede7f6", PUR))
    b.append(k(cx, 141, cx, 172)); b.append(T(cx + 8, 162, "外加荷重", 11.5, MUT, "start")); b.append(dia(cx, 208, 210, 66, ["面積多大？", "點在哪？"]))
    b.append(k(130, 131, 130, 172)); b.append(dia(130, 208, 220, 70, ["上下邊界", "h 相同？"]))
    b.append(k(80, 233, 80, 280)); b.append(T(74, 262, "是", 11.5, GRN, "end", 700)); b.append(box(80, 304, 130, 46, ["靜水", "u = γ_{w} × 水下深"], "#e3f2fd", BLU))
    b.append(k(185, 232, 220, 280)); b.append(T(214, 256, "否", 11.5, RED, "start", 700)); b.append(box(228, 304, 146, 46, ["h 線性內插", "u = (h − z)γ_{w}"], "#e3f2fd", BLU))
    b.append(k(cx, 241, cx, 280)); b.append(box(cx, 312, 176, 62, ["有限矩形：切塊疊加", "大面積：q 直接加", "指定 2:1 才用 2:1"], "#fff8e1", ORG))
    b.append(ln([(80, 327), (80, 384)])); b.append(ln([(228, 327), (228, 384)])); b.append(ln([(80, 384), (228, 384)])); b.append(k(228, 384, 268, 384))
    b.append(k(cx, 343, cx, 364)); b.append(box(cx, 384, 260, 38, ["σ = Σγh＋Δσ，σ′ = σ − u"], "#e3f2fd", BLU))
    b.append(ln([(670, 221), (670, 384)])); b.append(k(cx, 403, cx, 428))
    b.append(box(cx, 450, 560, 42, ["檢查：σ′ 往下遞增？　交界面兩側都寫？　I ≤ 0.25？　γ_{w} 與假設寫了？"], "#ede7f6", PUR))
    b.append(ln([(670, 384), (670, 410)])); b.append(k(670, 410, 640, 427))
    return svg(800, 482, b)

FIG.update(g0=g0(), g1=g1(), g2=g2(), g3=g3(), g4=g4(), g5=g5(), g6=g6(), g7=g7())

def inject(path):
    s = open(path, encoding='utf-8').read()
    for k_, v in FIG.items():
        tag = f'<!--FIG:{k_}-->'
        if s.count(tag) != 1: raise SystemExit(f'marker {tag} count = {s.count(tag)}')
        s = re.sub(re.escape(tag) + r'\s*<svg\b.*?</svg>', lambda m: tag + '\n' + v, s, flags=re.S)
    open(path, 'w', encoding='utf-8', newline='').write(s); print('injected', len(FIG))

if __name__ == '__main__':
    if len(sys.argv) > 1: inject(sys.argv[1])
    else: print('ok', len(FIG))
