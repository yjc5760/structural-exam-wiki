#!/usr/bin/env python3
"""SA-2026-2：題目附圖重繪（struct-diagram 規範；2026-11-29）
幾何、支承逐項對應題目正本 SA-2026-2-problem.md §4 判讀清單（註解中的 #n），只畫考卷給的東西。
用法：python3 gen_SA-2026-2_problem.py [輸出目錄]；之後執行 struct-diagram 的 render.py 產生 2× PNG。"""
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
TAG = "SA-2026-2"
A_, B_ = 12.0, 16.0                                                                   # #3
SPEC = dict(
    nodes={"A": (0, 0), "B": (A_, 0), "C": (A_ + B_, 0)},
    members=[dict(ij=("A", "B")), dict(ij=("B", "C"))],                               # #1 連續
    supports=[("A", "pin"), ("B", "roller"), ("C", "roller")],                        # #2
    labels={"A": (0, -26), "B": (0, -26), "C": (0, -26)},
    dims=[((0, 0), (A_, 0), "12 m", 62), ((A_, 0), (A_ + B_, 0), "16 m", 62)],
    extra_pts=[(-1.5, 2.0), (A_ + B_ + 1.5, -3.5)])

def fig1_problem():
    return problem_figure(SPEC, f"{OUT}/{TAG}-fig-1-problem.svg", 760, 280,
                          note="A 鉸支承、B 與 C 滾支承；全梁 EI 常數；梁上無載重（單位移動載重）")

FIGURES = [(fig1_problem, "跨長對調、B 處誤畫成鉸")]

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for fn, catches in FIGURES:
        print(os.path.basename(fn()), "攔：", catches)
