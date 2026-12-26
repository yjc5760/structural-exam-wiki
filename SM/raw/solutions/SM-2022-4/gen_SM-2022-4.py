# -*- coding: utf-8 -*-
"""SM-2022-4 圖解：懸臂式鋼板樁的淨壓力分布與四次式求根。
   所有數字由本檔依 SM-2022-4.md §4 重算，未從文字複製。"""
import sys, os, math
sys.path.insert(0, os.environ.get("STRUCTDRAW", os.path.expanduser("~/sd")))
from structdraw import Canvas, C, compose

R = math.radians
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "figs")

# ── 題給參數 ────────────────────────────────────────────
G, GSAT, GW, PHI = 16.5, 19.3, 9.81, 38.0
L1, L2 = 3.0, 6.0                      # 水位以上、水位至開挖面
GP = GSAT - GW                         # γ' = 9.49
KA_EX = math.tan(R(45 - PHI/2))**2     # 0.237943
KP_EX = math.tan(R(45 + PHI/2))**2     # 4.204036
# 全程用未捨入的 K 值計算（.md 內文所寫的 0.2379 / 4.2037 僅為顯示用近似）
KA, KP = KA_EX, KP_EX
DK = KP - KA
PA2 = G*L1*KA                          # 水位處主動土壓 11.776
SV9 = G*L1 + GP*L2                     # 106.44
PA3 = SV9*KA                           # 開挖面主動土壓 25.322
RATE = GP*DK                           # 37.635
L3 = PA3/RATE                          # 0.6728

# 合力與力臂（對零淨壓力點取矩）
P1, Z1 = 0.5*L1*PA2, L2 + L3 + L1/3.0
P2a, Z2a = PA2*L2, L3 + L2/2.0
P2b, Z2b = 0.5*L2*(PA3-PA2), L3 + L2/3.0
P3, Z3 = 0.5*L3*PA3, (2.0/3)*L3
PT = P1 + P2a + P2b + P3               # 137.476
MT = P1*Z1 + P2a*Z2a + P2b*Z2b + P3*Z3
ZB = MT/PT                             # 3.6914

# 四次式常數
A1 = (SV9*KP + GP*L3*DK)/RATE
A2 = 8*PT/RATE
A3 = 6*PT*(RATE*(2*ZB + L3) + SV9*KP)/RATE**2
A4 = PT*(6*ZB*SV9*KP + 6*ZB*GP*L3*DK + 4*PT)/RATE**2

def f(x):
    return x**4 + A1*x**3 - A2*x**2 - A3*x - A4

def bisect(lo, hi, n=200):
    for _ in range(n):
        m = 0.5*(lo+hi)
        if f(lo)*f(m) <= 0: hi = m
        else: lo = m
    return 0.5*(lo+hi)

L4 = bisect(1.0, 20.0)                 # 6.4516
DL = L3 + L4                           # 7.1244

# ══════════════════════════════════════════════════════════
# 圖一：淨壓力分布（A-C-D-E-F-G-B）
# ══════════════════════════════════════════════════════════
# E 以下：先朝開挖側增加到 F，再反向經過零到樁底 G（力與力矩平衡推得，即考卷四次式的來源）
P5 = SV9*KP + GP*L3*DK                 # 472.77
P3E = RATE*L4                          # 242.81（若一路增加到樁底的值）
P4G = P5 + RATE*L4                     # 715.58（樁底、填土側）
L5 = (P3E*L4 - 2*PT)/(P3E + P4G)       # 1.3476（反向段高度）
ZF = L4 - L5                           # F 在 E 下方 5.104 m
PF = RATE*ZF                           # 192.1


