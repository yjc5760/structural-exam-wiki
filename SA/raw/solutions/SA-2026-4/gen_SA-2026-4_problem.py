#!/usr/bin/env python3
"""SA-2026-4：題目附圖重繪（struct-diagram 規範；2026-11-29）
幾何、支承、載重逐項對應題目正本 SA-2026-4-problem.md §4 判讀清單（註解中的 #n），只畫考卷給的東西。
尺寸線為重繪時依題文補上（考卷附圖無尺寸線）。
用法：python3 gen_SA-2026-4_problem.py [輸出目錄]；之後執行 struct-diagram 的 render.py 產生 2× PNG。"""
import sys, os, math
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, "figs", "_lib"))
from probfig import problem_figure
from structdraw import Canvas, C
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(_HERE, "figs")

def _post(fn, post):
    """在 problem_figure 存檔前補畫，不改共用程式庫。"""
    orig = Canvas.save
    def save(self, path):
        post(self); return orig(self, path)
    Canvas.save = save
    try: return fn()
    finally: Canvas.save = orig
TAG = "SA-2026-4"
HAB, HDC, L = 6.0, 4.0, 12.0                                                          # #1
SPEC = dict(
    nodes={"A": (0, 0), "B": (0, HAB), "C": (L, HAB), "D": (L, HAB - HDC)},
    members=[dict(ij=("A", "B")), dict(ij=("B", "C")), dict(ij=("D", "C"))],          # #3
    supports=[("A", "fixed"), ("D", "fixed")],                                        # #2
    udl=[("A", "B", 1.4, None), ("B", "C", 1.0, "5 kN/m")],                           # #5 #6
    udl_n=9,
    labels={"A": (18, -14), "B": (16, -16), "C": (-16, -16), "D": (-18, 18)},
    mlabels=[((1.9, 2.4), "I_{AB} = 800×10^{6} mm^{4}", None, "start"),
             ((6.0, 5.2), "I_{BC} = 600×10^{6} mm^{4}", None, "middle"),
             ((10.9, 3.3), "I_{DC} = 500×10^{6} mm^{4}", None, "end")],
    dims=[((0, 0), (0, HAB), "6 m", 34), ((L, HAB - HDC), (L, HAB), "4 m", 40),
          ((0, 0), (L, 0), "12 m", 40)],
    extra_pts=[(-3.4, HAB + 1.8), (L + 1.6, -1.2)])

def _lat(cv):
    cv.math_px(cv.X(-1.4) - 34, cv.Y(HAB / 2), "10 kN/m", 15, C["load"], weight="700")

def fig1_problem():
    return _post(lambda: problem_figure(SPEC, f"{OUT}/{TAG}-fig-1-problem.svg", 680, 520,
                 note="A、D 固定；B、C 剛接；E = 200 GPa；D 比 A 高 2 m（尺寸線依題文補繪）"), _lat)

FIGURES = [(fig1_problem, "柱高對調、側向載重只畫半高、D 與 A 同高")]

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for fn, catches in FIGURES:
        print(os.path.basename(fn()), "攔：", catches)
