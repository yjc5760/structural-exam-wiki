# -*- coding: utf-8 -*-
"""lecture-RC-U1-1 圖解產生器：就地換掉 study/lecture-RC-U1-1.html 裡 <!--FIG:圖號--> 後面的 <svg>。
用法：python3 -B RC/study/figs-src/lecture-RC-U1-1/gen_figs.py

來歷：這份講義的 13 張圖原本沒有留下腳本，本檔是 2026-12-25 依講義現有的圖重寫的，
輸出與原圖逐一比對過（文字全同，座標差在 0.2 px 以內）。
- 會算的圖（曲線、交點、圖上標的數值）：block、beta1、cdmax、phi、sweep、fsp、lag、mphi；
  材料與斷面公式用教科書的 ../textbook-RC-U1-1/calcs.py，改規範數值時兩邊一起更新。
- 只是排版的圖（示意斷面、流程圖）：lines、cs、tee、flow、design，直接寫螢幕座標（px）。
- 另外兩張（rc11-2-1、rc11-7-1）由根目錄 scripts/fixes/lecture_added_figs_2026_12.py 產生，不在這裡。
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '..'), os.path.join(HERE, '..', 'textbook-RC-U1-1')]
from calcs import AB, ES, beta1, hognestad, mphi, phi_of, stress_block_equiv  # noqa: E402
from svglib import embed  # noqa: E402

RED, GRN, BLU, ORG, PUR = '#c62828', '#2e7d32', '#1565c0', '#ef6c00', '#6a1b9a'
AX, MUT, INK, LIN, GRID = '#455a64', '#607d8b', '#263238', '#90a4ae', '#eceff1'
NAVY, RED_D, ORG_D, BRN, DK = '#0d47a1', '#b71c1c', '#e65100', '#8d6e63', '#37474f'
FONT = 'Microsoft JhengHei,Noto Sans TC,Noto Sans CJK TC,sans-serif'


class Fig:
    def __init__(s, box, label, marks=()):
        s.box, s.label, s.o, s.mk = box, label, [], {c: f'm{i}' for i, c in enumerate(marks)}
        if marks:
            s.o.append('<defs>' + ''.join(
                f'<marker id="{i}" markerWidth="9" markerHeight="9" refX="8" refY="4.5" orient="auto" '
                f'markerUnits="userSpaceOnUse"><path d="M0,0 L9,4.5 L0,9 z" fill="{c}"/></marker>'
                for c, i in s.mk.items()) + '</defs>')

    def text(s, x, y, t, size, color, anchor='start', bold=False, dy=None):
        s.o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{color}" text-anchor="{anchor}"'
                   + (' font-weight="bold"' if bold else '') + (f' dy="{dy}"' if dy else '') + f'>{t}</text>')

    def line(s, x1, y1, x2, y2, color, w, dash=None, extra=''):
        d = f' stroke-dasharray="{dash}"' if dash else ''
        s.o.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{w}"{d}{extra}/>')

    def arrow(s, x1, y1, x2, y2, color, w):
        s.line(x1, y1, x2, y2, color, w, extra=f' marker-end="url(#{s.mk[color]})"')

    def rect(s, x, y, w, h, fill, color, sw, rx=0, dash=None, op=None):
        s.o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" stroke="{color}" '
                   f'stroke-width="{sw}"' + (f' stroke-dasharray="{dash}"' if dash else '') + (f' opacity="{op}"' if op else '') + '/>')

    def dot(s, x, y, r, fill, color='none', sw=1.5):
        s.o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" stroke="{color}" stroke-width="{sw}"/>')

    def path(s, pts, color, w, fill='none', close=False, dash=None):
        d = 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts) + (' Z' if close else '')
        s.o.append(f'<path d="{d}" fill="{fill}" stroke="{color}" stroke-width="{w}"' + (f' stroke-dasharray="{dash}"' if dash else '') + '/>')

    def dim(s, x, y1, y2, label, color, side='left'):
        """垂直尺寸線"""
        s.line(x, y1, x, y2, color, 1.4)
        s.line(x - 5, y1, x + 5, y1, color, 1.4)
        s.line(x - 5, y2, x + 5, y2, color, 1.4)
        k, an = (-7, 'end') if side == 'left' else (7, 'start')
        s.text(x + k, (y1 + y2) / 2 + 4, label, 12.5, color, an)

    def hdim(s, x1, x2, y, color, label, size, dy=17):
        s.line(x1, y, x2, y, color, 1.4)
        s.line(x1, y - 5, x1, y + 5, color, 1.4)
        s.line(x2, y - 5, x2, y + 5, color, 1.4)
        s.text((x1 + x2) / 2, y + dy, label, size, color, 'middle')

    def frame(s, x0, x1, y0, y1):
        """座標軸：左下 (x0, y0)、右 x1、頂 y1"""
        s.line(x0, y0, x1, y0, AX, 1.8)
        s.line(x0, y0, x0, y1, AX, 1.8)

    def xtick(s, x, y0, label, size=12, dy=20):
        s.line(x, y0, x, y0 + 6, AX, 1.5)
        s.text(x, y0 + dy, label, size, AX, 'middle')

    def ytick(s, x0, y, label, size=12):
        s.line(x0 - 6, y, x0, y, AX, 1.5)
        s.text(x0 - 10, y + 4, label, size, AX, 'end')

    def hatch(s, i, op):
        s.o.append(f'<defs><pattern id="{i}" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
                   f'<line x1="0" y1="0" x2="0" y2="7" stroke="{RED}" stroke-width="1.2" opacity="{op}"/></pattern></defs>')

    def svg(s):
        return (f'<svg viewBox="{s.box}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{s.label}" '
                f'font-family="{FONT}">' + ''.join(s.o) + '</svg>')


def check(got, want, tol):
    """圖上手寫的說明文字若引用了算出來的數，在這裡對帳；不符就停止、不寫檔"""
    if abs(got - want) > tol:
        raise SystemExit(f'對帳不符：算得 {got}，說明文字寫 {want}')


def lin(v0, v1, p0, p1):
    return lambda v: p0 + (p1 - p0) * (v - v0) / (v1 - v0)


def fig_lines():
    """強度（a）與安全（c）兩條線；d = 180 px，依 εt = 0.005 即 c/d = 3/8 等比例"""
    c = 180 * 3 / 8
    a = 0.85 * c
    yn, yc = 70 + c, 70 + a / 2
    g = Fig('0 0 900 400', '強度與安全兩條線', (RED, GRN))
    g.line(40, yn, 860, yn, LIN, 1, dash='5 4')
    g.text(862, 141.5, '中性軸', 12, MUT, 'end', dy=-8)
    g.line(450, 20, 450, 390, '#b0bec5', 1.5, dash='6 5')
    g.text(225, 34, '強度 = 力的平衡（用 a）', 17, RED, 'middle', bold=True)
    g.text(675, 34, '安全 = 應變的幾何（用 c）', 17, GRN, 'middle', bold=True)
    g.rect(120, 70, 110, 210, '#fafafa', AX, 2)
    g.rect(120, 70, 110, a, '#ffcdd2', RED, 1.5)
    g.text(175, 70 + a / 2 + 5, '0.85f′c', 13, RED_D, 'middle')
    g.dot(145, 250, 6, BLU)
    g.dot(175, 250, 6, BLU)
    g.dot(205, 250, 6, BLU)
    g.dim(106, 70, 70 + a, 'a', RED)
    g.dim(80, 70, 250, 'd', AX)
    g.arrow(240, yc, 325, yc, RED, 3)
    g.text(280, yc - 8, 'C', 14, RED, 'middle', bold=True)
    g.arrow(325, 250, 240, 250, GRN, 3)
    g.text(280, 242, 'T', 14, GRN, 'middle', bold=True)
    g.dim(340, yc, 250, 'd − a/2', MUT, 'right')
    g.text(60, 312, 'C = 0.85 f′c · a · b', 13.5, INK)
    g.text(60, 333, 'T = As · fy', 13.5, INK)
    g.text(60, 358, 'C = T  →  解出 a', 13.5, RED, bold=True)
    g.text(60, 381, 'Mn = T · (d − a/2)', 13.5, RED, bold=True)
    g.line(640, 70, 640, 280, AX, 2)
    g.path([(640, 70), (700, 70), (540, 250), (640, 250)], INK, 1.8, fill='#f1f8e9', close=True)
    g.path([(640, 70), (700, 70), (640, yn)], 'none', 0, fill='#ffebee', close=True)
    g.line(700, 70, 540, 250, INK, 2)
    g.text(700, 60, 'εcu = 0.003（固定）', 13, RED, 'middle')
    g.text(534, 255, 'εt = 0.005', 13, GRN, 'end')
    g.dim(725, 70, yn, 'c', BLU, 'right')
    g.dim(725, yn, 250, 'dt − c', BLU, 'right')
    g.text(500, 312, '相似三角形：εt / (dt − c) = 0.003 / c', 13.5, INK)
    g.text(500, 333, 'c 越淺 → εt 越大 → 破壞越有預警', 13.5, INK)
    g.text(500, 358, 'εt 決定 φ、ρmax、μφ', 13.5, GRN, bold=True)
    g.text(500, 381, '兩側共用同一個 c（a = β₁c）', 13.5, GRN, bold=True)
    return g.svg()


def fig_block():
    """Whitney 應力塊：Hognestad 曲線（峰值 100 px）與等值矩形，中性軸深 c = 150 px"""
    g = Fig('0 0 900 322', 'Whitney 應力塊等效', (PUR,))
    top, c, w = 60, 150, 100
    yn = top + c
    E = stress_block_equiv(1.0)
    check(E['k1k3'], 0.764, 6e-4)
    check(E['k2'], 0.41, 5e-4)
    sg = lambda y: hognestad(0.003 * (1 - (y - top) / c), 1.0)  # noqa: E731
    g.line(30, yn, 880, yn, LIN, 1, dash='4 3')
    g.line(30, 110, 880, 110, LIN, 1, dash='4 3')
    g.text(880, 226, '中性軸', 11.5, MUT, 'end')
    g.text(150, 30, '① 應變（直線）', 14.5, NAVY, 'middle', bold=True)
    g.line(100, top, 100, 250, AX, 2)
    g.path([(100, top), (190, top), (100, yn)], INK, 1.6, fill='#ffebee', close=True)
    g.line(100, yn, 76, 250, INK, 1.6, dash='4 3')
    g.text(194, 64, '0.003', 12, RED)
    g.text(168, 125, '0.002', 12, MUT)
    g.dot(100 + 90 * 2 / 3, top + c / 3, 3, MUT)
    g.dim(82, top, yn, 'c', BLU)
    g.text(415, 30, '② 真實應力（曲線）', 14.5, NAVY, 'middle', bold=True)
    ys = [top + c * i / 120 for i in range(121)]
    g.path([(360, top)] + [(360 + w * sg(y), y) for y in ys] + [(360, yn)], RED, 2, fill='#ffcdd2', close=True)
    g.line(360, top, 360, 250, AX, 2)
    g.text(468, 102, '峰值 k₃f′c（ε = 0.002 處）', 12, RED)
    g.text(360 + w * sg(top) + 4, 56, f'{sg(top):.2f}×峰值', 11.5, RED)
    yr = top + E['k2'] * c
    g.arrow(300, yr, 356, yr, PUR, 2.5)
    g.text(296, yr - 4, 'C', 13, PUR, 'end', bold=True)
    g.text(296, yr + 13, f"在 {E['k2']:.2f}c", 11.5, PUR, 'end')
    g.text(340, 242, f"合力 = {E['k1k3']:.3f} × 峰值 × c · b", 12, AX)
    g.text(745, 30, '③ 等值矩形（a = β₁c）', 14.5, NAVY, 'middle', bold=True)
    a, wr = 0.85 * c, w * E['k1k3'] / 0.85  # 矩形寬：合力與曲線相同
    g.line(690, top, 690, 250, AX, 2)
    g.rect(690, top, wr, a, '#ffcdd2', RED, 2)
    g.text(690 + wr / 2, 76, '0.85f′c', 12, RED_D, 'middle')
    g.dim(690 + wr + 16, top, top + a, 'a = 0.85c', RED, 'right')
    g.arrow(630, top + a / 2, 686, top + a / 2, PUR, 2.5)
    g.text(626, top + a / 2 - 4, 'C', 13, PUR, 'end', bold=True)
    g.text(626, top + a / 2 + 30, '在 a/2 = 0.425c', 11.5, PUR, 'end')
    g.text(670, 242, '合力 = 0.85f′c · a · b', 12, AX)
    g.line(356, yr, 626, top + a / 2, PUR, 1, dash='2 3')
    g.text(40, 285, '兩個等效條件：合力大小相等（0.85β₁f′c = k₁k₃f′c）＋ 作用點相同（β₁/2 = k₂ → β₁ = 2k₂）', 13.5, INK, bold=True)
    g.text(40, 309, f"以 Hognestad 曲線（εo = 0.002）積分：k₂ = {E['k2']:.3f} → 2k₂ = {E['beta']:.2f}；規範由試驗迴歸取 β₁ = 0.85（f′c ≤ 280），相差約 4%。", 12.5, RED)
    return g.svg()


def fig_beta1():
    g = Fig('0 55 760 260', 'β1 分段曲線')
    X, Y = lin(0, 700, 90, 690), lin(0.60, 0.90, 250, 70)
    g.frame(90, 690, 250, 70)
    for v in range(0, 701, 140):
        g.xtick(X(v), 250, v, dy=21)
        g.text(X(v), 286, f'MPa 版 {v // 10}' if v else '', 10.5, MUT, 'middle')
    for v in (0.65, 0.70, 0.75, 0.80, 0.85):
        g.ytick(90, Y(v), f'{v:.2f}')
        g.line(90, Y(v), 690, Y(v), GRID, 1)
    g.text(390, 300, 'f′c（kgf/cm²；下排為 MPa 版公式的對應刻度）', 13.5, INK, 'middle')
    g.text(36, 160, 'β₁', 14, INK, 'middle')
    P = lambda fc: (X(fc), Y(beta1(fc)))  # noqa: E731
    g.path([P(0), P(280), P(560), P(700)], BLU, 3)
    for fc, s in ((280, '高原結束'), (560, '地板')):
        x, y = P(fc)
        g.dot(x, y, 5, RED)
        g.text(x + 8, y - 9, f'({fc}, {beta1(fc):.2f}) {s}', 12.5, RED)
    for fc, dx, dy, an, s in ((350, 8, -7, 'start', '　← RC-2002-4'), (420, -8, 20, 'end', '')):
        x, y = P(fc)
        g.dot(x, y, 4.5, ORG)
        g.line(x, y, x, 250, ORG, 1, dash='3 3')
        g.text(x + dx, y + dy, f'f′c={fc} → β₁={beta1(fc):.2f}{s}', 12.5, ORG, an)
    (x0, y0), (x1, y1) = P(420), P(490)
    g.path([(x0, y0), (x1, y0), (x1, y1)], MUT, 1, close=True, dash='3 2')
    g.text((x0 + x1) / 2, y0 - 5, '+70', 11.5, MUT, 'middle')
    g.text(x1 + 4, 169, f'−{beta1(420) - beta1(490):.2f}', 11.5, MUT)
    return g.svg()


def fig_cdmax():
    """三代規範允許的最大 c/d 對 fy"""
    g = Fig('0 0 780 330', '兩代最大配筋 c/d 比較')
    X, Y = lin(2000, 7000, 90, 730), lin(0.30, 0.75, 270, 40)
    cb = lambda fy: 0.003 * ES / (0.003 * ES + fy)  # noqa: E731
    for v in (0.30, 0.375, 0.45, 0.60, 0.75):
        g.line(90, Y(v), 730, Y(v), GRID, 1)
    for v in (0.30, 0.40, 0.50, 0.60, 0.70):
        g.ytick(90, Y(v), f'{v:.2f}')
    g.frame(90, 730, 270, 40)
    for v in range(2000, 7001, 1000):
        g.xtick(X(v), 270, v, dy=21)
    g.text(410, 316, 'fy（kgf/cm²）', 13.5, INK, 'middle')
    g.text(30, 157.6, 'c/d', 14, INK, 'middle')
    fs = range(2000, 7001, 50)
    g.path([(X(v), Y(cb(v))) for v in fs], LIN, 2, dash='6 4')
    g.text(X(6600), Y(cb(6600)) - 8, '平衡 cb/d', 12, MUT, 'middle')
    g.path([(X(v), Y(0.75 * cb(v))) for v in fs], '#546e7a', 3)
    g.text(X(2100), Y(0.75 * cb(2100)) - 10, 'ACI 318-99：0.75ρb ⇔ c/d = 0.75·cb/d', 12.5, DK)
    y4, y5 = Y(3 / 7), Y(3 / 8)
    g.line(90, y4, 730, y4, BLU, 3)
    g.text(726, y4 - 8, '土木401-100（ACI 318-02～14）：εt ≥ 0.004 ⇔ c/d = 3/7', 12.5, BLU, 'end')
    g.line(90, y5, 730, y5, GRN, 1.5, dash='5 4')
    g.text(726, y5 + 16, '現行 112 年版：梁須拉力控制，SD420 ⇔ c/d = 3/8', 12, GRN, 'end')
    fx = 0.003 * ES * (0.75 * 7 / 3 - 1)  # 0.75·cb/d = 3/7
    g.dot(X(fx), y4, 5, RED)
    g.text(X(fx) - 8, y4 + 20, f'交點 fy ≈ {fx:.0f}', 12, RED, 'end')
    for fy, name in ((2800, 'SD280'), (4200, 'SD420'), (5600, 'SD550')):
        x, v = X(fy), 0.75 * cb(fy)
        r = 3 / 7 / v
        g.line(x, 270, x, Y(0.74), ORG, 1, dash='2 3')
        g.text(x, Y(0.74) - 4.5, name, 12, ORG, 'middle', bold=True)
        g.dot(x, Y(v), 4, '#546e7a')
        g.text(x + 6, Y(v) - 6, f'{v:.3f}', 11.5, DK)
        g.text(x + 6, 65.6, f'0.004 版/0.75ρb = {r:.3f}', 11.5, ORG)
        g.text(x + 6, 80.6, f"（{'嚴' if r < 1 else '寬'} {abs(r - 1) * 100:.0f}%）", 11.5, ORG)
    return g.svg()


def fig_phi():
    """φ–εt（SD420，表 21.2.2）"""
    g = Fig('0 0 780 305', 'φ 與 εt')
    X, Y = lin(0, 0.008, 90, 730), lin(0.60, 0.95, 250, 40)
    x2, x5 = X(0.002), X(0.005)
    for a, b, col in ((90, x2, '#ffebee'), (x2, x5, '#fff3e0'), (x5, 730, '#e8f5e9')):
        g.rect(a, 40, b - a, 210, col, 'none', 0, op='.7')
    g.hatch('hatch', '.45')
    g.rect(90, 40, x5 - 90, 210, 'url(#hatch)', 'none', 0)
    g.line(x5, 40, x5, 250, RED, 1.6, dash='5 3')
    g.text(200, 130, '非預力梁不允許', 13, RED, 'middle', bold=True)
    g.text(200, 147, 'εt &lt; 0.005（§9.3.3.1 須拉力控制）', 11.5, RED, 'middle')
    for a, b, s, col in ((90, x2, '壓力控制', RED), (x2, x5, '過渡區', ORG_D), (x5, 730, '拉力控制', GRN)):
        g.text((a + b) / 2, 56, s, 12.5, col, 'middle')
    g.frame(90, 730, 250, 40)
    for i in range(9):
        g.xtick(X(i / 1000), 250, i / 1000 if i else 0, 11.5)
    g.line(90, 40, 730, 40, LIN, 1)
    for i in (1, 2, 3, 4, 5, 6, 8):
        g.line(X(i / 1000), 40, X(i / 1000), 35, MUT, 1.5)
        g.text(X(i / 1000), 31, f'{3 / (3 + i):.3f}', 10.5, MUT, 'middle')
    g.text(82, 31, 'c/dt =', 10.5, MUT, 'end')
    for v in (0.65, 0.75, 0.80, 0.90):
        g.ytick(90, Y(v), f'{v:.2f}')
    g.text(410, 296, 'εt（最外層拉力筋淨拉應變）', 13.5, INK, 'middle')
    g.text(36, 145, 'φ', 15, INK, 'middle')
    P = lambda e: (X(e), Y(phi_of(e)))  # noqa: E731
    g.path([P(0), P(0.002), P(0.005), P(0.008)], BLU, 3)
    x, y = P(0.002)
    g.dot(x, y, 5, RED)
    g.text(x + 7, y + 17, f'(εty = 0.002, {phi_of(0.002):.2f})', 12, RED)
    x, y = P(0.004)
    g.dot(x, y, 5, ORG)
    g.text(x - 8, y - 8, f'εt = 0.004 → φ = {phi_of(0.004):.3f}', 12.5, ORG, 'end', bold=True)
    x, y = P(0.005)
    g.dot(x, y, 5, GRN)
    g.text(x + 7, y + 18, f'(0.005, {phi_of(0.005):.2f})', 12.5, GRN)
    return g.svg()


def rc2015_2(et, b=35.0, d=63.0, dp=7.0, Asp=2 * AB['D25'], fc=350.0, fy=4200.0):
    """RC-2015-2（一）：給 εt，回傳 (As, Mn tf·m, φMn tf·m)"""
    c = 0.003 * d / (0.003 + et)
    a = beta1(fc) * c
    fsp = min(0.003 * ES * (c - dp) / c, fy)
    Cc = 0.85 * fc * a * b
    Cs = Asp * (fsp - 0.85 * fc)
    Mn = (Cc * (d - a / 2) + Cs * (d - dp)) / 1e5
    return (Cc + Cs) / fy, Mn, phi_of(et) * Mn


def fig_sweep():
    g = Fig('0 0 780 335', 'RC-2015-2 φMn 掃描')
    X, Y = lin(0.003, 0.008, 90, 710), lin(80, 160, 260, 40)
    M4, M5, M6 = (rc2015_2(e) for e in (0.004, 0.005, 0.006))
    x4, x5 = X(0.004), X(0.005)
    g.hatch('hatch', '.35')
    g.rect(90, 40, x5 - 90, 220, 'url(#hatch)', 'none', 0)
    g.text((90 + x5) / 2, 249, '現行規範：梁不允許（εt &lt; 0.005）', 12, RED, 'middle', bold=True)
    for v in range(80, 161, 20):
        g.line(90, Y(v), 710, Y(v), GRID, 1)
        g.ytick(90, Y(v), v)
    g.frame(90, 710, 260, 40)
    for i in range(3, 9):
        g.xtick(X(i / 1000), 260, i / 1000)
        g.text(X(i / 1000), 295, f'As={rc2015_2(i / 1000)[0]:.1f}', 10.5, MUT, 'middle')
    g.text(400, 322, 'εt（右移 = 少放拉力筋；下排為對應 As, cm²）', 13, INK, 'middle')
    g.text(34, 150, 'tf·m', 12.5, INK, 'middle')
    es = [0.003 + 0.000025 * i for i in range(201)]
    g.path([(X(e), Y(rc2015_2(e)[1])) for e in es], LIN, 2.2, dash='6 4')
    g.text(X(0.0031), Y(rc2015_2(0.0031)[1]) - 8, 'Mn（標稱）', 12.5, MUT)
    g.path([(X(e), Y(rc2015_2(e)[2])) for e in es], BLU, 3)
    g.text(X(0.0075), Y(rc2015_2(0.0075)[2]) + 20, 'φMn（設計）', 12.5, BLU, 'middle', bold=True)
    g.dot(x4, Y(M4[2]), 5, ORG)
    g.text(x4, Y(M4[2]) + 24.6, f'舊規範下限 0.004：{M4[2]:.1f}', 12.5, ORG, 'middle', bold=True)
    g.dot(x5, Y(M5[2]), 5, RED)
    g.text(x5, Y(M5[2]) - 14, f'峰值 0.005：{M5[2]:.1f} ← 答案（＝現行最大鋼筋量）', 12.5, RED, 'middle', bold=True)
    x6 = X(0.006)
    g.dot(x6, Y(M6[2]), 5, GRN)
    g.text(x6 + 8, Y(M6[2]) - 10, f'0.006：{M6[2]:.1f}', 12.5, GRN, bold=True)
    p4, p5 = phi_of(0.004), phi_of(0.005)
    g.text((x4 + x5) / 2, Y(150), f'φ 從 {p4:.3f} 爬到 {p5:.2f}（+{(p5 / p4 - 1) * 100:.1f}%）', 12, ORG_D, 'middle')
    g.text((x4 + x5) / 2, Y(150) + 16, f'Mn 只退 {(1 - M5[1] / M4[1]) * 100:.1f}% → 乘積上升', 12, ORG_D, 'middle')
    g.text(X(0.0068), Y(150), 'φ 觸頂 0.90 → 乘積跟著 Mn 下降', 12, GRN, 'middle')
    return g.svg()


def fig_cs():
    g = Fig('0 0 870 350', '壓力筋扣除 0.85fc', (RED, ORG, GRN))
    g.text(145, 34, '✗ 混凝土算滿＋鋼筋全額', 15, RED, 'middle', bold=True)
    g.rect(40, 70, 210, 150, '#fafafa', AX, 1.8)
    g.rect(40, 70, 210, 74, '#ffcdd2', RED, 1.5)
    g.line(36, 144, 254, 144, RED, 1, dash='4 3')
    g.dot(85, 114, 12, '#ffe0b2', ORG, 2)
    g.dot(205, 114, 12, '#ffe0b2', ORG, 2)
    g.dim(266, 70, 144, 'a', RED, 'right')
    g.dim(26, 70, 114, 'd′', ORG)
    g.text(145, 248, '鋼筋位置的混凝土被算了兩次', 13, RED, 'middle')
    g.text(145, 270, 'Cs = A′s·f′s → Mn 高估', 13.5, RED, 'middle', bold=True)
    g.text(435, 34, '✓ 鋼筋只補差額', 15, GRN, 'middle', bold=True)
    g.rect(330, 70, 210, 150, '#fafafa', AX, 1.8)
    g.rect(330, 70, 210, 74, '#ffcdd2', RED, 1.5)
    g.line(326, 144, 544, 144, RED, 1, dash='4 3')
    g.dot(375, 114, 12, '#ffffff', GRN, 2.2)
    g.line(367, 106, 383, 122, GRN, 1.2)
    g.line(367, 122, 383, 106, GRN, 1.2)
    g.dot(495, 114, 12, '#ffffff', GRN, 2.2)
    g.line(487, 106, 503, 122, GRN, 1.2)
    g.line(487, 122, 503, 106, GRN, 1.2)
    g.dim(556, 70, 144, 'a', RED, 'right')
    g.dim(316, 70, 114, 'd′', ORG)
    g.text(435, 248, '先把鋼筋位置「挖洞」退還', 13, GRN, 'middle')
    g.text(435, 270, 'Cs = A′s(f′s − 0.85f′c)', 13.5, GRN, 'middle', bold=True)
    g.text(725, 34, 'a ≤ d′：根本沒重疊', 15, BLU, 'middle', bold=True)
    g.rect(620, 70, 210, 150, '#fafafa', AX, 1.8)
    g.rect(620, 70, 210, 30, '#ffcdd2', RED, 1.5)
    g.line(616, 100, 834, 100, RED, 1, dash='4 3')
    g.dot(665, 114, 12, '#ffe0b2', ORG, 2)
    g.dot(785, 114, 12, '#ffe0b2', ORG, 2)
    g.dim(846, 70, 100, 'a', RED, 'right')
    g.dim(606, 70, 114, 'd′', ORG)
    g.text(725, 248, '壓力筋在應力塊下方', 13, BLU, 'middle')
    g.text(725, 270, 'Cs = A′s·f′s，不必扣', 13.5, BLU, 'middle', bold=True)
    g.rect(40, 300, 790, 40, '#f3e5f5', PUR, 1, rx=7)
    g.text(435, 325, '判斷要不要扣，看的是「鋼筋有沒有埋在 0.85f′c 那塊裡」：a > d′ 才扣；f′s 未降伏時一樣要扣', 13.5, '#4a148c', 'middle')
    return g.svg()


def fig_fsp():
    """f′s = 6120(1 − d′/c)，到 fy 截平"""
    g = Fig('0 0 780 310', '壓力筋應力與 c/d′')
    X, Y = lin(0.5, 6, 90, 710), lin(-2000, 4500, 250, 40)
    f = lambda r: min(6120 * (1 - 1 / r), 4200)  # noqa: E731
    for v in range(-2000, 4001, 1000):
        g.line(90, Y(v), 710, Y(v), GRID if v else AX, 1 if v else 1.4)
        g.ytick(90, Y(v), v, 11.5)
    g.frame(90, 710, 250, 40)
    for v in range(1, 7):
        g.xtick(X(v), 250, v)
    g.text(400, 298, 'c / d′', 13.5, INK, 'middle')
    g.text(30, 145, 'f′s', 13.5, INK, 'middle')
    g.text(30, 161, 'kgf/cm²', 10, MUT, 'middle')
    r0 = 0.76
    g.path([(X(r0 + (6 - r0) * i / 299), Y(f(r0 + (6 - r0) * i / 299))) for i in range(300)], BLU, 3)
    ry, yt = 6120 / (6120 - 4200), Y(4200)
    g.line(X(ry), 250, X(ry), yt, RED, 1.4, dash='5 3')
    g.dot(X(ry), yt, 5, RED)
    g.text(X(ry) - 8, yt - 12, f'c/d′ ≥ {ry:.2f} 才降伏', 12.5, RED, 'end', bold=True)
    g.text(X(1) + 6, Y(0) - 8, 'c = d′：應變為零', 11.5, MUT)
    g.text(X(1.12), Y(-750), '← c &lt; d′：「壓力筋」其實受拉', 12, ORG)
    r1 = 23.625 / 7  # RC-2015-2（一）：c = 3/8 × 63，d′ = 7
    g.dot(X(r1), yt, 4.5, GRN)
    g.text(X(r1) + 8, yt + 22, f'RC-2015-2（一）：c/d′ = {r1:.2f}，勉強降伏', 12, GRN)
    r2 = 5.69 / 7  # 同題（二）：cu = 5.69 cm，由題解的力平衡二次式解出
    g.dot(X(r2), Y(f(r2)), 4.5, ORG)
    g.text(X(r2) + 10, Y(f(r2)) + 4, f'RC-2015-2（二）：c/d′ = {r2:.2f}，A′s 受拉', 12, ORG)
    x, y = X(3), Y(f(3))
    g.dot(x, y, 4.5, PUR)
    g.line(x, y, x - 4, y + 28, PUR, 1)
    g.text(x - 8, y + 40, '常見 d=60、d′=6、c≈0.3d：c/d′ = 3.0 未降伏', 12, PUR, 'end')
    g.text(708, yt - 10, 'f′s = fy = 4200', 12, BLU, 'end')
    return g.svg()


def fig_lag():
    """剪力遲滯：翼板應力取示意分布 0.28 + 0.72 sech(2.6 x/340)，be 由積分等面積求出"""
    g = Fig('0 0 820 364', '有效翼板寬等面積')
    xc, half, y0, hh = 410, 340, 128, 70
    sg = lambda x: 0.28 + 0.72 / math.cosh(2.6 * x / half)  # noqa: E731
    xs = [i * 2 - half for i in range(half + 1)]
    be = sum(sg(x) + sg(x + 2) for x in xs[:-1])  # 梯形積分，Δx = 2
    xl, xr = xc - be / 2, xc + be / 2
    g.path([(xc - half, y0)] + [(xc + x, y0 - hh * sg(x)) for x in xs] + [(xc + half, y0)], RED, 2, fill='#ffcdd2', close=True)
    g.rect(xl, y0 - hh, be, hh, 'none', BLU, 2.2, dash='6 4')
    g.text(70, 22, '紅：真實壓應力，離腹板越遠越小（剪力遲滯 shear lag）', 12.5, RED)
    g.text(70, 40, '藍虛框：最大應力 × be，面積與紅色相等（由積分算出）', 12.5, BLU)
    g.rect(70, 128, 680, 30, GRID, MUT, 1.8)
    g.rect(380, 158, 60, 90, GRID, MUT, 1.8)
    g.rect(xl, 128, be, 30, '#bbdefb', BLU, 2)
    g.text(78, 148, '樓版', 12.5, AX)
    g.hdim(xl, xr, 288, BLU, 'be（有效翼板寬）', 13)
    g.hdim(380, 440, 256, AX, 'bw', 12)
    g.text(70, 330, 'be 不是幾何量，是力學等效量：「最大應力 × be」＝「真實應力對全寬的積分」。', 13.5, INK)
    g.text(70, 352, '跨度越長，應力分布越平 → 等效寬越大，這就是 be 跟 L 掛鉤的原因。', 13.5, INK)
    return g.svg()


def fig_tee():
    g = Fig('0 0 900 340', 'T 形梁兩種模型', (RED, ORG, GRN))
    g.line(450, 16, 450, 335, '#b0bec5', 1.5, dash='6 5')
    g.text(225, 30, 'a ≤ hf：其實是寬 be 的矩形梁', 15.5, GRN, 'middle', bold=True)
    g.text(675, 30, 'a > hf：才是真 T 形梁', 15.5, ORG, 'middle', bold=True)
    g.rect(70, 60, 240, 36, GRID, MUT, 1.8)
    g.rect(155, 96, 70, 186, GRID, MUT, 1.8)
    g.dot(170, 260, 6, BLU)
    g.dot(190, 260, 6, BLU)
    g.dot(210, 260, 6, BLU)
    g.dim(56, 60, 96, 'hf', MUT)
    g.rect(70, 60, 240, 22, '#ffcdd2', RED, 1.6)
    g.dim(324, 60, 82, 'a', RED, 'right')
    g.arrow(350, 71, 410, 71, RED, 2.5)
    g.text(380, 64, 'C', 13, RED, 'middle', bold=True)
    g.text(70, 306, 'a = As·fy / (0.85f′c · be)', 13.5, GRN)
    g.text(70, 328, 'Mn = As·fy (d − a/2)\u3000← 一條式子', 13.5, GRN)
    g.dim(26, 60, 260, 'd', MUT)
    g.rect(520, 60, 240, 36, GRID, MUT, 1.8)
    g.rect(605, 96, 70, 186, GRID, MUT, 1.8)
    g.dot(620, 260, 6, BLU)
    g.dot(640, 260, 6, BLU)
    g.dot(660, 260, 6, BLU)
    g.dim(506, 60, 96, 'hf', MUT)
    g.rect(520, 60, 85, 36, '#ffcdd2', RED, 1.6)
    g.rect(675, 60, 85, 36, '#ffcdd2', RED, 1.6)
    g.rect(605, 60, 70, 70, '#ffe0b2', ORG, 1.8)
    g.text(562.5, 83, 'Cf', 13, RED_D, 'middle', bold=True)
    g.text(717.5, 83, 'Cf', 13, RED_D, 'middle', bold=True)
    g.text(640, 120, 'Cw', 13, ORG_D, 'middle', bold=True)
    g.dim(774, 60, 96, 'hf', RED, 'right')
    g.dim(802, 60, 130, 'aw（從頂面量）', ORG, 'right')
    g.line(603, 130, 677, 130, ORG, 1, dash='3 2')
    g.text(520, 306, 'Cf 力臂 d − hf/2；Cw 力臂 d − aw/2', 13.5, ORG)
    g.text(520, 328, 'a = aw（同起點，hf 與 aw 不相加）', 13.5, ORG, bold=True)
    return g.svg()


def fig_mphi():
    """RC-2023-1 斷面（b = 40、h = 60、d = 53、4-#8）兩種 f′c 的彎矩–曲率"""
    g = Fig('0 20 860 292', 'RC-2023-1 彎矩曲率')
    X, Y = lin(0, 3, 90, 730), lin(0, 50, 260, 60)
    for v in range(0, 51, 10):
        g.line(90, Y(v), 730, Y(v), GRID, 1)
        g.ytick(90, Y(v), v)
    g.frame(90, 730, 260, 60)
    for i in range(7):
        g.xtick(X(i / 2), 260, i / 2)
    g.text(410, 300, '曲率 φ（×10⁻⁴ 1/cm）', 13.5, INK, 'middle')
    g.text(36, 160, 'M', 14, INK, 'middle')
    g.text(36, 176, 'tf·m', 11, MUT, 'middle')
    R = {}
    for fc in (210, 280):
        r = R[fc] = mphi(fc, As=20.28)
        fr = 2 * math.sqrt(fc)  # 開裂點用全斷面（不計鋼筋）
        r['Mcr'], r['phcr'] = fr * 40 * 60 ** 2 / 6, fr / (r['Ec'] * 30)
    for fc, col, yd in ((210, ORG, 238), (280, BLU, 220)):
        r = R[fc]
        P = [(X(p * 1e4), Y(m / 1e5)) for p, m in ((r['phcr'], r['Mcr']), (r['phy'], r['My']), (r['phu'], r['Mn']))]
        g.path([(90, 260)] + P, col, 3)
        for p in P:
            g.dot(*p, 4.5, col)
        (xy, _), (xu, yu) = P[1:]
        g.text(xu, yu - 10, f'f′c={fc}', 12.5, col, 'middle', bold=True)
        g.line(xy, yd, xu, yd, col, 2)
        g.text(xu + 8, yd + 4, f"μφ = {r['mu']:.2f}", 12, col, bold=True)
        g.line(xy, yd - 5, xy, yd + 5, col, 2)
        g.line(xu, yd - 5, xu, yd + 5, col, 2)
    a, b = R[210], R[280]
    x, y = X(a['phcr'] * 1e4), Y(a['Mcr'] / 1e5)
    g.text(x + 8, y + 4, f"開裂 Mcr = {a['Mcr'] / 1e5:.1f}", 12, MUT)
    x, y = X(b['phy'] * 1e4), Y(b['My'] / 1e5)
    g.text(x - 0.4, y - 28.9, f"降伏 My ≈ {a['My'] / 1e5:.1f}", 12, INK, 'middle')
    g.text(x - 0.4, y - 13.9, f"（此時混凝土 εc = {a['ec_top']:.5f}）", 11, MUT, 'middle')
    g.text(X(1.6), Y(b['Mn'] / 1e5) - 29, f"極限 Mn ≈ {a['Mn'] / 1e5:.1f}（兩種 f′c 只差 {(b['Mn'] / a['Mn'] - 1) * 100:.1f}%）", 12, INK, 'middle')
    g.text(X(0.95), Y(27), '① 開裂→降伏：開裂後彈性（轉換斷面）求 φy', 12.5, NAVY)
    g.text(X(0.95), Y(22.5), '② 降伏→極限：Whitney 應力塊求 φu = 0.003/c', 12.5, GRN)
    return g.svg()


