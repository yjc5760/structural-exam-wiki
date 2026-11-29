#!/usr/bin/env python3
"""
SS-2026-4 三層 BRB 構架柱之容量設計檢核 — 產圖腳本

用法（知識庫根目錄或本資料夾皆可）：
    python3 gen_SS-2026-4.py [輸出目錄]

圖 1 重繪依據：題目正本 SS-2026-4-problem.md §4 判讀清單（2026-11-29 已確認）。
"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "skills", "struct-diagram", "scripts"))

from structdraw import Canvas, C, compose

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "figs")
TAG = "SS-2026-4"

# ══════════════════════════════════════════════════════════
# 判讀清單（SS-2026-4-problem.md §4，已確認）
# ══════════════════════════════════════════════════════════
L = 8.0                       # #14 跨度 8 m
H = 4.0                       # #14 層高 4 m（三層相同）
ASC = [42, 28, 14]            # #11 第一～三層每支 BRB 核心面積 cm²
# #8 柱底固定、兩柱連續；#9 倒 V 形；#1 梁視為剛體；#12 斜撐 SN490B、柱 SN400B


def fig1_problem():
    W, H_px = 640, 800
    cv = Canvas(W, H_px, sx=40, ox=150, oy=130)
    cv.panel("三層 BRB 構架", "每層一對倒 V 形挫屈束制斜撐；梁為剛體")
    top = 3 * H
    for x in (0, L):
        cv.line((x, 0), (x, top), C["member"], 3.2, cap="butt")
        cv.fixed_support((x, 0), 0, 20)
    for i in range(3):
        y0, y1 = i * H, (i + 1) * H
        cv.polygon([(-0.1, y1 - 0.22), (L + 0.1, y1 - 0.22), (L + 0.1, y1 + 0.22), (-0.1, y1 + 0.22)], C["member"])
        cv.line((0.05, y0 + 0.05), (L / 2, y1 - 0.22), C["accent"], 3.0)
        cv.line((L - 0.05, y0 + 0.05), (L / 2, y1 - 0.22), C["accent"], 3.0)
        cv.text((L / 2, y0 + 1.35), f"BRB{i + 1}", 15, C["text"], weight="700")
        cv.text((L / 2, y0 + 0.75), f"Asc = {ASC[i]} cm²", 12.5, C["accent"])
        cv.dim((L, y0), (L, y1), "H = 4 m", off=56, label_off=34, size=13)
        cv.text((-0.6, y1), f"{i + 1 + 1}F" if i < 2 else "R", 12.5, C["muted"], "end")
    cv.dim((0, top), (L, top), "L = 8 m", off=-42, label_off=-16, size=13)
    cv.text((L / 2, -0.95), "柱 RH488×300×11×18（SN400B），一至三層相同", 13, C["text"])
    cv.text((L / 2, -1.6), "斜撐核心 SN490B：ω = 1.3、β = 1.15", 13, C["text"])
    path = os.path.join(OUT, f"{TAG}-fig-1-problem.svg")
    compose([cv], title="SS-2026-4 題目附圖（重繪）",
            sub="依題目正本判讀清單 #1、#8–#14；斜撐與水平夾 45°（推得）",
            note="斜撐下端在該層兩柱柱腳，上端交於上方梁跨中",
            path=path)
    return path


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(fig1_problem())
