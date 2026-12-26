#!/usr/bin/env python3
"""SA-2026-3：解析圖解（struct-diagram 規範；2026-11-29）
圖 2　變形形狀與彎矩圖。以 frame2d 直接勁度法求解（EA→∞ 模擬不計軸向變形），並以 assert 核對解析 §4.5 的桿端彎矩。
用法：python3 gen_SA-2026-3.py [輸出目錄]；之後執行 struct-diagram 的 render.py 產生 2× PNG。"""
import sys, os
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, "figs", "_lib"))
from structdraw import C
from frameviz import build_frame, end_moments, member_moment
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(_HERE, "figs")
TAG = "SA-2026-3"

L, H1, H2, W1, W2 = 12.0, 5.0, 4.0, 25.0, 20.0                     # 題目正本
N_ = {"C": (0, 0), "B": (0, H1), "A": (0, H1 + H2), "E": (L, H1), "D": (L, H1 + H2)}
SOL = dict(nodes=N_, supports=[("C", "fixed"), ("E", "fixed"), ("D", "pin")],
           members=[dict(name="CB", ij=("C", "B"), EI=1.0), dict(name="BA", ij=("B", "A"), EI=1.0),
                    dict(name="BE", ij=("B", "E"), EI=1.0, w=W1), dict(name="AD", ij=("A", "D"), EI=1.0, w=W2)])
# ── 解析 §4.5（分數形式，kN·m，順時針為正）──
SOLN = {"AB": 8586/29, "AD": -8586/29, "BA": 6048/29, "BE": -7920/29, "BC": 1872/29, "CB": 936/29, "EB": 9090/29}

def fig2_solution():
    from beamfig import frame_figure
    f = build_frame(SOL); M = end_moments(f)
    got = {"CB": M["CB"][0], "BC": M["CB"][1], "BA": M["BA"][0], "AB": M["BA"][1],
           "BE": M["BE"][0], "EB": M["BE"][1], "AD": M["AD"][0]}
    for k, v in SOLN.items(): assert abs(got[k] - v) < 1e-3, (k, got[k], v)
    def ends(_a, b):            # 標出桿端代號（BE＝桿 BE 的 B 端），文字放在各自的桿端旁；座標單位 m
        for name, xi, tag, x, y, anc in (
                ("BA", 1.0, "AB", -1.95, 8.30, "end"), ("AD", 0.0, "AD", 0.45, 10.80, "start"),
                ("BA", 0.0, "BA", 0.20, 4.40, "start"), ("BE", 0.0, "BE", -0.25, 6.05, "end"),
                ("CB", 1.0, "BC", -0.55, 4.10, "end"), ("CB", 0.0, "CB", 0.40, 0.75, "start"),
                ("BE", 1.0, "EB", 12.0, 7.32, "middle")):
            m = next(mm for mm in f.M if mm["name"] == name)
            b.text((x, y), f"{tag} {abs(member_moment(f, m, xi)):.2f}", 14, C["bmd"], anchor=anc, weight="700")
    return frame_figure(f, SOL, f"{OUT}/{TAG}-fig-2-deflected-bmd.svg",
        "圖 2　SA-2026-3 變形形狀與彎矩圖（kN·m）", "A、B 只轉不移（無側移）", "標註為桿端：BE＝桿 BE 的 B 端", [],
        W=560, H=520, dfrac=0.10, mfrac=0.16, margins=(110, 55, 95, 95), notes=("", "D 端彎矩為 0（鉸支承）"), extra=ends)

FIGURES = [(fig2_solution, "誤判有側移、柱端受拉側與順時針正換號錯誤")]

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for fn, catches in FIGURES:
        print(os.path.basename(fn()), "攔：", catches)