def fig_flow():
    g = Fig('0 0 960 1084', '解題決策流程', (AX, ORG, RED, GRN))
    g.rect(180, 14, 360, 44, '#e3f2fd', BLU, 1.8, rx=22)
    g.text(360, 41, '讀題：正 / 負彎矩？壓力區長什麼形狀？', 13.5, BLU, 'middle')
    g.arrow(360, 58, 360, 83, AX, 2)
    g.path([(360, 84), (490, 124), (360, 164), (230, 124)], ORG, 2, fill='#fff3e0', close=True)
    g.text(360, 120, '壓力側有翼板？', 13.5, ORG, 'middle', bold=True)
    g.text(360, 138, '負彎矩時翼板在拉力側 → 否', 11.5, BRN, 'middle')
    g.arrow(490, 124, 569, 124, ORG, 2)
    g.text(530, 117, '是', 12.5, ORG, 'middle')
    g.rect(570, 98, 370, 52, '#fff', ORG, 1.8, rx=8)
    g.text(755, 119.5, 'be = min（三條件），b ← be', 13, ORG, 'middle')
    g.text(755, 138.5, '內梁 / 邊梁公式不同', 12, BRN, 'middle')
    g.arrow(360, 164, 360, 199, AX, 2)
    g.text(368, 180, '否 → b ← bw', 12, AX)
    g.path([(755, 150), (755, 188), (400, 188)], ORG, 1.6, dash='5 4')
    g.arrow(400, 188, 362, 188, ORG, 1.6)
    g.rect(170, 200, 380, 52, '#e8f5e9', GRN, 1.8, rx=8)
    g.text(360, 221.5, '假設拉力筋 fs = fy（有 A′s 也先假設 f′s = fy）', 13, GRN, 'middle')
    g.text(360, 240.5, '力平衡 C = T 求 a', 13, GRN, 'middle')
    g.arrow(360, 252, 360, 277, AX, 2)
    g.path([(360, 278), (490, 318), (360, 358), (230, 318)], ORG, 2, fill='#fff3e0', close=True)
    g.text(360, 323, '有壓力鋼筋 A′s？', 13.5, ORG, 'middle', bold=True)
    g.arrow(490, 318, 569, 318, ORG, 2)
    g.text(530, 311, '是', 12.5, ORG, 'middle')
    g.rect(570, 266, 370, 104, '#fff', ORG, 1.8, rx=8)
    g.text(755, 294.5, 'a > d′ → Cs 扣 0.85f′c；a ≤ d′ → 不扣', 12.5, ORG, 'middle')
    g.text(755, 313.5, '驗 ε′s = 0.003(c − d′)/c ≥ εy ？', 12.5, ORG, 'middle')
    g.text(755, 332.5, '否 → f′s = 6120(c − d′)/c，解 c 的二次式', 12.5, ORG, 'middle')
    g.text(755, 351.5, '（c < d′ 時 A′s 其實落在拉力區）', 11.5, BRN, 'middle')
    g.arrow(360, 358, 360, 397, AX, 2)
    g.text(368, 374, '否（單筋）', 12, AX)
    g.path([(755, 370), (755, 386), (400, 386)], ORG, 1.6, dash='5 4')
    g.arrow(400, 386, 362, 386, ORG, 1.6)
    g.path([(360, 398), (490, 438), (360, 478), (230, 438)], ORG, 2, fill='#fff3e0', close=True)
    g.text(360, 434, 'T 形且 a > hf ？', 13.5, ORG, 'middle', bold=True)
    g.text(360, 452, '中性軸掉進腹板', 11.5, BRN, 'middle')
    g.arrow(490, 438, 569, 438, ORG, 2)
    g.text(530, 431, '是', 12.5, ORG, 'middle')
    g.rect(570, 404, 370, 68, '#fff', ORG, 1.8, rx=8)
    g.text(755, 424, '拆兩塊：Asf、Asw、aw', 12.5, ORG, 'middle')
    g.text(755, 443, 'Mn = Asf·fy(d − hf/2) + Asw·fy(d − aw/2)', 12.5, ORG, 'middle')
    g.text(755, 462, 'a = aw（不是 hf + aw）', 12, BRN, 'middle')
    g.arrow(360, 478, 360, 513, AX, 2)
    g.text(368, 494, '否 → 矩形梁', 12, AX)
    g.path([(755, 472), (755, 502), (400, 502)], ORG, 1.6, dash='5 4')
    g.arrow(400, 502, 362, 502, ORG, 1.6)
    g.rect(170, 514, 380, 52, '#e8f5e9', GRN, 1.8, rx=8)
    g.text(360, 535.5, 'c = a / β₁', 13.5, GRN, 'middle')
    g.text(360, 554.5, 'εt = 0.003(dt − c)/c\u3000（dt 用最外層！）', 13, GRN, 'middle')
    g.arrow(360, 566, 360, 591, AX, 2)
    g.path([(360, 592), (490, 632), (360, 672), (230, 632)], RED, 2, fill='#ffebee', close=True)
    g.text(360, 628, 'εt ≥ εy ？', 13.5, RED, 'middle', bold=True)
    g.text(360, 646, '拉力筋真的降伏了嗎', 11.5, BRN, 'middle')
    g.arrow(230, 632, 201, 632, RED, 2)
    g.text(215, 625, '否', 12.5, RED, 'middle')
    g.rect(10, 598, 190, 68, '#ffebee', RED, 1.8, rx=8)
    g.text(105, 618, '過筋梁：fs < fy', 13, RED, 'middle')
    g.text(105, 637, '應變相容重解 c', 12.5, RED, 'middle')
    g.text(105, 656, '（RC-2014-1）', 11.5, BRN, 'middle')
    g.path([(105, 598), (105, 226), (168, 226)], RED, 1.4, dash='5 4')
    g.arrow(160, 226, 169, 226, RED, 1.4)
    g.text(111, 396, '改用 fs = Es·εs', 11.5, RED)
    g.arrow(360, 672, 360, 697, AX, 2)
    g.text(368, 688, '是', 12, AX)
    g.path([(360, 698), (490, 738), (360, 778), (230, 738)], RED, 2, fill='#ffebee', close=True)
    g.text(360, 734, 'εt ≥ 0.005 ？', 13.5, RED, 'middle', bold=True)
    g.text(360, 752, '非預力梁須拉力控制（§9.3.3.1）', 11.5, BRN, 'middle')
    g.arrow(230, 738, 201, 738, RED, 2)
    g.text(215, 731, '否', 12.5, RED, 'middle')
    g.rect(10, 694, 190, 88, '#ffebee', RED, 1.8, rx=8)
    g.text(105, 714.5, '規範不准當梁', 13, RED, 'middle')
    g.text(105, 733.5, '設計題：加深 / 加 A′s 重來', 12, BRN, 'middle')
    g.text(105, 752.5, '分析題：照算 φMn，', 12, BRN, 'middle')
    g.text(105, 771.5, '並寫明「不符規範」', 12, BRN, 'middle')
    g.arrow(360, 778, 360, 809, AX, 2)
    g.text(368, 794, '是', 12, AX)
    g.path([(360, 810), (490, 850), (360, 890), (230, 850)], ORG, 2, fill='#fff3e0', close=True)
    g.text(360, 846, 'εt ≥ εty + 0.003 ？', 13.5, ORG, 'middle', bold=True)
    g.text(360, 864, 'SD420 即 0.005', 11.5, BRN, 'middle')
    g.arrow(490, 850, 569, 850, GRN, 2)
    g.text(530, 843, '是', 12.5, GRN, 'middle')
    g.rect(570, 828, 240, 44, '#e8f5e9', GRN, 1.8, rx=8)
    g.text(690, 855, 'φ = 0.90（拉力控制）', 13.5, GRN, 'middle')
    g.arrow(230, 850, 201, 850, ORG, 2)
    g.text(215, 843, '否', 12.5, ORG, 'middle')
    g.rect(10, 816, 190, 68, '#fff3e0', ORG, 1.8, rx=8)
    g.text(105, 836, '過渡區 φ 內插', 13, ORG, 'middle')
    g.text(105, 855, 'φ = 0.65 + 0.25 ×', 12, BRN, 'middle')
    g.text(105, 874, '(εt − εty)/0.003（柱、分析題）', 12, BRN, 'middle')
    g.path([(105, 884), (105, 912), (690, 912), (690, 872)], AX, 2)
    g.line(360, 890, 360, 912, AX, 1, dash='2 3')
    g.arrow(360, 912, 360, 937, AX, 2)
    g.rect(190, 938, 340, 44, '#e3f2fd', BLU, 1.8, rx=22)
    g.text(360, 965, 'φMn ≥ Mu ？', 14.5, BLU, 'middle')
    g.rect(100, 996, 760, 76, '#f3e5f5', PUR, 1.8, rx=8)
    g.text(480, 1020, '收尾必查：ρ ≥ ρmin ‧ 鋼筋排得下（改雙排 → d 變小 → 重算）', 12.5, PUR, 'middle')
    g.text(480, 1039, '反向彎矩組合（0.9D + 1.0E 可能讓梁端翻成正彎矩）', 12.5, PUR, 'middle')
    g.text(480, 1058, '題目說「適當設置 / 調整○○後的最大設計彎矩」→ 掃描 εt，峰值在拉力控制界限', 12.5, '#4a148c', 'middle')
    return g.svg()


