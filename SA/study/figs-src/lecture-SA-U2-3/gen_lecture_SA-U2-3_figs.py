#!/usr/bin/env python3
"""gen_lecture_SA-U2-3_figs.py — 產生 study/lecture-SA-U2-3.html 的 13 張 SVG 圖解

做法與 gen_lecture_SA-U2-4_figs.py 相同：HTML 內以 <!--FIG:id--> 標記圖位，本腳本只替換
標記後 <div class="fig"> 裡的 <svg>…</svg>，圖說（.cap）與正文不動，可重複執行。

來歷：這份講義的圖在 2026-07 產生時沒有留下腳本，本檔是 2026-12-25 依講義現有的圖重寫的，
輸出與原圖逐一比對過（文字全同，座標差多在 0.3 px 以內）。
會算的部分：所有彈性曲線由桿端位移、轉角代入三次形狀函數（有均佈載重時加上固端梁撓度），
圖 4-2 與圖 6-1 的桿端值由 portal() 解門型剛架的傾角變位方程得到，圖 4-2 對照 SA-2024-4 的
解析（5PL³/21EI、4/7、3/7），對不上就停止、不寫檔。
只是排版的部分（文字、箭頭、說明框）直接寫螢幕座標（px）。

用法：python study/figs-src/lecture-SA-U2-3/gen_lecture_SA-U2-3_figs.py [study/lecture-SA-U2-3.html]
"""
import math
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / 'scripts'))
from svg_slim import slim_svg  # noqa: E402

INK, MUT, SUP, GHOST, DIV = '#263238', '#607d8b', '#78909c', '#cfd8dc', '#b0bec5'
RED, RED_D, BLU, BLU_D = '#c62828', '#b71c1c', '#1565c0', '#0d47a1'
PUR, PUR_D, PUR_L = '#6a1b9a', '#4a148c', '#f3e5f5'
ORG, ORG_D, GRN, GRN_D = '#ef6c00', '#e65100', '#2e7d32', '#1b5e20'
FONT = 'Microsoft JhengHei, Noto Sans TC, Noto Sans CJK TC, sans-serif'


def f(v):
    s = f'{v:.1f}'.rstrip('0').rstrip('.')
    return '0' if s == '-0' else s


def esc(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def check(got, want, tol=1e-9):
    if abs(got - want) > tol:
        raise SystemExit(f'數值對不上：算得 {got}，應為 {want}')


# ======================= 門型剛架（傾角變位法） =======================
def solve(a, b):
    """高斯消去法。"""
    n = len(b)
    a = [row[:] + [v] for row, v in zip(a, b)]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(a[r][i]))
        a[i], a[p] = a[p], a[i]
        for r in range(n):
            if r != i:
                k = a[r][i] / a[i][i]
                a[r] = [x - k * y for x, y in zip(a[r], a[i])]
    return [a[i][n] / a[i][i] for i in range(n)]


def portal(h, lb, ec=1.0, eb=1.0, p=0.0, w=0.0):
    """柱底固接的對稱門型剛架 ABCD：柱高 h、柱 EI = ec；梁長 lb、梁 EI = eb。
    p：B 點向右的節點力；w：梁上向下均佈載重。順時針為正。未知量 θB、θC、Δ（右移）。"""
    kc, kb = 2 * ec / h, 2 * eb / lb
    fem = w * lb ** 2 / 12
    tb, tc, sway = solve(
        [[2 * kc + 2 * kb, kb, -3 * kc / h],            # ΣM_B = 0
         [kb, 2 * kc + 2 * kb, -3 * kc / h],            # ΣM_C = 0
         [3 * kc, 3 * kc, -12 * kc / h]],               # Σ(柱端彎矩) = −P·h
        [fem, -fem, -p * h])
    psi = sway / h
    return {'tb': tb, 'tc': tc, 'sway': sway,
            'mbot': kc * (tb - 3 * psi), 'mtop': kc * (2 * tb - 3 * psi)}


