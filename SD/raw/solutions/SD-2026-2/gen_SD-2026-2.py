#!/usr/bin/env python3
"""SD-2026-2 解題圖解（struct-diagram；2026-11-29）。數值取自 SD-2026-2.md §4（勿手改）。
用法：python3 gen_SD-2026-2.py [輸出目錄]；之後執行 struct-diagram 的 render.py 產生 2× PNG。"""
import sys, os, math
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, "figs", "_lib"))
from structdraw import Canvas, C, compose
from sdprob import xy_plot, spring, ground
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(_HERE, "figs")

TAG = "SD-2026-2"
S3, S2 = math.sqrt(3), math.sqrt(2)
# §4 Step 1–2：振態 φ = [u1, u2]（u1 自由端 2m、u2 靠牆 3m）
MODES = (("ω_{1}^{2} = k/3m", (3, 2), C["deform"]), ("ω_{2}^{2} = 2k/m", (1, -1), C["load"]))
# §4 Step 5：以 τ = Ωt 表示（ω1 = Ω/√3、ω2 = √2 Ω），位移單位 F/k
u1 = lambda tau: -0.5*math.sin(tau) + 3*S3/10*math.sin(tau/S3) + S2/10*math.sin(S2*tau)
u2 = lambda tau: S3/5*math.sin(tau/S3) - S2/10*math.sin(S2*tau)

def fig2():
    panels = []
    for n, (title, (a1, a2), col) in enumerate(MODES):
        cv = Canvas(480, 300, bg="#FFFFFF"); cv.panel(None)
        cv.text_px(200, 34, f"第 {n+1} 振態", 15.5, C["text"], "end", weight="700")
        cv.math_px(214, 34, title, 15.5, C["text"], "start", weight="700")
        sx, y0, xw, xa, xb = 46, 150, 40, 200, 380                   # 像素：牆、3m、2m 位置
        cv.parts.append(f'<line x1="{xw}" y1="{y0-40}" x2="{xw}" y2="{y0+40}" stroke="{C["member"]}" stroke-width="3"/>')
        for xx, lab in ((xa, "3m"), (xb, "2m")):
            cv.parts.append(f'<circle cx="{xx}" cy="{y0}" r="20" fill="#E4E7EC" stroke="{C["member2"]}" stroke-width="1.6"/>')
            cv.math_px(xx, y0, lab, 13, C["muted"])
        # 振態向量畫成鉛垂偏移（示意縱向位移的大小與正負）
        sc = 26
        pts = [(xw, y0), (xa, y0 - a2*sc), (xb, y0 - a1*sc)]
        cv.parts.append('<polyline points="' + " ".join(f"{x},{y}" for x, y in pts) + f'" fill="none" stroke="{col}" stroke-width="2.6"/>')
        for (xx, yy), v, lab in (((xa, y0 - a2*sc), a2, "u_{2}"), ((xb, y0 - a1*sc), a1, "u_{1}")):
            cv.parts.append(f'<circle cx="{xx}" cy="{yy}" r="5" fill="{col}"/>')
            cv.text_px(xx + 12, yy - 12 if v > 0 else yy + 14, f"{v:+d}", 13, col, "start")
            cv.math_px(xx, 262, lab, 14, C["muted"])
        cv.text_px(240, 282, f"φ = [u1, u2] = [{a1}, {a2}]", 12.5, C["muted"])
        panels.append(cv)
    return compose(panels, title="圖 2　兩個振態（縱向位移以鉛垂偏移示意；分量順序 [u1, u2]）",
                   note="第 2 振態兩質量反向、振幅相同；正交檢核 2m·3·1 + 3m·2·(−1) = 0",
                   path=f"{OUT}/{TAG}-fig-2-modes.svg")

def fig3():
    taus = [i*0.02 for i in range(0, 2001)]                       # τ = Ωt = 0 ~ 40
    a = Canvas(1000, 300, bg="#FFFFFF"); a.panel("u_{1}(t)（自由端 2m）", "實線：完整解　虛線：穩態項 −0.5 sinΩt")
    X, Y = xy_plot(a, (70, 72, 880, 178), (0, 40), (-1.2, 1.2),
                   [([(t, u1(t)) for t in taus], C["deform"], 2.2, None),
                    ([(t, -0.5*math.sin(t)) for t in taus], C["accent"], 1.6, "5 4")],
                   xticks=(0, 10, 20, 30, 40), yticks=(-1, -0.5, 0, 0.5, 1), xlabel="Ωt")
    b = Canvas(1000, 300, bg="#FFFFFF"); b.panel("u_{2}(t)（靠牆 3m，受力點）", "穩態項為 0（反共振）：只剩兩個自由振動項")
    X2, Y2 = xy_plot(b, (70, 72, 880, 178), (0, 40), (-1.2, 1.2),
                     [([(t, u2(t)) for t in taus], C["load"], 2.2, None),
                      ([(t, 0.0) for t in taus], C["accent"], 1.6, "5 4")],
                     xticks=(0, 10, 20, 30, 40), yticks=(-1, -0.5, 0, 0.5, 1), xlabel="Ωt")
    return compose([a, b], cols=1, title="圖 3　完整解（位移單位 F/k；t = 0 靜止）",
                   note="受力的 3m 在穩態不動：Ω² = k/m 恰等於「2m＋2k」子系統的自然頻率，2m 當成吸振器",
                   path=f"{OUT}/{TAG}-fig-3-response.svg")

FIGURES = [(fig2, "振態分量順序跟著 [u1, u2]，u1 是自由端"),
           (fig3, "只寫穩態解（漏自由振動項）；u2 穩態為 0 不是算錯")]
if __name__ == "__main__":
    for fn, c in FIGURES: fn(); print(fn.__name__, "—", c)
