#!/usr/bin/env python3
"""SA-2026-2：解析圖解（struct-diagram 規範；2026-11-29）
圖 2　M_B 影響線。曲線、極值、B 點轉角分配全由下方常數區（題目正本跨長＋解析 §4.2–§4.4 公式）算出。
用法：python3 gen_SA-2026-2.py [輸出目錄]；之後執行 struct-diagram 的 render.py 產生 2× PNG。"""
import sys, os, math
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, "figs", "_lib"))
from structdraw import Canvas, C
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(_HERE, "figs")
TAG = "SA-2026-2"

A_, B_ = 12.0, 16.0                                              # 題目正本
def il(x):                                                        # x 自 A 量起；§4.3
    if x <= A_: return -x * (A_**2 - x**2) / (2 * A_ * (A_ + B_))
    u = A_ + B_ - x; return -u * (B_**2 - u**2) / (2 * B_ * (A_ + B_))
TH_L, TH_R = A_ / (A_ + B_), B_ / (A_ + B_)                      # §4.2
X1 = A_ / math.sqrt(3); X2 = A_ + B_ - B_ / math.sqrt(3)         # §4.4 極值位置（自 A）

def fig2_il():
    W, H = 840, 470
    ys = 5.0 / abs(il(X2))                                       # 縱距 → 模型高度
    cv = Canvas(W, H, sx=(W - 140) / (A_ + B_), ox=70, oy=H - 150, bg="#FFFFFF")
    n = 140; pts = [((A_ + B_) * i / n, il((A_ + B_) * i / n) * ys) for i in range(n + 1)]
    cv.polygon([(0, 0)] + pts + [(A_ + B_, 0)], C["fill_c"]); cv.poly(pts, C["deform"], 2.6)
    cv.line((0, 0), (A_ + B_, 0), C["member"], 3.0, cap="butt")
    for x, k in ((0, "pin"), (A_, "roller"), (A_ + B_, "roller")):
        cv.support((x, 0), k, 0, 11)
    for x, s in ((0, "A"), (A_, "B"), (A_ + B_, "C")):
        cv.text((x, 0), s, 16, C["text"], weight="700", dy=-18 if s != "B" else -40)
    # B 點切線（相對轉角 1 rad：左 3/7、右 4/7）
    tl = 2.0
    cv.line((A_ - tl, -TH_L * tl * ys), (A_, 0), C["accent"], 1.6, dash="6 4")
    cv.line((A_, 0), (A_ + tl, -TH_R * tl * ys), C["accent"], 1.6, dash="6 4")
    cv.math((A_, 0), "θ_{BA} = 3/7 rad", 13.5, C["accent"], "end", dx=-26, dy=-22)
    cv.math((A_, 0), "θ_{BC} = 4/7 rad", 13.5, C["accent"], "start", dx=26, dy=-22)
    cv.text_px(cv.X(A_), cv.Y(0) - 64, "B 點相對轉角 = 1 rad", 13, C["accent"], weight="700")
    for x, v in ((X1, il(X1)), (X2, il(X2))):
        p = (x, v * ys); cv.line((x, 0), p, C["deform"], 1.2, dash="4 3"); cv.dot(p, 4.5, fill=C["deform"])
        cv.math(p, "%.3f" % v, 15, C["deform"], "start", dx=8, dy=18, weight="700")
    cv.dim((X1, 0), (A_, 0), "%.2f m" % (A_ - X1), off=160, label_off=14)
    cv.dim((A_, 0), (X2, 0), "%.2f m" % (X2 - A_), off=160, label_off=14)
    cv.text_px(W / 2, 26, "圖 2　B 點彎矩 M_B 影響線（kN·m/kN；下緣受拉為正，負值畫在基線下方）", 15, C["text"], weight="700")
    cv.text_px(W / 2, H - 16, "B 插入鉸、左右相對轉角 1 rad 的變形曲線；靜不定 → 三次曲線，極值位置以距 B 標示", 12.5, C["muted"])
    return cv.save(f"{OUT}/{TAG}-fig-2-il.svg")

FIGURES = [(fig2_il, "把 1 單位當成 B 點撓度、靜不定影響線畫成折線")]

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for fn, catches in FIGURES:
        print(os.path.basename(fn()), "攔：", catches)
