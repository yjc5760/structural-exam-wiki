#!/usr/bin/env python3
"""SA-2026-3：題目附圖重繪（struct-diagram 規範；2026-11-29）
幾何、支承、載重逐項對應題目正本 SA-2026-3-problem.md §4 判讀清單（註解中的 #n），只畫考卷給的東西。
用法：python3 gen_SA-2026-3_problem.py [輸出目錄]；之後執行 struct-diagram 的 render.py 產生 2× PNG。"""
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
TAG = "SA-2026-3"
L, H1, H2 = 12.0, 5.0, 4.0                                                            # #5
SPEC = dict(
    nodes={"C": (0, 0), "B": (0, H1), "A": (0, H1 + H2), "E": (L, H1), "D": (L, H1 + H2)},   # #2
    members=[dict(ij=("C", "B")), dict(ij=("B", "A")), dict(ij=("B", "E")), dict(ij=("A", "D"))],   # #4 A、B 剛接
    supports=[("C", "fixed"), ("E", "fixed"), ("D", "pin")],                          # #3
    udl=[("B", "E", 1.3, "w_{1} = 25 kN/m"), ("A", "D", 1.3, "w_{2} = 20 kN/m")],     # #1 #7
    udl_n=13,
    labels={"A": (-16, -16), "B": (-16, -16), "C": (-20, 10), "D": (26, 0), "E": (26, 0)},
    dims=[((0, H1), (0, H1 + H2), "H_{2} = 4 m", -64), ((0, 0), (0, H1), "H_{1} = 5 m", -64),
          ((0, 0), (L, 0), "L = 12 m", 46)],
    extra_pts=[(-3.2, H1 + H2 + 2.0), (L + 1.4, -1.6)])

def fig1_problem():
    return problem_figure(SPEC, f"{OUT}/{TAG}-fig-1-problem.svg", 640, 560,
                          note="C、E 固定端，D 鉸支承；A、B 剛接；各桿 EI 相同；w_2 依題文為 kN/m")

FIGURES = [(fig1_problem, "D 誤為固定、E 誤為鉸，H1／H2 對調，w2 當集中載重")]

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for fn, catches in FIGURES:
        print(os.path.basename(fn()), "攔：", catches)