def fig1():
    W1, H1 = 1240, 860
    PSU, PSL = 0.075, 0.0125           # 壓力縮尺（m/kPa）：E 以上放大 6 倍，E 處為零故可換縮尺
    ZTOT = L1 + L2 + DL
    ZE = L1 + L2 + L3
    cv = Canvas(W1, H1, sx=42.0, ox=560, oy=110, bg=C["panel"])
    Yz = lambda z: (ZTOT - z)          # 深度 → 模型 y（向上為正）
    cv.panel()
    XG, XR = -13.0, 15.6
    # 右側為填土、左側為開挖（與考卷附圖同向）
    cv.polygon([(0, Yz(0)), (XR, Yz(0)), (XR, Yz(L1)), (0, Yz(L1))], "rgba(180,83,9,0.10)")
    cv.polygon([(0, Yz(L1)), (XR, Yz(L1)), (XR, Yz(L1+L2)), (0, Yz(L1+L2))], "rgba(29,78,216,0.07)")
    cv.polygon([(XG, Yz(L1)), (0, Yz(L1)), (0, Yz(L1+L2)), (XG, Yz(L1+L2))], "rgba(29,78,216,0.10)")
    cv.polygon([(XG, Yz(L1+L2)), (XR, Yz(L1+L2)), (XR, Yz(ZTOT)), (XG, Yz(ZTOT))],
               "rgba(107,118,132,0.12)")
    cv.line((0, Yz(0)), (XR, Yz(0)), C["member"], 2.2)
    cv.line((XG, Yz(L1)), (XR, Yz(L1)), C["deform"], 1.4, dash="7 4")
    cv.line((0, Yz(L1+L2)), (XR, Yz(L1+L2)), C["muted"], 1.2, dash="4 4")
    cv.line((XG, Yz(L1+L2)), (0, Yz(L1+L2)), C["member"], 2.6)
    for xw in (-6.0, 10.0):
        yw = Yz(L1)
        cv.polygon([(xw-0.30, yw+0.46), (xw+0.30, yw+0.46), (xw, yw)], "none", C["deform"], 2.0)
    cv.text_px(cv.X(-5.4), cv.Y(Yz(L1))-14, "兩側水位同高 ⇒ 靜水壓抵銷", 12, C["deform"],
               anchor="start", weight="700")
    cv.line((0, Yz(0)), (0, Yz(ZTOT)), C["member"], 5.4)      # 鋼板樁

    # ── E 以上：淨主動（填土側，推向開挖側）──
    cv.polygon([(0, Yz(0)), (PA2*PSU, Yz(L1)), (PA3*PSU, Yz(L1+L2)), (0, Yz(ZE))],
               "rgba(192,57,43,0.24)", C["load"], 2.4)
    for k in range(7):
        z = (L1+L2)*(k+0.5)/7.0
        q_ = PA2*z/L1 if z <= L1 else PA2 + (PA3-PA2)*(z-L1)/L2
        cv.arrow((q_*PSU, Yz(z)), (0.06, Yz(z)), C["load"], 1.5, 6)
    # ── E–F–H：淨被動（開挖側，推向填土側）；H–G：反向（填土側，推向開挖側）──
    zF, zH = ZE + ZF, ZE + ZF + L5*PF/(PF + P4G)
    cv.polygon([(0, Yz(ZE)), (-PF*PSL, Yz(zF)), (0, Yz(zH))], "rgba(29,78,216,0.22)", C["deform"], 2.4)
    cv.polygon([(0, Yz(zH)), (P4G*PSL, Yz(ZTOT)), (0, Yz(ZTOT))], "rgba(192,57,43,0.24)", C["load"], 2.4)
    for k in range(4):
        z = ZE + ZF*(k+0.9)/4.0
        cv.arrow((-RATE*(z-ZE)*PSL, Yz(z)), (-0.06, Yz(z)), C["deform"], 1.5, 6)
    for t in (0.45, 0.8):
        z = zH + (ZTOT-zH)*t
        cv.arrow((P4G*PSL*t, Yz(z)), (0.06, Yz(z)), C["load"], 1.5, 6)
    cv.line((-PF*PSL, Yz(zF)), (-P3E*PSL, Yz(ZTOT)), C["deform"], 1.3, dash="4 4")
    cv.text_px(cv.X(-P3E*PSL)-8, cv.Y(Yz(ZTOT))-8, "若不反向會到 %.1f kPa（錯）" % P3E, 11, C["muted"], anchor="end")

    def node(x, z, lab, col, dx=0, dy=0, an="start"):
        cv.dot((x, Yz(z)), 4.8, fill=col)
        cv.text_px(cv.X(x)+dx, cv.Y(Yz(z))+dy, lab, 12.5, col, anchor=an, weight="700")
    node(0, 0, "A", C["load"], 10, -12)
    node(PA2*PSU, L1, "C　p_{a2} = %.3f kPa" % PA2, C["load"], 12, 16)
    node(PA3*PSU, L1+L2, "D　p_{a3} = %.3f kPa" % PA3, C["load"], 12, -12)
    node(0, ZE, "E", C["accent"], -12, 4, "end")
    node(-PF*PSL, zF, "F　%.1f kPa（E 下 %.3f m）" % (PF, ZF), C["deform"], -12, 0, "end")
    node(P4G*PSL, ZTOT, "G　p_4 = %.1f kPa" % P4G, C["load"], 10, -4)
    cv.text_px(cv.X(0), cv.Y(Yz(ZTOT))+18, "B（樁底）", 12, C["member"], weight="700")
    cv.text_px(cv.X(1.0), cv.Y(Yz(ZE))+8, "E：淨壓力 = 0，L_3 = p_{a3}/[γ′(K_p − K_a)] = %.4f m" % L3,
               12.5, C["accent"], anchor="start", weight="700")
    cv.text_px(cv.X(5.0), cv.Y(Yz(zH))+2, "淨壓力反向段高 L_5 = %.3f m" % L5, 12, C["muted"], anchor="start")

    # 合力 P 與力臂（對 E 取）
    zb = ZE - ZB
    qx = (PA2 + (PA3-PA2)*(zb-L1)/L2)*PSU
    cv.arrow((qx+2.4, Yz(zb)), (qx+0.1, Yz(zb)), C["load"], 4.0, 12)
    cv.text_px(cv.X(qx+2.6), cv.Y(Yz(zb))-9, "P = %.3f kN/m" % PT, 13.5, C["load"], anchor="start", weight="700")
    cv.text_px(cv.X(qx+2.6), cv.Y(Yz(zb))+12, "作用點距 E：z_c = %.4f m" % ZB, 12, C["muted"], anchor="start")

    xd = XR - 0.5
    cv.dim((xd, Yz(0)), (xd, Yz(L1)), "L1 = 3 m", off=0, label_off=38, size=13)
    cv.dim((xd, Yz(L1)), (xd, Yz(L1+L2)), "L2 = 6 m", off=0, label_off=38, size=13)
    cv.dim((xd, Yz(L1+L2)), (xd, Yz(ZTOT)), "DL = 7.12 m", off=0, label_off=48, size=13)

    # 參數說明（開挖側上方空白處）
    tx = -12.6
    for i, (t, col, w) in enumerate([
            ("砂土：γ = 16.5、γ_{sat} = 19.3 kN/m³、φ′ = 38°", C["accent"], "700"),
            ("K_a = %.4f　K_p = %.4f　K_p − K_a = %.4f" % (KA, KP, DK), C["muted"], "400")]):
        cv.text_px(cv.X(tx), cv.Y(Yz(0.6))+i*21, t, 12.5, col, anchor="start", weight=w)
    for i, (t, col, w) in enumerate([
            ("水面下：γ′ = 19.3 − 9.81 = %.2f kN/m³" % GP, C["deform"], "700"),
            ("淨壓力變化率 γ′(K_p − K_a) = %.3f kPa/m" % RATE, C["muted"], "400"),
            ("p_4 = p_5 + γ′(K_p − K_a)L_4 = %.1f + %.1f = %.1f kPa" % (P5, P3E, P4G), C["muted"], "400")]):
        cv.text_px(cv.X(tx), cv.Y(Yz(4.6))+i*21, t, 12.5, col, anchor="start", weight=w)
    cv.text_px(cv.X(tx), cv.Y(Yz(L1+L2))-14, "開挖側（坑內開挖面）", 12.5, C["member"], anchor="start", weight="700")
    cv.text_px(cv.X(7.0), cv.Y(Yz(0))-14, "填土側", 12.5, C["member"], anchor="start", weight="700")
    cv.text_px(cv.X(tx), cv.Y(Yz(L1+L2+1.2)), "壓力縮尺：E 以上放大 6 倍", 11.5, C["muted"], anchor="start")
    # 平衡自我檢查
    fx = PT - 0.5*P3E*L4 + 0.5*(P3E + P4G)*L5
    mb = PT*(L4 + ZB) - 0.5*P3E*L4*L4/3 + 0.5*(P3E + P4G)*L5*L5/3
    assert abs(fx) < 0.05 and abs(mb) < 0.5, (fx, mb)
    return cv


