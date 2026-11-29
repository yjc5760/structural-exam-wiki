#!/usr/bin/env python3
"""SD-2026-2：題目附圖重繪（struct-diagram 規範；2026-11-29）
幾何、支承、載重逐項對應題目正本 SD-2026-2-problem.md §4 判讀清單（註解中的 #n），只畫考卷給的東西。
用法：python3 gen_SD-2026-2_problem.py [輸出目錄]；之後執行 struct-diagram 的 render.py 產生 2× PNG。"""
import sys, os
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, "figs", "_lib"))
from structdraw import C
from sdprob import fit, spring, ground
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(_HERE, "figs")

TAG = "SD-2026-2"
R = 0.42                                  # 質量圓半徑（示意）
XA, XB = 3.0, 6.4                         # 3m（靠牆）、2m（自由端）圓心
def fig1():
    cv = fit(860, 330, (-0.8, 8.2), (-2.0, 1.3), L=20, R=20, T=20, B=20)
    ground(cv, (0, 0.9), (0, -0.9))                                                   # 固定牆（剖線在左）
    spring(cv, (0, 0), (XA - R, 0), amp=0.16); cv.math(((XA - R)/2, 0.42), "2k", 16)  # #3 牆–3m
    spring(cv, (XA + R, 0), (XB - R, 0), amp=0.16); cv.math(((XA + XB)/2, 0.42), "2k", 16)  # #3 3m–2m
    for x, lab in ((XA, "3m"), (XB, "2m")):                                            # #4
        cv.circle((x, 0), R, "#E4E7EC", C["member"], 2.2); cv.math((x, 0), lab, 17)
    # #1 #5 自由度：u2 在靠牆 3m、u1 在自由端 2m，皆向右為正
    for x, lab in ((XA, "u_{2}"), (XB, "u_{1}")):
        cv.line((x, -R), (x, -0.85), C["deform"], 1.6)
        cv.arrow((x, -0.85), (x + 0.85, -0.85), C["deform"], 2.6, 9)
        cv.math((x + 0.85, -0.85), lab, 16, C["deform"], "start", dx=6)
    # #2 外力只作用在 3m（u2 自由度）：p2(t) = F sin(Ωt)；p1 = 0
    cv.arrow((XA - 1.3, -1.45), (XA - 0.05, -1.45), C["load"], 3.0, 11)
    cv.math((XA - 1.3, -1.45), "p_{2}(t) = F sin(Ωt)", 15, C["load"], "end", dx=-6)
    cv.line((XA, -1.45), (XA, -0.85), C["load"], 1.2, dash="3 3")
    cv.math((XB + 0.2, -1.45), "p_{1}(t) = 0", 15, C["muted"], "start")
    cv.text_px(430, 318, "無阻尼；t = 0 靜止；Ω = √(k/m)。注意編號：u_{2} 在靠牆的 3m，u_{1} 在自由端的 2m", 12.5, C["muted"])
    return cv.save(f"{OUT}/{TAG}-fig-1-problem.svg")
FIGURES = [(fig1, "u2 在靠牆的 3m、u1 在自由端的 2m；外力作用在 3m")]

if __name__ == "__main__":
    for fn, catches in FIGURES: print(fn(), "—", catches)
