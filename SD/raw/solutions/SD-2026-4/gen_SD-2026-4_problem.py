#!/usr/bin/env python3
"""SD-2026-4：題目附圖重繪（struct-diagram 規範；2026-11-29）
幾何、支承、載重逐項對應題目正本 SD-2026-4-problem.md §4 判讀清單（註解中的 #n），只畫考卷給的東西。
用法：python3 gen_SD-2026-4_problem.py [輸出目錄]；之後執行 struct-diagram 的 render.py 產生 2× PNG。"""
import sys, os, math
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, "figs", "_lib"))
from structdraw import C
from sdprob import fit, spring, ground
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(_HERE, "figs")

TAG = "SD-2026-4"
BX0, BX1, BY0, BY1 = 2.6, 4.4, 0.32, 1.32        # 方塊（示意尺寸）
P = ((BX0 + BX1)/2, (BY0 + BY1)/2 + 0.08)         # #1 擺的鉸點：方塊中心黑點
Lp, TH = 3.0, math.radians(14)                    # 擺長、擺角（示意）
def fig1():
    cv = fit(760, 560, (-0.6, 7.2), (-3.4, 2.4), L=20, R=20, T=20, B=20)
    ground(cv, (-0.3, 0), (6.8, 0))                                                     # 地面
    ground(cv, (0, 1.6), (0, 0))                                                         # 牆（剖線在左）
    spring(cv, (0, 0.82), (BX0, 0.82), amp=0.14); cv.math((BX0/2, 1.25), "2k", 16)         # #5
    cv.polygon([(BX0, BY0), (BX1, BY0), (BX1, BY1), (BX0, BY1)], "#E4E7EC", C["member"], 2.2)
    cv.math(((BX0 + BX1)/2, BY1 + 0.32), "M", 17)
    for xw in (BX0 + 0.4, BX1 - 0.4): cv.circle((xw, 0.16), 0.16, "#FFFFFF", C["member"], 2.0)  # #6 滾輪、無摩擦
    cv.arrow((P[0] - 0.2, 2.05), (P[0] + 0.9, 2.05), C["deform"], 2.6, 9); cv.math((P[0] + 0.9, 2.05), "x", 16, C["deform"], "start", dx=6)  # #4
    cv.line(P, (P[0], P[1] - Lp - 0.35), C["muted"], 1.2, dash="5 4")                   # 鉛垂參考線
    B = (P[0] + Lp*math.sin(TH), P[1] - Lp*math.cos(TH))
    cv.line(P, B, C["member"], 2.4)                                                      # #2 無質量剛桿
    cv.dot(P, 5.5, C["member"])
    cv.circle(B, 0.2, "#9AA3B2", C["member"], 2.0); cv.math(B, "m", 16, C["text"], "start", dx=26)
    cv.math((P[0] + 0.17, P[1] - 1.3), "θ", 16, C["deform"])                            # #3 θ 由鉛垂量起，擺錘偏 +x 為正
    cv.poly([(P[0] + 1.0*math.sin(t), P[1] - 1.0*math.cos(t)) for t in [TH*i/12 for i in range(13)]], C["deform"], 1.8)
    cv.math(((P[0] + B[0])/2 + 0.25, (P[1] + B[1])/2), "L", 16, C["text"], "start")
    Rm = (P[0] + 0.62*Lp*math.sin(TH), P[1] - 0.62*Lp*math.cos(TH))
    cv.line((Rm[0] + 0.08, Rm[1]), (Rm[0] + 1.1, Rm[1] + 0.3), C["muted"], 1.2)
    cv.text((Rm[0] + 1.15, Rm[1] + 0.3), "無質量剛桿", 13, C["muted"], "start")
    cv.arrow((5.95, -1.1), (5.95, -1.95), C["load"], 2.2, 9); cv.math((5.95, -1.5), "g", 15, C["load"], "start", dx=10)  # #7 重力
    cv.text_px(380, 545, "θ 由鉛垂線量起，擺錘偏向 +x 側為正；x = 0 時彈簧無伸長；無外力、無阻尼、無摩擦", 12.5, C["muted"])
    return cv.save(f"{OUT}/{TAG}-fig-1-problem.svg")
FIGURES = [(fig1, "擺鉸於方塊中心、隨方塊平移；θ 正向與 x 同側")]

if __name__ == "__main__":
    for fn, catches in FIGURES: print(fn(), "—", catches)
