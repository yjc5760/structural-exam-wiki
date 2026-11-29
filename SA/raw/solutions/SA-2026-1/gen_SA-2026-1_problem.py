#!/usr/bin/env python3
"""SA-2026-1：題目附圖重繪（struct-diagram 規範；2026-11-29）
幾何、支承、載重逐項對應題目正本 SA-2026-1-problem.md §4 判讀清單（註解中的 #n），只畫考卷給的東西。
用法：python3 gen_SA-2026-1_problem.py [輸出目錄]；之後執行 struct-diagram 的 render.py 產生 2× PNG。"""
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
TAG = "SA-2026-1"
L1, L2, GAP = 12.0, 4.0, 2.6          # #5（GAP＝B、C 高差，考卷未給，僅作圖用）

SPEC = dict(
    nodes={"A": (0, GAP), "B": (L1, GAP), "C": (L1, 0), "D": (L1 + L2, 0)},          # #1 #4
    members=[dict(ij=("A", "B")), dict(ij=("D", "C"))],
    supports=[("A", "fixed"), ("D", "fixed")],                                        # #2
    udl=[("A", "B", 1.1, "w = 5 kN/m"), ("C", "D", 1.1, "w = 5 kN/m")],              # #7
    udl_n=11,
    labels={"A": (-4, 24), "B": (16, -14), "C": (-16, 22), "D": (6, 24)},
    dims=[((0, 0), (L1, 0), "L_{1} = 12 m", 46), ((L1, 0), (L1 + L2, 0), "L_{2} = 4 m", 46)],
    extra_pts=[(-1.2, GAP + 2.2), (L1 + L2 + 1.2, -2.2)])

def _spring(cv):                                                                     # #3：B–C 垂直彈簧，兩端鉸
    (x, yb), (_, yc) = cv.P(SPEC["nodes"]["B"]), cv.P(SPEC["nodes"]["C"])
    n, amp = 6, 8; y0, y1 = yb + 9, yc - 9; seg = (y1 - y0) / n
    pts = [(x, yb), (x, y0)] + [(x + (amp if i % 2 == 0 else -amp), y0 + seg * (i + 0.5)) for i in range(n)] + [(x, y1), (x, yc)]
    cv.parts.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="2.2" stroke-linejoin="round"/>'
                    % (" ".join("%.2f,%.2f" % q for q in pts), C["member"]))
    for nd in ("B", "C"):
        cv.dot(SPEC["nodes"][nd], 5.5, fill="#FFFFFF", stroke=C["member"], w=2.2)
    cv.math_px(x - 16, (yb + yc) / 2, "k = 10000 kN/m", 14, C["text"], "end")
    for nd in ("A", "B"):                                                              # 尺寸基準虛線
        pass

def fig1_problem():
    return _post(lambda: problem_figure(SPEC, f"{OUT}/{TAG}-fig-1-problem.svg", 760, 400,
                 note="A、D 固定端；B、C 自由端以彈簧（兩端鉸）相連；兩梁 E = 200 GPa、I = 1200×10^6 mm^4"), _spring)

FIGURES = [(fig1_problem, "彈簧接錯端點、L2 量錯基準、CD 的固定端畫在左側")]

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for fn, catches in FIGURES:
        print(os.path.basename(fn()), "攔：", catches)