DESIGN = '''<svg viewBox="0 0 960 232" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="mm-b" markerWidth="10" markerHeight="10" refX="9" refY="5" orient="auto">
      <path d="M0,0 L10,5 L0,10 z" fill="#1565c0"/></marker>
    <marker id="mm-o" markerWidth="10" markerHeight="10" refX="9" refY="5" orient="auto">
      <path d="M0,0 L10,5 L0,10 z" fill="#ef6c00"/></marker>
    <marker id="mm-r" markerWidth="10" markerHeight="10" refX="9" refY="5" orient="auto">
      <path d="M0,0 L10,5 L0,10 z" fill="#c62828"/></marker>
  </defs>

  <text x="20" y="20" font-size="13" font-weight="bold" fill="#0d47a1">分析：順藤摸瓜（起點齊全，由上往下一次到底）</text>
  <rect x="20" y="30" width="190" height="40" rx="8" fill="#e3f2fd" stroke="#1565c0" stroke-width="2"/>
  <text x="115" y="55" text-anchor="middle" font-size="12.5" fill="#0d47a1">起點：已知 As</text>
  <line x1="210" y1="50" x2="250" y2="50" stroke="#1565c0" stroke-width="2" marker-end="url(#mm-b)"/>
  <rect x="254" y="30" width="250" height="40" rx="8" fill="#fff3e0" stroke="#ef6c00" stroke-width="1.6"/>
  <text x="379" y="55" text-anchor="middle" font-size="12.5" fill="#e65100">§8 決策流程（由上往下）</text>
  <line x1="504" y1="50" x2="544" y2="50" stroke="#1565c0" stroke-width="2" marker-end="url(#mm-b)"/>
  <rect x="548" y="30" width="150" height="40" rx="8" fill="#e8f5e9" stroke="#2e7d32" stroke-width="2"/>
  <text x="623" y="55" text-anchor="middle" font-size="12.5" fill="#1b5e20">終點：Mn</text>

  <text x="20" y="102" font-size="13" font-weight="bold" fill="#e65100">設計：先射箭、後驗靶（起點用猜的，仍由上往下走）</text>
  <rect x="20" y="112" width="190" height="40" rx="8" fill="#fff3e0" stroke="#ef6c00" stroke-width="2" stroke-dasharray="4 3"/>
  <text x="115" y="132" text-anchor="middle" font-size="11.5" fill="#e65100">目標 Mu（As 未知）</text>
  <text x="115" y="147" text-anchor="middle" font-size="11" fill="#8d6e63">§7.2 射箭猜 As</text>
  <line x1="210" y1="132" x2="250" y2="132" stroke="#ef6c00" stroke-width="2" marker-end="url(#mm-o)"/>
  <rect x="254" y="112" width="250" height="40" rx="8" fill="#fff3e0" stroke="#ef6c00" stroke-width="1.6"/>
  <text x="379" y="132" text-anchor="middle" font-size="11.5" fill="#e65100">同一張 §8 流程</text>
  <text x="379" y="147" text-anchor="middle" font-size="11" fill="#8d6e63">帶著猜的 As 由上往下走一次</text>
  <line x1="504" y1="132" x2="544" y2="132" stroke="#1565c0" stroke-width="2" marker-end="url(#mm-b)"/>
  <rect x="548" y="112" width="150" height="40" rx="8" fill="#fff" stroke="#455a64" stroke-width="1.6"/>
  <text x="623" y="132" text-anchor="middle" font-size="12.5" fill="#263238">驗靶：φMn≥Mu？</text>

  <path d="M623,152 L623,190 L115,190 L115,158" fill="none" stroke="#c62828" stroke-width="1.8" stroke-dasharray="5 4" marker-end="url(#mm-r)"/>
  <text x="369" y="205" text-anchor="middle" font-size="11.5" fill="#c62828">沒中靶 → 回頭改猜的 As，再射一次（不是逆著箭頭走）</text>
</svg>'''

FIGS = {'lines': fig_lines, 'block': fig_block, 'beta1': fig_beta1, 'cdmax': fig_cdmax, 'phi': fig_phi, 'sweep': fig_sweep,
        'cs': fig_cs, 'fsp': fig_fsp, 'lag': fig_lag, 'tee': fig_tee, 'mphi': fig_mphi, 'flow': fig_flow, 'design': lambda: DESIGN}

if __name__ == '__main__':
    embed('RC-U1-1', {k: f() for k, f in FIGS.items()})