# ══════════════════════════════════════════════════════════
# 圖二：四次式求根 + D_L 對安全係數的放大
# ══════════════════════════════════════════════════════════
def _seg(cv, x0, y0, x1, y1, col, w, dash=None):
    d = ' stroke-dasharray="%s"' % dash if dash else ""
    cv.parts.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" '
                    'stroke-width="%s" stroke-linecap="round"%s/>' % (x0, y0, x1, y1, col, w, d))


def _dot(cv, x, y, r, col):
    cv.parts.append('<circle cx="%.2f" cy="%.2f" r="%.1f" fill="%s" stroke="#FFFFFF" '
                    'stroke-width="2.2"/>' % (x, y, r, col))


def fig2():
    W2, H2 = 620, 560

    # ── (a) f(L4) 勘根曲線 ──
    xlo, xhi = 5.8, 7.0
    ylo, yhi = -700.0, 400.0
    ca = Canvas(W2, H2, sx=1.0, ox=0, oy=0, bg=C["panel"])
    ca.panel("(a) 四次式勘根：f 由負轉正只有一個正實根")
    L, Rr, T, B = 96, 42, 108, 96
    Xp = lambda x: L + (x-xlo)/(xhi-xlo)*(W2-L-Rr)
    Yp = lambda y: (H2-B) - (y-ylo)/(yhi-ylo)*(H2-T-B)
    for yv in range(-600, 401, 200):
        _seg(ca, Xp(xlo), Yp(yv), Xp(xhi), Yp(yv), C["border"], 1.0)
        ca.text_px(Xp(xlo)-9, Yp(yv), "%d" % yv, 11.5, C["muted"], anchor="end")
    _seg(ca, Xp(xlo), Yp(0), Xp(xhi), Yp(0), C["muted"], 2.0)
    _seg(ca, Xp(xlo), Yp(yhi), Xp(xlo), Yp(ylo), C["muted"], 1.8)
    for xv in [5.8, 6.0, 6.2, 6.4, 6.6, 6.8, 7.0]:
        _seg(ca, Xp(xv), Yp(ylo), Xp(xv), Yp(ylo)+6, C["muted"], 1.4)
        ca.text_px(Xp(xv), Yp(ylo)+20, "%.1f" % xv, 11.5, C["muted"])

    pts, n = [], 320
    for i in range(n+1):
        x = xlo + (xhi-xlo)*i/n
        y = f(x)
        if ylo <= y <= yhi:
            pts.append("%.2f,%.2f" % (Xp(x), Yp(y)))
    ca.parts.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="3.0" '
                    'stroke-linejoin="round"/>' % (" ".join(pts), C["load"]))

    # 勘根點（與 .md 表格同一組試算值）
    for xv, dx, dy in [(6.30, -14, 6), (6.40, -14, 6), (6.45, -14, 6), (6.50, 14, 4)]:
        _dot(ca, Xp(xv), Yp(f(xv)), 4.6, C["muted"])
        ca.text_px(Xp(xv)+dx, Yp(f(xv))+dy, "f(%.2f) = %+.2f" % (xv, f(xv)), 11,
                   C["muted"], anchor=("end" if dx < 0 else "start"))
    _dot(ca, Xp(L4), Yp(0), 6.6, C["load"])
    _seg(ca, Xp(L4), Yp(0), Xp(L4), Yp(ylo), C["load"], 1.6, dash="6 4")
    ca.text_px(Xp(L4)+12, Yp(ylo)-46, "L_4 = %.4f m" % L4, 13.5, C["load"],
               anchor="start", weight="700")
    ca.text_px(Xp(L4)+12, Yp(ylo)-26, "（f 在此由負變正）", 11.5, C["muted"], anchor="start")
    ca.text_px((Xp(xlo)+Xp(xhi))/2, Yp(ylo)+46, "試算深度 L_4 (m)", 13, C["text"])
    ca.text_px(Xp(xlo)-52, T-16, "f(L_4)", 13, C["text"], anchor="start")
    ca.text_px(Xp(xlo)-2, T-16,
               "f = L_4⁴ + %.3f L_4³ − %.3f L_4² − %.2f L_4 − %.2f" % (A1, A2, A3, A4),
               11.5, C["muted"], anchor="start")

    # ── (b) 臨界深度 ≠ 設計深度 ──
    cb = Canvas(W2, H2, sx=1.0, ox=0, oy=0, bg=C["panel"])
    cb.panel("(b) 臨界深度 ≠ 設計深度")
    DLS = round(L3, 4) + round(L4, 4)
    cb.text_px(W2/2, 92, "D_L = L_3 + L_4 = %.4f + %.4f = %.4f m"
               % (round(L3, 4), round(L4, 4), DLS), 14.5, C["load"], weight="700")
    cb.text_px(W2/2, 116, "（FS = 1.0 的臨界深度，不可直接施工）", 12, C["muted"])

    rows = [("×1.0（理論臨界）", DLS, C["load"], "剛好不倒，任何施工誤差都失敗"),
            ("×1.2（下限）", DLS*1.2, C["member"], "常用最小設計倍數"),
            ("×1.4（上限）", DLS*1.4, C["deform"], "軟弱或水位不確定時採用")]
    y0, barx, barw = 176, 160, 268
    smax = DLS*1.4
    for i, (lab, v, col, note) in enumerate(rows):
        y = y0 + i*96
        cb.text_px(barx-12, y, lab, 12.5, col, anchor="end", weight="700")
        cb.rect_px(barx, y-13, barw*v/smax, 26, col, 5)
        cb.text_px(barx + barw*v/smax + 10, y, "%.2f m" % v, 13, col,
                   anchor="start", weight="700")
        cb.text_px(barx, y+30, note, 11.5, C["muted"], anchor="start")
    yb = y0 + 3*96 - 6
    _seg(cb, 60, yb, W2-60, yb, C["border"], 1.4)
    cb.text_px(W2/2, yb+30, "設計貫入深度約 8.6 ~ 10.0 m　⇒　總樁長約 18 m", 13,
               C["text"], weight="700")
    cb.text_px(W2/2, yb+54, "等效做法：先把 K_p 除以 FS = 1.5 ~ 2.0 再重解四次式", 11.5,
               C["muted"])

    return [ca, cb]



