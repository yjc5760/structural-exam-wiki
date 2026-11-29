#!/usr/bin/env python3
"""SD-2026-4 解題圖解（struct-diagram；2026-11-29）。幾何關係取自 SD-2026-4.md §4（勿手改）。
用法：python3 gen_SD-2026-4.py [輸出目錄]；之後執行 struct-diagram 的 render.py 產生 2× PNG。"""
import sys, os, math
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, "figs", "_lib"))
from structdraw import Canvas, C, compose
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(_HERE, "figs")

TAG = "SD-2026-4"
TH = math.radians(22)                       # 示意擺角（放大畫，方便標註）
def mk(title, sub):
    cv = Canvas(460, 470, sx=60, ox=60, oy=60, bg="#FFFFFF"); cv.panel(title, sub); return cv

def fig2():
    # (a) 運動學：擺錘位置 = 鉸點位置 + 擺的相對位置
    a = mk("(a) 擺錘位置", "以 x、θ 表示（§4 Step 1）")
    x0, P = 1.0, (2.2, 4.0)
    a.line((0.2, 3.45), (6.2, 3.45), C["member2"], 1.2, dash="4 3")
    a.polygon([(P[0] - 0.7, 3.6), (P[0] + 0.7, 3.6), (P[0] + 0.7, 4.4), (P[0] - 0.7, 4.4)], "#E4E7EC", C["member"], 2)
    a.math((P[0] + 0.95, 4.2), "M", 15)
    a.line((x0 + 0.2, 4.95), (x0 + 0.2, 4.0), C["muted"], 1, dash="3 3")
    a.line((P[0], 4.95), (P[0], 4.4), C["muted"], 1, dash="3 3")
    a.dim((x0 + 0.2, 4.85), (P[0], 4.85), "x", 0, C["deform"], label_off=-13)
    L = 2.6; B = (P[0] + L*math.sin(TH), P[1] - L*math.cos(TH))
    a.line(P, (P[0], P[1] - L - 0.3), C["muted"], 1.1, dash="5 4"); a.line(P, B, C["member"], 2.4); a.dot(P, 5)
    a.circle(B, 0.17, "#9AA3B2", C["member"], 2); a.math(B, "m", 15, C["text"], "start", dx=16)
    a.math((P[0] + 0.32, P[1] - 1.2), "θ", 15, C["deform"])
    a.dim((P[0], B[1] - 0.35), (B[0], B[1] - 0.35), "L sinθ", 0, C["accent"])
    a.dim((B[0] + 0.55, B[1]), (B[0] + 0.55, P[1]), "L cosθ", 0, C["accent"])
    a.text_px(230, 448, "x_{m} = x + L sinθ　　y_{m} = −L cosθ", 13.5, C["text"])

    # (b) 擺錘自由體
    b = mk("(b) 擺錘 m 自由體", "張力 T 沿桿指向鉸點")
    B2 = (3.4, 2.2); T2 = (B2[0] - 1.9*math.sin(TH), B2[1] + 1.9*math.cos(TH))
    b.line((B2[0] - 2.6*math.sin(TH), B2[1] + 2.6*math.cos(TH)), B2, C["member2"], 1.4, dash="4 3")
    b.circle(B2, 0.2, "#9AA3B2", C["member"], 2)
    b.arrow(B2, T2, C["load"], 2.8, 10); b.math(T2, "T", 15, C["load"], "end", dx=-8)
    b.arrow((B2[0], B2[1] - 0.2), (B2[0], B2[1] - 1.6), C["load"], 2.8, 10); b.math((B2[0], B2[1] - 1.6), "mg", 15, C["load"], "start", dx=8)
    b.text_px(230, 410, "水平：m(x″ + Lθ″cosθ − Lθ′²sinθ) = −T sinθ", 13, C["text"])
    b.text_px(230, 434, "鉛垂：mL(θ″sinθ + θ′²cosθ) = T cosθ − mg", 13, C["text"])

    # (c) 方塊自由體
    c = mk("(c) 方塊 M 自由體", "擺的張力反作用 T 拉向擺錘")
    c.polygon([(1.6, 2.6), (4.0, 2.6), (4.0, 4.0), (1.6, 4.0)], "#E4E7EC", C["member"], 2)
    c.math((2.0, 3.7), "M", 16)
    c.arrow((1.6, 3.3), (0.25, 3.3), C["load"], 2.8, 10); c.math((0.6, 3.65), "2kx", 15, C["load"])
    Pc = (2.8, 3.3); Tc = (Pc[0] + 1.5*math.sin(TH), Pc[1] - 1.5*math.cos(TH))
    c.arrow(Pc, Tc, C["load"], 2.8, 10); c.math(Tc, "T", 15, C["load"], "start", dx=8)
    c.arrow((2.0, 1.4), (2.0, 2.6), C["load"], 2.4, 9); c.arrow((3.6, 1.4), (3.6, 2.6), C["load"], 2.4, 9)
    c.text_px(230, 345, "N（滾輪，鉛垂）", 12.5, C["load"])
    c.text_px(230, 410, "水平：Mx″ = −2kx + T sinθ", 13, C["text"])
    c.text_px(230, 434, "鉛垂方向不動（N 平衡 Mg ＋ T cosθ）", 13, C["muted"])
    return compose([a, b, c], title="圖 2　運動學與自由體圖（θ 放大示意）",
                   note="（′ 表示對時間微分）小變位：sinθ ≈ θ、cosθ ≈ 1、θ′² 項略去、T ≈ mg；Newton 式與 Lagrange 式等價",
                   path=f"{OUT}/{TAG}-fig-2-fbd.svg")

FIGURES = [(fig2, "擺錘水平位移漏掉方塊的 x；把張力 T 當成未知數忘了消去")]
if __name__ == "__main__":
    for fn, c in FIGURES: fn(); print(fn.__name__, "—", c)
