#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RC-2026-1 中空梁斷面 — 題目附圖重繪腳本

用法：python gen_RC-2026-1.py [輸出目錄]（預設本資料夾 figs/）
重繪依據：題目正本 RC-2026-1-problem.md §4 判讀清單（2026-11-29 已確認）。只畫考卷給的東西，不含解題結果。
FIGURES
  fig-1-problem  題目附圖重繪  攔：左下 15 讀成拉力筋層距、52.5 讀成全深、漏看上層 2-D32 在側壁
解題圖解（2026-11-29）
  fig-2-section  斷面／應變／內力三聯圖  攔：壓力區當 60 寬實心矩形、壓力筋當已降伏
"""
import sys, os
sys.path.insert(0, os.environ.get("STRUCTDRAW_DIR", os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "skills", "struct-diagram", "scripts")))
from structdraw import Canvas, C, compose

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "figs")
TAG = "RC-2026-1"

# ── 判讀清單（RC-2026-1-problem.md §4，已確認）──
B = 60.0                  # 外寬（尺寸線）
H = 60.0                  # #1 全深：比例推得，考卷無尺寸線
TW = 15.0                 # #6 側壁厚
TT, TB = 15.0, 15.0       # #4 頂板、#5 底板
D_BOT = 52.5              # #7 下層 6-D32 中心深
LAYER = 7.5               # #8 兩層中心距
D_UP = D_BOT - LAYER      # #8 上層 2-D32 中心深（推得 45）
D_C = 7.5                 # #10 壓力筋深度
R_BAR = 3.22 / 2          # D32 直徑 3.22 cm（示意半徑）
X_BOT = [7.5 + 9.0 * i for i in range(6)]   # 水平位置考卷無尺寸，示意等距
X_UP = [TW / 2, B - TW / 2]                  # 上層兩支在側壁內（示意置中）


def fig1_problem():
    W, Hc = 760, 640
    s = 6.2
    # 模型座標：x 向右、y 向上，原點在梁底左角；深度 z = H − y
    cv = Canvas(W, Hc, sx=s, ox=W / 2 - B * s / 2 - 20, oy=96)
    cv.panel("中空梁斷面（重繪）", "依題目正本判讀清單 #1–#11")
    out = [(0, 0), (B, 0), (B, H), (0, H)]
    cv.polygon(out, "#E4E9F0", C["member"], 2.6)
    vd = [(TW, TB), (B - TW, TB), (B - TW, H - TT), (TW, H - TT)]
    cv.polygon(vd, "#FFFFFF", C["member"], 2.0)
    cv.line(vd[0], vd[2], C["member2"], 1.2); cv.line(vd[1], vd[3], C["member2"], 1.2)
    cv.text((B / 2, H / 2 - 4), "中空", 15, C["muted"], weight="700")
    # 壓力筋（支數待求）
    for x in (TW / 2, B - TW / 2):
        cv.circle((x, H - D_C), R_BAR, fill="#FFFFFF", stroke=C["compr"], w=2.0, dash="3 2")
    cv.text((B / 2, H - D_C), "壓力鋼筋 A'_s（所求，支數未定）", 13, C["compr"], weight="700")
    # 拉力筋
    for x in X_BOT:
        cv.circle((x, H - D_BOT), R_BAR, fill=C["tension"], stroke=C["tension"], w=1.0)
    for x in X_UP:
        cv.circle((x, H - D_UP), R_BAR, fill=C["tension"], stroke=C["tension"], w=1.0)
    cv.text_px(cv.X(0) - 62, cv.Y(H - D_UP), "上層 2-D32", 13, C["tension"], "end", weight="700")
    cv.text_px(cv.X(0) - 62, cv.Y(H - D_BOT), "下層 6-D32", 13, C["tension"], "end", weight="700")
    # 上方水平尺寸
    cv.dim((0, H), (B, H), "60 cm", off=-58, label_off=-13)
    cv.dim((0, H), (TW, H), "15", off=-26, label_off=-12)
    cv.dim((TW, H), (B - TW, H), "30", off=-26, label_off=-12)
    cv.dim((B - TW, H), (B, H), "15", off=-26, label_off=-12)
    # 左側：頂板、底板
    cv.dim((0, H - TT), (0, H), "15", off=-26, label_off=-16)
    cv.dim((0, 0), (0, TB), "15", off=-26, label_off=-16)
    # 右側：d'、下層 d、層距
    cv.dim((B, H - D_C), (B, H), "7.5", off=26, label_off=20)
    cv.dim((B, H - D_BOT), (B, H), "52.5", off=66, label_off=24)
    cv.dim((B, H - D_BOT), (B, H - D_UP), "7.5", off=26, label_off=20)
    # 全深：推得值
    cv.dim((B, 0), (B, H), "h = 60", off=112, label_off=24, color=C["accent"])
    cv.text_px(cv.X(B) + 150, cv.Y(H / 2) + 26, "（推得）", 12.5, C["accent"], weight="700")
    cv.text_px(cv.X(B / 2), cv.Y(0) + 30, "左下 15 由中空底量到梁底，不是兩層拉力筋的層距", 13, C["accent"], weight="700")
    cv.text_px(cv.X(B / 2), cv.Y(0) + 52, "鋼筋水平位置考卷無尺寸，示意", 12, C["muted"])
    path = os.path.join(OUT, f"{TAG}-fig-1-problem.svg")
    compose([cv], title=f"{TAG} 題目附圖（圖一，重繪）",
            sub="外寬 60、中空 30×30、頂底板與側壁各 15；下層 6-D32 深 52.5，上層 2-D32 深 45；壓力筋深 7.5",
            note="全深 h 考卷沒有尺寸線，依比例推得 60 cm（判讀 #1 已確認）",
            path=path)
    return path


FIGURES = [(fig1_problem, "§1（題目正本 §4）", "左下 15 讀成層距、52.5 讀成全深、漏看上層 2-D32")]


# ══════════════════════════════════════════════════════════
# 解題圖解：斷面／應變／內力（數值由題給量現算，與 RC-2026-1.md §4 對照）
# ══════════════════════════════════════════════════════════
FY, FC, ES, ECU, B1, ETY = 4200.0, 280.0, 2.04e6, 0.003, 0.85, 0.002
AB = 8.14
C_NA = ECU / (ECU + ETY + 0.003) * D_BOT          # §4 Step 3
A_BLK = B1 * C_NA
EPS_UP = ECU * (D_UP - C_NA) / C_NA
EPS_C = ECU * (C_NA - D_C) / C_NA
FS_C = min(ES * EPS_C, FY)
T_TOT = 8 * AB * FY
CF = 0.85 * FC * B * TT
CW = 0.85 * FC * 2 * TW * (A_BLK - TT)
ASP = (T_TOT - CF - CW) / (FS_C - 0.85 * FC)
CS = ASP * (FS_C - 0.85 * FC)
PW3, PH3 = 400, 560


def _depth_canvas(title, sub):
    s = 5.6
    cv = Canvas(PW3, PH3, sx=s, ox=0, oy=PH3 - 120 - H * s)   # y 模型＝H − z
    cv.panel(title, sub)
    return cv


def panel_sec():
    cv = _depth_canvas("斷面與壓力區", "a > 15：頂板 + 兩側壁")
    cv.ox = PW3 / 2 - B * cv.sx / 2
    cv.polygon([(0, 0), (B, 0), (B, H), (0, H)], "#E4E9F0", C["member"], 2.2)
    cv.polygon([(TW, TB), (B - TW, TB), (B - TW, H - TT), (TW, H - TT)], "#FFFFFF", C["member"], 1.6)
    cv.polygon([(0, H - TT), (B, H - TT), (B, H), (0, H)], C["fill_c"], C["compr"], 1.2)
    for x0 in (0, B - TW):
        cv.polygon([(x0, H - A_BLK), (x0 + TW, H - A_BLK), (x0 + TW, H - TT), (x0, H - TT)], C["fill_c"], C["compr"], 1.2)
    for x in (TW / 2, B - TW / 2):
        cv.circle((x, H - D_C), R_BAR, fill=C["compr"], stroke=C["compr"], w=1)
    for x in X_BOT:
        cv.circle((x, H - D_BOT), R_BAR, fill=C["tension"], stroke=C["tension"], w=1)
    for x in X_UP:
        cv.circle((x, H - D_UP), R_BAR, fill=C["tension"], stroke=C["tension"], w=1)
    cv.line((-3, H - C_NA), (B + 3, H - C_NA), C["accent"], 1.6, dash="6 4")
    cv.text_px(cv.X(B / 2), cv.Y(H - C_NA) + 16, f"中性軸 c = {C_NA:.2f}", 12.5, C["accent"], weight="700")
    cv.text_px(cv.X(B / 2), cv.Y(H - TT / 2), f"a = {A_BLK:.2f} cm", 12.5, C["compr"], weight="700")
    cv.text_px(cv.X(B / 2), cv.Y(0) + 26, f"A's,min = {ASP:.2f} cm²（藍點）", 13, C["compr"], weight="700")
    return cv


def panel_strain():
    cv = _depth_canvas("應變分佈", "εt 恰為 0.005（拉力控制界限）")
    k = 3200.0                       # 應變 → 模型寬
    x0 = 20.0
    cv.ox = 40
    cv.line((x0, 0), (x0, H), C["member2"], 1.4)
    top = (x0 - ECU * k, H); bot = (x0 + 0.005 * k, H - D_BOT)
    cv.polygon([(x0, H), top, (x0, H - C_NA)], C["fill_c"], C["compr"], 1.6)
    cv.polygon([(x0, H - C_NA), bot, (x0, H - D_BOT)], C["fill_t"], C["tension"], 1.6)
    cv.text_px(cv.X(top[0]), cv.Y(H) - 12, "0.003", 12.5, C["compr"], weight="700")
    for z, e, col in ((D_C, -EPS_C, C["compr"]), (D_UP, EPS_UP, C["tension"]), (D_BOT, 0.005, C["tension"])):
        xx = x0 + e * k
        cv.line((x0, H - z), (xx, H - z), col, 1.2, dash="3 2")
        cv.dot((xx, H - z), 4.2, fill=col)
        cv.text_px(cv.X(xx) + (10 if e > 0 else -10), cv.Y(H - z), f"{abs(e):.6f}".rstrip("0"), 12, col,
                   "start" if e > 0 else "end", weight="700")
    cv.text_px(cv.X(x0) + 8, cv.Y(H - D_C) + 18, "壓力筋未降伏（小於 εy = 0.002059）", 11.5, C["compr"], "start")
    cv.text_px(cv.X(x0) + 8, cv.Y(H - D_UP) + 18, "上層筋已降伏", 11.5, C["tension"], "start")
    return cv


def panel_force():
    cv = _depth_canvas("內力（tf）", "ΣC = T；對頂面取矩求 Mn")
    cv.ox = 60
    sc = 0.11 / 1000.0               # kgf → 模型長
    x0 = 10.0
    items = [(TT / 2, CF, "C_{f}", C["compr"]), (TT + (A_BLK - TT) / 2, CW, "C_{w}", C["compr"]),
             (D_C, CS, "C_{s}", C["compr"])]
    yC = [H - D_C + 3.2, H - TT - (A_BLK - TT) / 2, H - D_C - 3.2]
    for (z, F, nm, col), yy in zip(items, [H - TT / 2 + 3.2, H - TT - (A_BLK - TT) / 2 - 1.0, H - D_C - 3.6]):
        cv.arrow((x0 + F * sc, yy), (x0, yy), col, 3.0, 9)
        cv.math_px(cv.X(x0 + F * sc) + 6, cv.Y(yy), f"{nm} = {F/1000:.2f}", 13, col, "start", weight="700")
    for z, F, nm in ((D_UP, 2 * AB * FY, "T_{2}"), (D_BOT, 6 * AB * FY, "T_{1}")):
        cv.arrow((x0, H - z), (x0 + F * sc, H - z), C["tension"], 3.0, 9)
        cv.math_px(cv.X(x0 + F * sc) + 6, cv.Y(H - z), f"{nm} = {F/1000:.2f}", 13, C["tension"], "start", weight="700")
    cv.line((x0, -2), (x0, H + 2), C["member2"], 1.2)
    cv.text_px(cv.X(x0) + 4, cv.Y(0) + 26, f"T = {T_TOT/1000:.2f} tf（兩層皆降伏）", 12.5, C["tension"], "start", weight="700")
    return cv


def fig2_section():
    path = os.path.join(OUT, f"{TAG}-fig-2-section.svg")
    compose([panel_sec(), panel_strain(), panel_force()], title=f"{TAG} 圖 2　斷面／應變／內力（εt = 0.005）",
            sub=f"c = {C_NA:.4f}、a = {A_BLK:.3f} cm；A's,min = {ASP:.2f} cm²",
            note="壓力區越過頂板後只剩兩側壁 30 cm 寬；壓力筋應變 0.001857 未達降伏，f's = 3788.6 kgf/cm²",
            path=path)
    return path


FIGURES.append((fig2_section, "§4 Step 3", "壓力區當實心矩形、壓力筋當已降伏"))


if __name__ == "__main__":
    for f, *_ in FIGURES:
        print(f())