# ══════ fig-1-problem：題目附圖重繪（2026-11-15，題目正本推廣 SM-U2-3 批 1）══════
# 幾何只取自題目正本 SM-2022-4-problem.md §4 判讀清單，不含任何解題結果。
# 用法：python gen_SM-2022-4.py [輸出資料夾]；只寫 SM-2022-4-fig-1-problem.svg 到該資料夾（預設本題 figs/）。
def _pgeo():
    sys.path.insert(0, os.path.join(HERE, ".."))      # SM/raw/solutions/geo.py
    import geo
    return geo


def _ground(cv, x0, x1, y, n=4, s=0.35):
    for k in range(n):
        x = x0 + (x1 - x0) * (k + 0.5) / n
        cv.line((x, y), (x - s, y - s), C["member"], 1.3)


def _wall(cv, x, y0, y1, t=0.18, fill="#3F4A5A"):
    cv.polygon([(x - t / 2, y0), (x + t / 2, y0), (x + t / 2, y1), (x - t / 2, y1)], fill)


def fig_problem(out):
    g = _pgeo()
    # 判讀清單：L1 = 3 m（水位面，兩側同高）、L2 = 6 m（開挖線）；L3、L4、DL 為所求，只畫符號（示意比例）
    L1_, L2_ = 3.0, 6.0
    L3S, L4S = 1.6, 3.4                         # 示意
    ZD, ZE, ZB = L1_ + L2_, L1_ + L2_ + L3S, L1_ + L2_ + L3S + L4S
    Wd, Ht = 900, 680
    XL, XR = -5.0, 6.0
    cv = Canvas(Wd, Ht, bg="#FFFFFF", **g.fit(Wd, Ht, (XL - 1.6, XR + 4.4), (-(ZB + 0.9), 1.0), 30, 30, 40, 40))
    Y = lambda d: -d
    g.soil_fill(cv, 0, XR, Y(L1_), Y(0), "rgba(180,83,9,0.12)")
    g.soil_fill(cv, 0, XR, Y(ZD), Y(L1_), "rgba(180,83,9,0.24)")
    g.soil_fill(cv, XL, XR, Y(ZB + 0.4), Y(ZD), "rgba(180,83,9,0.24)")
    cv.line((0, Y(0)), (XR, Y(0)), C["member"], 2.2)
    cv.line((XL, Y(L1_)), (XR, Y(L1_)), C["deform"], 1.5, dash="8 5")
    g.wt_symbol(cv, -3.6, Y(L1_), C["deform"], 0.12)
    g.wt_symbol(cv, XR - 0.6, Y(L1_), C["deform"], 0.12)
    cv.text_px(cv.X(-3.6), cv.Y(Y(L1_)) - 26, "水位面", 14, C["text"], weight="700")
    cv.line((XL, Y(ZD)), (XR, Y(ZD)), C["member"], 1.6, dash="10 4 2 4")
    _wall(cv, 0, Y(0), Y(ZB), 0.2)
    # 淨土壓力圖（示意形狀，僅標點名，不含數值）
    PC, PD, PF, PG = 1.0, 1.9, -2.2, 3.0
    pts = [(0, 0), (PC, L1_), (PD, ZD), (0, ZE), (PF, ZE + 0.72 * L4S), (PG, ZB)]
    cv.poly([(x, Y(z)) for x, z in pts], C["member"], 1.6)
    for x, z in ((0.55, 1.6), (1.4, 5.5), (1.0, ZD + 0.75)):
        cv.arrow((x * 0.98, Y(z)), (0.15, Y(z)), C["member"], 1.4, 7)
    for z in (ZE + 0.4 * L4S, ZE + 0.72 * L4S):
        x = PF * (z - ZE) / (0.72 * L4S)
        cv.arrow((x, Y(z)), (-0.15, Y(z)), C["member"], 1.4, 7)
    cv.arrow((2.0, Y(ZB - 0.15)), (0.15, Y(ZB - 0.15)), C["member"], 1.4, 7)
    zP = 6.3
    cv.arrow((3.6, Y(zP)), (0.15, Y(zP)), C["load"], 4.0, 13)
    cv.text_px(cv.X(3.8), cv.Y(Y(zP)), "P", 15, C["load"], anchor="start", weight="700")
    for lab, x, z, dx, dy in (("A", 0, 0, 0, -14), ("C", PC, L1_, 14, -10), ("D", PD, ZD, 14, -10), ("E", 0, ZE, 14, 12),
                              ("F", PF, ZE + 0.72 * L4S, -14, 10), ("G", PG, ZB, 10, 16), ("B", 0, ZB, 0, 18)):
        cv.text_px(cv.X(x) + dx, cv.Y(Y(z)) + dy, lab, 14, C["text"], weight="700")
    cv.math_px(cv.X(PC) + 30, cv.Y(Y(L1_)) + 16, "σ'_{1}", 13, C["text"])
    cv.math_px(cv.X(PD) - 34, cv.Y(Y(ZD)) - 10, "σ'_{2}", 13, C["text"])
    # 參數
    xp = XR + 0.4
    cv.text_px(cv.X(xp), cv.Y(Y(0.8)), "砂土", 13, C["text"], anchor="start", weight="700")
    cv.math_px(cv.X(xp), cv.Y(Y(1.5)), "γ = 16.5 kN/m^{3}，φ' = 38°".replace("，", ", "), 13, C["text"], anchor="start")
    cv.text_px(cv.X(xp), cv.Y(Y(4.4)), "砂土", 13, C["text"], anchor="start", weight="700")
    cv.math_px(cv.X(xp), cv.Y(Y(5.1)), "γ_{sat} = 19.3 kN/m^{3}, φ' = 38°", 13, C["text"], anchor="start")
    cv.text_px(cv.X(xp), cv.Y(Y(ZD + 1.6)), "砂土", 13, C["text"], anchor="start", weight="700")
    cv.math_px(cv.X(xp), cv.Y(Y(ZD + 2.3)), "γ_{sat} = 19.3 kN/m^{3}, φ' = 38°", 13, C["text"], anchor="start")
    cv.math_px(cv.X(xp), cv.Y(Y(ZB - 0.3)), "γ_{w} = 9.81 kN/m^{3}", 13, C["text"], anchor="start")
    # 尺寸線
    xa = -1.0
    cv.dim((xa, Y(L1_)), (xa, Y(0)), "L_{1} = 3 m", 0, C["dim"], 12.5, label_off=-40)
    cv.dim((xa, Y(ZD)), (xa, Y(L1_)), "L_{2} = 6 m", 0, C["dim"], 12.5, label_off=-40)
    cv.dim((-2.6, Y(ZE)), (-2.6, Y(ZD)), "L_{3}", 0, C["dim"], 12.5, label_off=-18)
    cv.dim((-2.6, Y(ZB)), (-2.6, Y(ZE)), "L_{4}", 0, C["dim"], 12.5, label_off=-18)
    cv.dim((XL + 0.3, Y(ZB)), (XL + 0.3, Y(ZD)), "D_{L} = ?", 0, C["dim"], 12.5, label_off=-30)
    cv.dim((-0.5, Y(ZE)), (-0.5, Y(zP)), "z̄", 0, C["dim"], 13, label_off=-12)
    cv.line((-0.65, Y(zP)), (-0.1, Y(zP)), C["dim"], 0.8, dash="2 3")
    for z in (ZE, ZB):
        cv.line((XL + 0.1, Y(z)), (-0.1, Y(z)), C["dim"], 0.8, dash="2 3")
    cv.text_px(cv.X(XL + 0.3), cv.Y(Y(ZB)) + 18, "H", 14, C["text"], weight="700")
    compose([cv], title="SM-2022-4 題目附圖重繪（淨土壓力圖為示意形狀）",
            sub="依題目正本判讀清單；水位面兩側同高（地表下 3 m），開挖線在地表下 9 m",
            note="攔錯用：L3 由開挖線量到零壓點 E，DL = L3 + L4 量到樁底 B；z̄ 是合力 P 到 E 的距離；兩側同水位，淨水壓為零。",
            path=os.path.join(out, "SM-2022-4-fig-1-problem.svg"))

