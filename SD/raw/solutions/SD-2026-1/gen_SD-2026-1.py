#!/usr/bin/env python3
"""SD-2026-1 解題圖解（struct-diagram；2026-11-29）。式子取自 SD-2026-1.md §4（勿手改）。
用法：python3 gen_SD-2026-1.py [輸出目錄]；之後執行 struct-diagram 的 render.py 產生 2× PNG。"""
import sys, os, math
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, "figs", "_lib"))
from structdraw import Canvas, C, compose
from sdprob import xy_plot
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(_HERE, "figs")

TAG = "SD-2026-1"
TR = lambda b, x: math.sqrt((1 + (2*x*b)**2) / ((1 - b*b)**2 + (2*x*b)**2))
PHI = lambda b, x: math.degrees(math.atan2(2*x*b, 1 - b*b) - math.atan(2*x*b))   # §4 Step 4
XIS = ((0.05, C["load"]), (0.10, C["accent"]), (0.20, C["deform"]), (0.50, C["bmd"]), (1.00, C["sfd"]))

def fig1():
    bs = [i*0.004 for i in range(1, 751)]                 # β = 0.004 ~ 3.0
    a = Canvas(500, 440, bg="#FFFFFF"); a.panel("㈠ 傳遞率 TR", "TR = √[1+(2ξβ)²] ÷ √[(1−β²)²+(2ξβ)²]")
    X, Y = xy_plot(a, (62, 80, 390, 290), (0, 3), (0, 6),
                   [([(b, min(TR(b, x), 6)) for b in bs], col, 2.4, None) for x, col in XIS],
                   xticks=(0, 0.5, 1, 1.5, 2, 2.5, 3), yticks=(0, 1, 2, 3, 4, 5, 6), xlabel="β = Ω/ωn")
    a.parts.append(f'<line x1="{X(0):.1f}" y1="{Y(1):.1f}" x2="{X(3):.1f}" y2="{Y(1):.1f}" stroke="{C["muted"]}" stroke-dasharray="3 3"/>')
    r2 = math.sqrt(2)
    a.parts.append(f'<line x1="{X(r2):.1f}" y1="{Y(0):.1f}" x2="{X(r2):.1f}" y2="{Y(6):.1f}" stroke="{C["accent"]}" stroke-dasharray="4 3"/>')
    a.parts.append(f'<circle cx="{X(r2):.1f}" cy="{Y(1):.1f}" r="4.5" fill="{C["text"]}"/>')
    a.text_px(X(r2) + 6, Y(4.8), "β = √2：各 ξ 的 TR 皆 = 1", 12, C["accent"], "start")
    a.text_px(X(1.0) + 14, Y(5.85), "ξ = 0.05 峰值 ≈ 10（截頂）", 11, C["load"], "start")
    a.text_px(X(2.2), Y(2.3), "隔振區（TR &lt; 1）", 12, C["muted"])
    a.text_px(X(2.2), Y(1.9), "ξ 越大 TR 越大", 12, C["muted"])
    for i, (x, col) in enumerate(XIS): a.text_px(X(0.08), Y(5.6 - 0.42*i), f"ξ = {x:.2f}", 12, col, "start")

    b = Canvas(500, 440, bg="#FFFFFF"); b.panel("㈡ 相位角 φ（絕對位移落後地表）", "φ = arctan[2ξβ/(1−β²)] − arctan(2ξβ)")
    X2, Y2 = xy_plot(b, (62, 80, 390, 290), (0, 3), (0, 180),
                     [([(bb, PHI(bb, x)) for bb in bs], col, 2.4, None) for x, col in XIS],
                     xticks=(0, 0.5, 1, 1.5, 2, 2.5, 3), yticks=(0, 30, 60, 90, 120, 150, 180), xlabel="β = Ω/ωn")
    b.parts.append(f'<line x1="{X2(1):.1f}" y1="{Y2(0):.1f}" x2="{X2(1):.1f}" y2="{Y2(180):.1f}" stroke="{C["accent"]}" stroke-dasharray="4 3"/>')
    b.parts.append(f'<line x1="{X2(0):.1f}" y1="{Y2(90):.1f}" x2="{X2(3):.1f}" y2="{Y2(90):.1f}" stroke="{C["muted"]}" stroke-dasharray="3 3"/>')
    for i, (x, col) in enumerate(XIS):
        p = PHI(1.0, x)
        b.parts.append(f'<circle cx="{X2(1):.1f}" cy="{Y2(p):.1f}" r="4" fill="{col}"/>')
        b.text_px(X2(0.06), Y2(150 - 11*i), f"ξ = {x:.2f}：φ = {p:.1f}°", 12, col, "start")
    b.text_px(X2(0.06), Y2(166), "β = 1 時（tanφ = 1/(2ξ)）", 12, C["accent"], "start")
    return compose([a, b], title="圖 1　基礎簡諧激振的傳遞率與相位角（ξ 為示意值）",
                   note="β = 1 時 φ 隨 ξ 增大而減小（90° → 0°）；外力型位移相位在 β = 1 恆為 90°，兩者不要混淆",
                   path=f"{OUT}/{TAG}-fig-1-tr-phase.svg")

FIGURES = [(fig1, "β>√2 時阻尼越大 TR 越大；β=1 的傳遞相位不是恆為 90°")]
if __name__ == "__main__":
    for fn, c in FIGURES: fn(); print(fn.__name__, "—", c)