# ======================= 繪圖工具 =======================
class SVG:
    def __init__(self, w, h):
        self.w, self.h, self.el = w, h, []

    def line(self, x1, y1, x2, y2, c=INK, w=2, dash=None, cap='round'):
        d = f' stroke-dasharray="{dash}"' if dash else ''
        self.el.append(f'<line x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" stroke="{c}" '
                       f'stroke-width="{w}" stroke-linecap="{cap}"{d}/>')

    def pl(self, pts, c=INK, w=2):
        p = ' '.join(f'{x:.2f},{y:.2f}' for x, y in pts)
        self.el.append(f'<polyline points="{p}" fill="none" stroke="{c}" stroke-width="{w}" '
                       f'stroke-linejoin="round" stroke-linecap="round"/>')

    def poly(self, pts, fill, c=None, w=1):
        p = ' '.join(f'{f(x)},{f(y)}' for x, y in pts)
        s = (f' stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"' if c else '')
        self.el.append(f'<polygon points="{p}" fill="{fill}"{s}/>')

    def circle(self, x, y, r, fill, c, w):
        self.el.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{r}" fill="{fill}" stroke="{c}" stroke-width="{w}"/>')

    def rect(self, x, y, w, h, fill, c, sw, rx=0):
        self.el.append(f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{rx}" '
                       f'fill="{fill}" stroke="{c}" stroke-width="{sw}"/>')

    def box(self, x, y, w, h, fill, c):
        """流程圖方塊。"""
        self.rect(x, y, w, h, fill, c, 2, rx=9)

    def text(self, x, y, t, size, c, an='middle', bold=False):
        b = ' font-weight="bold"' if bold else ''
        self.el.append(f'<text x="{f(x)}" y="{f(y)}" font-size="{size}" fill="{c}" text-anchor="{an}"{b}>{esc(t)}</text>')

    def head(self, x, y, ux, uy, size, c):
        """箭頭：尖端在 (x, y)，指向單位向量 (ux, uy)。"""
        bx, by, k = x - size * ux, y - size * uy, 0.46 * size
        self.poly([(x, y), (bx - k * uy, by + k * ux), (bx + k * uy, by - k * ux)], c)

    def arrow(self, x1, y1, x2, y2, c, w, head=8, dash=None):
        n = math.hypot(x2 - x1, y2 - y1)
        ux, uy = (x2 - x1) / n, (y2 - y1) / n
        self.line(x1, y1, x2 - 0.66 * head * ux, y2 - 0.66 * head * uy, c, w, dash=dash, cap='butt')
        self.head(x2, y2, ux, uy, head, c)

    def arc(self, cx, cy, r, a0, a1, sense, c, w, head=None):
        """圓弧：螢幕角度（度，向右為 0、順時針為正）a0 → a1；sense = 1 順時針、−1 逆時針。"""
        p = [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in (a0, a1)]
        big = 1 if (sense * (a1 - a0)) % 360 > 180 else 0
        (x0, y0), (x1, y1) = p
        self.el.append(f'<path d="M{f(x0)},{f(y0)} A{r},{r} 0 {big},{1 if sense > 0 else 0} {f(x1)},{f(y1)}" '
                       f'fill="none" stroke="{c}" stroke-width="{w}"/>')
        if head:
            ux, uy = -sense * math.sin(math.radians(a1)), sense * math.cos(math.radians(a1))
            self.head(x1 + 2 * ux, y1 + 2 * uy, ux, uy, head, c)

    # ---------- 支承與載重 ----------
    def hatch(self, x, y, dx, dy, step, n, c=SUP, w=1.6):
        for k in range(n):
            self.line(x + k * step[0], y + k * step[1], x + k * step[0] + dx, y + k * step[1] + dy, c, w)

    def ground(self, x, y, half, up=False, w=1.6):
        """水平固定面；up=True 時剖面線畫在上方。"""
        self.line(x - half, y, x + half, y, SUP, 4, cap='butt')
        self.hatch(x - half + 4, y, -7, -9 if up else 9, (8, 0), int((2 * half - 4) // 8) + 1, w=w)

    def wall(self, x, y, half, side, w=1.6):
        """垂直固定面；side = −1 剖面線在左、1 在右。"""
        self.line(x, y - half, x, y + half, SUP, 4, cap='butt')
        self.hatch(x, y - half + 4, 9 * side, -7, (0, 8), int((2 * half - 4) // 8) + 1, w=w)

    def pin(self, x, y):
        self.poly([(x, y), (x - 13, y + 16.9), (x + 13, y + 16.9)], '#eceff1', SUP, 2)
        self.line(x - 19, y + 16.9, x + 19, y + 16.9, SUP, 2.5)
        self.hatch(x - 15, y + 16.9, -6, 7, (7, 0), 5, w=1.3)
        self.circle(x, y, 3.5, '#fff', INK, 1.8)

    def udl(self, x0, x1, y0, y1, n, w, head):
        for k in range(n):
            x = x0 + (x1 - x0) * k / (n - 1)
            self.arrow(x, y0, x, y1, MUT, w, head=head)

    # ---------- 彈性曲線 ----------
    def member(self, p0, p1, c, w=4, d0=(0, 0), d1=(0, 0), th0=0.0, th1=0.0, q=0.0, n=40):
        """桿件的彈性曲線。p0、p1：未變形兩端；d0、d1：兩端位移（px，已放大）；
        th0、th1：兩端轉角（順時針為正，已放大）；q：均佈載重 w·L⁴/EI 的放大係數
        （L 以 px/150 計），加上固端梁撓度 wL⁴/24EI·ξ²(1−ξ)²。"""
        L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        u = ((p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L)
        nrm = (-u[1], u[0])
        ax0, ax1 = (d[0] * u[0] + d[1] * u[1] for d in (d0, d1))
        v0, v1 = (d[0] * nrm[0] + d[1] * nrm[1] for d in (d0, d1))
        pts = []
        for k in range(n + 1):
            t = k / n
            v = (v0 * (1 - 3 * t ** 2 + 2 * t ** 3) + v1 * (3 * t ** 2 - 2 * t ** 3)
                 + L * th0 * (t - 2 * t ** 2 + t ** 3) + L * th1 * (t ** 3 - t ** 2)
                 + q * (L / 150) ** 4 / 24 * t ** 2 * (1 - t) ** 2)
            s = t * L + ax0 + (ax1 - ax0) * t
            pts.append((p0[0] + s * u[0] + v * nrm[0], p0[1] + s * u[1] + v * nrm[1]))
        self.pl(pts, c, w)

    def render(self):
        s = (f'<svg viewBox="0 0 {self.w} {self.h}" xmlns="http://www.w3.org/2000/svg" font-family="{FONT}">\n'
             + '\n'.join(self.el) + '\n</svg>')
        return slim_svg(s)


# ======================= 各圖 =======================


def fig_0_1():
    """圖 0-1　弦轉動與桿端轉動：同一個減法"""
    S = SVG(880, 330)
    drop = 270 * math.tan(math.radians(13))      # 弦轉 ψ = 13°（與左圖同角度）
    S.text(440, 24, '同樣是「桿端動了」，彎矩只看切線偏離弦多少', 15, PUR_D, bold=True)
    S.line(440, 42, 440, 320, DIV, 2, dash='7 5')
    S.text(220, 62, '① 剛體轉動：θA = θB = ψ', 14, GRN, bold=True)
    S.line(85, 165, 355, 165, GHOST, 3, dash='6 5')
    S.text(363, 169, '原位', 11.5, MUT, an='start')
    S.line(85, 165, 348.1, 225.7, GRN, 5)
    S.line(57.7, 158.7, 112.3, 171.3, GRN_D, 1.6, dash='3 3')
    S.line(320.8, 219.4, 375.4, 232, GRN_D, 1.6, dash='3 3')
    S.circle(85, 165, 4.5, '#fff', GRN, 2)
    S.circle(348.1, 225.7, 4.5, '#fff', GRN, 2)
    S.arc(78, 165, 200, 0, 13, 1, ORG, 1.6)
    S.text(290, 195, 'ψ', 13, ORG, an='start', bold=True)
    S.text(79, 153, 'A', 13, BLU_D, an='end', bold=True)
    S.text(356.1, 241.7, 'B', 13, BLU_D, an='start', bold=True)
    S.text(220, 248, '切線（虛線）與弦重合 ⟹ 桿身沒有曲率', 13, GRN_D)
    S.text(220, 272, 'θ − ψ = 0 ⟹ M = 0', 14, GRN_D, bold=True)
    S.text(220, 300, '公式檢查：整根桿當剛體轉，M 必須恰好為零', 12, MUT)
    S.text(660, 62, '② 真正的彎曲：θA = θB = 0，ψ ≠ 0', 14, RED, bold=True)
    S.line(525, 150, 795, 150, GHOST, 3, dash='6 5')
    S.line(525, 150, 795, 212.3, MUT, 1.8, dash='6 4')
    S.text(645, 167.7, '弦', 12, MUT, an='start', bold=True)
    S.member((525, 150), (795, 150), RED, 5, d1=(0, drop))
    S.wall(523, 150, 22, side=-1)
    S.wall(797, 212.3, 22, side=1)
    S.line(525, 150, 595, 150, RED_D, 2)
    S.arc(525, 149.9, 58, 0, 13, 1, PUR, 2)
    S.text(589, 140, 'θA − ψ', 12, PUR, an='start', bold=True)
    S.line(795, 212.3, 725, 212.3, RED_D, 2)
    S.arc(795, 212.4, 58, -180, -167, 1, PUR, 2)
    S.text(729, 234.3, 'θB − ψ', 12, PUR, an='end', bold=True)
    S.arrow(825, 150, 825, 212.3, ORG, 2.2, head=8.1)
    S.text(831, 186.2, 'Δ', 13, ORG, an='start', bold=True)
    S.text(517, 136, 'A', 13, BLU_D, an='end', bold=True)
    S.text(785, 238.3, 'B', 13, BLU_D, an='start', bold=True)
    S.text(660, 248, '切線偏離弦 ⟹ S 形雙曲率，中點反曲', 13, RED_D)
    S.text(660, 272, 'M = (2EI/L)[2(0−ψ)+(0−ψ)] = −6EIψ/L', 14, RED_D, bold=True)
    S.text(660, 300, 'θ 與 ψ 不是兩種東西，而是同一個減法的兩項', 12, MUT)
    return S.render()


def fig_1_1():
    """圖 1-1　三個單位狀態：變形曲線與彎矩圖"""
    S = SVG(900, 470)
    S.text(155, 26, '① 近端轉 θA = 1', 14, BLU_D, bold=True)
    S.line(50, 95, 260, 95, GHOST, 3, dash='6 5')
    S.member((50, 95), (260, 95), BLU, th0=0.42)
    S.wall(48, 95, 22, side=-1)
    S.wall(262, 95, 22, side=1)
    S.line(50, 95, 92.8, 116.8, ORG, 2)
    S.arc(50, 95, 40, 0, 27, 1, ORG, 1.8)
    S.text(104.5, 112.1, 'θA', 12, ORG, bold=True)
    S.arc(54, 95, 17, -160, 60, 1, RED, 2.3, head=8.1)
    S.arc(256, 95, 17, 20, -120, 1, RED, 2.3, head=8.1)
    S.text(54, 67, '+4EI/L', 12.5, RED, bold=True)
    S.text(256, 67, '+2EI/L', 12.5, RED, bold=True)
    S.line(50, 245, 260, 245, INK, 1.5)
    S.poly([(50, 245), (50, 285), (190, 245)], PUR_L, PUR, 1.5)
    S.poly([(190, 245), (260, 225), (260, 245)], PUR_L, PUR, 1.5)
    S.text(46, 301, '4', 12, PUR, an='end', bold=True)
    S.text(264, 219, '2', 12, PUR, an='start', bold=True)
    S.line(190, 195, 190, 295, ORG, 1.2, dash='3 3')
    S.text(190, 313, '反曲點距 B 端 L/3', 11.5, ORG_D)
    S.text(155, 183, '彎矩圖（畫在受拉側，單位 EI/L）', 11, MUT)
    S.text(155, 342, '遠端拿到近端的一半 ⟹ C = 1/2', 12, INK)
    S.text(455, 26, '② 遠端轉 θB = 1', 14, BLU_D, bold=True)
    S.line(350, 95, 560, 95, GHOST, 3, dash='6 5')
    S.member((350, 95), (560, 95), BLU, th1=0.42)
    S.wall(348, 95, 22, side=-1)
    S.wall(562, 95, 22, side=1)
    S.line(560, 95, 517.2, 73.2, ORG, 2)
    S.arc(560, 95, 40, -180, -153, 1, ORG, 1.8)
    S.text(505.5, 85.9, 'θB', 12, ORG, bold=True)
    S.arc(354, 95, 17, -160, 60, 1, RED, 2.3, head=8.1)
    S.arc(556, 95, 17, 20, -120, 1, RED, 2.3, head=8.1)
    S.text(354, 67, '+2EI/L', 12.5, RED, bold=True)
    S.text(556, 67, '+4EI/L', 12.5, RED, bold=True)
    S.line(350, 245, 560, 245, INK, 1.5)
    S.poly([(350, 245), (350, 265), (420, 245)], PUR_L, PUR, 1.5)
    S.poly([(420, 245), (560, 205), (560, 245)], PUR_L, PUR, 1.5)
    S.text(346, 281, '2', 12, PUR, an='end', bold=True)
    S.text(564, 199, '4', 12, PUR, an='start', bold=True)
    S.line(420, 195, 420, 295, ORG, 1.2, dash='3 3')
    S.text(420, 313, '反曲點距 A 端 L/3', 11.5, ORG_D)
    S.text(455, 342, '同一根桿反過來看，係數對調', 12, INK)
    S.text(755, 26, '③ 弦轉 ψ = 1', 14, BLU_D, bold=True)
    S.line(650, 95, 860, 145.4, MUT, 1.6, dash='6 4')
    S.line(650, 95, 860, 95, GHOST, 3, dash='6 5')
    S.member((650, 95), (860, 95), BLU, d1=(0, 0.24 * 210))
    S.wall(648, 95, 22, side=-1)
    S.wall(862, 145.4, 22, side=1)
    S.arrow(884, 95, 884, 145.4, ORG, 2.2, head=8.2)
    S.text(890, 125.2, 'Δ', 13, ORG, an='start', bold=True)
    S.text(725, 83, 'ψ = Δ/L', 12, ORG, bold=True)
    S.arc(654, 95, 17, -20, 120, -1, RED, 2.3, head=8.1)
    S.arc(856, 145.4, 17, 160, -60, -1, RED, 2.3, head=8.1)
    S.text(654, 67, '−6EI/L', 12.5, RED, bold=True)
    S.text(856, 117.4, '−6EI/L', 12.5, RED, bold=True)
    S.line(650, 245, 860, 245, INK, 1.5)
    S.poly([(650, 245), (650, 185), (755, 245)], PUR_L, PUR, 1.5)
    S.poly([(755, 245), (860, 305), (860, 245)], PUR_L, PUR, 1.5)
    S.text(646, 179, '6', 12, PUR, an='end', bold=True)
    S.text(864, 321, '6', 12, PUR, an='start', bold=True)
    S.line(755, 195, 755, 295, ORG, 1.2, dash='3 3')
    S.text(755, 313, '反曲點在跨中', 11.5, ORG_D)
    S.text(755, 342, '兩端同大小：6EI/L·ψ = 6EIΔ/L²', 12, INK)
    S.rect(30, 360, 840, 100, PUR_L, '#ce93d8', 1.4, rx=9)
    S.text(450, 384, '疊加（線彈性 ⟹ 三個狀態可以直接相加；紅色箭頭＝作用在桿端、順時針為正）', 13.5, PUR_D, bold=True)
    S.text(450, 410, 'M_AB = (4EI/L)·θA + (2EI/L)·θB − (6EI/L)·ψ + M^F_AB', 13.5, INK)
    S.text(450, 436, '= (2EI/L)·[ 2(θA − ψ) + (θB − ψ) ] + M^F_AB\u3000\u3000← 記這一形', 13.5, PUR_D, bold=True)
    return S.render()


def fig_1_2():
    """圖 1-2　M、θ、ψ 的共用轉向約定"""
    S = SVG(880, 290)
    S.text(440, 24, '一套約定管三個量：M、θ、ψ 全部「順時針為正」', 15, PUR_D, bold=True)
    S.line(440, 42, 440, 282, DIV, 2, dash='7 5')
    S.text(220, 62, '(a) M_AB 是「節點作用在桿端」的力矩', 13.5, BLU_D, bold=True)
    S.rect(48, 136, 28, 28, '#eceff1', INK, 1.8, rx=3)
    S.text(62, 194, '節點 A', 12, MUT)
    S.rect(364, 136, 28, 28, '#eceff1', INK, 1.8, rx=3)
    S.text(378, 194, '節點 B', 12, MUT)
    S.line(106, 150, 334, 150, BLU, 7, cap='butt')
    S.text(220, 176, '桿件 AB', 12, BLU)
    S.arc(112, 150, 24, -160, 80, 1, RED, 2.3, head=8.2)
    S.arc(328, 150, 24, 20, -100, 1, RED, 2.3, head=8.2)
    S.text(112, 114, '+M_AB', 13, RED, bold=True)
    S.text(328, 114, '+M_BA', 13, RED, bold=True)
    S.arc(62, 150, 26, -20, 110, -1, MUT, 1.8, head=8.2)
    S.arc(378, 150, 26, 160, -70, -1, MUT, 1.8, head=8.2)
    S.text(220, 222, '節點受到的是反作用（灰色、逆時針）', 12, MUT)
    S.text(220, 246, '⟹ 節點平衡：Σ M_ij（匯於該節點）= 外加於節點的順時針力矩', 12.5, INK, bold=True)
    S.text(220, 270, '桿端正值 = 節點把桿端往順時針扭', 12, RED_D)
    S.text(660, 62, '(b) θ 與 ψ 也用同一個轉向', 13.5, BLU_D, bold=True)
    S.line(500, 110, 800, 110, GHOST, 3, dash='6 5')
    S.member((500, 110), (800, 110), BLU, d1=(0, 48), th0=0.30, th1=0.18)
    S.line(500, 110, 800, 158, MUT, 1.8, dash='6 4')
    S.circle(500, 110, 4.5, '#fff', INK, 2)
    S.circle(800, 158, 4.5, '#fff', INK, 2)
    S.line(500, 110, 590.8, 138.1, ORG, 2)
    S.arc(500, 110, 86, 0, 17, 1, ORG, 2)
    S.text(592, 140, 'θA', 13, ORG, an='start', bold=True)
    S.arc(500, 109.9, 150, 0, 9, 1, PUR, 2)
    S.text(656, 122, 'ψ', 13, PUR, an='start', bold=True)
    S.text(492, 100, 'A', 13, BLU_D, an='end', bold=True)
    S.text(808, 163, 'B', 13, BLU_D, an='start', bold=True)
    S.arrow(826, 110, 826, 158, ORG, 2, head=7.3)
    S.text(832, 140, 'Δ', 12, ORG, an='start', bold=True)
    S.text(660, 222, 'θA：節點切線的轉角（順時針 +）', 12.5, INK)
    S.text(660, 246, 'ψ = Δ/L：弦的轉角（順時針 +）', 12.5, INK)
    S.text(660, 270, '右端相對下沉 ⟹ 弦順時針 ⟹ ψ > 0', 12, RED_D)
    return S.render()


def fig_2_1():
    """圖 2-1　SA-2020-1：三個平移量鎖成一個 Δ"""
    S = SVG(880, 370)
    S.text(440, 24, 'SA-2020-1：三個「不能動」把位移鎖成一個 Δ', 15, PUR_D, bold=True)
    S.wall(88, 110, 26, side=-1)
    S.wall(522, 266, 60, side=1, w=1.5)
    S.circle(516, 259, 5, '#fff', SUP, 1.8)
    S.circle(516, 273, 5, '#fff', SUP, 1.8)
    S.line(90, 110, 298, 110, INK, 5)
    S.line(298, 110, 506, 266, INK, 5)
    S.circle(298, 110, 4.5, '#fff', INK, 2)
    S.circle(506, 266, 4.5, '#fff', INK, 2)
    S.text(82, 96, 'a', 14, BLU_D, an='end', bold=True)
    S.text(298, 96, 'b', 14, BLU_D, bold=True)
    S.text(502, 252, 'c', 14, BLU_D, an='end', bold=True)
    S.arrow(402, 132, 402, 182, RED, 3, head=10)
    S.text(408, 144, '68 kN', 13, RED, an='start', bold=True)
    S.text(194, 98, '4 m（水平）', 12, MUT)
    S.text(472, 174, '水平 4 m、垂直 3 m', 12, MUT)
    S.text(472, 190, '（斜長 5 m）', 12, MUT)
    S.line(90, 110, 298, 156.8, ORG, 3, dash='8 5')
    S.line(298, 156.8, 506, 312.8, GRN, 3, dash='8 5')
    S.arrow(298, 116, 298, 156.8, ORG, 2.2, head=8.2)
    S.text(306, 139.4, 'Δ', 13, ORG, an='start', bold=True)
    S.arrow(480, 268, 480, 312.8, ORG, 2.2, head=8.2)
    S.text(460, 297.4, 'Δ', 13, ORG, an='start', bold=True)
    S.arc(90, 110, 100, 0, 13, 1, PUR, 2)
    S.text(150, 162, 'ψab = Δ/4', 13, PUR, an='start', bold=True)
    S.text(372, 268.8, 'bc 平移：ψbc = 0', 13, GRN, bold=True)
    S.rect(560, 52, 300, 276, '#e3f2fd', '#90caf9', 1.4, rx=9)
    S.text(710, 76, '鎖定位移的三個條件', 13.5, BLU_D, bold=True)
    S.text(576, 102, '① ab 水平且不伸縮', 12.5, INK, an='start')
    S.text(590, 121, '⟹ ub = 0', 12, MUT, an='start')
    S.text(576, 142, '② c 貼垂直牆的滾支承', 12.5, INK, an='start')
    S.text(590, 161, '⟹ uc = 0（可上下滑、可轉）', 12, MUT, an='start')
    S.text(576, 182, '③ bc 不伸縮且兩端 u = 0', 12.5, INK, an='start')
    S.text(590, 201, '⟹ vb = vc = Δ', 12, MUT, an='start')
    S.text(576, 222, '結果：只剩一個側移 Δ', 12.5, PUR_D, an='start', bold=True)
    S.text(576, 244, 'ab：a 不動、b 下沉 Δ', 12.5, INK, an='start')
    S.text(590, 263, '⟹ ψab = +Δ/4（順時針）', 12, RED_D, an='start', bold=True)
    S.text(576, 284, 'bc：兩端同沉 Δ', 12.5, INK, an='start')
    S.text(590, 303, '⟹ ψbc = 0（斜桿也不轉）', 12, RED_D, an='start', bold=True)
    S.text(300, 352, '虛線＝側移機構（誇大比例）：橘＝弦有轉、綠＝純平移', 12, MUT)
    return S.render()


def fig_3_1():
    """圖 3-1　修正 FEM 的物理過程"""
    S = SVG(900, 300)
    S.text(450, 24, '修正 FEM＝「先鎖住，再把遠端放掉，傳一半回來」', 15, PUR_D, bold=True)
    S.text(150, 58, '① 鎖住：兩端固定', 13.5, BLU_D, bold=True)
    S.line(50, 150, 250, 150, INK, 5)
    S.wall(48, 150, 22, side=-1)
    S.wall(252, 150, 22, side=1)
    S.udl(58, 242, 108, 143, n=9, w=1.6, head=6.3)
    S.line(50, 106, 250, 106, MUT, 1.6)
    S.text(150, 98, 'w', 13, MUT, bold=True)
    S.arc(54, 150, 20, -20, 120, -1, RED, 2.3, head=8.1)
    S.text(56, 200, '−wL²/12', 13, RED, bold=True)
    S.arc(246, 150, 20, 20, -120, 1, RED, 2.3, head=8.1)
    S.text(244, 200, '+wL²/12', 13, RED, bold=True)
    S.text(310, 155, '＋', 22, PUR_D, bold=True)
    S.text(450, 58, '② 放開 B：施加 −M^F_BA', 13.5, BLU_D, bold=True)
    S.line(350, 150, 550, 150, INK, 5)
    S.wall(348, 150, 22, side=-1)
    S.pin(550, 153)
    S.arc(546, 149.9, 22, 160, -60, -1, ORG, 2.3, head=8.1)
    S.text(544, 200, '−wL²/12', 13, ORG, bold=True)
    S.arc(354, 150, 20, -20, 120, -1, ORG, 2.3, head=8.1)
    S.text(356, 200, '−wL²/24', 13, ORG, bold=True)
    S.arrow(510, 124, 400, 124, PUR, 1.8, head=7.3)
    S.text(450, 118, '傳遞 × 1/2', 12, PUR, bold=True)
    S.text(610, 155, '＝', 22, PUR_D, bold=True)
    S.text(750, 58, '③ 疊加結果：B 端 = 0', 13.5, BLU_D, bold=True)
    S.line(650, 150, 850, 150, INK, 5)
    S.wall(648, 150, 22, side=-1)
    S.pin(850, 153)
    S.udl(658, 842, 108, 143, n=9, w=1.6, head=6.3)
    S.line(650, 106, 850, 106, MUT, 1.6)
    S.text(750, 98, 'w', 13, MUT, bold=True)
    S.arc(654, 150, 22, -20, 120, -1, RED, 2.3, head=8.1)
    S.text(656, 200, '−wL²/8', 13, RED, bold=True)
    S.text(844, 200, '0', 13, RED, bold=True)
    S.rect(30, 224, 840, 62, PUR_L, '#ce93d8', 1.4, rx=9)
    S.text(450, 248, 'M̄^F_AB = M^F_AB − ½·M^F_BA = −wL²/12 − ½(+wL²/12) = −wL²/8', 13.5, PUR_D, bold=True)
    S.text(450, 272, '修正後近端變大（1/12 → 1/8）：遠端不再分擔，載重效應全推回近端', 12.5, INK)
    return S.render()


def fig_4_1():
    """圖 4-1　側移方程的兩條路：層剪力與虛功"""
    S = SVG(900, 400)
    S.text(450, 24, '側移方程的兩條路（以 SA-2024-4 門型剛架為例：P 向右、柱高 h）', 15, PUR_D, bold=True)
    S.line(450, 42, 450, 392, DIV, 2, dash='7 5')
    S.text(225, 64, '路 A｜層剪力：切開柱、對柱取矩', 14, ORG_D, bold=True)
    S.line(170, 104, 170, 262, INK, 6)
    S.arc(170, 104, 22, 130, -120, -1, RED, 2.3, head=8.1)
    S.text(200, 90, 'M_BA（實際為負＝逆時針）', 12, RED, an='start')
    S.arc(170, 262, 22, 130, -120, -1, RED, 2.3, head=8.1)
    S.text(200, 286, 'M_AB（實際為負＝逆時針）', 12, RED, an='start')
    S.arrow(164, 262, 110, 262, BLU, 3, head=9.1)
    S.text(106, 252, 'V_A', 13, BLU, an='end', bold=True)
    S.arrow(176, 104, 230, 104, BLU, 3, head=9.1)
    S.text(236, 124, 'V_A', 13, BLU, an='start', bold=True)
    S.text(140, 188, 'h', 13, MUT, an='end', bold=True)
    S.text(225, 320, '對柱頂取矩：V_A·h + M_AB + M_BA = 0', 12.5, INK)
    S.text(225, 344, '⟹ V_A = −(M_AB + M_BA) / h\u3000（順時針約定）', 13, RED_D, bold=True)
    S.text(225, 368, '再寫 V_A + V_D = P。柱上有跨內載重時 V 要另推', 12, MUT)
    S.text(675, 64, '路 B｜虛功：給一個側移機構 δΔ', 14, GRN, bold=True)
    S.line(615, 280, 615, 130, GHOST, 3, dash='6 5')
    S.line(615, 130, 725, 130, GHOST, 3, dash='6 5')
    S.line(725, 280, 725, 130, GHOST, 3, dash='6 5')
    S.line(615, 280, 661, 130, GRN, 4)
    S.line(661, 130, 771, 130, GRN, 4)
    S.line(725, 280, 771, 130, GRN, 4)
    S.circle(615, 280, 5, '#fff', GRN_D, 2)
    S.circle(725, 280, 5, '#fff', GRN_D, 2)
    S.circle(661, 130, 5, '#fff', GRN_D, 2)
    S.circle(771, 130, 5, '#fff', GRN_D, 2)
    S.ground(615, 286, 18)
    S.ground(725, 286, 18)
    S.arrow(555, 130, 609, 130, RED, 3, head=10)
    S.text(549, 135, 'P', 14, RED, an='end', bold=True)
    S.arrow(615, 114, 661, 114, ORG, 2, head=7.3)
    S.text(638, 106, 'δΔ', 12, ORG, bold=True)
    S.arc(615, 280, 80, -90, -73, 1, PUR, 2)
    S.text(639, 194, 'δψ', 12.5, PUR, an='start', bold=True)
    S.text(765, 205, '節點改成鉸', 12, MUT, an='start')
    S.text(765, 223, '只剩剛體運動', 12, MUT, an='start')
    S.text(675, 320, '外力作功 P·δΔ ＋ 桿端彎矩作功 Σ(M_ij+M_ji)·δψ_ij = 0', 12.5, INK)
    S.text(675, 344, '⟹ Σ(M_ij + M_ji)·ψ_ij = −Σ P·δ\u3000（同除 δ）', 13, GRN_D, bold=True)
    S.text(675, 368, '本例：(M_AB+M_BA+M_CD+M_DC)/h = −P，與路 A 完全相同', 12, MUT)
    return S.render()


def fig_4_2():
    """圖 4-2　SA-2024-4：變形曲線與彎矩圖"""
    S = SVG(900, 380)
    # 柱高 2L、2EI；梁長 L、EI（題目尺寸），EI = P = L = 1；L 畫成 120 px
    r = portal(h=2, lb=1, ec=2, eb=1, p=1)
    check(r['sway'], 5 / 21); check(r['mbot'], -4 / 7); check(r['mtop'], -3 / 7)
    amp = 45.7 / r['sway']                       # 變形放大：柱頂側移畫成 45.7 px
    D, t = amp * r['sway'], amp * r['tb'] / 120
    mb, mt = 48 * abs(r['mbot']), 48 * abs(r['mtop'])   # 彎矩圖比例 48 px / PL
    S.text(450, 24, 'SA-2024-4 解出來的樣子：反對稱變形（左）與彎矩圖（右，單位 PL）', 15, PUR_D, bold=True)
    S.line(450, 42, 450, 372, DIV, 2, dash='7 5')
    S.line(165, 330, 165, 90, GHOST, 3, dash='6 5')
    S.member((165, 330), (165, 90), BLU, d1=(D, 0), th1=t)
    S.line(165, 90, 285, 90, GHOST, 3, dash='6 5')
    S.member((165, 90), (285, 90), BLU, d0=(D, 0), d1=(D, 0), th0=t, th1=t)
    S.line(285, 90, 285, 330, GHOST, 3, dash='6 5')
    S.member((285, 90), (285, 330), BLU, d0=(D, 0), th0=t)
    S.ground(165, 333, 20)
    S.ground(285, 333, 20)
    S.arrow(103, 90, 157, 90, RED, 3, head=10)
    S.text(97, 95, 'P', 14, RED, an='end', bold=True)
    S.text(131, 334, 'A', 13, BLU_D, bold=True)
    S.text(151, 80, 'B', 13, BLU_D, bold=True)
    S.text(299, 80, 'C', 13, BLU_D, bold=True)
    S.text(319, 334, 'D', 13, BLU_D, bold=True)
    S.text(270.7, 66, 'Δ_B = 5PL³/21EI →', 12.5, ORG, bold=True)
    S.text(225, 362, '兩柱變形完全相同（不是鏡像）：θB = θC', 12.5, INK)
    S.line(615, 330, 615, 90, INK, 3)
    S.line(615, 90, 735, 90, INK, 3)
    S.line(735, 90, 735, 330, INK, 3)
    S.ground(615, 333, 20)
    S.ground(735, 333, 20)
    S.poly([(615, 330), (615 - mb, 330), (615 + mt, 90), (615, 90)], PUR_L, PUR, 1.6)
    S.poly([(615, 90), (615, 90 + mt), (735, 90 - mt), (735, 90)], PUR_L, PUR, 1.6)
    S.poly([(735, 90), (735 + mt, 90), (735 - mb, 330), (735, 330)], PUR_L, PUR, 1.6)
    S.text(581.6, 334, '4/7', 12.5, PUR, an='end', bold=True)
    S.text(701.6, 334, '4/7', 12.5, PUR, an='end', bold=True)
    S.text(641, 116.6, '3/7', 12.5, PUR, an='start', bold=True)
    S.text(727, 65.4, '3/7', 12.5, PUR, an='end', bold=True)
    S.text(675, 362, '柱底 4/7 > 柱頂 3/7：柱頂要和梁分攤節點彎矩', 12.5, INK)
    return S.render()


def fig_5_1():
    """圖 5-1　四種 ψ，一個定義"""
    S = SVG(900, 400)
    S.text(112, 28, '① 柱的水平側移', 13.5, BLU_D, bold=True)
    S.text(337, 28, '② 水平桿的垂直位移', 13.5, BLU_D, bold=True)
    S.text(562, 28, '③ 兩端同量平移', 13.5, BLU_D, bold=True)
    S.text(787, 28, '④ 位移平行桿軸', 13.5, BLU_D, bold=True)
    S.line(225, 40, 225, 214, GHOST, 1.5, dash='4 4')
    S.line(450, 40, 450, 214, GHOST, 1.5, dash='4 4')
    S.line(675, 40, 675, 214, GHOST, 1.5, dash='4 4')
    S.line(82, 170, 82, 60, GHOST, 3, dash='6 5')
    S.ground(82, 173, 18)
    S.line(82, 170, 116, 60, MUT, 1.6, dash='6 4')
    S.member((82, 170), (82, 60), BLU, d1=(34, 0))
    S.arrow(82, 48, 116, 48, ORG, 2, head=7.3)
    S.text(99, 40, 'Δ', 12, ORG, bold=True)
    S.arc(82, 170, 70, -90, -73, 1, PUR, 2)
    S.text(112, 94, 'ψ', 13, PUR, an='start', bold=True)
    S.text(112, 196, '頂右移 ⟹ 弦順時針，ψ = +Δ/L', 11.5, INK)
    S.line(252, 85, 422, 85, GHOST, 3, dash='6 5')
    S.wall(250, 85, 18, side=-1)
    S.line(252, 85, 422, 119, MUT, 1.6, dash='6 4')
    S.member((252, 85), (422, 85), BLU, d1=(0, 34), th1=0.15)
    S.circle(422, 119, 4.5, '#fff', INK, 2)
    S.arrow(440, 85, 440, 119, ORG, 2, head=7.3)
    S.text(446, 107, 'Δ', 12, ORG, an='start', bold=True)
    S.arc(252, 85, 110, 0, 11, 1, PUR, 2)
    S.text(368, 101, 'ψ', 13, PUR, an='start', bold=True)
    S.text(337, 196, '右端下沉 ⟹ ψ = +Δ/L（同一個定義）', 11.5, INK)
    S.line(482, 70, 622, 130, GHOST, 3, dash='6 5')
    S.line(482, 104, 622, 164, GRN, 4)
    S.circle(482, 104, 4.5, '#fff', GRN, 2)
    S.circle(622, 164, 4.5, '#fff', GRN, 2)
    S.arrow(468, 70, 468, 104, ORG, 2, head=7.3)
    S.arrow(636, 130, 636, 164, ORG, 2, head=7.3)
    S.text(462, 92, 'Δ', 12, ORG, an='end', bold=True)
    S.text(642, 152, 'Δ', 12, ORG, an='start', bold=True)
    S.text(562, 196, '相對位移 = 0 ⟹ ψ = 0（斜桿也一樣）', 11.5, GRN_D, bold=True)
    S.line(767, 48, 767, 148, GHOST, 7, cap='butt')
    S.text(755, 96, '原位', 11, MUT, an='end')
    S.line(767, 82, 767, 182, GRN, 3.5)
    S.circle(767, 82, 4.5, '#fff', GRN, 2)
    S.circle(767, 182, 4.5, '#fff', GRN, 2)
    S.arrow(783, 48, 783, 82, ORG, 2, head=7.3)
    S.arrow(783, 140, 783, 174, ORG, 2, head=7.3)
    S.text(795, 74, '兩端都沿軸向', 11, ORG, an='start')
    S.text(795, 90, '下移同一個 Δ', 11, ORG, an='start')
    S.text(787, 196, '平行桿軸的分量只造成軸向位移', 11.5, GRN_D, bold=True)
    S.text(562, 214, 'SA-2020-1 的 bc 桿', 11, MUT)
    S.text(787, 214, 'SA-2005-2 的 BD 垂直桿', 11, MUT)
    S.text(337, 214, 'SA-2005-2、SA-2020-1 的 ab', 11, MUT)
    S.text(112, 214, '大家都會的那一種', 11, MUT)
    S.rect(30, 234, 840, 152, '#e3f2fd', '#90caf9', 1.4, rx=9)
    S.text(450, 260, '判斷 ψ 的三步（永遠適用）', 14, BLU_D, bold=True)
    S.text(56, 288, '① 用「桿長不變」把各節點位移連動出來，畫出每根桿兩端的新位置', 12.5, INK, an='start')
    S.text(56, 314, '② 取兩端位移的「差」，只保留垂直於原桿軸的分量 → 這才是 Δ', 12.5, INK, an='start')
    S.text(56, 340, '③ ψ = Δ/L；弦往順時針轉為正、逆時針為負（與 θ、M 同一套約定）', 12.5, INK, an='start')
    S.text(56, 368, '藍＝彈性曲線，灰虛線＝弦。① ② 的弦有轉；③ ④ 有位移、弦卻沒轉。', 12, PUR, an='start')
    return S.render()


def fig_5_2():
    """圖 5-2　SA-2014-3：斜桿把側移翻成上抬"""
    S = SVG(900, 440)
    S.text(450, 24, 'SA-2014-3：斜桿 DE 把 B 的水平側移「翻譯」成 D 的上抬', 15, PUR_D, bold=True)
    S.line(170, 75, 170, 215, INK, 4.5)
    S.line(170, 215, 170, 355, INK, 4.5)
    S.line(170, 215, 291.2, 215, INK, 4.5)
    S.line(291.2, 215, 412.5, 285, INK, 4.5)
    S.ground(170, 72, 20, up=True)
    S.ground(170, 358, 20)
    S.ground(412.5, 288, 20)
    S.circle(170, 215, 4.5, '#fff', INK, 2)
    S.circle(291.2, 215, 4.5, '#fff', INK, 2)
    S.text(186, 81, 'A', 14, BLU_D, bold=True)
    S.text(156, 207, 'B', 14, BLU_D, bold=True)
    S.text(186, 361, 'C', 14, BLU_D, bold=True)
    S.text(295.2, 203, 'D', 14, BLU_D, bold=True)
    S.text(438.5, 289, 'E', 14, BLU_D, bold=True)
    S.arrow(110, 215, 162, 215, RED, 3, head=10)
    S.text(106, 207, 'P = 66 kN', 12.5, RED, an='end', bold=True)
    S.line(170, 75, 190.1, 215, ORG, 2.6, dash='7 5')
    S.line(190.1, 215, 170, 355, ORG, 2.6, dash='7 5')
    S.line(190.1, 215, 311.4, 180.1, PUR, 2.6, dash='7 5')
    S.line(311.4, 180.1, 412.5, 285, GRN, 2.6, dash='7 5')
    S.arrow(291.2, 215, 311.4, 180.1, RED_D, 2.6, head=9.1)
    S.line(291.2, 215, 311.4, 215, ORG_D, 1.6, dash='3 3')
    S.line(311.4, 215, 311.4, 180.1, ORG_D, 1.6, dash='3 3')
    S.text(301.3, 231, 'Δ', 12, ORG_D, bold=True)
    S.text(317.4, 201.6, '√3Δ', 12, ORG_D, an='start', bold=True)
    S.text(303.4, 172.1, '2Δ', 12.5, RED_D, an='end', bold=True)
    S.pl([(301.6, 221), (307.6, 210.6), (297.2, 204.6)], RED_D, 1.4)
    S.text(280.2, 265.8, 'L = 8 m', 11.5, MUT, an='start')
    S.text(230.6, 233, '√3L/2', 11.5, MUT)
    S.rect(520, 56, 350, 338, '#fff', GHOST, 1.4, rx=9)
    S.text(695, 80, '設 B 右移 Δ，R = Δ/L（順時針為正）', 13, BLU_D, bold=True)
    S.text(540, 108, '桿', 12, MUT, an='start', bold=True)
    S.text(580, 108, '兩端相對位移', 12, MUT, an='start', bold=True)
    S.text(800, 108, 'ψ', 12, MUT, bold=True)
    S.text(540, 136, 'AB', 13, ORG, an='start', bold=True)
    S.text(580, 136, 'A 在上、B 右移', 12, INK, an='start')
    S.text(580, 154, '−Δ/L', 11.5, MUT, an='start')
    S.text(800, 144, '−R', 14, ORG, bold=True)
    S.line(534, 164, 858, 164, '#eceff1', 1)
    S.text(540, 186, 'BC', 13, ORG, an='start', bold=True)
    S.text(580, 186, 'C 在下、B 右移', 12, INK, an='start')
    S.text(580, 204, '+Δ/L', 11.5, MUT, an='start')
    S.text(800, 194, '+R', 14, ORG, bold=True)
    S.line(534, 214, 858, 214, '#eceff1', 1)
    S.text(540, 236, 'BD', 13, PUR, an='start', bold=True)
    S.text(580, 236, 'D 相對 B 上抬 √3Δ', 12, INK, an='start')
    S.text(580, 254, '−√3Δ/(√3L/2)', 11.5, MUT, an='start')
    S.text(800, 244, '−2R', 14, PUR, bold=True)
    S.line(534, 264, 858, 264, '#eceff1', 1)
    S.text(540, 286, 'DE', 13, GRN, an='start', bold=True)
    S.text(580, 286, 'D 位移 2Δ ⊥ DE', 12, INK, an='start')
    S.text(580, 304, '+2Δ/L', 11.5, MUT, an='start')
    S.text(800, 294, '+2R', 14, GRN, bold=True)
    S.line(534, 314, 858, 314, '#eceff1', 1)
    S.text(536, 342, 'DE 長度不變 ⟹ D 的位移必須 ⊥ DE：', 12, INK, an='start', bold=True)
    S.text(536, 362, '(Δ, v)·(√3, −1) = 0 ⟹ v = √3Δ（向上）', 12, RED_D, an='start')
    S.text(536, 382, 'BD 水平不伸縮 ⟹ D 的水平位移 = Δ', 12, INK, an='start')
    S.text(300, 425, '虛線＝側移機構（誇大）。若以為 D 只水平右移，DE 會被拉長 —— 違反「不計軸向變形」', 12, MUT)
    return S.render()


def fig_6_1():
    """圖 6-1　對稱與反對稱載重的轉角關係"""
    S = SVG(900, 450)
    # 圖說所示比例：柱、梁同 EI，Lb = 1.4 h；h 畫成 150 px
    s, a = portal(h=1, lb=1.4, w=1), portal(h=1, lb=1.4, p=1)
    check(s['tb'], -s['tc']); check(s['sway'], 0); check(a['tb'], a['tc'])
    ks = 0.1814 / s['tb']                        # 放大倍率：對稱 θB 畫成 0.1814 rad
    ts, qs = ks * s['tb'], ks * 150
    ka = 8.8 / a['sway']                         # 放大倍率：反對稱側移畫成 8.8 px
    D, ta = ka * a['sway'], ka * a['tb'] / 150
    S.text(450, 24, '同一個對稱門型剛架，兩種載重給出兩種轉角關係（變形由勁度法實算、誇大顯示）', 15, PUR_D, bold=True)
    S.line(450, 42, 450, 442, DIV, 2, dash='7 5')
    S.text(225, 64, '對稱載重（梁上均佈 w）', 14.5, GRN, bold=True)
    S.text(675, 64, '反對稱載重（節點側向力 P）', 14.5, RED, bold=True)
    S.line(110, 285, 110, 135, GHOST, 3, dash='6 5')
    S.member((110, 285), (110, 135), GRN, th1=ts)
    S.line(110, 135, 320, 135, GHOST, 3, dash='6 5')
    S.member((110, 135), (320, 135), GRN, th0=ts, th1=-ts, q=qs)
    S.line(320, 135, 320, 285, GHOST, 3, dash='6 5')
    S.member((320, 135), (320, 285), GRN, th0=-ts)
    S.ground(110, 288, 18)
    S.ground(320, 288, 18)
    S.line(215, 87.5, 215, 297, PUR, 1.4, dash='7 5')
    S.text(221, 294, '對稱軸', 11, PUR, an='start')
    S.udl(122, 308, 102, 127.5, n=8, w=1.4, head=5.4)
    S.text(215, 88, 'w', 13, MUT, bold=True)
    S.arc(110, 135, 20, -160, 40, 1, BLU, 2.2, head=8.2)
    S.arc(320, 135, 20, -20, 140, -1, BLU, 2.2, head=8.2)
    S.text(106, 107, 'θB', 12.5, BLU, bold=True)
    S.text(324, 107, 'θC', 12.5, BLU, bold=True)
    S.text(225, 330, 'θB 順時針、θC 逆時針 ⟹ θC = −θB', 13, GRN_D, bold=True)
    S.text(225, 354, 'M_BC = (2EI/Lb)(2θB + θC) = (2EI/Lb)·θB', 12.5, INK)
    S.text(225, 378, '跨對稱軸的梁有效勁度 2EI/Lb（4EI/L 的一半）', 12.5, GRN_D, bold=True)
    S.text(225, 402, 'Δ = 0：對稱結構不會歪向一邊', 12.5, MUT)
    S.text(225, 428, 'SA-2020-2', 12, GRN_D, bold=True)
    S.line(560, 285, 560, 135, GHOST, 3, dash='6 5')
    S.member((560, 285), (560, 135), RED, d1=(D, 0), th1=ta)
    S.line(560, 135, 770, 135, GHOST, 3, dash='6 5')
    S.member((560, 135), (770, 135), RED, d0=(D, 0), d1=(D, 0), th0=ta, th1=ta)
    S.line(770, 135, 770, 285, GHOST, 3, dash='6 5')
    S.member((770, 135), (770, 285), RED, d0=(D, 0), th0=ta)
    S.ground(560, 288, 18)
    S.ground(770, 288, 18)
    S.line(665, 87.5, 665, 297, PUR, 1.4, dash='7 5')
    S.text(671, 294, '對稱軸', 11, PUR, an='start')
    S.arrow(508.8, 135, 560.8, 135, RED, 3, head=10)
    S.text(504.8, 140, 'P', 14, RED, an='end', bold=True)
    S.arc(569, 135, 20, -160, 40, 1, BLU, 2.2, head=8.1)
    S.arc(779, 135, 20, -160, 40, 1, BLU, 2.2, head=8.1)
    S.text(564.8, 107, 'θB', 12.5, BLU, bold=True)
    S.text(782.8, 107, 'θC', 12.5, BLU, bold=True)
    S.text(675, 330, 'θB、θC 同為順時針 ⟹ θC = +θB', 13, RED_D, bold=True)
    S.text(675, 354, 'M_BC = (2EI/Lb)(2θB + θC) = (6EI/Lb)·θB', 12.5, INK)
    S.text(675, 378, '跨對稱軸的梁有效勁度 6EI/Lb（4EI/L 的 1.5 倍）', 12.5, RED_D, bold=True)
    S.text(675, 402, 'Δ ≠ 0，兩柱均分層剪力', 12.5, MUT)
    S.text(675, 428, 'SA-2002-4、2009-3、2021-2', 12, RED_D, bold=True)
    return S.render()


def fig_7_1():
    """圖 7-1　遠端固定與遠端鉸接"""
    S = SVG(900, 300)
    S.text(450, 24, '同樣讓近端轉 θA：遠端固定 vs 遠端鉸接', 15, PUR_D, bold=True)
    S.line(450, 42, 450, 292, DIV, 2, dash='7 5')
    S.line(70, 110, 350, 110, GHOST, 3, dash='6 5')
    S.member((70, 110), (350, 110), BLU, th0=0.36)
    S.wall(68, 110, 20, side=-1)
    S.wall(352, 110, 20, side=1)
    S.arc(74, 110, 18, -160, 60, 1, RED, 2.3, head=8.1)
    S.text(210, 64, '遠端固定', 14, BLU_D, bold=True)
    S.text(74, 82, '4EI/L·θA', 12.5, RED, bold=True)
    S.arc(346, 110, 18, 20, -120, 1, RED, 2.3, head=8.1)
    S.text(346, 82, '2EI/L·θA', 12.5, RED, bold=True)
    S.text(210, 200, '遠端提供轉動約束，近端較硬', 12.5, INK)
    S.text(210, 226, '勁度 4EI/L，傳遞係數 1/2', 13, RED_D, bold=True)
    S.line(520, 110, 800, 110, GHOST, 3, dash='6 5')
    S.member((520, 110), (800, 110), BLU, th0=0.36, th1=-0.36 / 2)
    S.wall(518, 110, 20, side=-1)
    S.pin(800, 112)
    S.arc(524, 110, 18, -160, 60, 1, RED, 2.3, head=8.1)
    S.text(660, 64, '遠端鉸接（M_BA = 0）', 14, BLU_D, bold=True)
    S.text(524, 82, '3EI/L·θA', 12.5, RED, bold=True)
    S.line(800, 110, 731.1, 122.5, ORG, 2)
    S.arc(800, 110, 56, -180, 170, -1, ORG, 1.8)
    S.text(738, 86, 'θB = −θA/2', 12.5, ORG, an='end', bold=True)
    S.text(806, 82, '0', 13, RED, bold=True)
    S.text(660, 200, '遠端自由轉了（θB = −θA/2），只是不傳彎矩', 12.5, INK)
    S.text(660, 226, '勁度 3EI/L（降 25%），傳遞係數 0', 13, RED_D, bold=True)
    S.text(450, 272, '由 M_BA = (2EI/L)(2θB + θA) = 0 ⟹ θB = −θA/2，代回 M_AB = (2EI/L)(2θA − θA/2) = 3EI/L·θA', 12.5, PUR, bold=True)
    return S.render()


def fig_7_2():
    """圖 7-2　SA-2006-4：短柱效應"""
    S = SVG(900, 340)
    D = 20.2
    rm, rv = (3 / 2) ** 2, (3 / 2) ** 3          # 短柱 2 m、長柱 3 m：M ∝ 1/L²、V ∝ 1/L³
    S.text(450, 24, 'SA-2006-4：同一個 Δ，短柱吃掉不成比例的剪力', 15, PUR_D, bold=True)
    S.rect(384, 235, 282, 27, GHOST, SUP, 1.5, rx=0)
    S.text(525, 257, '剛性矮牆（1 m）', 12, INK)
    S.line(93, 262, 687, 262, SUP, 3)
    S.hatch(93, 262, -7, 8, step=(10, 0), n=60, c=SUP, w=1.3)
    S.line(120, 181, 660, 181, GHOST, 7, dash='8 5', cap='butt')
    S.line(140.2, 181, 680.2, 181, INK, 9, cap='butt')
    S.text(390, 167, '剛性梁 I = ∞', 12.5, INK, bold=True)
    S.line(120, 262, 120, 181, GHOST, 3, dash='6 5')
    S.member((120, 262), (120, 181), BLU, d1=(D, 0))
    S.line(255, 262, 255, 181, GHOST, 3, dash='6 5')
    S.member((255, 262), (255, 181), BLU, d1=(D, 0))
    S.line(390, 235, 390, 181, GHOST, 3, dash='6 5')
    S.member((390, 235), (390, 181), RED, d1=(D, 0))
    S.line(525, 235, 525, 181, GHOST, 3, dash='6 5')
    S.member((525, 235), (525, 181), RED, d1=(D, 0))
    S.line(660, 235, 660, 181, GHOST, 3, dash='6 5')
    S.member((660, 235), (660, 181), RED, d1=(D, 0))
    S.arrow(50, 181, 106, 181, RED, 3, head=10)
    S.text(46, 186, '100 kN', 12.5, RED, an='end', bold=True)
    S.text(187.5, 221.5, '長柱 3 m', 12.5, BLU, bold=True)
    S.text(457.5, 210.7, '短柱 2 m', 12.5, RED, bold=True)
    S.arrow(680, 159, 700.2, 159, ORG, 2, head=7.2)
    S.text(686, 151, 'Δ', 12.5, ORG, an='start', bold=True)
    S.text(390, 292, '兩端 θ = 0 ⟹ M = 6EIΔ/L²、V = 12EIΔ/L³（S 形，反曲點在柱中）', 12.5, INK)
    S.text(790, 52, '短柱 ÷ 長柱', 13, PUR_D, bold=True)
    S.rect(738, 212, 13, 50, BLU, 'none', 1, rx=0)
    S.rect(753, 262 - 50 * rm, 13, 50 * rm, RED, 'none', 1, rx=0)
    S.text(752, 280, '彎矩', 12, INK, bold=True)
    S.text(754, 141.5, '9/4', 12.5, RED_D, bold=True)
    S.rect(814, 212, 13, 50, BLU, 'none', 1, rx=0)
    S.rect(829, 262 - 50 * rv, 13, 50 * rv, RED, 'none', 1, rx=0)
    S.text(828, 280, '剪力', 12, INK, bold=True)
    S.text(830, 85, '27/8', 12.5, RED_D, bold=True)
    S.text(790, 302, '藍＝長柱、紅＝短柱', 11, MUT)
    S.text(790, 320, '外力 100 kN 不影響比值', 11, MUT)
    return S.render()


def fig_8_1():
    """圖 8-1　解題決策流程圖"""
    S = SVG(900, 900)
    S.rect(300, 12, 300, 42, PUR, 'none', 1, rx=21)
    S.text(450, 39, '題目指定／適合用傾角變位法', 14, '#fff', bold=True)
    S.arrow(450, 54, 450, 80, INK, 2, head=8.2)
    S.box(240, 82, 420, 98, '#e3f2fd', BLU)
    S.text(450, 104, '① 翻譯邊界條件、數自由度（§2）', 13.5, BLU_D, bold=True)
    S.text(256, 126, '固定端 → θ = 0；剛性構件 → 其上 θ 全為 0', 12, INK, an='start')
    S.text(256, 145, '鉸／滾支承 → M = 0（用 3EI/L 修正式消 θ，不是令 θ = 0）', 12, INK, an='start')
    S.text(256, 164, '框角下方的鉸／滾 → 只解除對地束制，桿間仍剛接', 12, RED, an='start')
    S.arrow(450, 180, 450, 206, INK, 2, head=8.2)
    S.box(240, 208, 420, 98, '#e3f2fd', BLU)
    S.text(450, 230, '② 畫側移機構，算每根桿的 ψ（§5）', 13.5, BLU_D, bold=True)
    S.text(256, 252, '用「桿長不變」連動出各節點位移', 12, INK, an='start')
    S.text(256, 271, 'Δ 只取垂直於桿軸的分量；順時針為正', 12, RED, an='start')
    S.text(256, 290, '純平移或沿軸位移 ⟹ ψ = 0', 12, RED, an='start')
    S.arrow(450, 306, 450, 330, INK, 2, head=8.2)
    S.poly([(450, 332), (670, 384), (450, 436), (230, 384)], PUR_L, PUR, 2)
    S.text(450, 379, '結構（幾何＋勁度）對稱嗎？', 13, PUR_D, bold=True)
    S.text(450, 399, '是的話，載重對稱還是反對稱？', 11.5, PUR_D)
    S.line(230, 384, 140, 384, INK, 2)
    S.arrow(140, 384, 140, 452, INK, 2, head=8.2)
    S.text(222, 374, '對稱載重', 12, GRN, an='end', bold=True)
    S.line(670, 384, 760, 384, INK, 2)
    S.arrow(760, 384, 760, 452, INK, 2, head=8.2)
    S.text(678, 374, '反對稱載重', 12, RED, an='start', bold=True)
    S.box(14, 454, 252, 80, '#e8f5e9', GRN)
    S.text(140, 476, 'θC = −θB、Δ = 0', 13.5, GRN_D, bold=True)
    S.text(30, 498, '跨軸梁有效勁度 2EI/L', 12, INK, an='start')
    S.text(30, 517, '未知量減半，不必列側移方程', 12, INK, an='start')
    S.box(634, 454, 252, 80, '#ffebee', RED)
    S.text(760, 476, 'θC = +θB、Δ ≠ 0', 13.5, RED_D, bold=True)
    S.text(650, 498, '跨軸梁有效勁度 6EI/L', 12, INK, an='start')
    S.text(650, 517, '仍要列側移方程', 12, INK, an='start')
    S.arrow(450, 436, 450, 566, INK, 2, head=8.2)
    S.text(460, 470, '不對稱', 12, MUT, an='start', bold=True)
    S.line(140, 534, 140, 552, INK, 1.6, dash='5 4')
    S.line(140, 552, 436, 552, INK, 1.6, dash='5 4')
    S.line(760, 534, 760, 552, INK, 1.6, dash='5 4')
    S.line(760, 552, 464, 552, INK, 1.6, dash='5 4')
    S.box(240, 568, 420, 98, '#fff', BLU)
    S.text(450, 590, '③ 算 FEM（§3）＋ 寫出所有桿端彎矩式', 13.5, BLU_D, bold=True)
    S.text(256, 612, '節點載重 → FEM = 0，只進側移方程', 12, INK, an='start')
    S.text(256, 631, '遠端鉸接 → 3EI/L(θ − ψ)，FEM 改成 M^F_AB − ½M^F_BA', 12, RED, an='start')
    S.text(256, 650, '剛體檢查：θA = θB = ψ 時 M 必須 = 0', 12, PUR, an='start')
    S.arrow(450, 666, 450, 690, INK, 2, head=8.2)
    S.poly([(450, 691), (640, 736), (450, 781), (260, 736)], '#fff3e0', ORG, 2)
    S.text(450, 731, '有獨立側移嗎？', 13, ORG_D, bold=True)
    S.text(450, 751, '看「無束制的自由度」，不看有無水平力', 11.5, ORG_D)
    S.line(260, 736, 160, 736, INK, 2)
    S.arrow(160, 736, 160, 776, INK, 2, head=8.2)
    S.text(252, 726, '無', 12.5, GRN, an='end', bold=True)
    S.line(640, 736, 744, 736, INK, 2)
    S.arrow(744, 736, 744, 776, INK, 2, head=8.2)
    S.text(648, 726, '有', 12.5, RED, an='start', bold=True)
    S.box(24, 778, 272, 62, '#e8f5e9', GRN)
    S.text(160, 800, '只列節點彎矩平衡', 13.5, GRN_D, bold=True)
    S.text(40, 822, '每個自由 θ 一條 ΣM = 0', 12, INK, an='start')
    S.box(560, 778, 330, 104, '#fff3e0', ORG)
    S.text(725, 800, '每個獨立側移補一條側移方程', 13.5, ORG_D, bold=True)
    S.text(576, 822, '柱無跨內載重、幾何正交 → 層剪力 V = −ΣM/h', 12, INK, an='start')
    S.text(576, 841, '斜桿／非正交／柱有集中力 → 虛功法', 12, RED, an='start')
    S.text(576, 860, 'Σ(M_ij+M_ji)·ψ_ij = −Σ P·δ', 12, GRN_D, an='start')
    S.box(300, 848, 250, 44, '#e3f2fd', BLU)
    S.text(425, 870, '④ 聯立 → 回代 → 繪 BMD → 檢查', 13.5, BLU_D, bold=True)
    S.line(160, 840, 160, 870, INK, 1.8)
    S.arrow(160, 870, 298, 870, INK, 1.8, head=8.2)
    S.line(560, 870, 552, 870, INK, 1.8)
    S.arrow(560, 870, 552, 870, INK, 1.8, head=8.2)
    return S.render()


# ======================= driver =======================
FIGS = {
    '0-1': fig_0_1, '1-1': fig_1_1, '1-2': fig_1_2, '2-1': fig_2_1, '3-1': fig_3_1,
    '4-1': fig_4_1, '4-2': fig_4_2, '5-1': fig_5_1, '5-2': fig_5_2, '6-1': fig_6_1,
    '7-1': fig_7_1, '7-2': fig_7_2, '8-1': fig_8_1,
}


def inject(html):
    for fid, fn in FIGS.items():
        pat = re.compile(r'(<!--FIG:%s-->\s*<div class="fig">\s*)<svg.*?</svg>' % re.escape(fid), re.S)
        svg = fn()
        html, k = pat.subn(lambda m: m.group(1) + svg, html)
        if k != 1:
            raise SystemExit(f'marker FIG:{fid} found {k} times')
    return html


if __name__ == '__main__':
    p = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else
                     pathlib.Path(__file__).resolve().parents[2] / 'lecture-SA-U2-3.html')
    p.write_text(inject(p.read_text(encoding='utf-8')), encoding='utf-8', newline='\n')
    print(f'{p}: {len(FIGS)} figures regenerated')
