#!/usr/bin/env python3
"""SA-2026-4：解析圖解（struct-diagram 規範；2026-11-29）
圖 2　自由度與正負號。幾何取題目正本；弦轉角 ψ = Δ/h 與 {f} 由下方常數區算出（解析 §4.2–§4.5）。
用法：python3 gen_SA-2026-4.py [輸出目錄]；之後執行 struct-diagram 的 render.py 產生 2× PNG。"""
import sys, os
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, "figs", "_lib"))
from structdraw import Canvas, C
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(_HERE, "figs")
TAG = "SA-2026-4"

H1, H2, L, W, Q = 6.0, 4.0, 12.0, 10.0, 5.0                     # 題目正本
F1 = -(W * H1**2 / 12 - Q * L**2 / 12)                          # §4.5：−(M^F_BA + M^F_BC)
F2 = -(Q * L**2 / 12)                                           # −M^F_CB
F3 = W * H1 / 2                                                 # 柱 AB 固端剪力
A, B, Cn, D = (0, 0), (0, H1), (L, H1), (L, H1 - H2)
DX = 1.3                                                        # 側移示意放大量（模型單位）

def fig2_dof():
    Wp, Hp = 900, 520
    cv = Canvas(Wp, Hp, sx=(Wp - 400) / L, ox=90, oy=110, bg="#FFFFFF")
    for p, q in ((A, B), (B, Cn), (D, Cn)):
        cv.line(p, q, C["member"], 5.0, cap="butt")
    cv.fixed_support(A, 0, 16); cv.fixed_support(D, 0, 16)
    # 側移後的弦線（只示意 ψ，不含彎曲）
    B2, C2 = (B[0] + DX, B[1]), (Cn[0] + DX, Cn[1])
    cv.line(A, B2, C["deform"], 2.2, dash="7 5"); cv.line(D, C2, C["deform"], 2.2, dash="7 5")
    cv.line(B2, C2, C["deform"], 2.2, dash="7 5")
    cv.math(((A[0] + B2[0]) / 2, H1 / 2), "ψ_{AB} = Δ/%g" % H1, 15, C["deform"], "start", dx=14, weight="700")
    cv.math(((D[0] + C2[0]) / 2, D[1] + H2 / 2), "ψ_{DC} = Δ/%g" % H2, 15, C["deform"], "end", dx=-56, weight="700")
    # 自由度
    cv.moment_arrow(B, r=26, ccw=False, color=C["deform"], w=2.8, span=250, start=200)
    cv.math(B, "d_{1}", 16, C["deform"], "end", dx=-30, dy=-30, weight="700")
    cv.moment_arrow(Cn, r=26, ccw=False, color=C["deform"], w=2.8, span=250, start=60)
    cv.math(Cn, "d_{2}", 16, C["deform"], "start", dx=32, dy=-30, weight="700")
    cv.arrow((L / 2 - 1.2, H1 + 0.9), (L / 2 + 1.2, H1 + 0.9), C["deform"], 2.8, 11)
    cv.math((L / 2, H1 + 0.9), "d_{3}", 16, C["deform"], "middle", dy=-20, weight="700")
    for p, s, dx, dy in ((A, "A", 18, -12), (B, "B", -16, 18), (Cn, "C", -18, 18), (D, "D", 18, -12)):
        cv.text(p, s, 16, C["text"], weight="700", dx=dx, dy=dy)
    # 自由度定義與等效節點載重（中文用 text_px、符號用 math_px，分開下）
    x0 = cv.X(L) + 110
    cv.text_px(x0, cv.Y(H1 + 1.6), "自由度（題目指定）", 14, C["text"], "start", weight="700")
    for k, (sym, zh) in enumerate((("d_{1} = θ_{B}", "順時針為正"), ("d_{2} = θ_{C}", "順時針為正"), ("d_{3} = Δ", "向右為正"))):
        y = cv.Y(H1 + 1.6) + 26 * (k + 1)
        cv.math_px(x0, y, sym, 15, C["deform"], "start", weight="700")
        cv.text_px(x0 + 82, y, zh, 13, C["deform"], "start")
    cv.text_px(x0, cv.Y(H1 - 2.4), "等效節點載重 {f}", 14, C["text"], "start", weight="700")
    for k, (lab, v, u) in enumerate((("f_{1}", F1, "kN·m"), ("f_{2}", F2, "kN·m"), ("f_{3}", F3, "kN"))):
        cv.math_px(x0, cv.Y(H1 - 2.4) + 26 * (k + 1), "%s = %+g %s" % (lab, v, u), 15, C["load"], "start", weight="700")
    cv.text_px(Wp / 2, 28, "圖 2　自由度與正負號（藍虛線＝側移後的弦線，示意放大）", 15, C["text"], weight="700")
    cv.text_px(Wp / 2, Hp - 16, "同一個 Δ：短柱 DC 的弦轉角 Δ/4 大於長柱 AB 的 Δ/6；f 為鎖住自由度後固端反力取負", 12.5, C["muted"])
    return cv.save(f"{OUT}/{TAG}-fig-2-dof.svg")

FIGURES = [(fig2_dof, "K13、K23 號反，兩柱 ψ 當成相同")]

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for fn, catches in FIGURES:
        print(os.path.basename(fn()), "攔：", catches)
