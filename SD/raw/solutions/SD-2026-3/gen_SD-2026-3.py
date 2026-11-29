#!/usr/bin/env python3
"""SD-2026-3 解題圖解（struct-diagram；2026-11-29）。譜形取自 SD-2026-3.md §4 Step 5–6（勿手改）。
SDS、SD1 為示意值（題目未給數值）。用法：python3 gen_SD-2026-3.py [輸出目錄]；之後執行 render.py 產生 2× PNG。"""
import sys, os
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, "figs", "_lib"))
from structdraw import Canvas, C
from sdprob import xy_plot
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(_HERE, "figs")

TAG = "SD-2026-3"
SDS, SD1 = 0.80, 0.45                    # 示意
BS10, B110 = 1.33, 1.25                  # 表 3-1，阻尼 10%
def SaD(T, sds, sd1):
    T0 = sd1 / sds
    if T <= 0.2*T0: return sds*(0.4 + 3*T/T0)
    if T <= T0:     return sds
    if T <= 2.5*T0: return sd1 / T
    return 0.4*sds

def fig1():
    cv = Canvas(900, 520, bg="#FFFFFF"); cv.panel("一般工址設計水平譜加速度係數 S_{aD}", "示意：S_{DS} = 0.80、S_{D1} = 0.45 → T_{0}^{D} = 0.5625 s")
    Ts = [i*0.002 for i in range(0, 1501)]
    s2, s1 = SDS / BS10, SD1 / B110
    X, Y = xy_plot(cv, (90, 90, 740, 340), (0, 3.0), (0, 1.0),
                   [([(t, SaD(t, SDS, SD1)) for t in Ts], C["deform"], 2.8, None),
                    ([(t, SaD(t, s2, s1)) for t in Ts if t >= 0.2*s1/s2], C["accent"], 2.0, "6 4")],
                   xticks=(0, 0.5, 1, 1.5, 2, 2.5, 3), yticks=(0, 0.2, 0.4, 0.6, 0.8, 1.0), xlabel="基本振動週期 T（s）", ylabel="S_{aD}")
    T0 = SD1 / SDS; T0d = s1 / s2
    for t, lab, dy in ((0.2*T0, "0.2T_{0}^{D}", 0), (T0, "T_{0}^{D}", 0), (2.5*T0, "2.5T_{0}^{D}", 0)):
        cv.parts.append(f'<line x1="{X(t):.1f}" y1="{Y(0):.1f}" x2="{X(t):.1f}" y2="{Y(SaD(t, SDS, SD1)):.1f}" stroke="{C["muted"]}" stroke-dasharray="3 3"/>')
        cv.math_px(X(t) + 5, Y(0.05), lab, 13, C["text"], "start")
    cv.parts.append(f'<circle cx="{X(T0):.1f}" cy="{Y(SDS):.1f}" r="5" fill="{C["load"]}"/>')
    cv.math_px(X(0.62), Y(0.93), "S_{DS} = S_{D1}/T  ⇒  T_{0}^{D} = S_{D1}/S_{DS}", 14, C["load"], "start")
    cv.parts.append(f'<line x1="{X(T0)+4:.1f}" y1="{Y(SDS)-6:.1f}" x2="{X(0.66):.1f}" y2="{Y(0.91):.1f}" stroke="{C["load"]}" stroke-width="1.2"/>')
    cv.math_px(X(0.36), Y(SDS) + 16, "S_{DS}", 13, C["deform"])
    cv.math_px(X(1.05), Y(SD1/1.05) - 14, "S_{D1}/T", 13, C["deform"], "start")
    cv.math_px(X(2.2), Y(0.4*SDS) - 14, "0.4S_{DS}", 13, C["deform"], "start")
    cv.parts.append(f'<circle cx="{X(T0d):.1f}" cy="{Y(s2):.1f}" r="4.5" fill="{C["accent"]}"/>')
    cv.text_px(X(2.25), Y(0.56), "虛線：阻尼 10%（S_{DS}/B_{S}、S_{D1}/B_{1}，B_{S} = 1.33、B_{1} = 1.25）", 12.5, C["accent"])
    cv.text_px(X(2.25), Y(0.50), "T_{0} = (S_{D1}/B_{1})/(S_{DS}/B_{S}) = 1.064 T_{0}^{D}，分界右移", 12.5, C["accent"])
    return cv.save(f"{OUT}/{TAG}-fig-1-spectrum.svg")

FIGURES = [(fig1, "T0 是平台與 1/T 段的交點（不是 ASCE 的 0.2SD1/SDS）；阻尼修正後 T0 會移動")]
if __name__ == "__main__":
    for fn, c in FIGURES: fn(); print(fn.__name__, "—", c)
