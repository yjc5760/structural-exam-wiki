#!/usr/bin/env python3
"""
SS-2002-1 (一) H 型鋼弱軸剪力之剪力流 — 圖解腳本（概念題：斷面比例取 H400×400×13×21，箭頭長短依 q(x) 計算）

用法：
    python3 gen_SS-2002-1.py [輸出目錄]
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "..", "skills", "struct-diagram", "scripts"))
from structdraw import Canvas, C, compose

OUT = sys.argv[1] if len(sys.argv) > 1 else "figs"
TAG = "SS-2002-1"
BF, TF, D, TW = 40.0, 2.1, 40.0, 1.3        # cm


def q_rel(x):
    """q(x)/qmax；x 為距翼板中央的距離（全寬同號）"""
    return 1 - (x / (BF / 2)) ** 2


def fig1_shearflow():
    s = 9.0
    cv = Canvas(900, 640, sx=s, ox=330, oy=130)
    cv.panel("弱軸剪力 Vx 的剪力流（彈性）", "斷面比例 H400×400×13×21；紅色箭頭長短依 q(x) 計算")
    h = D
    for y0 in (0, h - TF):
        cv.polygon([(-BF/2, y0), (BF/2, y0), (BF/2, y0+TF), (-BF/2, y0+TF)], fill="#E8ECF2", stroke=C["member"], w=1.6)
    cv.polygon([(-TW/2, TF), (TW/2, TF), (TW/2, h-TF), (-TW/2, h-TF)], fill="#E8ECF2", stroke=C["member"], w=1.6)
    cv.line((0, -10), (0, h + 7), C["dim"], 1.1, dash="8 4 2 4")
    cv.text((0, -10), "y-y（弱軸）", 12, C["muted"], dy=14)
    Lmax = 5.2
    for yc, side in ((h - TF/2, 1), (TF/2, -1)):
        for k in range(-3, 4):                      # 7 支箭頭，中心在 x
            x = k * 5.6
            L = Lmax * q_rel(x)
            if L > 0.6:
                cv.arrow((x - L/2, yc), (x + L/2, yc), C["load"], 2.6, head=7)
        base = yc + side * (TF/2 + 1.2)             # 翼板外側畫 q 的拋物線
        n = 60
        pts = [(-BF/2 + BF*i/n, base + side * 5.0 * q_rel(-BF/2 + BF*i/n)) for i in range(n+1)]
        cv.poly([(-BF/2, base)] + pts + [(BF/2, base)], C["sfd"], 1.8, fill=C["fill_s"])
        cv.math((1.2, base + side * 6.3), "q_{max} = V_{x}t_{f}b_{f}^{2}/(8I_{y})", 13, C["sfd"], "start")
        for sx in (-1, 1):
            cv.text((sx * (BF/2 + 0.6), base + side*0.6), "q = 0", 12, C["sfd"], "start" if sx > 0 else "end")
    cv.text((TW/2 + 1.0, h/2), "腹板 q ≈ 0（翼板左側流入＝右側流出）", 12.5, C["muted"], "start")
    cv.arrow((-34, h/2), (-25, h/2), C["load"], 4, head=12)
    cv.math((-29.5, h/2 + 2.0), "V_{x}", 16, C["load"], weight="700")
    cv.text((BF/2 + 4.0, h - TF/2), "上翼板：全寬 → 同向", 13, C["load"], "start", weight="700")
    cv.text((BF/2 + 4.0, TF/2), "下翼板：全寬 → 同向", 13, C["load"], "start", weight="700")
    cv.math((BF/2 + 4.0, h/2 + 6), "2·(2/3)b_{f}q_{max} = V_{x} ✓", 13.5, C["text"], "start")
    path = os.path.join(OUT, f"{TAG}-fig-1-shearflow.svg")
    compose([cv], cols=1,
            title="圖 1　弱軸剪力由兩片翼板承受：剪力流全寬與 Vx 同向、中央最大、腹板約為零",
            sub="Qy(x) = (tf/2)[(bf/2)² − x²]，全寬不變號，所以方向不會在中央反轉",
            note="兩半段若畫成相向匯聚，水平合力為 0；上、下翼板若畫成反向，則是扭矩而不是剪力",
            path=path)
    return path


FIGURES = [(fig1_shearflow, "§4 (一)", "左右半段畫成相向匯聚；上、下翼板反向；腹板畫出剪力流")]

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for fn, section, catches in FIGURES:
        print(f"{os.path.basename(fn()):<34} {section:<20} 攔：{catches}")