if __name__ == "__main__":
    fig_problem(sys.argv[1] if len(sys.argv) > 1 else OUT)
    os.makedirs(OUT, exist_ok=True)
    c1 = fig1()
    compose([c1], title="SM-2022-4　懸臂式鋼板樁：淨土壓力分布與零淨壓力點",
            sub="γ = 16.5、γsat = 19.3、φ = 38°；L1 = 3 m、L2 = 6 m",
            note="陷阱：零淨壓力點 E 不在開挖面上，而在其下 %.4f m；合力 P 與力臂都要對 E 取。" % L3,
            path=os.path.join(OUT, "SM-2022-4-fig-1-net-pressure.svg"))
    compose(fig2(), title="SM-2022-4　四次式求根與設計貫入深度",
            sub="f(L4) = L4⁴ + A1·L4³ − A2·L4² − A3·L4 − A4 = 0，只取正實根",
            note="陷阱：L3 必須用未進位的 %.4f 相加；若先取 0.673 再相加會得 7.13，與正解差一個進位。" % L3,
            cols=2, path=os.path.join(OUT, "SM-2022-4-fig-2-quartic.svg"))
    print("Ka(exact)=%.6f Kp(exact)=%.6f ; 圖用 Ka=%.4f Kp=%.4f  γ'=%.2f  rate=%.4f"
          % (KA_EX, KP_EX, KA, KP, GP, RATE))
    print("p_a2=%.3f p_a3=%.3f  L3=%.4f" % (PA2, PA3, L3))
    print("P=%.3f  M=%.3f  zbar=%.4f" % (PT, MT, ZB))
    print("A1=%.3f A2=%.3f A3=%.2f A4=%.2f" % (A1, A2, A3, A4))
    for xv in (6.30, 6.40, 6.45, 6.4516, 6.50):
        print("  f(%.4f) = %+.2f" % (xv, f(xv)))
    print("L4=%.4f  DL=%.4f" % (L4, DL))
    print("P1=%.3f z1=%.4f | P2a=%.3f z2a=%.4f | P2b=%.3f z2b=%.4f | P3=%.3f z3=%.4f"
          % (P1, Z1, P2a, Z2a, P2b, Z2b, P3, Z3))
    print("M項 = %.3f %.3f %.3f %.3f ; σv9=%.2f ; σv9*Kp=%.3f ; γ'L3ΔK=%.3f ; rate²=%.2f"
          % (P1*Z1, P2a*Z2a, P2b*Z2b, P3*Z3, SV9, SV9*KP, GP*L3*DK, RATE**2))
    print("A3 括號 = %.2f ; A4 括號 = %.2f"
          % (RATE*(2*ZB+L3) + SV9*KP,
             6*ZB*SV9*KP + 6*ZB*GP*L3*DK + 4*PT))
