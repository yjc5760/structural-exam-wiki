#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RC-2026-3 梁柱接頭平面 — 題目附圖重繪腳本

用法：python gen_RC-2026-3.py [輸出目錄]（預設本資料夾 figs/）
重繪依據：題目正本 RC-2026-3-problem.md §4 判讀清單（2026-11-29 已確認）。只畫考卷給的東西，不含解題結果。
FIGURES
  fig-1-problem  題目附圖重繪  攔：當成四面有梁的內柱、E-W 向當成兩側有梁、忽略東梁偏心
解題圖解（2026-11-29）
  fig-2-ties     接頭橫向鋼筋配置  攔：N-S 減半後只留外箍（hx 超過 35 cm）、E-W 只用 3 肢
  fig-3-joint    兩向接頭剪力自由體＋需求/強度比較  攔：E-W 用 T+C、東梁 bj 照 ACI 取 70、套內柱係數
"""
import sys, os
sys.path.insert(0, os.environ.get("STRUCTDRAW_DIR", os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "skills", "struct-diagram", "scripts")))
from structdraw import Canvas, C, compose

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "figs")
TAG = "RC-2026-3"

# ── 判讀清單（RC-2026-3-problem.md §4，已確認）──
HC = 90.0              # #8 柱 90×90
BW = 70.0              # #7 梁寬
NS_OFF = (HC - BW) / 2 # #2 N-S 梁置中，兩側各 10（比例量測）
E_SOUTH = 0.0          # #1 東梁南緣與柱南面齊平
E_NORTH = HC - BW - E_SOUTH   # #1 東梁北緣距柱北面 20（比例量測）
NBAR = 6               # #8 每面 6 支（含角筋）
EB = 7.0               # 縱筋中心距柱面（示意，考卷未給）
LB = 85.0              # 梁畫出長度（示意）
R32 = 3.22 / 2


def fig1_problem():
    W, Hc = 760, 760
    s = 2.55
    # 模型座標：x 向東、y 向北，原點在柱西南角
    cv = Canvas(W, Hc, sx=s, ox=150, oy=200)
    cv.panel("柱梁接頭平面（重繪）", "依題目正本判讀清單 #1–#9")
    beam = "#EEF1F5"
    # N-S 梁：北、南兩側皆有（貫穿接頭）
    xn0, xn1 = NS_OFF, NS_OFF + BW
    cv.polygon([(xn0, HC), (xn1, HC), (xn1, HC + LB), (xn0, HC + LB)], beam, C["member"], 1.8)
    cv.polygon([(xn0, -LB * 0.55), (xn1, -LB * 0.55), (xn1, 0), (xn0, 0)], beam, C["member"], 1.8)
    # 東梁：南緣齊平柱南面
    ye0, ye1 = E_SOUTH, E_SOUTH + BW
    cv.polygon([(HC, ye0), (HC + LB * 1.3, ye0), (HC + LB * 1.3, ye1), (HC, ye1)], beam, C["member"], 1.8)
    # 柱
    cv.polygon([(0, 0), (HC, 0), (HC, HC), (0, HC)], "#D5DCE6", C["member"], 2.6)
    cv.poly([(4.5, 4.5), (HC - 4.5, 4.5), (HC - 4.5, HC - 4.5), (4.5, HC - 4.5), (4.5, 4.5)], C["member"], 1.8)
    pts = set()
    for i in range(NBAR):
        t = EB + (HC - 2 * EB) * i / (NBAR - 1)
        for p in ((t, EB), (t, HC - EB), (EB, t), (HC - EB, t)):
            pts.add((round(p[0], 6), round(p[1], 6)))
    for p in pts:
        cv.circle(p, R32, fill=C["member"], stroke=C["member"], w=1.0)
    cv.text((HC / 2, HC / 2 + 6), "柱 90×90", 14, C["text"], weight="700")
    cv.text((HC / 2, HC / 2 - 6), f"20-D32（每面 {NBAR} 支）", 12.5, C["muted"])
    # 標註
    cv.text((HC / 2, HC + LB * 0.55), "N-S 梁 70×90", 13, C["text"], weight="700")
    cv.text((HC / 2, HC + LB * 0.55 - 10), "頂、底各 5-D32", 12, C["muted"])
    cv.text((HC / 2, -LB * 0.3), "N-S 梁（連續）", 13, C["text"], weight="700")
    cv.text((HC + LB * 0.7, ye1 / 2 + 5), "東梁 70×90", 13, C["text"], weight="700")
    cv.text((HC + LB * 0.7, ye1 / 2 - 6), "頂、底各 5-D32", 12, C["muted"])
    cv.text((-14, HC / 2), "西面無梁", 14, C["accent"], "end", weight="700")
    # 方位
    cv.arrow((HC + LB * 1.05, HC + LB * 0.55), (HC + LB * 1.05, HC + LB * 0.95), C["muted"], 2.2, 9)
    cv.text((HC + LB * 1.05, HC + LB * 1.04), "N", 15, C["muted"], weight="700")
    # 尺寸
    cv.dim((0, HC + LB), (xn0, HC + LB), "≈10", off=-22, label_off=-12, color=C["accent"])
    cv.dim((xn1, HC + LB), (HC, HC + LB), "≈10", off=-22, label_off=-12, color=C["accent"])
    cv.dim((0, -LB * 0.55), (HC, -LB * 0.55), "90", off=24, label_off=12)
    cv.dim((HC, ye1), (HC, HC), "≈20", off=-22, label_off=-18, color=C["accent"])
    cv.dim((HC + LB * 1.3, ye0), (HC + LB * 1.3, ye1), "70", off=-22, label_off=-16)
    cv.line((HC, HC), (HC + 14, HC), C["dim"], 1, dash="3 3")
    cv.text_px(cv.X(HC + LB * 0.65), cv.Y(0) + 26, "東梁南緣與柱南面齊平（判讀 #1）", 12.5, C["accent"], weight="700")
    cv.text_px(cv.X(HC + LB * 0.65), cv.Y(0) + 50, "≈ 為比例量測（考卷無偏心尺寸線）；縱筋位置示意", 12, C["muted"])
    path = os.path.join(OUT, f"{TAG}-fig-1-problem.svg")
    compose([cv], title=f"{TAG} 題目附圖（圖三，重繪）",
            sub="中間樓層接頭：北、南、東三面有梁，西面無梁；所有梁 70×90、頂底各 5-D32，d = 82 cm",
            note="樓層平均高度 3.4 m（上下柱）；N-S 向兩側有梁、E-W 向只有東側一根梁",
            path=path)
    return path


FIGURES = [(fig1_problem, "§1（題目正本 §4）", "四面有梁的內柱、E-W 兩側有梁、忽略東梁偏心")]


# ══════════════════════════════════════════════════════════
# 解題圖解（數值由題給量現算，與 RC-2026-3.md §4 對照）
# ══════════════════════════════════════════════════════════
import math
FC, FY, FYT = 280.0, 4200.0, 4200.0
COVER, S, AB13, DB13, DB32 = 4.0, 10.0, 1.267, 1.27, 3.22
BC = HC - 2 * COVER
ACH = BC ** 2
ASH = S * BC * max(0.3 * (HC ** 2 / ACH - 1) * FC / FYT, 0.09 * FC / FYT)
NLEG = math.ceil(ASH / AB13)
EBAR = COVER + DB13 + DB32 / 2
SP = (HC - 2 * EBAR) / (NBAR - 1)
HX = 2 * SP
AS_B = 5 * 8.14
T = 1.25 * FY * AS_B
MPR = T * 0.9 * 82.0
LC = 340.0
VCOL_NS, VCOL_EW = 2 * MPR / LC, MPR / LC
VJ_NS, VJ_EW = 2 * T - VCOL_NS, T - VCOL_EW
GAMMA = 3.9            # 112 年版表 18.5.4.3（N-S：梁連續無圍束；E-W：梁不連續有圍束）


def bj_eff(off):
    """§15.4.2.4：梁腹兩側各加 min(h/4, 該側梁面至柱邊距離)"""
    return min(BW + min(HC / 4, off) + min(HC / 4, HC - BW - off), HC)


BJ_NS, BJ_EW = bj_eff(NS_OFF), bj_eff(E_SOUTH)
PV_NS = 0.85 * GAMMA * math.sqrt(FC) * BJ_NS * HC
PV_EW = 0.85 * GAMMA * math.sqrt(FC) * BJ_EW * HC


def fig2_ties():
    W, Hc = 720, 640
    s = 4.4
    cv = Canvas(W, Hc, sx=s, ox=W / 2 - HC * s / 2 + 20, oy=150)
    cv.panel("接頭橫向鋼筋（D13 @10 cm）", f"每方向 {NLEG} 肢 = 外箍 2 肢 + 繫筋 {NLEG - 2} 支")
    cv.polygon([(0, 0), (HC, 0), (HC, HC), (0, HC)], "#E4E9F0", C["member"], 2.4)
    o = COVER + DB13 / 2
    cv.poly([(o, o), (HC - o, o), (HC - o, HC - o), (o, HC - o), (o, o)], C["deform"], 2.6)
    pos = [EBAR + SP * i for i in range(NBAR)]
    sup = (0, 2, 3, NBAR - 1)                       # 被支撐縱筋（角筋＋第 3、4 支）
    for i in (2, 3):
        cv.line((pos[i], o), (pos[i], HC - o), C["accent"], 2.2)       # N-S 向繫筋（提供 E-W 向肢數）
        cv.line((o, pos[i]), (HC - o, pos[i]), C["accent"], 2.2)       # E-W 向繫筋
    for i, x in enumerate(pos):
        for j, y in enumerate(pos):
            if i in (0, NBAR - 1) or j in (0, NBAR - 1):
                on = (i in sup and j in (0, NBAR - 1)) or (j in sup and i in (0, NBAR - 1))
                cv.circle((x, y), DB32 / 2, fill=C["member"] if on else "#FFFFFF", stroke=C["member"], w=1.6)
    cv.dim((0, 0), (HC, 0), "90", off=46, label_off=13)
    cv.dim((o - DB13 / 2, 0), (HC - o + DB13 / 2, 0), f"bc = {BC:.0f}", off=22, label_off=12)
    cv.dim((HC, pos[0]), (HC, pos[1]), f"{SP:.2f}", off=24, label_off=26)
    cv.dim((0, pos[3]), (0, pos[5]), f"hx = {HX:.2f}", off=-30, label_off=-46)
    cv.text_px(cv.X(HC / 2), cv.Y(0) + 86, f"實心＝被支撐縱筋（第 1、3、4、6 支）；空心＝未支撐，淨距 {SP - DB32:.2f} cm（不超過 15）", 12.5, C["muted"])
    cv.text_px(cv.X(HC / 2), cv.Y(0) + 108, f"每方向 Ash = {NLEG} × 1.267 = {NLEG * AB13:.2f} cm²；需求 E-W {ASH:.2f}、N-S 減半 {ASH / 2:.2f}；藍＝外箍、橙＝繫筋", 12.5, C["accent"], weight="700")
    path = os.path.join(OUT, f"{TAG}-fig-2-ties.svg")
    compose([cv], title=f"{TAG} 圖 2　接頭橫向鋼筋配置",
            sub="§18.5.3.2：平行 E-W 不可減半，由 Ash 控制；平行 N-S 可減半，但少一支繫筋 hx 就超過 35 cm",
            note=f"hx = {HX:.2f} ≤ 35 cm；so = {10 + (35 - HX) / 3:.2f} cm ≥ s = 10 cm",
            path=path)
    return path


def _fbd(cv, title_sym, forces, vcol, vj, two):
    """接頭上半部水平自由體（像素座標示意）"""
    x0, x1, y0, y1 = 120, 280, 160, 300
    cv.rect_px(x0, y0, x1 - x0, y1 - y0, "#E4E9F0", 4, C["member"], 2)
    cv.rect_px(x0 + 30, 40 + 40, x1 - x0 - 60, y0 - 80, "#EEF1F5", 2, C["member2"], 1.4)
    cv.parts.append(f'<line x1="{x0+30}" y1="{y0-2}" x2="{x1-30}" y2="{y0-2}" stroke="{C["member2"]}" stroke-width="1"/>')
    cv.arrow(cv_inv(cv, (x1 - 40, 105)), cv_inv(cv, (x0 + 40, 105)), C["compr"], 3.0, 10)
    cv.math_px((x0 + x1) / 2, 92, f"V_{{col}} = {vcol/1000:.2f}", 13, C["compr"], weight="700")
    cv.arrow(cv_inv(cv, (x0 + 10, y0 + 40)), cv_inv(cv, (x1 + 110, y0 + 40)), C["tension"], 3.2, 10)
    cv.math_px(x1 + 60, y0 + 24, f"T = {forces[0]/1000:.2f}", 13, C["tension"], weight="700")
    if two:
        cv.arrow(cv_inv(cv, (x0 - 110, y0 + 40)), cv_inv(cv, (x0 - 4, y0 + 40)), C["tension"], 3.2, 10)
        cv.math_px(x0 - 60, y0 + 24, f"C = {forces[1]/1000:.2f}", 13, C["tension"], weight="700")
    cv.parts.append(f'<line x1="{x0-10}" y1="{y1-20}" x2="{x1+10}" y2="{y1-20}" stroke="{C["accent"]}" stroke-width="2" stroke-dasharray="6 4"/>')
    cv.math_px((x0 + x1) / 2, y1 + 20, f"V_{{j}} = {vj/1000:.1f}", 14, C["accent"], weight="700")


def cv_inv(cv, pxy):
    return ((pxy[0] - cv.ox) / cv.sx, (cv.h - pxy[1] - cv.oy) / cv.sx)


def fig3_joint():
    PW, PH = 420, 360
    a = Canvas(PW, PH); a.panel("N-S 向（兩側有梁）", "Vj = T + C − Vcol")
    _fbd(a, "NS", (T, T), VCOL_NS, VJ_NS, True)
    b = Canvas(PW, PH); b.panel("E-W 向（只有東梁）", "Vj = T − Vcol")
    _fbd(b, "EW", (T, 0), VCOL_EW, VJ_EW, False)
    c = Canvas(PW, PH); c.panel("需求／強度（tf）", f"係數 {GAMMA}、φ = 0.85")
    peak = max(PV_NS, PV_EW)
    for i, (nm, vj, pv, bj) in enumerate((("N-S", VJ_NS, PV_NS, BJ_NS), ("E-W", VJ_EW, PV_EW, BJ_EW))):
        y = 120 + i * 120
        c.text_px(40, y - 26, f"{nm}　bj = {bj:.0f} cm", 13, C["text"], "start", weight="700")
        c.rect_px(40, y - 12, 300 * pv / peak, 22, "#D7DEEA", 5)
        c.rect_px(40, y + 14, 300 * vj / peak, 22, C["accent"], 5)
        c.text_px(48 + 300 * pv / peak, y - 1, f"φVn {pv/1000:.2f}", 12, C["muted"], "start")
        c.text_px(48 + 300 * vj / peak, y + 25, f"Vj {vj/1000:.1f}（{100*vj/pv:.0f}%）", 12, C["accent"], "start", weight="700")
    c.text_px(PW / 2, PH - 40, "兩向皆 Vj ≤ φVn → OK", 14, C["bmd"], weight="700")
    path = os.path.join(OUT, f"{TAG}-fig-3-joint.svg")
    compose([a, b, c], title=f"{TAG} 圖 3　接頭剪力：自由體與需求／強度",
            sub=f"T = 1.25 fy As = {T/1000:.2f} tf；Mpr = T(0.9d) = {MPR/1e5:.2f} tf·m；ℓc = 340 cm",
            note="E-W 向只有一支梁：Vj 只有 T 一項；東梁偏心，bj = 70 + 0 + 20 = 90（§15.4.2.4 兩側分開加）",
            path=path)
    return path


FIGURES += [(fig2_ties, "§4 ㈠ Step 5", "N-S 減半後只留外箍、E-W 只用 3 肢"),
            (fig3_joint, "§4 ㈡ Step 10", "E-W 用 T+C、東梁 bj 照 ACI 取 70、套內柱係數")]


if __name__ == "__main__":
    for f, *_ in FIGURES:
        print(f())
