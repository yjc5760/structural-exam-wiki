# -*- coding: utf-8 -*-
"""SM-2022-2 圖解：加勁擋土牆內穩定的五種破壞模式（示意圖，題目未給任何數值）。
用法：python gen_SM-2022-2.py [輸出資料夾]（預設本題 figs/）"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))          # SM/raw/solutions/geo.py
from geo import *
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "figs")
os.makedirs(OUT, exist_ok=True)

W, H = 430, 390
HW, LR, NL = 6.0, 4.6, 6                               # 牆高、加勁長、層數（示意）
ZL = [HW * (k + 0.5) / NL for k in range(NL)]          # 各層高程（由底往上）
SOIL, FACE = "rgba(180,83,9,0.13)", "#64748B"
slip = lambda y: 0.30 * HW * min(1.0, y / (0.5 * HW))  # 內部潛在滑動面（雙線性，0.3H）


def base(title, sub):
    cv = Canvas(W, H, sx=39.0, ox=104, oy=66, bg=C["panel"])
    cv.panel(title, sub=sub)
    return cv


def soil(cv, y0=0.0, y1=HW, dx=0.0):
    cv.polygon([(dx, y0), (6.6 + dx, y0), (6.6 + dx, y1), (dx, y1)], SOIL)


def face(cv, y0, y1, dx=0.0):
    cv.polygon([(dx - 0.22, y0), (dx, y0), (dx, y1), (dx - 0.22, y1)], FACE, C["member"], 1.0)


def ground(cv):
    cv.line((-1.9, 0), (6.6, 0), C["member"], 2.0)


def reinf(cv, x0, x1, y, col=None, w=2.6):
    cv.line((x0, y), (x1, y), col or C["deform"], w)


def slipline(cv):
    cv.poly([(0, 0), (slip(HW / 2), HW / 2), (slip(HW), HW)], C["accent"], 2.0, dash="6 4")


def note(cv, s, col):
    cv.text_px(W / 2, H - 26, s, 12.5, col, weight="700")


def p1():
    cv = base("① 加勁材拉斷", "拉力 > 加勁材容許抗拉強度")
    soil(cv); ground(cv); face(cv, 0, HW); slipline(cv)
    for y in ZL:
        xs = slip(y)
        reinf(cv, 0, xs - 0.14, y); reinf(cv, xs + 0.14, LR, y)
        for s in (-1, 1):                              # 斷口
            cv.line((xs + s * 0.14, y - 0.16), (xs + s * 0.05, y + 0.16), C["load"], 2.2)
    cv.arrow((-0.4, 4.6), (-1.5, 4.6), C["load"], 3.0, 9)
    cv.text_px(cv.X(1.95), cv.Y(3.0), "內部滑動面", 11.5, C["accent"], anchor="start")
    note(cv, "加勁材在與滑動面交會處斷裂", C["load"])
    return cv


def p2():
    cv = base("② 加勁材拔出", "錨固長度不足或界面摩擦不足")
    soil(cv); ground(cv); face(cv, 0, HW); slipline(cv)
    for k, y in enumerate(ZL):
        pull = 0.7 if k >= 3 else 0.0                  # 上層覆土壓小、錨固段短，先拔出
        reinf(cv, 0, LR - pull, y)
        if pull:
            cv.line((LR - pull, y), (LR, y), C["load"], 1.6, dash="3 3")
            cv.arrow((LR - pull - 0.1, y + 0.24), (LR - pull - 1.2, y + 0.24), C["load"], 2.0, 7)
    cv.arrow((-0.4, 4.6), (-1.5, 4.6), C["load"], 3.0, 9)
    cv.text_px(cv.X(LR) + 4, cv.Y(ZL[-1]) - 1, "原末端位置", 11, C["muted"], anchor="start")
    cv.dim((slip(ZL[1]), ZL[1] - 0.30), (LR, ZL[1] - 0.30), "", 0, C["dim"], 11)
    cv.text_px(cv.X(3.0), cv.Y(ZL[1] - 0.30) + 11, "錨固段（滑動面後方）", 11, C["muted"])
    note(cv, "加勁材未斷，整條沿土壤界面滑出", C["load"])
    return cv


def p3():
    cv = base("③ 面板與加勁材連結破壞", "接頭強度不足")
    soil(cv); ground(cv)
    for y in ZL:
        reinf(cv, 0.0, LR, y)
    tilt = lambda y: -0.28 - 0.16 * y                  # 面板外倒
    cv.polygon([(tilt(0) - 0.22, 0), (tilt(0), 0), (tilt(HW), HW), (tilt(HW) - 0.22, HW)], FACE, C["member"], 1.0)
    for y in ZL:
        cv.circle((0.0, y), 0.12, fill="#FFFFFF", stroke=C["load"], w=2.0)
        cv.line((tilt(y), y), (tilt(y) + 0.14, y), C["deform"], 2.6)
    cv.arrow((-1.45, 3.2), (-2.05, 3.2), C["load"], 3.0, 9)
    note(cv, "加勁材完好，節點脫開、面板外倒", C["load"])
    return cv


def p4():
    cv = base("④ 面板破壞或局部鼓出", "面板強度不足或加勁層間距過大")
    soil(cv); ground(cv)
    ys = [HW * i / 120 for i in range(121)]
    import math
    a, b = ZL[2], ZL[3]
    bul = lambda y: -0.62 * math.sin(math.pi * (y - a) / (b - a)) ** 2 if a <= y <= b else 0.0
    cv.polygon([(bul(y), y) for y in ys] + [(0, HW), (0, 0)], SOIL)
    cv.polygon([(bul(y) - 0.22, y) for y in ys] + [(bul(y), y) for y in reversed(ys)], FACE, C["member"], 1.0)
    for y in ZL:
        reinf(cv, 0, LR, y)
    for y in (a + 0.3, (a + b) / 2, b - 0.3):
        cv.arrow((0.95, y), (0.12, y), C["load"], 2.0, 7)
    cv.text_px(cv.X(1.05), cv.Y((a + b) / 2), "層間側壓力", 11.5, C["load"], anchor="start")
    cv.dim((LR + 0.45, a), (LR + 0.45, b), "S_{v}", 0, C["dim"], 12, label_off=-14)
    note(cv, "相鄰兩層加勁材之間的面板向外凸", C["load"])
    return cv


def p5():
    cv = base("⑤ 內部滑動（沿加勁層）", "界面摩擦角 δ 小於土壤 φ")
    ys, d = ZL[1], -0.75
    soil(cv, 0, ys); soil(cv, ys, HW, 0.0); ground(cv)
    face(cv, 0, ys); face(cv, ys, HW, d)
    cv.polygon([(d, ys), (0, ys), (0, HW), (d, HW)], SOIL)
    for k, y in enumerate(ZL):
        if y <= ys:
            reinf(cv, 0, LR, y, C["load"] if y == ys else None, 3.4 if y == ys else 2.6)
        else:
            reinf(cv, d, LR + d, y)
    cv.line((-1.0, ys), (LR + 1.6, ys), C["load"], 1.6, dash="6 4")
    cv.arrow((LR + 1.5, 4.3), (LR + 0.35, 4.3), C["load"], 3.0, 9)
    cv.text_px(cv.X(LR + 1.45), cv.Y(4.3) - 14, "側向推力", 11.5, C["load"], anchor="end")
    cv.arrow((d - 0.35, 3.6), (d - 1.2, 3.6), C["load"], 3.0, 9)
    cv.text_px(cv.X(LR + 1.6), cv.Y(ys) + 13, "滑動層", 11.5, C["load"], anchor="end")
    note(cv, "上半牆體沿某一層加勁材整體平移", C["load"])
    return cv


def p6():
    cv = Canvas(W, H, sx=1.0, bg=C["panel"])
    cv.panel("怎麼分：哪裡壞、往哪裡動")
    rows = [("①② 壞在加勁材", "有內部滑動面；斷掉是①，整條滑出是②", C["deform"]),
            ("③④ 壞在面板", "節點脫開是③，兩層之間鼓出是④", FACE),
            ("⑤ 壞在界面", "沿單一加勁層水平滑動", C["load"]),
            ("不要畫進來", "底面滑動、傾覆、承載力、整體滑動", C["muted"]),
            ("", "是外部穩定，不是內穩定", C["muted"])]
    y = 92
    for a, b, col in rows:
        if a:
            cv.text_px(34, y, a, 14, col, anchor="start", weight="700"); y += 24
        cv.text_px(34, y, b, 12.5, C["text"], anchor="start"); y += 34 if a and a != "不要畫進來" else 22
    return cv


compose([p1(), p2(), p3(), p4(), p5(), p6()], cols=3,
        title="SM-2022-2　加勁擋土牆內穩定的五種破壞模式",
        sub="藍線＝加勁材、灰＝面板、橘虛線＝內部潛在滑動面、紅＝破壞位置與移動方向（示意，不按比例）",
        note="攔錯用：題目問的是「內」穩定；答成滑動、傾覆、承載力破壞就整段不給分。",
        path=os.path.join(OUT, "SM-2022-2-fig-1-internal-modes.svg"))
print("ok")
