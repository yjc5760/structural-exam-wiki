#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RC-2026-4 後拉預力矩形梁 — 解題圖解產圖腳本（本題考卷無附圖，不做題目重繪）

用法：python gen_RC-2026-4.py [輸出目錄]（預設本資料夾 figs/）
數值由題目正本給定量現算，與 RC-2026-4.md §4 對照（2026-11-29）。
FIGURES
  fig-1-stress  開裂應力疊加＋極限力偶  攔：Mcr 只算 fr·Sb、偏心項正負號反、把 Pe 當極限拉力
"""
import sys, os, math
sys.path.insert(0, os.environ.get("STRUCTDRAW_DIR", os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "skills", "struct-diagram", "scripts")))
from structdraw import Canvas, C, compose

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "figs")
TAG = "RC-2026-4"

# ── 題目正本 RC-2026-4-problem.md（已確認）──
B, H, APS, YB = 50.0, 100.0, 14.0, 20.0
FPU, PE, FC, GP = 19000.0, 140000.0, 350.0, 0.28
DP = H - YB; E = DP - H / 2
A = B * H; S = B * H ** 2 / 6
FR = 2.0 * math.sqrt(FC)
F_AX = PE / A; F_EC = PE * E / S
MCR = S * (FR + F_AX + F_EC)
F_M = MCR / S
B1 = 0.85 - 0.05 * (FC - 280) / 70
RHO = APS / (B * DP)
FPS = FPU * (1 - GP / B1 * RHO * FPU / FC)
TP = APS * FPS
ABLK = TP / (0.85 * FC * B)
MN = TP * (DP - ABLK / 2)

PW, PH = 300, 520
KS = 1.0          # 應力 → 像素


def _stress_panel(title, sub, top, bot, col_t, col_b, lab_t, lab_b):
    """線性應力圖：上緣 top、下緣 bot（壓負拉正，kgf/cm²）；壓區藍、拉區紅分開填色"""
    cv = Canvas(PW, PH, sx=3.4, ox=PW / 2, oy=84)
    cv.panel(title, sub)
    y0, y1 = 0.0, H
    cv.line((0, y0 - 4), (0, y1 + 4), C["member2"], 1.4)
    xt, xb = top * KS / cv.sx, bot * KS / cv.sx
    def fill(v): return C["fill_c"] if v < 0 else C["fill_t"]
    if (top < 0) != (bot < 0):
        z = y0 + bot / (bot - top) * (y1 - y0)          # 零應力點
        cv.polygon([(0, y1), (xt, y1), (0, z)], fill(top), C["member"], 1.4)
        cv.polygon([(0, z), (xb, y0), (0, y0)], fill(bot), C["member"], 1.4)
    else:
        cv.polygon([(0, y1), (xt, y1), (xb, y0), (0, y0)], fill(top), C["member"], 1.4)
    clamp = lambda x: max(46, min(PW - 46, x))
    cv.text_px(clamp(cv.X(xt)), cv.Y(y1) - 14, lab_t, 13, col_t, weight="700")
    cv.text_px(clamp(cv.X(xb)), cv.Y(y0) + 18, lab_b, 13, col_b, weight="700")
    return cv


def _plus(cv, s):
    cv.text_px(PW - 4, PH / 2 + 10, s, 26, C["muted"], "end", weight="700")


def fig1_stress():
    p1 = _stress_panel("有效預力 均勻", "−Pe/A", -F_AX, -F_AX, C["compr"], C["compr"], f"−{F_AX:.1f}", f"−{F_AX:.1f}")
    _plus(p1, "+")
    p2 = _stress_panel("有效預力 偏心", "±Pe·e/S", +F_EC, -F_EC, C["tension"], C["compr"], f"+{F_EC:.1f}", f"−{F_EC:.1f}")
    _plus(p2, "+")
    p3 = _stress_panel("外加彎矩 Mcr", "∓Mcr/S", -F_M, +F_M, C["compr"], C["tension"], f"−{F_M:.2f}", f"+{F_M:.2f}")
    _plus(p3, "=")
    tot_t, tot_b = -F_AX + F_EC - F_M, -F_AX - F_EC + F_M
    p4 = _stress_panel("開裂瞬間 合計", "下緣恰達 fr", tot_t, tot_b, C["compr"], C["tension"],
                       f"−{abs(tot_t):.2f}", f"+{tot_b:.2f} = fr")
    # 極限力偶
    p5 = Canvas(PW, PH, sx=3.4, ox=PW / 2 - B * 3.4 / 2, oy=84)
    p5.panel("極限狀態（Mn）", f"fps = {FPS:.1f}；a = {ABLK:.2f}")
    p5.polygon([(0, 0), (B, 0), (B, H), (0, H)], "#E4E9F0", C["member"], 2.0)
    p5.polygon([(0, H - ABLK), (B, H - ABLK), (B, H), (0, H)], C["fill_c"], C["compr"], 1.2)
    p5.circle((B / 2, YB), 2.2, fill=C["tension"], stroke=C["tension"], w=1)
    p5.text_px(p5.X(B / 2), p5.Y(H - ABLK / 2), f"C = {TP/1000:.1f} tf", 13, C["compr"], weight="700")
    p5.text_px(p5.X(B / 2), p5.Y(YB) + 22, f"Tp = Aps·fps = {TP/1000:.1f} tf", 12.5, C["tension"], weight="700")
    p5.dim((0, YB), (0, H - ABLK / 2), f"{DP - ABLK/2:.2f}", off=-22, label_off=-26)
    p5.text_px(p5.X(B / 2), p5.Y(0) + 30, f"Mn = {MN/1e5:.2f} tf·m", 14, C["bmd"], weight="700")
    path = os.path.join(OUT, f"{TAG}-fig-1-stress.svg")
    compose([p1, p2, p3, p4, p5], title=f"{TAG} 圖 1　開裂應力疊加（kgf/cm²）與極限力偶",
            sub=f"Mcr = S(fr + Pe/A + Pe·e/S) = {MCR/1e5:.2f} tf·m；fr·S 只有 {FR*S/1e5:.2f} tf·m",
            note="受壓藍、受拉紅；極限狀態鋼鍵拉力是 Aps·fps，不是 Pe",
            path=path)
    return path


FIGURES = [(fig1_stress, "§4 Step 3、Step 7", "Mcr 只算 fr·S、偏心項正負號反、把 Pe 當極限拉力")]

if __name__ == "__main__":
    for f, *_ in FIGURES:
        print(f())
