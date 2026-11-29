#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RC-2026-2 柱斷面 — 題目附圖重繪腳本

用法：python gen_RC-2026-2.py [輸出目錄]（預設本資料夾 figs/）
重繪依據：題目正本 RC-2026-2-problem.md §4 判讀清單（2026-11-29 已確認）。只畫考卷給的東西，不含解題結果。
FIGURES
  fig-1-problem  題目附圖重繪  攔：彎曲方向讀成 40 cm 向、d 量到斷面邊、漏看「橫箍筋柱」是假設
解題圖解（2026-11-29）
  fig-2-pm       P-M 交互曲線與 Pn,max 截平  攔：以為 φPn,max 時彎矩為 0、交點當平衡點、φ 取 0.9
"""
import sys, os
sys.path.insert(0, os.environ.get("STRUCTDRAW_DIR", os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "skills", "struct-diagram", "scripts")))
from structdraw import Canvas, C, compose

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "figs")
TAG = "RC-2026-2"

# ── 判讀清單（RC-2026-2-problem.md §4，已確認）──
H = 50.0          # #2 彎曲方向深度
B = 40.0          # #2 寬度
E = 6.5           # #3 鋼筋中心距外緣
NB = 4            # #3／#4 每面 4 支
R_BAR = 2.54 / 2  # D25
Y_BARS = [E + (B - 2 * E) * i / (NB - 1) for i in range(NB)]   # 沿 40 cm 面的位置考卷無尺寸，示意等距
PW, PH = 520, 560


def panel_section():
    s = 6.4
    cv = Canvas(PW, PH, sx=s, ox=PW / 2 - H * s / 2, oy=150)
    cv.panel("斷面", "判讀 #2–#5")
    cv.polygon([(0, 0), (H, 0), (H, B), (0, B)], "#E4E9F0", C["member"], 2.6)
    cv.poly([(2.5, 2.5), (H - 2.5, 2.5), (H - 2.5, B - 2.5), (2.5, B - 2.5), (2.5, 2.5)], C["member2"], 1.4, dash="5 3")
    for x in (E, H - E):
        for y in Y_BARS:
            cv.circle((x, y), R_BAR * 1.3, fill=C["member"], stroke=C["member"], w=1.0)
    cv.text((E + 6, B / 2), "4-D25", 13, C["text"], "start", weight="700")
    cv.text((H - E - 6, B / 2), "4-D25", 13, C["text"], "end", weight="700")
    cv.dim((0, B), (H, B), "50 cm", off=-56, label_off=-13)
    cv.dim((0, B), (E, B), "6.5", off=-24, label_off=-12)
    cv.dim((E, B), (H - E, B), "37", off=-24, label_off=-12)
    cv.dim((H - E, B), (H, B), "6.5", off=-24, label_off=-12)
    cv.dim((0, 0), (0, B), "40 cm", off=-30, label_off=-22)
    cv.text_px(cv.X(H / 2) + 40, cv.Y(B) - 82, "（彎曲方向 h）", 12.5, C["muted"], "start")
    cv.text_px(cv.X(H / 2), cv.Y(0) + 28, "虛線：橫箍筋（考卷未畫，判讀 #1 假設為橫箍筋柱）", 12.5, C["accent"], weight="700")
    cv.text_px(cv.X(H / 2), cv.Y(0) + 50, "兩列鋼筋在 50 cm 方向的兩端；沒有中間筋", 12.5, C["muted"])
    return cv


def panel_elev():
    s = 6.4
    cv = Canvas(PW, PH, sx=s, ox=PW / 2 - H * s / 2, oy=120)
    cv.panel("立面（示意）", "判讀 #8：Pu 作用於形心")
    hseg = 26.0
    cv.polygon([(0, 0), (H, 0), (H, hseg), (0, hseg)], "#E4E9F0", C["member"], 2.6)
    for x in (E, H - E):
        cv.polygon([(x - 1.3, 0), (x + 1.3, 0), (x + 1.3, hseg), (x - 1.3, hseg)], C["member2"])
    cv.arrow((H / 2, hseg + 22), (H / 2, hseg + 2), C["load"], 3.4, 12)
    cv.math((H / 2 + 2.5, hseg + 24), "P_{u}", 17, C["load"], "start", weight="700")
    cv.moment_arrow((H / 2, hseg + 4), r=58, ccw=False, color=C["load"], w=2.8, span=150, start=165)
    cv.math((H / 2 + 14, hseg + 16), "M_{u}", 17, C["load"], "start", weight="700")
    cv.text_px(cv.X(H / 2), cv.Y(0) + 28, "柱長、細長資料考卷未給：只問斷面強度", 12.5, C["muted"])
    return cv


def fig1_problem():
    path = os.path.join(OUT, f"{TAG}-fig-1-problem.svg")
    compose([panel_section(), panel_elev()], title=f"{TAG} 題目附圖（圖二，重繪）",
            sub="柱斷面 b = 40、h = 50 cm；兩面各 4-D25，中心距外緣 6.5 cm；單向彎矩沿 50 cm 方向",
            note="所求：在 Pu = φPn,max 之下的最大設計彎矩 Mu,max",
            path=path)
    return path


FIGURES = [(fig1_problem, "§1（題目正本 §4）", "彎曲方向讀反、d 量錯、箍筋型式當成題給")]


# ══════════════════════════════════════════════════════════
# 解題圖解：P-M 交互曲線（由題給量現算，與 RC-2026-2.md §4 對照）
# ══════════════════════════════════════════════════════════
FC, FY, ES, ECU, B1, ETY = 280.0, 4200.0, 2.04e6, 0.003, 0.85, 0.002
AB = 5.07
AS1 = AS2 = NB * AB
AST = 2 * NB * AB
D1, D2 = E, H - E
P0 = 0.85 * FC * (B * H - AST) + FY * AST
PNMAX = 0.80 * P0


def pn_mn(c):
    """回傳 (Pn, Mn, εt)；c 自受壓面量起。遠側鋼筋在應力塊內才扣混凝土。"""
    a = min(B1 * c, H)
    Cc = 0.85 * FC * B * a
    P = Cc; M = Cc * (H / 2 - a / 2)
    for A_, d_ in ((AS1, D1), (AS2, D2)):
        eps = ECU * (c - d_) / c
        f = max(-FY, min(FY, ES * eps))
        if eps > 0 and d_ < a:
            f -= 0.85 * FC
        P += A_ * f; M += A_ * f * (H / 2 - d_)
    return P, M, -ECU * (c - D2) / c


def phi_of(et):
    if et <= ETY:
        return 0.65
    if et >= ETY + 0.003:
        return 0.90
    return 0.65 + 0.25 * (et - ETY) / 0.003


def solve_c(target):
    lo, hi = 1.0, 200.0
    for _ in range(200):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if pn_mn(m)[0] < target else (lo, m)
    return lo


def fig2_pm():
    cs = [0.5 + 0.25 * i for i in range(1, 1200)]
    nom = [pn_mn(c) for c in cs]
    Pt = -FY * AST
    nom = [(0.0, Pt / 1000)] + [(M / 1e5, P / 1000) for P, M, _ in nom if P > Pt] + [(0.0, P0 / 1000)]
    des = []
    for c in cs:
        P, M, et = pn_mn(c)
        if P <= Pt:
            continue
        ph = phi_of(et)
        des.append((ph * M / 1e5, min(ph * P, 0.65 * PNMAX) / 1000))
    des = [(0.0, 0.9 * Pt / 1000)] + des
    cx = solve_c(PNMAX); Px, Mx, etx = pn_mn(cx)
    MUX = 0.65 * Mx / 1e5; PUX = 0.65 * PNMAX / 1000
    cb = ECU / (ECU + ETY) * D2; Pb, Mb, _ = pn_mn(cb)
    W, Hc = 760, 600
    mmax = max(m for m, _ in nom) * 1.15
    pmin, pmax = Pt / 1000 * 1.1, P0 / 1000 * 1.1
    sx = (W - 200) / mmax
    k = (Hc - 200) / (pmax - pmin) / sx
    cv = Canvas(W, Hc, sx=sx, ox=120, oy=110 - pmin * k * sx)
    cv.panel("P-M 交互曲線（tf、tf·m）", "灰虛線：標稱；藍：設計（頂端截 φPn,max）")
    cv.arrow((0, pmin * k), (0, pmax * k), C["muted"], 1.6, 9)
    cv.arrow((0, 0), (mmax, 0), C["muted"], 1.6, 9)
    cv.math((0, pmax * k), "P", 15, C["muted"], "end", dx=-10)
    cv.math((mmax, 0), "M", 15, C["muted"], "start", dx=8, dy=14)
    cv.poly([(m, p * k) for m, p in nom], C["member2"], 2.0, dash="6 4")
    cv.poly([(m, p * k) for m, p in des], C["compr"], 2.8)
    cv.line((0, PUX * k), (mmax * 0.8, PUX * k), C["accent"], 1.2, dash="4 3")
    cv.text((mmax * 0.8, PUX * k), f"φPn,max = {PUX:.2f}", 12.5, C["accent"], "start", dx=6, weight="700")
    cv.line((0, PNMAX / 1000 * k), (Mx / 1e5, PNMAX / 1000 * k), C["member2"], 1.0, dash="3 3")
    cv.dot((MUX, PUX * k), 5.6, fill=C["accent"])
    cv.text((MUX, PUX * k), f"Mu,max = {MUX:.2f}", 13, C["accent"], "start", dx=10, dy=18, weight="700")
    cv.dot((Mx / 1e5, PNMAX / 1000 * k), 4.6, fill=C["member2"])
    cv.text((Mx / 1e5, PNMAX / 1000 * k), f"(Mn, Pn,max) = ({Mx/1e5:.2f}, {PNMAX/1000:.2f})", 12, C["muted"], "start", dx=10, dy=-12)
    cv.dot((0, P0 / 1000 * k), 4.6, fill=C["member2"])
    cv.text((0, P0 / 1000 * k), f"P0 = {P0/1000:.2f}", 12, C["muted"], "start", dx=10)
    cv.dot((Mb / 1e5, Pb / 1000 * k), 4.6, fill=C["member2"])
    cv.text((Mb / 1e5, Pb / 1000 * k), f"平衡點 ({Mb/1e5:.2f}, {Pb/1000:.1f})", 12, C["muted"], "start", dx=10)
    path = os.path.join(OUT, f"{TAG}-fig-2-pm.svg")
    compose([cv], title=f"{TAG} 圖 2　P-M 交互曲線與 Pn,max 截平",
            sub=f"橫箍筋柱：Pn,max = 0.80 P0 = {PNMAX/1000:.2f} tf；交點 c = {cx:.2f} cm、壓力控制 φ = 0.65",
            note="軸力達 φPn,max 時彎矩不是 0：平頂線與設計曲線的交點就是 Mu,max",
            path=path)
    return path


FIGURES.append((fig2_pm, "§4 Step 4", "φPn,max 時彎矩為 0、交點當平衡點、φ 取 0.9"))


if __name__ == "__main__":
    for f, *_ in FIGURES:
        print(f())
