#!/usr/bin/env python3
"""
SS-2026-2 柱桿件設計強度（RH250×250×9×14，L = 4 m）— 產圖腳本

用法（知識庫根目錄或本資料夾皆可）：
    python3 gen_SS-2026-2.py [輸出目錄]

圖 1 重繪依據：題目正本 SS-2026-2-problem.md §4 判讀清單（2026-11-29 已確認）。
跨距為示意（考卷未給）；柱高 L、柱斷面方向、支承與斜撐依判讀清單。
"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "skills", "struct-diagram", "scripts"))

from structdraw import Canvas, C, compose

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "figs")
TAG = "SS-2026-2"

# ══════════════════════════════════════════════════════════
# 判讀清單（SS-2026-2-problem.md §4，已確認）
# ══════════════════════════════════════════════════════════
L_COL = 4.0            # #11 柱高 4 m
SPAN = 4.0             # 跨距（示意，考卷未給）
BRACED_BAY = (0, 1)    # #7 構架 1與2：A–B 跨有 X 形斜撐
# #5 六根柱翼板皆平行柱線 1、2（平面圖上水平）；#8、#9 柱底固定、柱頂接剛性樓版；#1 圓圈為斜撐兩端鉸接


def h_symbol(cv, x, y, s=0.32, w=4.0):
    """平面圖 H 形柱符號：翼板水平、腹板垂直（模型單位 m）"""
    cv.line((x - s, y + s), (x + s, y + s), C["member"], w, cap="butt")
    cv.line((x - s, y - s), (x + s, y - s), C["member"], w, cap="butt")
    cv.line((x, y - s), (x, y + s), C["member"], w * 0.6, cap="butt")


def bubble(cv, p, s):
    cv.circle(p, 0.32, "#FFFFFF", C["member"], 1.4)
    cv.text(p, s, 13, C["text"])


def plan():
    W, H = 540, 470
    cv = Canvas(W, H, sx=44, ox=62, oy=118)
    cv.panel("柱位平面", "翼板皆平行柱線 1、2；跨距為示意")
    xs, ys = [0, SPAN, 2 * SPAN], [SPAN, 0]
    for y in ys:
        cv.line((xs[0], y), (xs[-1], y), C["member2"], 1.4)
    for x in xs:
        cv.line((x, ys[0]), (x, ys[1]), C["member2"], 1.4)
    for x, n in zip(xs, "ABC"):
        cv.line((x, ys[0] + 0.45), (x, ys[0] + 0.9), C["muted"], 1.0)
        bubble(cv, (x, ys[0] + 1.25), n)
    for y, n in zip(ys, "12"):
        cv.line((xs[-1] + 0.45, y), (xs[-1] + 0.9, y), C["muted"], 1.0)
        bubble(cv, (xs[-1] + 1.25, y), n)
    for x in xs:
        for y in ys:
            h_symbol(cv, x, y)
    cv.text((SPAN, -1.05), "構架 1與2 平面內挫屈 → 繞弱軸", 12.5, C["deform"], weight="700")
    cv.text((SPAN, -1.55), "構架 A、B與C 平面內挫屈 → 繞強軸", 12.5, C["accent"], weight="700")
    return cv


def frame(cv, xs, braced, label):
    top = L_COL
    cv.polygon([(xs[0] - 0.15, top), (xs[0] - 0.15, top + 0.32), (xs[-1] + 0.15, top + 0.32),
                (xs[-1] + 0.15, top)], C["member"])
    for x in xs:
        cv.line((x, 0), (x, top), C["member"], 2.6, cap="butt")
        cv.fixed_support((x, 0), 0, 18)
        cv.arrow((x, top + 1.45), (x, top + 0.4), C["load"], 2.6, 10)
        cv.math((x, top + 1.3), "P", 15, C["load"], "start", dx=8)
    for i0, i1 in braced:
        a, b = xs[i0], xs[i1]
        c = 0.12
        cv.line((a + c, c), (b - c, top - c), C["member2"], 2.0)
        cv.line((a + c, top - c), (b - c, c), C["member2"], 2.0)
        for p in ((a + c, c), (b - c, top - c), (a + c, top - c), (b - c, c)):
            cv.circle(p, 0.12, "#FFFFFF", C["member"], 1.5)
    for i in range(len(xs) - 1):
        cv.text(((xs[i] + xs[i + 1]) / 2, top + 0.75), "剛性樓版", 12, C["text"])
    cv.dim((xs[-1], 0), (xs[-1], top), "L = 4 m", off=-44, label_off=-30, size=13)
    cv.text(((xs[0] + xs[-1]) / 2, -0.75), label, 13, C["text"], weight="700")


def elev12():
    W, H = 540, 470
    cv = Canvas(W, H, sx=48, ox=95, oy=110)
    cv.panel("構架 1與2", "A–B 跨 X 形斜撐（兩端鉸接）；柱底固定")
    frame(cv, [0, SPAN, 2 * SPAN], [BRACED_BAY], "側移受斜撐束制（繞弱軸）")
    return cv


def elevABC():
    W, H = 540, 470
    cv = Canvas(W, H, sx=48, ox=175, oy=110)
    cv.panel("構架 A、B與C", "單跨、無斜撐；柱底固定")
    frame(cv, [0, SPAN], [], "可側移（繞強軸）")
    return cv


def fig1_problem():
    path = os.path.join(OUT, f"{TAG}-fig-1-problem.svg")
    compose([plan(), elev12(), elevABC()], title="SS-2026-2 題目附圖（重繪）",
            sub="依題目正本判讀清單 #1、#5–#12；六根柱斷面、方向、長度相同",
            note="翼板平行柱線 1、2：構架 1與2 方向（有斜撐）對應弱軸，構架 A、B與C 方向（無斜撐）對應強軸",
            path=path)
    return path


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(fig1_problem())
