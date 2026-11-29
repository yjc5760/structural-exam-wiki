# -*- coding: utf-8 -*-
"""SM-2026-4 圖解。幾何取自題目正本判讀清單，力量由本檔依 SM-2026-4.md §3.5 的 L1 重算，非硬寫座標。
執行：STRUCTDRAW=<structdraw.py 所在資料夾> python gen_SM-2026-4.py [輸出資料夾]
"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("STRUCTDRAW", os.path.join(HERE, "..")))
from structdraw import Canvas, C, compose
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "figs")

# ── L1（題目正本 #3、#5、#6）──
B1, H_STEM, T, TOE, B = 1.2, 5.5, 0.5, 0.2, 2.8
PHI, GAM, GC = 30.0, 18.0, 24.0
PHIF, CF, MU = 25.0, 15.0, 0.30
# ── L2（§4）──
H = H_STEM + T
RUN = B - TOE - B1
KA = math.tan(math.radians(45 - PHI/2))**2
SIG = KA*GAM*H
PA = 0.5*KA*GAM*H**2
BLK = [(B*T, B/2), (B1*H_STEM, B-B1/2), (0.5*RUN*H_STEM, TOE+2*RUN/3)]
SV = sum(a*GC for a, _ in BLK)
XBAR = sum(a*GC*x for a, x in BLK)/SV
CA = 2/3*CF
RES = MU*SV + CA*B
FS = RES/PA
WALL = [(0, 0), (B, 0), (B, H), (B-B1, H), (TOE, T), (0, T)]


def canvas(W, Hp, xmin, xmax, ymin, ymax, pad=(40, 40, 30, 30)):
    L, R, Tp, Bm = pad
    sx = min((W-L-R)/(xmax-xmin), (Hp-Tp-Bm)/(ymax-ymin))
    return Canvas(W, Hp, sx=sx, ox=L-xmin*sx, oy=Bm-ymin*sx, bg="#FFFFFF")


# ══ fig-1-problem　題目附圖重繪（只用判讀清單，不含解題結果）══
def fig_problem():
    cv = canvas(820, 640, -2.0, 7.4, -1.6, 7.0)
    XE = 5.2
    cv.polygon([(-1.6, -1.0), (XE, -1.0), (XE, 0), (-1.6, 0)], "rgba(63,74,90,0.13)")   # 基礎土壤
    cv.polygon([(B, 0), (XE, 0), (XE, H), (B, H)], "rgba(180,83,9,0.13)")              # 填土
    cv.line((-1.6, 0), (0, 0), C["member"], 2.0)       # 牆前地面＝底板底面（#2）
    cv.line((B, H), (XE, H), C["member"], 2.0)         # 填土面水平、與牆頂齊（#3、#4）
    cv.polygon(WALL, "rgba(29,78,216,0.16)", C["deform"], 2.4)
    cv.line((TOE, T), (B, T), C["deform"], 1.4, dash="6 5")
    cv.text_px(cv.X(1.75), cv.Y(2.6), "牆體 γc = %g kN/m³" % GC, 12.5, C["deform"], weight="700")
    cv.text_px(cv.X(4.0), cv.Y(4.6), "填土", 14, C["accent"], weight="700")
    for i, s in enumerate(["φ' = %g°" % PHI, "c' = 0", "γ = %g kN/m³" % GAM]):
        cv.text_px(cv.X(4.0), cv.Y(4.6)+22+i*20, s, 12.5, C["muted"])
    cv.text_px(cv.X(4.0), cv.Y(-0.35), "基礎土壤", 13.5, C["member"], weight="700")
    cv.text_px(cv.X(6.25), cv.Y(-0.35), "φf = %g°, cf = %g kPa, μ = %.2f" % (PHIF, CF, MU),
               12, C["muted"])
    cv.dim((B-B1, H+0.45), (B, H+0.45), "b1 = 1.2 m", 0, C["dim"], 12.5, label_off=-14)
    cv.dim((B+0.55, T), (B+0.55, H), "5.5 m", 0, C["dim"], 12.5, label_off=24)
    cv.dim((B+0.55, 0), (B+0.55, T), "0.5 m", 0, C["dim"], 12, label_off=24)
    cv.dim((0, T+0.45), (TOE, T+0.45), "0.2 m", 0, C["dim"], 12, label_off=-14)
    cv.dim((-0.45, 0), (-0.45, T), "0.5 m", 0, C["dim"], 12, label_off=-24)
    cv.dim((0, -0.55), (B, -0.55), "B = 2.8 m", 0, C["dim"], 12.5, label_off=15)
    return cv


def fig_p():
    os.makedirs(OUT, exist_ok=True)
    compose([fig_problem()], title="SM-2026-4 題目附圖重繪",
            sub="依題目正本判讀清單；牆背垂直光滑、直通底板底面，無踵版",
            note="攔錯用：土壓作用高度 H = 5.5 + 0.5 = 6.0 m；牆前地面與底面齊平 → 無被動土壓。",
            path=os.path.join(OUT, "SM-2026-4-fig-1-problem.svg"))


# ══ fig-2　抗滑動自由體圖 ══
def fig_fbd():
    cv = canvas(820, 660, -2.6, 7.6, -2.4, 7.0)
    cv.polygon([(-2.2, -0.9), (5.0, -0.9), (5.0, 0), (-2.2, 0)], "rgba(63,74,90,0.10)")
    cv.line((-2.2, 0), (5.0, 0), C["member"], 1.6)
    cv.polygon(WALL, "rgba(148,163,184,0.30)", C["member"], 2.4)
    # 主動土壓三角形（以 1 m = 36 kPa 縮放成 1.4 m）
    k = 1.4/SIG
    tri = [(B, H), (B, 0), (B + SIG*k, 0)]
    cv.polygon(tri, "rgba(180,83,9,0.16)", C["accent"], 1.6)
    cv.text_px(cv.X(B+SIG*k)+4, cv.Y(0)+18, "Kaγ H = %.0f kPa" % SIG, 12, C["accent"], anchor="start")
    cv.arrow((B+1.15, H/3), (B+0.05, H/3), C["load"], 3.4)
    cv.text_px(cv.X(B+1.2), cv.Y(H/3)-14, "Pa = %.0f kN/m" % PA, 13.5, C["load"], anchor="start", weight="700")
    cv.text_px(cv.X(B+1.2), cv.Y(H/3)+6, "（距底 H/3 = 2.0 m，水平）", 11.5, C["muted"], anchor="start")
    # 牆重
    cv.arrow((XBAR, 3.6), (XBAR, 1.6), C["deform"], 3.4)
    cv.dot((XBAR, 3.6), 4.5, C["deform"])
    cv.text_px(cv.X(XBAR)-10, cv.Y(1.45), "ΣV =", 13, C["deform"], anchor="end", weight="700")
    cv.text_px(cv.X(XBAR)-10, cv.Y(1.45)+19, "%.1f kN/m" % SV, 13, C["deform"], anchor="end", weight="700")
    # 底面抗滑力
    cv.arrow((0.3, -0.45), (2.5, -0.45), C["member"], 3.4)
    cv.text_px(cv.X(1.4), cv.Y(-0.45)+22, "R = μΣV + caB = %.2f + %.1f = %.1f kN/m" % (MU*SV, CA*B, RES),
               12.5, C["member"], weight="700")
    cv.text_px(cv.X(1.4), cv.Y(-0.45)+42, "ca = (2/3)cf = %.0f kPa；牆前無覆土 → Pp = 0" % CA, 11.5, C["muted"])
    cv.text_px(cv.X(-1.3), cv.Y(5.8), "FS = R / Pa", 15, C["text"], weight="700")
    cv.text_px(cv.X(-1.3), cv.Y(5.8)+24, "= %.1f / %.0f = %.3f" % (RES, PA, FS), 15, C["load"], weight="700")
    cv.text_px(cv.X(-1.3), cv.Y(5.8)+48, "＜ 1.5　N.G.（不足）", 14, C["load"], weight="700")
    return cv


def fig2():
    compose([fig_fbd()], title="SM-2026-4　抗滑動自由體圖",
            sub="驅動力只有 Pa；抗滑力＝底面摩擦＋附著力（每公尺牆長）",
            note="攔錯用：無踵版，牆重只算混凝土；附著力取 (2/3)cf，與 μ = tan(2φf/3) 同一折減。",
            path=os.path.join(OUT, "SM-2026-4-fig-2-sliding-fbd.svg"))


if __name__ == "__main__":
    fig_p(); fig2()
    print("Ka=%.4f σa=%.1f Pa=%.1f ΣV=%.1f x̄=%.3f R=%.2f FS=%.4f" % (KA, SIG, PA, SV, XBAR, RES, FS))
