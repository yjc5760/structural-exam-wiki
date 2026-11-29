#!/usr/bin/env python3
"""SA-2026-1：解析圖解（struct-diagram 規範；2026-11-29）
圖 2　兩梁彎矩圖。所有數值由下方常數區（題目正本給定量＋解析 §4.4 的諧合方程式）算出，不寫死座標。
用法：python3 gen_SA-2026-1.py [輸出目錄]；之後執行 struct-diagram 的 render.py 產生 2× PNG。"""
import sys, os
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, "figs", "_lib"))
from structdraw import Canvas, C
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(_HERE, "figs")
TAG = "SA-2026-1"

# ── 題目正本給定量 ──
L1, L2, K_SP, EI, W = 12.0, 4.0, 10000.0, 200e6 * 1200e-6, 5.0
# ── 由 §4.4 諧合方程式解得 ──
F = (W * L2**4 / (8 * EI) - W * L1**4 / (8 * EI)) / (L1**3 / (3 * EI) + L2**3 / (3 * EI) + 1 / K_SP)
P = -F                                          # 彈簧壓力大小（推 B 向上、推 C 向下）
def M_AB(x): s = L1 - x; return -W * s**2 / 2 + P * s      # x 自 A 量起，下緣受拉為正
def M_CD(x): s = x; return -W * s**2 / 2 - P * s           # x 自 C 量起（C 為自由端）
X_MAX = L1 - P / W                                          # §4.5 剪力零點
X_ZERO = L1 - 2 * P / W                                     # §4.5 反曲點
GAP = 1.6                                                   # AB 與 CD 之間僅作圖用的水平間隔

def fig2_bmd():
    W_, H_ = 820, 480
    mmax = max(abs(M_AB(0)), abs(M_CD(L2)))
    ms = 4.2 / mmax                                         # 彎矩 → 模型高度
    cv = Canvas(W_, H_, sx=(W_ - 150) / (L1 + GAP + L2), ox=78, oy=H_ - 215, bg="#FFFFFF")
    x0c = L1 + GAP
    for xa, xb, f, lab in ((0, L1, M_AB, ("A", "B")), (0, L2, M_CD, ("C", "D"))):
        off = 0 if lab[0] == "A" else x0c
        n = 80; pts = [(off + xa + (xb - xa) * i / n, f(xa + (xb - xa) * i / n) * ms) for i in range(n + 1)]
        cv.polygon([(off + xa, 0)] + pts + [(off + xb, 0)], C["fill_m"])
        cv.poly(pts, C["bmd"], 2.4)
        cv.line((off + xa, 0), (off + xb, 0), C["member"], 5.0, cap="butt")
        cv.text((off + xa, 0), lab[0], 16, C["text"], weight="700", dx=-14 if lab[0] == "A" else 0, dy=-16 if lab[0] == "C" else 18)
        cv.text((off + xb, 0), lab[1], 16, C["text"], weight="700", dx=14 if lab[1] == "D" else 0, dy=18 if lab[1] == "D" else -16)
    cv.fixed_support((0, 0), 90, 16); cv.fixed_support((x0c + L2, 0), -90, 16)
    # 端點值
    cv.math((0, M_AB(0) * ms), "%.2f" % M_AB(0), 15, C["bmd"], "start", dx=8, dy=14, weight="700")
    cv.math((x0c + L2, M_CD(L2) * ms), "%.2f" % M_CD(L2), 15, C["bmd"], "end", dx=-8, dy=14, weight="700")
    cv.math((L1, 0), "0", 14, C["bmd"], "middle", dx=10, dy=14); cv.math((x0c, 0), "0", 14, C["bmd"], "middle", dx=-10, dy=14)
    # 梁中極值與反曲點
    pk = (X_MAX, M_AB(X_MAX) * ms)
    cv.line((X_MAX, 0), pk, C["accent"], 1.4, dash="4 3"); cv.dot(pk, 4.5, fill=C["accent"])
    cv.math(pk, "+%.2f" % M_AB(X_MAX), 15, C["accent"], "middle", dy=-16, weight="700")
    cv.dot((X_ZERO, 0), 4.5, fill="#FFFFFF", stroke=C["accent"], w=2)
    cv.math((X_ZERO, 0), "M = 0", 13, C["accent"], "start", dx=10, dy=16)
    cv.dim((0, 0), (X_MAX, 0), "%.2f m" % X_MAX, off=-112, label_off=-14)
    cv.dim((0, 0), (X_ZERO, 0), "%.2f m" % X_ZERO, off=-62, label_off=-14)
    cv.text_px(W_ / 2, 26, "圖 2　兩梁彎矩圖（kN·m；正值＝下緣受拉，畫在基線上方）", 15, C["text"], weight="700")
    cv.text_px(W_ / 2, H_ - 18, "彈簧受壓 %.2f kN：推 B 向上、推 C 向下；兩梁之間的空隙只為作圖分開，非實際尺寸" % P, 12.5, C["muted"])
    return cv.save(f"{OUT}/{TAG}-fig-2-bmd.svg")

FIGURES = [(fig2_bmd, "兩梁套同一極值公式、極值位置從自由端量起")]

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for fn, catches in FIGURES:
        print(os.path.basename(fn()), "攔：", catches)
