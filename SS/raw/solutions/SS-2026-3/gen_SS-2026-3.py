#!/usr/bin/env python3
"""
SS-2026-3 簡支梁柱（RH488×300×11×18，跨距 6 m，qu = 10 tf/m，Pu = 120 tf）— 產圖腳本

用法（知識庫根目錄或本資料夾皆可）：
    python3 gen_SS-2026-3.py [輸出目錄]

圖 1 重繪依據：題目正本 SS-2026-3-problem.md §4 判讀清單（2026-11-29 已確認）。
"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "skills", "struct-diagram", "scripts"))

from structdraw import Canvas, C, compose

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "figs")
TAG = "SS-2026-3"

# ══════════════════════════════════════════════════════════
# 判讀清單（SS-2026-3-problem.md §4，已確認）
# ══════════════════════════════════════════════════════════
SPAN = 6.0      # #6 跨距 6 m
QU = 10.0       # #7 係數化均布載重 tf/m（向下、滿跨）
PU = 120.0      # #8 係數化軸壓力 tf（兩端相向）
# #5 左端滾支、右端鉸支；#1 側撐只在兩端（Lb = 6 m）；#9 強軸受彎；#10 Kx = Ky = 1.0


def fig1_problem():
    W, H = 900, 400
    cv = Canvas(W, H, sx=95, ox=165, oy=150)
    cv.panel("簡支梁柱", "左端滾支、右端鉸支；側向支撐只在兩端")
    cv.line((0, 0), (SPAN, 0), C["member"], 7, cap="butt")
    cv.roller_support((0, 0), 0, 18)
    cv.pin_support((SPAN, 0), 0, 18)
    cv.udl((0, 0.12), (SPAN, 0.12), 0.75, n=13)
    cv.math((SPAN / 2, 1.13), f"q_{{u}} = {QU:g} tf/m", 16, C["load"], weight="700")
    cv.arrow((-1.15, 0), (-0.12, 0), C["load"], 3.4, 12)
    cv.arrow((SPAN + 1.15, 0), (SPAN + 0.12, 0), C["load"], 3.4, 12)
    cv.math((-0.75, 0.3), f"P_{{u}} = {PU:g} tf", 15, C["load"], weight="700")
    cv.math((SPAN + 0.75, 0.3), f"P_{{u}} = {PU:g} tf", 15, C["load"], weight="700")
    cv.dim((0, -0.35), (SPAN, -0.35), f"L = {SPAN:g} m", off=34, label_off=16)
    cv.text((SPAN / 2, -1.15), "RH488×300×11×18　SN490B　強軸受彎　Kx = Ky = 1.0", 13.5, C["text"])
    path = os.path.join(OUT, f"{TAG}-fig-1-problem.svg")
    compose([cv], title="SS-2026-3 題目附圖（重繪）",
            sub="依題目正本判讀清單 #1、#5–#10；qu、Pu 皆已係數化",
            note="跨內無側撐 → Lb = L = 6 m；軸壓力作用在梁軸線上",
            path=path)
    return path


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(fig1_problem())
