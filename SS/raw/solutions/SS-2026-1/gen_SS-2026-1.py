#!/usr/bin/env python3
"""
SS-2026-1 鋼拉力桿件（RH250×250×9×14，兩翼板以雙片接合板、M20 螺栓接合）— 產圖腳本

用法（知識庫根目錄或本資料夾皆可）：
    python3 gen_SS-2026-1.py [輸出目錄]

圖 1 重繪依據：題目正本 SS-2026-1-problem.md §4 判讀清單（2026-11-29 已確認）。
只畫考卷給的東西；接合板外形與厚度、左側桁架構材及其螺栓位置為示意（考卷未標尺寸）。單位 mm。
"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "skills", "struct-diagram", "scripts"))

from structdraw import Canvas, C, compose

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "figs")
TAG = "SS-2026-1"

# ══════════════════════════════════════════════════════════
# 判讀清單（SS-2026-1-problem.md §4，已確認）
# ══════════════════════════════════════════════════════════
D, BF, TW, TF = 250.0, 250.0, 9.0, 14.0   # #11 斷面 d × bf × tw × tf
E_END  = 40.0          # #8  桿件端至第一支螺栓（自桿件端量）
PITCH  = 60.0          # #9  螺栓間距
N_SP   = 3             # #9  3@60 → 每排 4 支
E_TIP  = 60.0          # #10 翼板邊緣至螺栓線
GAGE   = 130.0         # #10 同一翼板兩條螺栓線間距
D_BOLT = 20.0          # 題文 M20
# 以下為示意（考卷未標）：
T_PL   = 12.0          # 接合板厚
PL_OVER = 40.0         # 接合板超出最後一支螺栓的長度
D_HOLE_DRAW = D_BOLT + 1.5   # 立面圖上孔的畫法大小

XB = [E_END + i * PITCH for i in range(N_SP + 1)]      # 螺栓 x 座標（自桿件端）
YB = [GAGE / 2, -GAGE / 2]                              # 螺栓線 y 座標（翼板中心為 0）
assert abs(2 * E_TIP + GAGE - BF) < 1e-9               # 60 + 130 + 60 = 250


def zigzag(cv, x0, x1, y, color, w=1.6):
    xm = (x0 + x1) / 2
    cv.poly([(x0, y), (xm - 14, y), (xm - 5, y + 16), (xm + 5, y - 16), (xm + 14, y), (x1, y)], color, w)


def fig1_problem():
    W, H = 600, 440
    # ── 左：接合立面 ──
    sx = 0.6
    cv = Canvas(W, H, sx=sx, ox=228, oy=200)
    cv.panel("接合立面（看翼板正面）", "接合板外形、左側桁架構材與其螺栓為示意")
    x_pl_r = XB[-1] + PL_OVER                 # 接合板右緣
    hp = 230.0                                # 接合板左段半高（示意）
    xc0, xc1 = -300.0, -40.0                  # 桁架構材兩緣（示意）
    plate = [(xc0, -hp), (xc0, hp), (xc1, hp), (x_pl_r, BF / 2), (x_pl_r, -BF / 2), (xc1, -hp)]
    cv.polygon(plate, C["border"], C["member"], 1.8)
    # 桁架構材（示意）
    for x in (xc0, xc1):
        cv.line((x, hp), (x, 258), C["member2"], 1.6, cap="butt")
        cv.line((x, -hp), (x, -258), C["member2"], 1.6, cap="butt")
        cv.line((x, -hp), (x, hp), C["member2"], 1.2, dash="6 5", cap="butt")
    for x in ((xc0 + xc1) / 2 - 6, (xc0 + xc1) / 2 + 6):
        cv.line((x, -258), (x, 258), C["member2"], 1.0, dash="4 4", cap="butt")
    zigzag(cv, xc0 - 30, xc1 + 30, 258, C["member2"])
    zigzag(cv, xc0 - 30, xc1 + 30, -258, C["member2"])
    for x in (xc0 + 65, xc1 - 65):
        for k in range(7):
            cv.circle((x, -180 + 60 * k), 11, "#FFFFFF", C["member2"], 1.2)
    # 拉力桿件：被接合板遮住的部分畫虛線
    x_end = 520.0
    for y in (BF / 2, -BF / 2):
        cv.line((0, y), (x_pl_r, y), C["member"], 1.6, dash="7 5", cap="butt")
        cv.line((x_pl_r, y), (x_end, y), C["member"], 2.4, cap="butt")
    cv.line((0, -BF / 2), (0, BF / 2), C["member"], 1.6, dash="7 5", cap="butt")
    for y in (TW / 2, -TW / 2):                                    # 被遮住的腹板
        cv.line((0, y), (x_end, y), C["member"], 1.1, dash="5 4", cap="butt")
    cv.poly([(x_end, BF / 2 + 18), (x_end, 22), (x_end + 14, 8), (x_end - 14, -8), (x_end, -22),
             (x_end, -BF / 2 - 18)], C["member"], 1.4)
    # 桿件端螺栓：每排 4 支 × 2 排（每片翼板）
    for y in YB:
        for x in XB:
            cv.circle((x, y), D_HOLE_DRAW / 2, "#FFFFFF", C["member"], 1.8)
    # 尺寸：40 自桿件端量起
    yd = -140.0
    cv.dim((0, yd), (XB[0], yd), f"{E_END:g}", off=70, size=13)
    cv.dim((XB[0], yd), (XB[-1], yd), f"{N_SP}@{PITCH:g}", off=70, size=13)
    # 剖面記號 A-A
    xa = (XB[1] + XB[2]) / 2
    for y0, y1, ty in ((182, 214, 232), (-182, -214, -232)):
        cv.line((xa, y0), (xa, y1), C["text"], 1.8, cap="butt")
        cv.line((xa, y1), (xa + 22, y1), C["text"], 1.8, cap="butt")
        cv.math((xa + 34, ty if y1 > 0 else y1), "A", 14, C["text"])
    # 標註
    cv.line((-18, 205), (10, 250), C["muted"], 1.0)
    cv.text((14, 262), "接合板", 13, C["text"], "start", weight="700")
    cv.text((392, 82), "拉力桿件", 13, C["text"], weight="700")
    cv.text_px(cv.X(392), cv.Y(48), "RH250×250×9×14", 12.5, C["text"])
    cv.text((392, -62), "虛線：被遮住的腹板", 11.5, C["muted"])
    cv.text((392, -200), "單位：mm", 12.5, C["muted"])
    cv.text((-170, -300), "桁架構材（示意）", 11.5, C["muted"])

    # ── 右：A-A 斷面 ──
    s2 = 0.9
    c2 = Canvas(W, H, sx=s2, ox=262, oy=196)
    c2.panel("A-A 斷面", "接合板各貼一片翼板外側；腹板不接合")
    hb, hd = BF / 2, D / 2
    xi = hd - TF                                  # 翼板內緣 x
    Hsec = [(-hd, -hb), (-hd, hb), (-xi, hb), (-xi, TW / 2), (xi, TW / 2), (xi, hb), (hd, hb),
            (hd, -hb), (xi, -hb), (xi, -TW / 2), (-xi, -TW / 2), (-xi, -hb)]
    c2.polygon(Hsec, "#FFFFFF", C["member"], 2.0)
    hpl = 160.0                                   # 接合板半高（示意）
    for sgn in (-1, 1):
        xa0, xa1 = sgn * hd, sgn * (hd + T_PL)
        c2.polygon([(xa0, -hpl), (xa0, hpl), (xa1, hpl), (xa1, -hpl)], C["border"], C["member"], 1.6)
        for y in YB:                              # 螺栓（每片翼板 2 條螺栓線）
            c2.line((sgn * (xi - 8), y), (sgn * (hd + T_PL + 10), y), C["accent"], 4.5, cap="butt")
            c2.line((sgn * (xi - 26), y), (sgn * (hd + T_PL + 28), y), C["accent"], 0.9, dash="8 3 2 3", cap="butt")
    # 尺寸：60 自翼板邊緣量起（不是接合板邊緣）
    xd = hd + T_PL
    c2.dim((xd, YB[0]), (xd, hb), f"{E_TIP:g}", off=58, size=13)
    c2.dim((xd, YB[1]), (xd, YB[0]), f"{GAGE:g}", off=58, size=13)
    c2.line((0, 150), (-(hd + T_PL / 2), 132), C["muted"], 1.0)
    c2.line((0, 150), ((hd + T_PL / 2), 132), C["muted"], 1.0)
    c2.text((0, 164), "接合板（2 片，厚度考卷未給）", 12.5, C["text"], weight="700")
    c2.text((0, 78), f"翼板寬 {BF:g}、厚 {TF:g}", 12.5, C["text"])
    c2.text((0, 26), f"腹板厚 {TW:g}", 12.5, C["text"])
    c2.text((0, -62), f"M20 螺栓：每片翼板 2 排", 12.5, C["accent"], weight="700")
    c2.text((0, -86), f"每排 {N_SP + 1} 支，共 {2 * 2 * (N_SP + 1)} 支", 12.5, C["accent"], weight="700")
    c2.text((0, -176), "單位：mm", 12.5, C["muted"])

    path = os.path.join(OUT, f"{TAG}-fig-1-problem.svg")
    compose([cv, c2], title="SS-2026-1 題目附圖（重繪）",
            sub="依題目正本判讀清單 #5–#13；尺寸 40、3@60、60、130 為考卷所給",
            note="40 自桿件端量起、60 自翼板邊緣量起；60 + 130 + 60 = 250 = 翼板寬",
            path=path)
    return path


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    print(fig1_problem())
