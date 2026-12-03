#!/usr/bin/env python3
"""2026-12-03 講義補圖：把「整節沒有圖」的 9 個地方補上程式繪製的向量圖。
所有座標由公式或講義內文的數字算出（assert 對帳），不手填。用法（根目錄）：
    python3 scripts/fixes/lecture_added_figs_2026_12.py
可重跑：以 <!--FIG:id--> … <!--/FIG:id--> 標記就地替換；第一次執行時插在指定錨點之前。"""
import math, re, sys

BLUE, RED, GRN, ORG, PUR, INK, MUT, GRID = '#1565c0', '#c62828', '#2e7d32', '#ef6c00', '#6a1b9a', '#263238', '#607d8b', '#dfe6ea'
FONT = 'font-family="Noto Sans TC,Microsoft JhengHei,sans-serif"'

class S:
    def __init__(s, fid, w, h):
        s.id, s.w, s.h, s.o, s.mk = fid, w, h, [], {}
    def line(s, x1, y1, x2, y2, c=INK, w=1.5, dash=None, arrow=False):
        d = f' stroke-dasharray="{dash}"' if dash else ''
        a = ''
        if arrow:
            mid = s.mk.setdefault(c, f'{s.id}-ar{len(s.mk)}'); a = f' marker-end="url(#{mid})"'
        s.o.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}"{d}{a}/>')
    def poly(s, pts, c=INK, w=2, fill='none', dash=None, op=1):
        d = f' stroke-dasharray="{dash}"' if dash else ''
        p = ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts)
        s.o.append(f'<polyline points="{p}" fill="{fill}" fill-opacity="{op}" stroke="{c}" stroke-width="{w}" stroke-linejoin="round"{d}/>')
    def rect(s, x, y, w, h, fill='none', c='none', sw=1, rx=0, op=1):
        s.o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" fill-opacity="{op}" stroke="{c}" stroke-width="{sw}"/>')
    def dot(s, x, y, r=4.5, c=INK):
        s.o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{c}" stroke="#fff" stroke-width="1.2"/>')
    def t(s, x, y, txt, size=12.5, c=INK, anchor='start', bold=False, rot=None):
        b = ' font-weight="bold"' if bold else ''
        r = f' transform="rotate({rot} {x:.1f} {y:.1f})"' if rot is not None else ''
        s.o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{c}" text-anchor="{anchor}"{b}{r}>{txt}</text>')
    def svg(s):
        defs = '<defs>' + ''.join(f'<marker id="{i}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>' for c, i in s.mk.items()) + '</defs>\n' if s.mk else ''
        return f'<svg viewBox="0 0 {s.w} {s.h}" xmlns="http://www.w3.org/2000/svg" {FONT} role="img">\n' + defs + '\n'.join(s.o) + '\n</svg>'

def sub(a, b): return f'{a}<tspan baseline-shift="sub" font-size="72%">{b}</tspan>'

def axes(g, x0, y0, x1, y1, xt, yt, fx, fy, xl, yl, xfmt='{:g}', yfmt='{:g}'):
    """x0,y0 = 左下原點（像素）；x1,y1 = 右上；xt,yt = 刻度值；fx,fy = 值→像素"""
    for v in xt:
        g.line(fx(v), y0, fx(v), y1, GRID, 1); g.t(fx(v), y0 + 17, xfmt.format(v), 11.5, MUT, 'middle')
    for v in yt:
        g.line(x0, fy(v), x1, fy(v), GRID, 1); g.t(x0 - 8, fy(v) + 4, yfmt.format(v), 11.5, MUT, 'end')
    g.line(x0, y0, x1, y0, INK, 1.4); g.line(x0, y0, x0, y1, INK, 1.4)
    g.t((x0 + x1) / 2, y0 + 38, xl, 12.5, INK, 'middle'); g.t(x0 - 44, (y0 + y1) / 2, yl, 12.5, INK, 'middle', rot=-90)

# ───────────────────────── F1　SD-U1-3 §4：有效模態質量 ─────────────────────────
def fig_sd13():
    m = 1500.0; ph = [(0.62, 1.00), (-1.62, 1.00)]
    L = [m * sum(p) for p in ph]; M = [m * sum(v * v for v in p) for p in ph]
    Gam = [l / mm for l, mm in zip(L, M)]; Me = [l * l / mm for l, mm in zip(L, M)]; rho = [x / (2 * m) * 100 for x in Me]
    assert [round(x) for x in L] == [2430, -930] and round(Gam[0], 3) == 1.170 and round(Gam[1], 3) == -0.171
    assert round(rho[0], 1) == 94.8 and round(rho[1], 1) == 5.3, rho
    g = S('sd13f41', 880, 400)
    g.t(210, 26, '振態與地面運動 {ι} = {1, 1} 像不像 → L', 14, BLUE, 'middle', True)
    g.t(660, 26, '有效模態質量：把 3000 kg 分給兩個模態', 14, BLUE, 'middle', True)
    g.line(440, 44, 440, 380, GRID, 1.2, '5 4')
    yb, y1, y2, sc = 300, 205, 110, 55
    for k, (x0, col, p) in enumerate([(120, GRN, ph[0]), (330, RED, ph[1])]):
        g.line(x0 - 70, yb, x0 + 80, yb, INK, 2)
        for i in range(9): g.line(x0 - 70 + i * 18, yb, x0 - 78 + i * 18, yb + 9, MUT, 1)
        g.line(x0, yb, x0, y2 - 14, GRID, 1.2, '4 3')
        pts = [(x0, yb), (x0 + p[0] * sc, y1), (x0 + p[1] * sc, y2)]
        g.poly(pts, col, 3)
        for (x, y), v in zip(pts[1:], p):
            g.dot(x, y, 7, col)
            g.t(x + (12 if v > 0 else -12), y + 4, f'{v:+.2f}'.replace('+', '+') if k else f'{v:.2f}', 12.5, col, 'start' if v > 0 else 'end', True)
        g.t(x0 + 5, 78, f'第 {k + 1} 振態', 13, col, 'middle', True)
        g.t(x0 + 5, 330, sub('L', k + 1) + f' = 1500({p[0]:+.2f}{p[1]:+.2f}) = {L[k]:.0f} kg'.replace('(+', '('), 12, INK, 'middle')
        g.t(x0 + 5, 349, '兩層同號 → 相加' if k == 0 else '一正一負 → 互相抵銷', 12, col, 'middle', True)
        g.t(x0 + 5, 368, sub('Γ', k + 1) + f' = {Gam[k]:.3f}　' + sub('M', k + 1) + f'* = {Me[k]:.1f} kg', 12, MUT, 'middle')
    # 右：堆疊長條
    bx, bw, by, bh = 480, 360, 150, 54
    w1 = bw * Me[0] / (2 * m); w2 = bw * Me[1] / (2 * m)
    g.rect(bx, by, w1, bh, GRN, GRN, 1, 0, 0.85); g.rect(bx + w1, by, w2, bh, RED, RED, 1, 0, 0.9)
    g.rect(bx, by, bw, bh, 'none', INK, 1.3)
    g.t(bx + w1 / 2, by + 24, sub('M', '1') + f'* = {Me[0]:.1f} kg', 13.5, '#fff', 'middle', True)
    g.t(bx + w1 / 2, by + 43, f'ρ₁ = {rho[0]:.1f}%', 13, '#fff', 'middle', True)
    g.line(bx + w1 + w2 / 2, by + bh, bx + w1 + w2 / 2 - 30, by + bh + 34, RED, 1.2)
    g.t(bx + w1 + w2 / 2 - 34, by + bh + 50, sub('M', '2') + f'* = {Me[1]:.1f} kg（ρ₂ = {rho[1]:.1f}%）', 12.5, RED, 'end', True)
    g.line(bx, by - 14, bx + bw, by - 14, INK, 1.2); g.line(bx, by - 20, bx, by - 8, INK, 1.2); g.line(bx + bw, by - 20, bx + bw, by - 8, INK, 1.2)
    g.t(bx + bw / 2, by - 22, '總質量 Σm = 1500 + 1500 = 3000 kg（長條全長）', 12.5, INK, 'middle')
    x95 = bx + bw * 0.90
    g.line(x95, by - 6, x95, by + bh + 6, PUR, 1.6, '5 3'); g.t(x95 - 4, by + bh + 22, '90% 質量準則', 11.5, PUR, 'end')
    g.t(bx, 300, '・ΣM* 必等於總質量：加起來不是 3000 kg 就回頭找錯', 12.5, INK)
    g.t(bx, 322, '・第 1 振態已過 90% 線 → 只取第 1 振態就夠（低矮規則建築', 12.5, INK)
    g.t(bx + 13, 341, '可用等效靜力法的理由）', 12.5, INK)
    g.t(bx, 363, '・Γ₂ 為負只是相位相反；M₂* = Γ₂L₂ 兩個負號相乘，恆為正', 12.5, INK)
    cap = ('圖 4-1　手算範例的兩個振態（按比例）與有效模態質量。左：第 1 振態兩層同號，\\(L_1\\) 是相加；第 2 振態一正一負，\\(L_2\\) 互相抵銷，所以地震幾乎「看不見」它。'
           '右：\\(M_1^*+M_2^*\\) 填滿 3000 kg 的長條（多出的 ' + f'{sum(Me)-2*m:.1f}' + ' kg 來自 0.62／1.62 的四捨五入）。'
           '<b>這張圖攔的錯：</b>看到 \\(\\Gamma_2&lt;0\\) 就以為第 2 振態是「負貢獻」；以及把 \\(\\rho_n\\) 的分母寫成 \\(M_n\\) 而不是總質量。')
    return g.svg(), cap

# ───────────────────────── F2　SD-U2-3 §1：動能、位能互換 ─────────────────────────
def fig_sd23():
    g = S('sd23f11', 880, 366)
    x0, y0, x1, y1 = 90, 290, 800, 20
    fx = lambda v: x0 + (x1 - x0) * v / (2 * math.pi); fy = lambda v: y0 + (y1 - y0) * v / 1.75
    for v in (0.5, 1.0):
        g.line(x0, fy(v), x1, fy(v), GRID, 1); g.t(x0 - 8, fy(v) + 4, f'{v:g}', 11.5, MUT, 'end')
    for k, lab in enumerate(['0', 'π/2', 'π', '3π/2', '2π']):
        g.line(fx(k * math.pi / 2), y0, fx(k * math.pi / 2), y1, GRID, 1); g.t(fx(k * math.pi / 2), y0 + 17, lab, 11.5, MUT, 'middle')
    g.line(x0, y0, x1, y0, INK, 1.4); g.line(x0, y0, x0, y1, INK, 1.4)
    g.t(x1, y0 + 40, 'ωt（一個週期）；位移 u(x)·sin ωt', 12.5, INK, 'end')
    g.t(x0 - 46, (y0 + y1) / 2, '能量 ÷ 最大值', 12.5, INK, 'middle', rot=-90)
    N = 160; ts = [2 * math.pi * i / N for i in range(N + 1)]
    ke = [(fx(t), fy(math.cos(t) ** 2)) for t in ts]; pe = [(fx(t), fy(math.sin(t) ** 2)) for t in ts]
    assert all(abs(math.cos(t) ** 2 + math.sin(t) ** 2 - 1) < 1e-12 for t in ts)
    g.poly(ke, BLUE, 2.6); g.poly(pe, RED, 2.6)
    g.line(x0, fy(1), x1, fy(1), INK, 1.4, '6 4'); g.t(x1 - 4, fy(1) - 7, '動能＋位能 ＝ 常數（無阻尼）', 12, INK, 'end')
    g.dot(fx(0), fy(1), 5.5, BLUE); g.dot(fx(math.pi / 2), fy(1), 5.5, RED)
    g.line(fx(0), fy(1) - 6, fx(0) + 14, fy(1.36) + 6, BLUE, 1.2)
    g.t(fx(0) + 18, fy(1.52), '通過平衡位置：速度最大', 12, BLUE, 'start', True)
    g.t(fx(0) + 18, fy(1.52) + 18, '全部是動能 ' + sub('T', 'max') + ' = ½ω²∫(w/g)u²dx', 12, BLUE)
    g.line(fx(math.pi / 2), fy(1) - 6, fx(math.pi / 2) + 60, fy(1.36) + 6, RED, 1.2)
    g.t(fx(math.pi / 2) + 64, fy(1.52), '位移最大：速度為零', 12, RED, 'start', True)
    g.t(fx(math.pi / 2) + 64, fy(1.52) + 18, '全部是位能 ' + sub('V', 'max') + ' = ½∫w·u dx', 12, RED)
    g.rect(fx(4.25), fy(1.62), 218, 50, '#f3e5f5', '#ce93d8', 1, 8)
    g.t(fx(4.25) + 109, fy(1.62) + 21, '兩個峰一樣高 ⟹ ' + sub('T', 'max') + ' = ' + sub('V', 'max'), 12.5, PUR, 'middle', True)
    g.t(fx(4.25) + 109, fy(1.62) + 40, '⟹ ω² = g·β／γ', 12.5, PUR, 'middle', True)
    g.line(160, 350, 196, 350, BLUE, 2.6); g.t(202, 354, '動能 ∝ cos²ωt', 12, INK)
    g.line(330, 350, 366, 350, RED, 2.6); g.t(372, 354, '位能（應變能）∝ sin²ωt', 12, INK)
    cap = ('圖 1-1　無阻尼自由振動一個週期內的能量互換（曲線為 \\(\\cos^2\\omega t\\)、\\(\\sin^2\\omega t\\) 取點繪製）。動能與位能輪流到頂、總和不變，所以「動能的峰值＝位能的峰值」，'
           '這一個等式就把 \\(\\omega\\) 解出來了，不必解特徵值。<b>這張圖攔的錯：</b>把同一瞬間的動能與位能相等當成條件 —— 相等的是兩個<b>不同時刻</b>的最大值。')
    return g.svg(), cap

# ───────────────────────── F3　SD-U1-2 §5：單位位移法 ─────────────────────────
def fig_sd12():
    g = S('sd12f51', 880, 400)
    yb, yf1, yf2, d = 310, 215, 120, 46
    def frame(xc, u1, u2, title, colk):
        g.t(xc, 28, title, 14, BLUE, 'middle', True)
        g.line(xc - 105, yb, xc + 105, yb, INK, 2)
        for i in range(12): g.line(xc - 100 + i * 18, yb, xc - 108 + i * 18, yb + 9, MUT, 1)
        for xs in (-60, 60):
            g.line(xc + xs, yb, xc + xs, yf2, GRID, 1.3, '4 3')
            for (ya, yb_, ua, ub) in ((yb, yf1, 0, u1), (yf1, yf2, u1, u2)):
                pts = []
                for i in range(21):
                    s_ = i / 20; pts.append((xc + xs + (ua + (ub - ua) * (3 * s_ ** 2 - 2 * s_ ** 3)) * d, ya + (yb_ - ya) * s_))
                g.poly(pts, colk if ua != ub else MUT, 3 if ua != ub else 2)
        for y, u in ((yf1, u1), (yf2, u2)):
            g.line(xc - 75 + u * d, y, xc + 75 + u * d, y, INK, 5)
        g.t(xc + 82 + u1 * d, yf1 + 30, sub('k', '1') + '（下層）', 11.5, MUT); g.t(xc + 82 + max(u1, u2) * d, yf2 + 50, sub('k', '2') + '（上層）', 11.5, MUT)
    # 左：u1 = 1, u2 = 0
    xa = 215; frame(xa, 1, 0, '① 令 u₁ = 1、u₂ 強迫為 0', ORG)
    g.line(xa + 75, yf1 - 14, xa + 75 + d, yf1 - 14, ORG, 1.6, arrow=True); g.t(xa + 75 + d / 2, yf1 - 20, 'u₁ = 1', 12, ORG, 'middle', True)
    g.line(xa - 160, yf1, xa - 80 + d, yf1, RED, 2.6, arrow=True); g.t(xa - 160, yf1 - 9, sub('K', '11') + ' = ' + sub('k', '1') + ' + ' + sub('k', '2'), 13, RED, 'start', True)
    g.line(xa + 160, yf2, xa + 80, yf2, RED, 2.6, arrow=True); g.t(xa + 163, yf2 - 9, sub('K', '21') + ' = −' + sub('k', '2'), 13, RED, 'end', True)
    g.t(xa, 345, '上下兩層柱都被剪 → 第 1 層要施 k₁ + k₂', 12, INK, 'middle')
    g.t(xa, 364, '頂層想跟著走，要用 k₂ 往回拉才能留在 0', 12, INK, 'middle')
    # 右：u2 = 1, u1 = 0
    xb = 655; frame(xb, 0, 1, '② 令 u₂ = 1、u₁ 強迫為 0', ORG)
    g.line(xb + 75, yf2 - 14, xb + 75 + d, yf2 - 14, ORG, 1.6, arrow=True); g.t(xb + 75 + d / 2, yf2 - 20, 'u₂ = 1', 12, ORG, 'middle', True)
    g.line(xb - 160, yf2, xb - 80 + d, yf2, RED, 2.6, arrow=True); g.t(xb - 160, yf2 - 9, sub('K', '22') + ' = ' + sub('k', '2'), 13, RED, 'start', True)
    g.line(xb + 160, yf1, xb + 80, yf1, RED, 2.6, arrow=True); g.t(xb + 163, yf1 - 9, sub('K', '12') + ' = −' + sub('k', '2'), 13, RED, 'end', True)
    g.t(xb, 345, '只有上層柱被剪 → 頂層要施 k₂', 12, INK, 'middle')
    g.t(xb, 364, '下層柱沒變形；第 1 層被上層柱往右帶，要用 k₂ 拉住', 12, INK, 'middle')
    g.line(440, 44, 440, 372, GRID, 1.2, '5 4')
    g.t(440, 392, '第 1 行 = {k₁ + k₂, −k₂}（左圖）　第 2 行 = {−k₂, k₂}（右圖）　⟹ [K] 對稱、對角項為正', 12.5, PUR, 'middle', True)
    cap = ('圖 5-1　兩層剪力屋架的單位位移法（柱的變形曲線為兩端不轉動的三次式）。橘色是被剪到的柱，灰色是沒有變形的柱；紅色箭頭是「維持這個變位形狀」各自由度所需的外力，也就是 \\([K]\\) 的一整行。'
           '<b>這張圖攔的錯：</b>畫左圖時讓頂層也跟著移動 —— 那樣上層柱不變形，\\(K_{21}\\) 就變成 0、\\(K_{11}\\) 少了 \\(k_2\\)。')
    return g.svg(), cap

# ───────────────────────── F4　SS-U1-2 §6：Cv 三段 ─────────────────────────
def fig_ss12_cv():
    def Cv(x): return 1.0 if x <= 50 else (50 / x if x <= 62 else 3090 / x ** 2)
    assert abs(50 / 62 - 3090 / 62 ** 2) < 0.004           # 兩段在 62 處連續（0.806／0.804）
    g = S('ss12f61', 880, 380)
    x0, y0, x1, y1 = 90, 300, 600, 50
    fx = lambda v: x0 + (x1 - x0) * v / 140; fy = lambda v: y0 + (y1 - y0) * v / 1.2
    axes(g, x0, y0, x1, y1, [0, 20, 40, 60, 80, 100, 120, 140], [0, 0.2, 0.4, 0.6, 0.8, 1.0], fx, fy,
         '(h/t' + '<tspan baseline-shift="sub" font-size="72%">w</tspan>) ÷ √(k' + '<tspan baseline-shift="sub" font-size="72%">v</tspan>/F' + '<tspan baseline-shift="sub" font-size="72%">y</tspan>)　（F' + '<tspan baseline-shift="sub" font-size="72%">y</tspan>：tf/cm²）', sub('C', 'v'))
    g.rect(fx(0), y1, fx(50) - fx(0), y0 - y1, GRN, 'none', 0, 0, 0.07); g.rect(fx(50), y1, fx(62) - fx(50), y0 - y1, ORG, 'none', 0, 0, 0.12); g.rect(fx(62), y1, fx(140) - fx(62), y0 - y1, RED, 'none', 0, 0, 0.06)
    xs = [i * 0.5 for i in range(0, 281)]
    g.poly([(fx(x), fy(Cv(x))) for x in xs], BLUE, 3)
    g.poly([(fx(x), fy(3090 / x ** 2)) for x in xs if 51 <= x <= 62], RED, 1.4, dash='4 3')
    for x, lab, dy, dx, anc in ((50, '(50, 1.00)', -11, -8, 'end'), (62, f'(62, {50/62:.3f})', -4, 10, 'start')):
        g.dot(fx(x), fy(Cv(x)), 5, PUR); g.t(fx(x) + dx, fy(Cv(x)) + dy, lab, 12, PUR, anc, True)
    g.t(fx(22), fy(0.86), '剪力降伏', 12.5, GRN, 'middle', True); g.t(fx(22), fy(0.86) + 17, sub('C', 'v') + ' = 1.0', 12, GRN, 'middle')
    g.t(fx(56), y0 - 26, '非彈性', 11.5, ORG, 'middle', True); g.t(fx(56), y0 - 10, '50／x', 11.5, ORG, 'middle')
    g.t(fx(104), fy(0.62), '彈性剪力挫屈', 12.5, RED, 'middle', True); g.t(fx(104), fy(0.62) + 17, sub('C', 'v') + ' = 3090／x²', 12, RED, 'middle')
    r = math.sqrt(5 / 2.5); r2 = math.sqrt(5 / 3.3)
    g.rect(630, 70, 232, 196, '#f7f9fb', GRID, 1, 10)
    g.t(644, 94, '換成 h/t' + '<tspan baseline-shift="sub" font-size="72%">w</tspan>（無加勁，k' + '<tspan baseline-shift="sub" font-size="72%">v</tspan> = 5）', 12.5, INK, 'start', True)
    g.t(644, 122, 'F' + '<tspan baseline-shift="sub" font-size="72%">y</tspan> = 2.5 tf/cm²', 12, MUT)
    g.t(644, 142, f'　拿滿：h/t' + '<tspan baseline-shift="sub" font-size="72%">w</tspan>' + f' ≤ {50*r:.1f}', 12.5, GRN, 'start', True)
    g.t(644, 162, f'　彈性：h/t' + '<tspan baseline-shift="sub" font-size="72%">w</tspan>' + f' &gt; {62*r:.1f}', 12.5, RED, 'start', True)
    g.t(644, 192, 'F' + '<tspan baseline-shift="sub" font-size="72%">y</tspan> = 3.3 tf/cm²', 12, MUT)
    g.t(644, 212, f'　拿滿：h/t' + '<tspan baseline-shift="sub" font-size="72%">w</tspan>' + f' ≤ {50*r2:.1f}', 12.5, GRN, 'start', True)
    g.t(644, 232, f'　彈性：h/t' + '<tspan baseline-shift="sub" font-size="72%">w</tspan>' + f' &gt; {62*r2:.1f}', 12.5, RED, 'start', True)
    g.t(644, 256, '先算這兩個界限，再看 h/t 落在哪段', 11.5, MUT)
    g.t(345, 26, '腹板剪力強度的三段：降伏平台 → 線性過渡 → 彈性挫屈', 14, BLUE, 'middle', True)
    cap = ('圖 6-1　\\(C_v\\) 對正規化寬厚比的曲線（由三段公式取點；紅虛線是彈性式往左延伸）。兩個轉折點 \\((50,\\ 1.00)\\)、\\((62,\\ 0.806)\\) 都落在曲線上，'
           f'兩段在 62 處相接（50/62 = {50/62:.3f}，3090/62² = {3090/62**2:.3f}）。<b>這張圖攔的錯：</b>把 50、62 直接當成 \\(h/t_w\\) 的界限 —— 它們還要乘 \\(\\sqrt{{k_v/F_y}}\\)（右框）。')
    return g.svg(), cap

# ───────────────────────── F5　SS-U1-2 §5.3：ASD 的 Cb ─────────────────────────
def fig_ss12_cb():
    raw = lambda r: 1.75 + 1.05 * r + 0.3 * r * r
    rs = (-1.05 + math.sqrt(1.05 ** 2 + 4 * 0.3 * 0.55)) / 0.6
    assert abs(raw(-1) - 1.0) < 1e-12 and abs(raw(1) - 3.10) < 1e-12 and abs(raw(rs) - 2.3) < 1e-9
    g = S('ss12f51', 880, 380)
    x0, y0, x1, y1 = 100, 300, 640, 50
    fx = lambda v: x0 + (x1 - x0) * (v + 1) / 2; fy = lambda v: y0 + (y1 - y0) * (v - 0.5) / 3.0
    for v in (-1, -0.5, 0, 0.5, 1):
        g.line(fx(v), y0, fx(v), y1, GRID, 1); g.t(fx(v), y0 + 17, ('0' if v == 0 else f'{v:+g}').replace('-', '−'), 11.5, MUT, 'middle')
    for v in (1.0, 1.5, 2.0, 2.5, 3.0):
        g.line(x0, fy(v), x1, fy(v), GRID, 1); g.t(x0 - 8, fy(v) + 4, f'{v:.1f}', 11.5, MUT, 'end')
    g.line(x0, y0, x1, y0, INK, 1.4); g.line(x0, y0, x0, y1, INK, 1.4)
    g.t((x0 + x1) / 2, y0 + 38, 'M₁/M₂（小 ÷ 大；單曲率為負、雙曲率為正）', 12.5, INK, 'middle')
    g.t(x0 - 46, (y0 + y1) / 2, 'ASD 的 ' + sub('C', 'b'), 12.5, INK, 'middle', rot=-90)
    rr = [-1 + 2 * i / 200 for i in range(201)]
    g.poly([(fx(r), fy(raw(r))) for r in rr if r >= rs], MUT, 1.6, dash='5 4')
    g.poly([(fx(r), fy(min(raw(r), 2.3))) for r in rr], BLUE, 3)
    for r, lab, dx, dy, anc in ((-1, '均勻彎矩：(−1, 1.00)', 10, 18, 'start'), (0, '一端彎矩為 0：(0, 1.75)', 10, 16, 'start'), (rs, f'({rs:.2f}, 2.30) 開始被上限截住', -8, -10, 'end')):
        g.dot(fx(r), fy(min(raw(r), 2.3)), 5, PUR); g.t(fx(r) + dx, fy(min(raw(r), 2.3)) + dy, lab, 12, PUR, anc, True)
    g.dot(fx(1), fy(3.10), 4.5, MUT); g.t(fx(1) - 8, fy(3.10) + 4, '公式值 3.10（不可用）', 11.5, MUT, 'end')
    g.t(fx(0.78), fy(2.3) + 18, '上限 2.3', 12, BLUE, 'middle', True)
    # 右側兩個彎矩圖示意
    def bmd(xc, yc, m1, m2, title, col):
        g.line(xc - 80, yc, xc + 80, yc, INK, 2)
        g.poly([(xc - 80, yc), (xc - 80, yc - m1 * 30), (xc + 80, yc - m2 * 30), (xc + 80, yc)], col, 1.8, col, None, 0.2)
        g.t(xc, yc - 44, title, 12.5, col, 'middle', True)
    bmd(760, 120, 1, 1, '單曲率：M₁/M₂ = −1', RED); g.t(760, 142, '整段受壓翼板都滿載 → 最不利', 11.5, MUT, 'middle')
    bmd(760, 250, -1, 1, '雙曲率：M₁/M₂ = +1', GRN); g.t(760, 302, '彎矩變號，受壓翼板只有半段吃重', 11.5, MUT, 'middle')
    g.t(370, 26, 'ASD 的 Cb = 1.75 + 1.05(M₁/M₂) + 0.3(M₁/M₂)² ≤ 2.3', 14, BLUE, 'middle', True)
    cap = (f'圖 5-1　ASD 的 \\(C_b\\) 曲線（由公式取點；灰虛線為超過上限的公式值）。左端 \\(M_1/M_2=-1\\) 得 1.00，\\(M_1/M_2\\ge{rs:.2f}\\) 之後一律取 2.3。'
           '右側兩個彎矩圖說明正負號：兩端彎矩讓梁彎向同一側是單曲率（負）。<b>這張圖攔的錯：</b>均勻彎矩代成 \\(+1\\) 得到 3.10 —— 曲線最左端必須是 1.00，用它驗符號。')
    return g.svg(), cap

# ───────────────────────── F6　SS-U1-2 §8：弱軸 1.5 的來源 ─────────────────────────
def fig_ss12_weak():
    ratio = (1 / 4) / (1 / 6); assert abs(ratio - 1.5) < 1e-12
    over = (1.57 / 1.5 - 1) * 100
    g = S('ss12f81', 880, 360)
    def panel(xc, plastic, title, col):
        b = 200; yc = 170
        g.t(xc, 30, title, 13.5, col, 'middle', True)
        g.rect(xc - b / 2, yc - 9, b, 18, '#cfd8dc', INK, 1.2)
        g.line(xc, yc - 85, xc, yc + 85, MUT, 1, '4 3'); g.t(xc + 4, yc + 98, '中性軸（腹板位置）', 11, MUT, 'middle')
        if plastic:
            g.poly([(xc - b / 2, yc - 9), (xc - b / 2, yc - 69), (xc, yc - 69), (xc, yc - 9)], col, 1.6, col, None, 0.25)
            g.poly([(xc, yc + 9), (xc, yc + 69), (xc + b / 2, yc + 69), (xc + b / 2, yc + 9)], col, 1.6, col, None, 0.25)
            g.t(xc, 300, 'M = F' + '<tspan baseline-shift="sub" font-size="72%">y</tspan>·t·b²／4　（Z = t·b²／4）', 12.5, INK, 'middle')
        else:
            g.poly([(xc - b / 2, yc - 9), (xc - b / 2, yc - 69), (xc, yc - 9)], col, 1.6, col, None, 0.25)
            g.poly([(xc, yc + 9), (xc + b / 2, yc + 69), (xc + b / 2, yc + 9)], col, 1.6, col, None, 0.25)
            g.t(xc, 300, 'M = F' + '<tspan baseline-shift="sub" font-size="72%">y</tspan>·t·b²／6　（S = t·b²／6）', 12.5, INK, 'middle')
        g.t(xc - b / 2 - 6, yc - 62, '+F' + '<tspan baseline-shift="sub" font-size="72%">y</tspan>', 12, col, 'end', True); g.t(xc + b / 2 + 6, yc + 68, '−F' + '<tspan baseline-shift="sub" font-size="72%">y</tspan>', 12, col, 'start', True)
        g.line(xc - b / 2, yc + 30, xc + b / 2, yc + 30, MUT, 1); g.t(xc - 40, yc + 46, '翼板寬 b', 11.5, MUT, 'middle')
    panel(160, False, '初始降伏：應力沿翼板寬線性', BLUE); panel(440, True, '全塑性：兩半各自滿載', RED)
    g.t(300, 176, '→', 22, INK, 'middle'); g.t(300, 330, f'兩者相除：Z／S = (1/4)／(1/6) = {ratio:.2f} —— 就是矩形的形狀因子', 13, PUR, 'middle', True)
    bx, by = 640, 250
    g.line(bx - 10, by, bx + 220, by, INK, 1.4)
    for i, (v, lab, col) in enumerate(((1.50, '上限 1.5·F' + '<tspan baseline-shift="sub" font-size="72%">y</tspan>S' + '<tspan baseline-shift="sub" font-size="72%">y</tspan>', GRN), (1.57, 'F' + '<tspan baseline-shift="sub" font-size="72%">y</tspan>Z' + '<tspan baseline-shift="sub" font-size="72%">y</tspan>', RED))):
        h = v * 100; x = bx + 20 + i * 100
        g.rect(x, by - h, 64, h, col, col, 1, 0, 0.75); g.t(x + 32, by - h - 8, f'{v:.2f}', 13, col, 'middle', True); g.t(x + 32, by + 18, lab, 12, INK, 'middle')
    g.t(bx + 100, 40, 'SS-2014-3（W21×93）', 13, INK, 'middle', True); g.t(bx + 100, 60, '以 F' + '<tspan baseline-shift="sub" font-size="72%">y</tspan>S' + '<tspan baseline-shift="sub" font-size="72%">y</tspan> 為 1', 11.5, MUT, 'middle')
    g.t(bx + 100, 300, f'取小 → 上限控制；不比對會高估 {over:.1f}%', 12.5, RED, 'middle', True)
    g.line(600, 30, 600, 320, GRID, 1.2, '5 4')
    cap = ('圖 8-1　I 型鋼繞弱軸彎曲時，翼板就是一塊躺著的矩形板：應力沿翼板寬 \\(b\\) 分布，左為初始降伏（三角形）、中為全塑性（矩形）。兩個彎矩相除恰為 1.5。'
           f'右：實際斷面含腹板與圓角，\\(Z_y/S_y\\) 常超過 1.5（W21×93 為 1.57），規範取 \\(\\min(F_yZ_y,\\ 1.5F_yS_y)\\)。<b>這張圖攔的錯：</b>只寫 \\(\\phi_bF_yZ_y\\)、沒有比對上限。')
    return g.svg(), cap

# ───────────────────────── F7　RC-U4-1 §3：容許拉應力與分級 ─────────────────────────
def fig_rc41():
    k = math.sqrt(10.2); assert abs(k - 3.19) < 0.005
    marks = [(0.80, '傳遞階段容許', '0.80√f′ci ≈ 0.4 fr', ORG), (1.60, '使用階段容許（舊規範）', '1.6√f′c = 0.8 fr', BLUE), (2.00, '破裂模數 fr', '2.0√f′c', PUR), (3.20, 'T／C 分界', '3.2√f′c', RED)]
    for v, *_ in marks[:3]: assert abs(round(v / k, 2) - {0.80: 0.25, 1.60: 0.50, 2.00: 0.63}[v]) < 0.011
    g = S('rc41f31', 880, 305)
    x0, x1, yb = 60, 770, 170
    fx = lambda v: x0 + (x1 - x0) * v / 4.0
    g.t(440, 26, '底纖維拉應力落在哪一段？（係數 k：應力 = k√f′c，kgf/cm² 制）', 14, BLUE, 'middle', True)
    for a, b, col, lab, sub_ in ((0, 2.0, GRN, 'Class U　未開裂', '全斷面彈性分析'), (2.0, 3.2, ORG, 'Class T　過渡', '撓度用雙線性／有效慣性矩'), (3.2, 4.0, RED, 'Class C　開裂', '用 Icr、做裂縫控制')):
        g.rect(fx(a), yb - 26, fx(b) - fx(a), 52, col, col, 1, 0, 0.16)
        xm = fx(0.4) if a == 0 else (fx(a) + fx(b)) / 2
        g.t(xm, yb - 4, lab.replace('\u3000', ' '), 13, col, 'middle', True); g.t(xm, yb + 15, sub_, 11, col, 'middle')
    g.line(x0, yb + 26, x1, yb + 26, INK, 1.5)
    for i in range(0, 9):
        v = i * 0.5; g.line(fx(v), yb + 26, fx(v), yb + 32, INK, 1.2)
        g.t(fx(v), yb + 46, f'{v:.1f}', 11.5, MUT, 'middle'); g.t(fx(v), yb + 62, f'{v/k:.2f}', 11, '#90a4ae', 'middle')
    g.t(x1 + 26, yb + 46, 'kgf/cm² 制', 11, MUT); g.t(x1 + 26, yb + 62, 'MPa 制', 11, '#90a4ae')
    for i, (v, a, b, col) in enumerate(marks):
        up = 62 if i % 2 == 0 else 96
        g.line(fx(v), yb + 26, fx(v), yb - up + 20, col, 1.8); g.dot(fx(v), yb + 26, 4.5, col)
        anc, xx = 'middle', fx(v)
        g.t(xx, yb - up, a, 12.5, col, anc, True); g.t(xx, yb - up + 15, b, 12, col, anc)
    g.t(440, 290, f'下排刻度 = 上排 ÷ √10.2 = ÷ {k:.2f}　（0.80 → 0.25、1.6 → 0.50、2.0 → 0.63（規範取 0.62）、3.2 → 1.00）', 12, INK, 'middle')
    cap = ('圖 3-1　四個拉應力門檻放在同一條數線上（位置按係數比例；下排是同一應力換成 MPa 制的係數）。舊規範的使用階段容許值 \\(1.6\\sqrt{f\'_c}\\) 位在現行 Class U 內；'
           '題目給的容許值超過 \\(2.0\\sqrt{f\'_c}\\) 就進入 Class T，要補做開裂斷面撓度。傳遞階段那一點的根號內是 \\(f\'_{ci}\\)，圖上只表示係數。'
           '<b>這張圖攔的錯：</b>用 kgf/cm² 算應力卻套下排（MPa 制）的係數，容許值小 3.19 倍。')
    return g.svg(), cap

# ───────────────────────── F8　SM-U2-3 §1.2：黏土淨被動土壓力 ─────────────────────────
def fig_sm23():
    gam, H, D = 18.0, 6.0, 4.0
    g = S('sm23f11', 880, 430)
    g.t(440, 24, '黏土（φ = 0）開挖面以下的淨土壓力 = 4cᵤ − γH：與深度無關　（示例：γ = 18 kN/m³、H = 6 m、貫入 4 m）', 13.5, BLUE, 'middle', True)
    sy, sp = 30.0, 1.15            # 1 m = 30 px；1 kPa = 1.15 px
    def panel(xw, cu, ok):
        y0 = 70; ye = y0 + H * sy; yt = y0 + (H + D) * sy
        net = 4 * cu - gam * H; zc = 2 * cu / gam; paH = gam * H - 2 * cu; Ns = gam * H / cu
        assert abs((gam * (H + 2) - 2 * cu) - paH - gam * 2) < 1e-9          # 主動側隨深度線性
        for z in (H + 1.0, H + 3.0):                                          # 淨壓力與深度無關
            assert abs(((gam * (z - H) + 2 * cu) - (gam * z - 2 * cu)) - net) < 1e-9
        g.rect(xw - 190, y0, 190, (H + D) * sy, '#d7ccc8', 'none', 0, 0, 0.35); g.rect(xw, ye, 190, D * sy, '#d7ccc8', 'none', 0, 0, 0.35)
        g.line(xw - 190, y0, xw, y0, INK, 1.4); g.line(xw, ye, xw + 190, ye, INK, 1.4)
        g.line(xw, y0 - 8, xw, yt, INK, 5)
        g.t(xw - 185, y0 - 6, '擋土側', 11.5, MUT); g.t(xw + 185, ye - 6, '開挖面', 11.5, MUT, 'end')
        # 主動側（開挖面以上）：γz − 2cu，張力區不計
        g.poly([(xw, y0 + zc * sy), (xw - paH * sp, ye), (xw, ye)], RED, 1.8, RED, None, 0.22)
        g.line(xw, y0, xw, y0 + zc * sy, ORG, 3, '3 3')
        g.t(xw - 8, y0 + zc * sy / 2 + 4, f'張力區 0～{zc:.2f} m', 11.5, ORG, 'end')
        g.t(xw - paH * sp - 6, ye - 6, f'γH − 2cᵤ = {paH:.0f} kPa', 12, RED, 'end', True)
        # 開挖面以下：淨值
        if net > 0:
            g.rect(xw, ye, net * sp, D * sy, GRN, GRN, 1.6, 0, 0.25)
            g.t(xw + net * sp + 8, ye + D * sy / 2, f'淨被動 {net:+.0f} kPa', 12.5, GRN, 'start', True); g.t(xw + net * sp + 8, ye + D * sy / 2 + 17, '（矩形，往擋土側推）', 11.5, GRN)
        else:
            g.rect(xw + net * sp, ye, -net * sp, D * sy, RED, RED, 1.6, 0, 0.25)
            g.t(xw + 10, ye + D * sy / 2, f'淨值 {net:+.0f} kPa'.replace('-', '−'), 12.5, RED, 'start', True); g.t(xw + 10, ye + D * sy / 2 + 17, '（仍往開挖側推）', 11.5, RED)
        g.line(xw + 150, y0, xw + 150, ye, MUT, 1); g.line(xw + 144, y0, xw + 156, y0, MUT, 1); g.t(xw + 156, (y0 + ye) / 2 + 4, 'H = 6 m', 11.5, MUT)
        col = GRN if ok else RED
        g.t(xw, 396, f'cᵤ = {cu:.0f} kPa：4cᵤ − γH = {4*cu:.0f} − {gam*H:.0f} = {net:+.0f} kPa　Nₛ = γH/cᵤ = {Ns:.2f}'.replace('= -', '= −'), 12.5, col, 'middle', True)
        g.t(xw, 416, '插得越深，抵抗越多（線性增加）' if ok else '每多插 1 m，淨抵抗是負的 —— 插再深都沒用', 12.5, col, 'middle', True)
        return net, Ns
    n1, N1 = panel(230, 35.0, True); n2, N2 = panel(660, 25.0, False)
    assert n1 > 0 > n2 and N1 < 4 < N2
    g.line(440, 44, 440, 420, GRID, 1.2, '5 4')
    cap = ('圖 1-1　同一個開挖（\\(\\gamma H=108\\) kPa）、兩種不排水強度的土壓力圖（壓力按同一比例；不計水壓與超載，開挖面上下為同一種黏土）。開挖面以上只有擋土側的主動土壓力 \\(\\gamma z-2c_u\\)（張力區不計）；'
           '開挖面以下兩側相減，\\(\\gamma z\\) 項消掉，只剩常數 \\(4c_u-\\gamma H\\)。左圖 \\(N_s=3.09&lt;4\\) 淨值為正；右圖 \\(N_s=4.32&gt;4\\) 淨值為負。'
           '<b>這張圖攔的錯：</b>以為黏土裡的被動土壓力也像砂一樣是越深越大的三角形，所以「不夠就再插深」。')
    return g.svg(), cap

# ───────────────────────── F9　SD-U2-2 §6.2：動力分析的下限 ─────────────────────────
def fig_sd22():
    cases = [('規則建築', 0.9, 0.75), ('不規則建築', 1.0, 0.75), ('規則建築', 0.9, 0.95)]
    g = S('sd22f61', 880, 370)
    g.t(440, 26, '動力分析的基底剪力 ' + sub('V', 'd') + ' 要不要放大？（以靜力法 ' + sub('V', 's') + ' 為 1；' + sub('V', 'd') + ' 為示例數值）', 14, BLUE, 'middle', True)
    yb, sc = 290, 200
    for i, (name, eta, vd) in enumerate(cases):
        xc = 150 + i * 280; use = max(vd, eta); fac = use / vd
        assert abs(fac - (1.0 if vd >= eta else eta / vd)) < 1e-12
        g.line(xc - 110, yb, xc + 110, yb, INK, 1.4)
        for j, (v, col, lab) in enumerate(((1.0, '#b0bec5', sub('V', 's')), (vd, BLUE, sub('V', 'd')), (use, GRN if fac == 1 else RED, '採用'))):
            x = xc - 96 + j * 68
            g.rect(x, yb - v * sc, 52, v * sc, col, col, 1, 0, 0.8); g.t(x + 26, yb - v * sc - 7, f'{v:.2f}', 12.5, INK, 'middle', True); g.t(x + 26, yb + 17, lab, 12, INK, 'middle')
        g.line(xc - 112, yb - eta * sc, xc + 112, yb - eta * sc, PUR, 1.6, '6 4')
        g.t(xc, 54, f'{name}：下限 η = {eta:.1f}（紫虛線）', 13, INK, 'middle', True)
        msg = f'低於下限 → 全部結果 ×{fac:.3f}' if fac > 1 else '已高於下限 → 直接採用'
        g.t(xc, yb + 42, msg, 12.5, RED if fac > 1 else GRN, 'middle', True)
        if i < 2: g.line(xc + 140, 44, xc + 140, 345, GRID, 1.2, '5 4')
    g.t(440, 358, '放大的是「所有」動力分析結果（層剪力、構材內力、位移），不是只改基底剪力', 12.5, INK, 'middle')
    cap = ('圖 6-1　規範 3.3 節的下限檢核（長條高度按比例）。同樣是 \\(V_d=0.75V_s\\)：規則建築拉回 \\(0.9V_s\\)（乘 1.200），不規則建築拉回 \\(1.0V_s\\)（乘 1.333）；\\(V_d\\) 已超過 \\(\\eta V_s\\) 就直接用。'
           '<b>這張圖攔的錯：</b>把 \\(\\eta\\) 記反（以為不規則建築的動力分析比較可信、下限較低），以及只放大基底剪力而沒有把同一個倍數乘到各層與各構材。')
    return g.svg(), cap

# ═════════════════ 第二批（2026-12-03 續）：其餘 11 個整節無圖處 ═════════════════
def fig_rc11_fc():
    b, d, As0, fy, fc0 = 30.0, 53.0, 20.27, 4200.0, 280.0
    Mn = lambda fc, As: As * fy * (d - As * fy / (1.7 * fc * b)) / 1e5
    M0 = Mn(fc0, As0); assert abs(M0 - 40.05) < 0.02, M0
    kmax = (0.375 * d * 0.85) * 0.85 * fc0 * b / fy / As0          # εt = 0.005 → c = 0.375d
    assert abs(Mn(2 * fc0, As0) / M0 - 1.063) < 0.002 and 1.40 < kmax < 1.43
    g = S('rc11f21', 880, 380); x0, y0, x1, y1 = 100, 300, 620, 50
    fx = lambda v: x0 + (x1 - x0) * (v - 1) / 1.0; fy_ = lambda v: y0 + (y1 - y0) * (v - 1) / 0.5
    axes(g, x0, y0, x1, y1, [1, 1.2, 1.4, 1.6, 1.8, 2.0], [1.0, 1.1, 1.2, 1.3, 1.4, 1.5], fx, fy_, '把某一個量放大的倍數', 'Mn ÷ 原來的 Mn', '×{:g}', '{:.1f}')
    ks = [1 + i / 100 for i in range(101)]
    g.poly([(fx(k), fy_(Mn(fc0 * k, As0) / M0)) for k in ks], BLUE, 3)
    g.poly([(fx(k), fy_(Mn(fc0, As0 * k) / M0)) for k in ks if k <= kmax], RED, 3)
    g.poly([(fx(k), fy_(k)) for k in (1, 1.5)], MUT, 1.2, dash='5 4'); g.t(fx(1.33), fy_(1.36), '等比例線', 11.5, MUT, 'end')
    g.dot(fx(2), fy_(Mn(2 * fc0, As0) / M0), 5, BLUE); g.t(fx(2) - 8, fy_(Mn(2 * fc0, As0) / M0) - 12, f"f′c 加倍：Mn 只 +{(Mn(2*fc0, As0)/M0-1)*100:.1f}%", 12.5, BLUE, 'end', True)
    ym = Mn(fc0, As0 * kmax) / M0
    g.dot(fx(kmax), fy_(ym), 5, RED); g.t(fx(kmax) + 10, fy_(ym) + 4, f'As ×{kmax:.2f}：Mn +{(ym-1)*100:.0f}%', 12.5, RED, 'start', True)
    g.t(fx(kmax) + 10, fy_(ym) + 22, '到這裡 εt = 0.005，再加就不是拉力控制', 11.5, RED)
    g.rect(650, 80, 214, 150, '#f7f9fb', GRID, 1, 10)
    for i, ln in enumerate(['示例斷面', 'b = 30 cm、d = 53 cm', 'As = 20.27 cm²（4-D25）', "f′c = 280、fy = 4200 kgf/cm²", f'a = {As0*fy/(0.85*fc0*b):.2f} cm（a/d = {As0*fy/(0.85*fc0*b)/d:.2f}）', f'Mn = {M0:.2f} tf·m']):
        g.t(664, 104 + i * 22, ln, 12.5 if i else 13, INK, 'start', i == 0)
    g.t(360, 26, '同一根梁：提高 f′c 與增加 As，誰比較有用？', 14, BLUE, 'middle', True)
    cap = ('單筋矩形梁的 \\(M_n\\) 對 \\(f\'_c\\)（藍）與 \\(A_s\\)（紅）的敏感度，兩條線都由 \\(M_n=A_sf_y(d-a/2)\\) 取點。\\(f\'_c\\) 只出現在 \\(a\\) 裡，而 \\(a/2\\) 遠小於 \\(d\\)，所以加倍也只多 6%；'
           '\\(A_s\\) 幾乎等比例放大 \\(M_n\\)，但加到 \\(\\varepsilon_t=0.005\\) 就得停。<b>這張圖攔的錯：</b>彎矩不夠時先想到提高混凝土強度。')
    return g.svg(), cap

def fig_rc11_fixed():
    mf = lambda t: (6 * t - 6 * t * t - 1) / 12; ms = lambda t: t * (1 - t) / 2
    assert abs(mf(0) + 1 / 12) < 1e-12 and abs(mf(.5) - 1 / 24) < 1e-12 and abs(ms(.5) - 1 / 8) < 1e-12
    assert all(abs(ms(i / 20) - mf(i / 20) - 1 / 12) < 1e-12 for i in range(21))
    g = S('rc11f71', 880, 360); x0, x1, yz = 110, 640, 190; sc = 1100
    fx = lambda t: x0 + (x1 - x0) * t; fy_ = lambda m: yz - m * sc
    ts = [i / 100 for i in range(101)]
    g.line(x0 - 20, yz, x1 + 20, yz, INK, 1.4)
    g.poly([(fx(0), yz)] + [(fx(t), fy_(ms(t))) for t in ts] + [(fx(1), yz)], MUT, 1.6, 'none', '6 4')
    g.poly([(fx(0), yz)] + [(fx(t), fy_(mf(t))) for t in ts] + [(fx(1), yz)], BLUE, 2.8, BLUE, None, 0.12)
    g.line(x0, fy_(-1 / 12), x1, fy_(-1 / 12), ORG, 1.4, '3 3')
    g.t(fx(0) - 8, fy_(-1 / 12) + 4, '−wL²/12', 12.5, BLUE, 'end', True); g.t(fx(1) + 8, fy_(-1 / 12) + 4, '−wL²/12', 12.5, BLUE, 'start', True)
    g.dot(fx(.5), fy_(1 / 24), 5, BLUE); g.t(fx(.5) + 10, fy_(1 / 24) - 9, '+wL²/24', 12.5, BLUE, 'start', True)
    g.dot(fx(.5), fy_(1 / 8), 5, MUT); g.t(fx(.5) + 10, fy_(1 / 8) - 6, '簡支：+wL²/8', 12.5, MUT, 'start', True)
    g.line(fx(.5) - 22, fy_(-1 / 12), fx(.5) - 22, fy_(1 / 24), ORG, 1.8); g.line(fx(.5) - 27, fy_(-1 / 12), fx(.5) - 17, fy_(-1 / 12), ORG, 1.8); g.line(fx(.5) - 27, fy_(1 / 24), fx(.5) - 17, fy_(1 / 24), ORG, 1.8)
    g.t(fx(.5) - 30, yz + 30, '端＋跨中', 12, ORG, 'end', True); g.t(fx(.5) - 30, yz + 47, '= wL²/8', 12, ORG, 'end', True)
    g.t(x0 - 20, yz - 6, '0', 11.5, MUT, 'end')
    g.rect(672, 70, 196, 150, '#fff3e0', '#ffcc80', 1, 10)
    for i, ln in enumerate(['總彎矩守恆', 'wL²/12 + wL²/24 = wL²/8', '兩端固定的彎矩圖，就是', '簡支拋物線整條往負的', '方向平移 wL²/12']):
        g.t(686, 96 + i * 24, ln, 12.5 if i else 13.5, '#e65100' if i < 2 else INK, 'start', i < 2)
    g.t(375, 26, '兩端固定梁受均布載重：彎矩圖（正值＝底部受拉，畫在基線上方）', 14, BLUE, 'middle', True)
    g.t(375, 340, '橘色虛線是把簡支拋物線平移後的新基線；地震彎矩再疊上去時，梁端可能由負翻正', 12, MUT, 'middle')
    cap = ('兩端固定梁的彈性彎矩圖（藍，由 \\(M(x)=w(6Lx-6x^2-L^2)/12\\) 取點）與同載重的簡支梁（灰虛線）。兩條曲線處處相差 \\(wL^2/12\\)，所以端彎矩與跨中彎矩的絕對值相加恰為 \\(wL^2/8\\)。'
           '<b>這張圖攔的錯：</b>把 \\(wL^2/12\\) 與 \\(wL^2/24\\) 的位置記反 —— 加起來不是 \\(wL^2/8\\)，或端部比跨中小，就是寫錯了。')
    return g.svg(), cap

def fig_rc12_joint():
    k = math.sqrt(10.197)
    data = [('四面有梁', '（內部接頭）', 5.3, 3.9, 1.7, 1.2, 4), ('三面或相對兩面', '有梁', 3.9, 3.2, 1.2, 1.0, 3), ('其他', '（外接頭、角柱）', 3.2, 2.1, 1.0, 0.66, 2)]
    for _, _, a, b_, sa, sb, _ in data: assert abs(a / k - sa) < 0.05 and abs(b_ / k - sb) < 0.05
    g = S('rc12f71', 880, 400); yb, sc = 330, 36
    g.t(440, 26, '接頭剪力係數 γ：圍束的面數愈少，斜壓桿愈撐不住', 14, BLUE, 'middle', True)
    for i, (n1, n2, a, b_, sa, sb, nb) in enumerate(data):
        xc = 170 + i * 260
        # 平面示意：柱＋梁
        cx, cy, hw = xc, 92, 17
        for dx, dy, on in ((0, -1, nb >= 3), (1, 0, True), (0, 1, nb >= 2 and nb != 3 or nb == 4 or nb == 3), (-1, 0, nb == 4 or nb == 3)):
            pass
        sides = {4: 'NESW', 3: 'NEW', 2: 'NE'}[nb]
        for sd, (dx, dy) in zip('NESW', ((0, -1), (1, 0), (0, 1), (-1, 0))):
            if sd in sides:
                if dx: g.rect(cx + (hw if dx > 0 else -hw - 34), cy - 10, 34, 20, '#b0bec5', MUT, 1)
                else: g.rect(cx - 10, cy + (hw if dy > 0 else -hw - 34), 20, 34, '#b0bec5', MUT, 1)
        g.rect(cx - hw, cy - hw, 2 * hw, 2 * hw, '#546e7a', INK, 1.4)
        g.t(xc, 162, n1, 13, INK, 'middle', True); g.t(xc, 180, n2, 12, MUT, 'middle')
        for j, (v, sv, col, lab) in enumerate(((a, sa, BLUE, '柱連續'), (b_, sb, ORG, '柱不連續'))):
            x = xc - 62 + j * 66
            g.rect(x, yb - v * sc * 0.6, 56, v * sc * 0.6, col, col, 1, 0, 0.8)
            g.t(x + 28, yb - v * sc * 0.6 - 20, f'{v:.1f}', 14, col, 'middle', True); g.t(x + 28, yb - v * sc * 0.6 - 6, f'(SI {sv:g})', 11, MUT, 'middle')
            g.t(x + 28, yb + 17, lab, 11.5, INK, 'middle')
        g.line(xc - 80, yb, xc + 80, yb, INK, 1.4)
    g.t(440, 380, 'γ 用於 φVn = φ·γ·√f′c·Aj（kgf/cm² 制）；括號為 MPa 制，兩者差 √10.2 = 3.19 倍', 12, MUT, 'middle')
    cap = ('圖 7-1　接頭剪力係數 \\(\\gamma\\) 的六個值（長條高度按比例）。上排是平面示意：深色為柱、淺色為接入接頭的梁。梁愈多面，接頭核心的斜壓桿被圍得愈緊，\\(\\gamma\\) 愈大；'
           '柱在接頭上方不連續（如屋頂層）時整組再降一級。<b>這張圖攔的錯：</b>角柱接頭套 5.3，以及 kgf 制的題目代了 MPa 制的 1.7／1.2／1.0。')
    return g.svg(), cap

def fig_rc21_torsion():
    fc, bw, h, d, L, Wu, phi = 280.0, 35.0, 60.0, 53.0, 3.5, 2.5, 0.75
    Vu = Wu * (L - d / 100); assert abs(Vu - 7.425) < 1e-9
    Tth = math.sqrt(fc / 10.197) / 12 * (bw * h * 100) ** 2 / (2 * (bw + h) * 10) / 98.0665     # kgf·cm
    assert abs(Tth - 103354) / 103354 < 0.002, Tth
    pT = phi * Tth / 1e5; emax = pT / Vu * 100; assert abs(emax - 10.44) < 0.02, emax
    g = S('rc21f71', 880, 380); x0, y0, x1, y1 = 100, 300, 640, 50
    fx = lambda v: x0 + (x1 - x0) * v / 40; fy_ = lambda v: y0 + (y1 - y0) * v / 3.0
    g.rect(fx(0), y1, fx(emax) - fx(0), y0 - y1, GRN, 'none', 0, 0, 0.10); g.rect(fx(emax), y1, fx(40) - fx(emax), y0 - y1, RED, 'none', 0, 0, 0.06)
    axes(g, x0, y0, x1, y1, [0, 5, 10, 15, 20, 25, 30, 35, 40], [0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0], fx, fy_, '載重偏心量 e（cm）', 'Tu（tf·m）', '{:g}', '{:.1f}')
    g.poly([(fx(e), fy_(Vu * e / 100)) for e in (0, 40)], BLUE, 3)
    g.line(x0, fy_(pT), x1, fy_(pT), PUR, 1.8, '6 4'); g.t(x1 - 4, fy_(pT) - 7, 'φ' + sub('T', 'th') + f' = {pT:.3f} tf·m（開裂扭矩的 1/4 再乘 φ）', 12, PUR, 'end', True)
    g.line(x0, fy_(Tth / 1e5 * 4), x1, fy_(Tth / 1e5 * 4), MUT, 1.2, '3 3') if Tth / 1e5 * 4 < 3 else None
    g.dot(fx(emax), fy_(pT), 5.5, PUR); g.line(fx(emax), fy_(pT), fx(emax), y0, PUR, 1.2, '3 3')
    g.t(fx(emax) + 8, y0 - 10, f'e = {emax:.2f} cm', 12.5, PUR, 'start', True)
    g.line(fx(35), y0, fx(35), y1, ORG, 1.2, '4 3'); g.t(fx(35) - 4, y1 + 14, '梁寬 35 cm', 11.5, ORG, 'end')
    g.t(fx(emax / 2), fy_(2.6), '可忽略', 13, GRN, 'middle', True); g.t(fx(25), fy_(2.6), '必須做扭力設計', 13, RED, 'middle', True)
    g.t(fx(27), fy_(Vu * 27 / 100) - 10, f'Tu = Vu·e = {Vu:.3f}·e', 12.5, BLUE, 'end', True)
    g.rect(664, 80, 204, 132, '#f7f9fb', GRID, 1, 10)
    for i, ln in enumerate(['RC-2023-3', 'Acp = 35 × 60 = 2100 cm²', 'pcp = 2(35 + 60) = 190 cm', sub('T', 'th') + f' = {Tth:,.0f} kgf·cm', '開裂扭矩 ≈ 4' + sub('T', 'th') + f' = {4*Tth/1e5:.2f} tf·m']):
        g.t(678, 104 + i * 23, ln, 12.5 if i else 13, INK, 'start', i == 0)
    g.t(370, 26, '扭矩隨偏心量線性增加，門檻是一條水平線', 14, BLUE, 'middle', True)
    cap = (f'RC-2023-3 的扭矩—偏心量關係（依題目數值計算）。斜線是 \\(T_u=V_ue\\)，水平虛線是忽略門檻 \\(\\phi T_{{th}}\\)，交點 \\(e={emax:.2f}\\) cm，約為梁寬的 0.3 倍。'
           '門檻只有開裂扭矩的四分之一，所以「可忽略」的範圍很窄。<b>這張圖攔的錯：</b>門檻用箍筋中心線面積 \\(A_{oh}\\) 去算（應為全外緣 \\(A_{cp}\\)），或把平衡扭矩也拿來套門檻。')
    return g.svg(), cap

def fig_rc33_wall():
    ME = 30 * 8.0 + 20 * 4.5; Mu = 1.5 * ME; C = Mu / 9.0
    assert ME == 330 and Mu == 495 and abs(C - 55) < 1e-9
    g = S('rc33f71', 880, 400); sc = 30; xl = 250; yb = 330
    xr = xl + 9.0 * sc; bw = 18
    g.t(440, 26, 'RC-2003-4 的剪力牆：一根躺著的深梁＋兩根柱（立面，按比例）', 14, BLUE, 'middle', True)
    g.rect(xl + bw / 2, yb - 8 * sc, 9 * sc - bw, 8 * sc, '#cfd8dc', MUT, 1, 0, 0.7)
    for x in (xl, xr): g.rect(x - bw / 2, yb - 8 * sc, bw, 8 * sc, '#546e7a', INK, 1.2)
    g.line(xl - 60, yb, xr + 60, yb, INK, 2.2)
    for i in range(22): g.line(xl - 56 + i * 18, yb, xl - 64 + i * 18, yb + 9, MUT, 1)
    for hh, F in ((8.0, 30), (4.5, 20)):
        g.line(xl - 110, yb - hh * sc, xl - bw / 2 - 2, yb - hh * sc, RED, 2.6, arrow=True)
        g.t(xl - 114, yb - hh * sc + 4, f'{F} tf', 13, RED, 'end', True)
        g.line(xr + 90, yb - hh * sc, xr + 90, yb, MUT, 1); g.t(xr + 96, yb - hh * sc / 2 + (14 if hh < 5 else -40), f'{hh:g} m', 11.5, MUT)
    g.line(xl, yb - 8 * sc - 16, xr, yb - 8 * sc - 16, MUT, 1); g.line(xl, yb - 8 * sc - 22, xl, yb - 8 * sc - 10, MUT, 1); g.line(xr, yb - 8 * sc - 22, xr, yb - 8 * sc - 10, MUT, 1)
    g.t((xl + xr) / 2, yb - 8 * sc - 22, '邊界構材中心距 9.0 m', 12, MUT, 'middle')
    g.line(xl, yb + 44, xl, yb + 12, GRN, 2.8, arrow=True); g.t(xl, yb + 60, f'拉 {C:.0f} tf', 13, GRN, 'middle', True)
    g.line(xr, yb + 12, xr, yb + 44, PUR, 2.8, arrow=True); g.t(xr, yb + 60, f'壓 {C:.0f} tf', 13, PUR, 'middle', True)
    g.t((xl + xr) / 2, yb - 4.6 * sc, '牆版＝深梁的腹板', 13.5, INK, 'middle', True); g.t((xl + xr) / 2, yb - 4.6 * sc + 20, '負責剪力：水平＋垂直剪力筋', 12, INK, 'middle')
    g.t((xl + xr) / 2, yb - 2.2 * sc, sub('M', 'E') + f' = 30×8.0 + 20×4.5 = {ME:.0f} tf·m', 12.5, RED, 'middle')
    g.t((xl + xr) / 2, yb - 2.2 * sc + 20, sub('M', 'u') + ' = 1.5' + sub('M', 'E') + f' = {Mu:.0f}；' + sub('M', 'u') + f'／9.0 = {C:.0f} tf', 12.5, RED, 'middle', True)
    g.t(xl - 16, yb - 6.2 * sc, '邊界構材', 12.5, INK, 'end', True); g.t(xl - 16, yb - 6.2 * sc + 17, '＝柱', 12.5, INK, 'end', True)
    g.t(xr + 16, yb - 6.2 * sc, '負責彎矩的', 12, INK); g.t(xr + 16, yb - 6.2 * sc + 17, '拉壓力偶', 12, INK)
    cap = ('RC-2003-4 剪力牆的傳力分工（地震力作用高度與邊界構材中心距按比例）。覆沒彎矩由兩端邊界構材的拉壓力偶承擔，剪力由牆版承擔。圖上的 ±55 tf 只是地震造成的部分；'
           '與每端重力軸力相加後最大壓力 171.5 tf、最小仍為壓力，所以本題邊界構材由壓力控制。<b>這張圖攔的錯：</b>把覆沒彎矩除以牆全長，而不是邊界構材中心距。')
    return g.svg(), cap

def fig_rc41_comp():
    b1, h1, tf_, be, f1, f2 = 30.0, 80.0, 15.0, 100.0, 350.0, 280.0
    n = math.sqrt(f2 / f1); bt = be * n; A1 = b1 * h1; A2 = bt * tf_
    yb = (A1 * 40 + A2 * 87.5) / (A1 + A2); Ic = b1 * h1 ** 3 / 12 + A1 * (yb - 40) ** 2 + bt * tf_ ** 3 / 12 + A2 * (87.5 - yb) ** 2
    assert abs(n - 0.8944) < 1e-4 and abs(yb - 57.03) < 0.01 and abs(Ic - 3246813) / 3246813 < 5e-4, (yb, Ic)
    M2 = 5e6; s2t = M2 * (80 - yb) / Ic; s2b = -M2 * yb / Ic
    assert abs(s2t - 35.37) < 0.05 and abs(s2b + 87.83) < 0.05
    s1t, s1b = 69.69, 105.31; tt, tb = s1t + s2t, s1b + s2b; assert abs(tb - 17.5) < 0.05
    g = S('rc41f51', 880, 400); sc = 2.6; y0 = 330; Y = lambda y: y0 - y * sc
    g.t(440, 26, 'RC-2006-4：變換斷面與兩階段應力疊加（斷面按比例；壓應力畫在右側）', 14, BLUE, 'middle', True)
    xc = 150
    g.rect(xc - be * sc / 2, Y(95), be * sc, tf_ * sc, '#eceff1', MUT, 1.2); g.rect(xc - bt * sc / 2, Y(95), bt * sc, tf_ * sc, '#90caf9', BLUE, 1.2, 0, 0.6)
    g.rect(xc - b1 * sc / 2, Y(80), b1 * sc, h1 * sc, '#cfd8dc', INK, 1.3)
    g.line(xc - 150, Y(yb), xc + 150, Y(yb), RED, 1.4, '6 3'); g.t(xc + 46, Y(yb) + 16, f'組合形心 ȳ = {yb:.2f} cm', 12, RED)
    g.dot(xc, Y(15), 5, PUR); g.t(xc + 10, Y(15) + 4, 'c.g.s.', 11.5, PUR)
    g.t(xc, Y(95) - 22, f'版 100 cm（f′c = 280）→ 換算寬 {bt:.2f} cm', 12, BLUE, 'middle', True); g.t(xc, Y(95) - 6, f'n = √(280/350) = {n:.4f}', 12, BLUE, 'middle')
    g.t(xc, y0 + 18, '梁 30 × 80（f′c = 350）', 12, INK, 'middle')
    ss = 0.62
    def diag(xa, top, bot, title, sub_):
        g.line(xa, Y(80) - 6, xa, Y(0) + 6, INK, 1.4)
        pts = [(xa, Y(80)), (xa + top * ss, Y(80)), (xa + bot * ss, Y(0)), (xa, Y(0))]
        if bot < 0:
            yz = 80 * (-bot) / (top - bot); yz = 80 - 80 * top / (top - bot)
            g.poly([(xa, Y(80)), (xa + top * ss, Y(80)), (xa, Y(yz))], BLUE, 1.6, BLUE, None, 0.2); g.poly([(xa, Y(yz)), (xa + bot * ss, Y(0)), (xa, Y(0))], RED, 1.6, RED, None, 0.2)
        else: g.poly(pts, BLUE, 1.6, BLUE, None, 0.2)
        g.t(xa + max(top, 0) * ss + 6, Y(80) + 12, f'{top:+.1f}', 12, BLUE, 'start', True)
        g.t(xa + (bot * ss + 6 if bot > 0 else bot * ss - 6), Y(0) - 4, f'{bot:+.1f}'.replace('-', '−'), 12, BLUE if bot > 0 else RED, 'start' if bot > 0 else 'end', True)
        g.t(xa + 20, Y(80) - 34, title, 12.5, INK, 'middle', True); g.t(xa + 20, Y(80) - 18, sub_, 11.5, MUT, 'middle')
    diag(390, s1t, s1b, '① 非組合梁', 'Pe＋梁重＋濕版重'); g.t(505, Y(40), '+', 22, INK, 'middle')
    diag(600, s2t, s2b, '② 組合斷面', '活載重'); g.t(690, Y(40), '=', 22, INK, 'middle')
    diag(740, tt, tb, '合計', '梁頂／梁底')
    g.line(600 - 70, Y(yb), 600 + 40, Y(yb), RED, 1.2, '6 3')
    g.t(630, y0 + 40, '單位 kgf/cm²；② 的零點在組合形心，不在梁中央；合計梁底仍為壓應力（U 類）', 12, MUT, 'middle')
    cap = ('RC-2006-4 的變換斷面與應力疊加（數值由斷面尺寸重算，與 §5.2 手算一致）。左：強度較低的版換算成較窄的藍色寬度後，組合形心落在梁形心 40 與版形心 87.5 之間、偏梁側。'
           '右：階段 ① 的應力由梁自己的斷面算，階段 ② 的應力由組合斷面算，兩者中性軸不同，只能把應力相加、不能把彎矩相加。<b>這張圖攔的錯：</b>把濕版重也放到組合斷面上算，或用未換算的 100 cm 版寬。')
    return g.svg(), cap

def fig_rc42_window():
    a0, a1, b0, b1 = 27.68, 30.19, 12.83, 34.71
    ratio = (b1 - b0) / (a1 - a0); assert abs(ratio - 8.72) < 0.02
    g = S('rc42f21', 880, 250); x0, x1 = 230, 800; fx = lambda v: x0 + (x1 - x0) * v / 40
    g.t(440, 26, 'RC-2010-4：容許拉應力怎麼取，決定偏心距的可行窗口有多寬', 14, BLUE, 'middle', True)
    for v in range(0, 41, 5):
        g.line(fx(v), 60, fx(v), 190, GRID, 1); g.t(fx(v), 207, f'{v}', 11.5, MUT, 'middle')
    g.t((x0 + x1) / 2, 228, '偏心距 e（cm）', 12.5, INK, 'middle')
    for y, lo, hi, col, lab, sub_ in ((84, a0, a1, RED, '容許拉應力取 0', '（完全預力，舊解）'), (144, b0, b1, GRN, '現行規範 U 類', '（傳遞 0.8√f′ci、使用 2.0√f′c）')):
        g.rect(fx(lo), y - 16, fx(hi) - fx(lo), 32, col, col, 1.2, 4, 0.55)
        g.t(x0 - 14, y, lab, 13, col, 'end', True); g.t(x0 - 14, y + 17, sub_, 11, MUT, 'end')
        g.t(fx(lo) - 5, y + 5, f'{lo}', 12, col, 'end', True); g.t(fx(hi) + 5, y + 5, f'{hi}', 12, col, 'start', True)
    g.t(fx(8), 90, f'寬 {a1-a0:.2f} cm', 12, RED, 'middle'); g.t(fx((b0 + b1) / 2), 149, f'寬 {b1-b0:.2f} cm（{ratio:.1f} 倍）', 12.5, '#fff', 'middle', True)
    cap = (f'RC-2010-4 的可行偏心範圍（兩組界限取自題解，長條按比例）。拉應力取 0 的窗口只有 {a1-a0:.2f} cm，依現行規範 U 類取值則有 {b1-b0:.2f} cm，寬了約 {ratio:.1f} 倍。'
           '<b>這張圖攔的錯：</b>考卷沒給容許值時自動把拉應力當 0 —— 那是可以選擇的嚴格做法，不是規範要求；反過來，考卷明寫 \\(f_{ta}=0\\) 時就要照用。')
    return g.svg(), cap

def fig_ss11_built():
    assert abs(math.sqrt(1 + 0.75 ** 2) - 1.25) < 1e-12
    g = S('ss11f81', 880, 380)
    x0, y0, x1, y1 = 80, 300, 400, 60; fx = lambda v: x0 + (x1 - x0) * v / 8; fy_ = lambda v: y0 + (y1 - y0) * v / 70
    axes(g, x0, y0, x1, y1, [0, 2, 4, 6, 8], [0, 10, 20, 30, 40, 50, 60, 70], fx, fy_, '分肢形心到組合形心的距離 d ÷ 分肢 r₀', 'I ÷ ΣI₀')
    g.poly([(fx(i / 10), fy_(1 + (i / 10) ** 2)) for i in range(81)], BLUE, 3)
    for dd in (0, 3, 6, 8):
        g.dot(fx(dd), fy_(1 + dd * dd), 5, PUR); g.t(fx(dd) + (8 if dd < 8 else -8), fy_(1 + dd * dd) + (-8 if dd else -10), f'{1+dd*dd}', 12.5, PUR, 'start' if dd < 8 else 'end', True)
    g.t(240, 30, '平行軸定理：I = Σ(I₀ + A·d²)', 14, BLUE, 'middle', True); g.t(240, 48, '同樣的鋼料，撐開就多出 (d/r₀)² 倍', 12, MUT, 'middle')
    x0, x1 = 520, 840; fx2 = lambda v: x0 + (x1 - x0) * v / 1.0; fy2 = lambda v: y0 + (y1 - y0) * (v - 1) / 0.5
    g.rect(fx2(0.75), y1, fx2(1) - fx2(0.75), y0 - y1, RED, 'none', 0, 0, 0.08)
    axes(g, x0, y0, x1, y1, [0, 0.25, 0.5, 0.75, 1.0], [1.0, 1.1, 1.2, 1.3, 1.4, 1.5], fx2, fy2, '(a/rᵢ) ÷ (KL/r)ₒ', '(KL/r)ₘ ÷ (KL/r)ₒ', '{:g}', '{:.1f}')
    g.poly([(fx2(i / 100), fy2(math.sqrt(1 + (i / 100) ** 2))) for i in range(101)], BLUE, 3)
    g.dot(fx2(0.75), fy2(1.25), 5, PUR); g.t(fx2(0.75) - 8, fy2(1.25) - 10, '(0.75, 1.25)', 12.5, PUR, 'end', True)
    g.t(fx2(0.875), y1 + 16, '不允許', 12, RED, 'middle', True)
    g.t(fx2(0.3), fy2(1.13), '繫材愈密 → 愈接近實心柱', 12, INK, 'middle')
    g.t(680, 30, '修正細長比：緊配螺栓式', 14, BLUE, 'middle', True); g.t(680, 48, '規範上限 a/rᵢ ≤ ¾(KL/r)ₒ → 最多放大 25%', 12, MUT, 'middle')
    g.line(440, 20, 440, 350, GRID, 1.2, '5 4')
    cap = ('圖 8-1｜組合柱的兩件事。左：\\(I/\\sum I_0=1+(d/r_0)^2\\)，分肢撐開到 \\(d=6r_0\\) 時慣性矩是原來的 37 倍，這就是格構柱划算的原因。'
           '右：分肢之間不是剛接，細長比要放大成 \\(\\sqrt{1+\\rho^2}\\) 倍（\\(\\rho\\) 為橫軸）；規範限 \\(\\rho\\le0.75\\)，所以放大最多 1.25 倍。'
           '<b>這張圖攔的錯：</b>\\(d\\) 量到分肢邊緣而不是形心；以及 \\(r_i\\) 代成組合斷面的 \\(r\\)。')
    return g.svg(), cap

def fig_ss12_mech():
    first, coll = 12.0, 4 / (1 / 4); assert coll == 16 and abs(coll / first - 4 / 3) < 1e-12
    g = S('ss12f91', 880, 360); xa, xb, y0, dl = 130, 620, 110, 78; xm = (xa + xb) / 2
    g.t(375, 26, '兩端固接梁受均布載重 w：靜不定 2 度 → 要 3 個塑性鉸才崩塌', 14, BLUE, 'middle', True)
    for x, sgn in ((xa, -1), (xb, 1)):
        g.line(x, y0 - 34, x, y0 + 34, INK, 3)
        for i in range(7): g.line(x, y0 - 30 + i * 10, x + sgn * 10, y0 - 36 + i * 10, MUT, 1)
    for i in range(13):
        x = xa + 12 + i * (xb - xa - 24) / 12; g.line(x, y0 - 40, x, y0 - 12, RED, 1.2, arrow=True)
    g.line(xa + 12, y0 - 40, xb - 12, y0 - 40, RED, 1.2); g.t(xm, y0 - 48, 'w', 14, RED, 'middle', True)
    g.line(xa, y0, xb, y0, MUT, 1.4, '5 4')
    g.poly([(xa, y0), (xm, y0 + dl), (xb, y0)], BLUE, 3.2)
    for x, y in ((xa, y0), (xm, y0 + dl), (xb, y0)): g.dot(x, y, 7, ORG)
    g.t(xa + 44, y0 + 30, 'θ', 14, PUR, 'middle', True); g.t(xb - 44, y0 + 30, 'θ', 14, PUR, 'middle', True); g.t(xm, y0 + dl + 26, '2θ', 14, PUR, 'middle', True)
    g.line(xm, y0, xm, y0 + dl - 8, MUT, 1.2, arrow=True); g.t(xm + 8, y0 + dl / 2, 'δ = θ·L/2', 12.5, MUT)
    g.t(xa, y0 + 56, 'Mp', 12.5, ORG, 'middle', True); g.t(xb, y0 + 56, 'Mp', 12.5, ORG, 'middle', True); g.t(xm - 34, y0 + dl + 6, 'Mp', 12.5, ORG, 'middle', True)
    g.t(xm, 262, '外功 = w × 三角形面積 = w·(L·δ/2) = wL²θ/4', 13, INK, 'middle'); g.t(xm, 286, '內功 = Mp·θ + Mp·2θ + Mp·θ = 4Mpθ', 13, INK, 'middle')
    g.t(xm, 314, '⟹ ' + sub('w', 'u') + ' = 16Mp/L²', 14.5, RED, 'middle', True)
    g.rect(664, 86, 204, 150, '#f3e5f5', '#ce93d8', 1, 10)
    for i, ln in enumerate(['內力重分配的紅利', '第一個鉸（梁端）：', '　w = 12Mp/L²', '崩塌（三個鉸）：', '　w = 16Mp/L²', '多出 33%']):
        g.t(678, 110 + i * 22, ln, 12.5 if i else 13, PUR if i in (0, 5) else INK, 'start', i in (0, 5))
    cap = ('圖 9-1｜兩端固接梁的崩塌機構（橘點為塑性鉸，藍線為機構的剛體位移）。彈性階段梁端彎矩 \\(wL^2/12\\) 最大，梁端先到 \\(M_p\\)；之後梁端維持 \\(M_p\\) 繼續轉動，跨中彎矩補上來，直到第三個鉸形成。'
           '虛功式兩邊的 \\(\\theta\\) 會消掉。<b>這張圖攔的錯：</b>跨中鉸的轉角寫成 \\(\\theta\\)（兩段各轉 \\(\\theta\\)，相對轉角是 \\(2\\theta\\)）；以及把塑性鉸當一般鉸、內功寫成零。')
    return g.svg(), cap

def fig_ss13_axis():
    pts = [('SS-2026-2', 10.84 / 6.37, 1.2 / 0.65), ('SS-2026-3', 20.8 / 7.14, 1.0 / 1.0)]
    assert pts[0][2] > pts[0][1] and pts[1][2] < pts[1][1]
    g = S('ss13f51', 880, 380); x0, y0, x1, y1 = 100, 300, 600, 50
    fx = lambda v: x0 + (x1 - x0) * (v - 1) / 3; fy_ = lambda v: y0 + (y1 - y0) * v / 3
    g.poly([(fx(1), fy_(1)), (fx(3), fy_(3)), (fx(1), fy_(3))], 'none', 0, RED, None, 0.08); g.poly([(fx(1), fy_(1)), (fx(3), fy_(3)), (fx(4), fy_(3)), (fx(4), fy_(0)), (fx(1), fy_(0))], 'none', 0, BLUE, None, 0.07)
    axes(g, x0, y0, x1, y1, [1, 1.5, 2, 2.5, 3, 3.5, 4], [0, 0.5, 1, 1.5, 2, 2.5, 3], fx, fy_, '斷面的 rₓ／r_y'.replace('_y', '<tspan baseline-shift="sub" font-size="72%">y</tspan>'), 'Kₓ／K' + '<tspan baseline-shift="sub" font-size="72%">y</tspan>', '{:g}', '{:g}')
    g.poly([(fx(1), fy_(1)), (fx(3), fy_(3))], INK, 2.2); g.t(fx(2.5) - 8, fy_(2.5) - 8, '分界：Kₓ/K_y = rₓ/r_y'.replace('_y', '<tspan baseline-shift="sub" font-size="72%">y</tspan>'), 12, INK, 'end', True)
    g.t(fx(1.5), fy_(2.6), '強軸控制', 14, RED, 'middle', True); g.t(fx(1.5), fy_(2.6) + 18, 'KₓL/rₓ 較大', 12, RED, 'middle')
    g.t(fx(3.2), fy_(0.5), '弱軸控制', 14, BLUE, 'middle', True); g.t(fx(3.2), fy_(0.5) + 18, '多數人的直覺只對這一區', 12, BLUE, 'middle')
    for name, rx, kk in pts:
        g.dot(fx(rx), fy_(kk), 6, PUR); g.t(fx(rx) + 10, fy_(kk) - 9, f'{name}（{rx:.2f}, {kk:.2f}）', 12.5, PUR, 'start', True)
    g.rect(626, 90, 240, 128, '#f7f9fb', GRID, 1, 10)
    for i, ln in enumerate(['兩軸無支撐長度相同時', '比的是 K/r：', 'SS-2026-2　1.2/10.84 對 0.65/6.37', '　→ 強軸控制（一向有斜撐）', 'SS-2026-3　兩軸 K = 1.0', '　→ 弱軸控制']):
        g.t(638, 112 + i * 20, ln, 12 if i else 12.5, INK, 'start', i == 0)
    g.t(350, 26, '哪一軸控制柱強度？兩個比值比大小', 14, BLUE, 'middle', True)
    cap = ('圖 5-1　控制軸的判斷圖。橫軸是斷面性質（寬翼 H 型鋼約 1.7，窄翼深梁型可到 3 以上），縱軸是兩個方向邊界條件的差異。點在斜線上方代表 \\(K_xL/r_x\\) 較大、由強軸控制。'
           '兩個標記點取自 115 年考題的題解數值。<b>這張圖攔的錯：</b>「弱軸一定控制」—— 弱軸有斜撐、強軸可側移的寬翼柱，很容易落到斜線上方。')
    return g.svg(), cap

def fig_ss21_tee():
    L = 600.0
    w = lambda t, MA, MC: 2 * (MA * (1 - t) + MC) / (L * L * t * (1 - t)) * 100            # tf/m；t = x/L
    cases = [('考卷版：兩鉸都取 Mp = 1668.6', 1668.6, 1668.6, MUT), ('AISC 360-16 F9：M_A = 930.1、M_C = 1488.2', 930.1, 1488.2, RED)]
    res = []
    for _, MA, MC, _c in cases:
        t = ((MA + MC) - math.sqrt((MA + MC) * MC)) / MA; res.append((t, w(t, MA, MC)))
    assert abs(res[0][0] - (2 - math.sqrt(2))) < 1e-9 and abs(res[0][1] - 5.40) < 0.01 and abs(res[1][0] - 0.560) < 0.001 and abs(res[1][1] - 4.28) < 0.01, res
    g = S('ss21f61', 880, 380); x0, y0, x1, y1 = 100, 300, 640, 50
    fx = lambda v: x0 + (x1 - x0) * (v - 0.3) / 0.6; fy_ = lambda v: y0 + (y1 - y0) * (v - 4) / 4
    axes(g, x0, y0, x1, y1, [0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9], [4, 5, 6, 7, 8], fx, fy_, '假設的跨間塑性鉸位置 x／L（自固定端量起）', '對應的崩塌載重 w（tf/m）', '{:g}', '{:g}')
    ts = [0.3 + i * 0.6 / 150 for i in range(151)]
    for (lab, MA, MC, col), (tm, wm) in zip(cases, res):
        g.poly([(fx(t), fy_(w(t, MA, MC))) for t in ts if w(t, MA, MC) <= 8], col, 3)
        g.dot(fx(tm), fy_(wm), 5.5, PUR); g.line(fx(tm), fy_(wm), fx(tm), y0, PUR, 1, '3 3')
        g.t(fx(tm) + (8 if col == MUT else -8), fy_(wm) - 10, f'{wm:.2f}', 13, INK if col == MUT else RED, 'start' if col == MUT else 'end', True)
    g.rect(660, 70, 210, 214, '#f7f9fb', GRID, 1, 10)
    g.t(672, 94, 'SS-2005-4（L = 6 m）', 13, INK, 'start', True)
    g.line(672, 114, 700, 114, MUT, 3); g.t(706, 118, '考卷版：兩鉸皆 Mp', 12, INK); g.t(706, 136, f'最低 {res[0][1]:.2f}，在 {res[0][0]:.3f}L', 12, INK, 'start', True)
    g.line(672, 158, 700, 158, RED, 3); g.t(706, 162, 'AISC 360-16 F9 版', 12, RED); g.t(706, 180, f'最低 {res[1][1]:.2f}，在 {res[1][0]:.3f}L', 12, RED, 'start', True)
    g.t(672, 210, '機構法是上限解：鉸的位置', 12, INK); g.t(672, 228, '猜錯，w 只會偏高 → 真正的', 12, INK); g.t(672, 246, '崩塌載重是曲線最低點', 12, INK)
    g.t(672, 270, f'F9 版低 {(1-res[1][1]/res[0][1])*100:.0f}%', 12.5, RED, 'start', True)
    g.t(370, 26, '一端固定一端滾支的 T 型梁：崩塌載重對鉸位置的曲線', 14, BLUE, 'middle', True)
    cap = ('SS-2005-4 的崩塌載重曲線（由 \\(w(x)=2[M_A(L-x)+M_CL]/[Lx(L-x)]\\) 取點，單位換成 tf/m）。兩鉸強度相同時最低點在 \\((2-\\sqrt2)L=0.586L\\)、\\(w_u=5.40\\)；'
           '依 F9 把兩個鉸的強度砍低後，最低點移到 \\(0.560L\\)、\\(w_u=4.28\\)。<b>這張圖攔的錯：</b>把跨間鉸直接放在跨中（\\(0.5L\\)）—— 兩條曲線在那裡都還沒到最低點，算出的載重偏高。')
    return g.svg(), cap

JOBS2 = [
    ('RC/study/lecture-RC-U1-1.html', 'rc11-2-1', '<b>因果鏈②', None, fig_rc11_fc),
    ('RC/study/lecture-RC-U1-1.html', 'rc11-7-1', '<h3>7.2 反解 As', '<h3', fig_rc11_fixed),
    ('RC/study/lecture-RC-U1-2.html', 'rc12-7-1', '<h3>7.3 加大柱', '<h3', fig_rc12_joint),
    ('RC/study/lecture-RC-U2-1.html', 'rc21-7-1', '<b>陷阱：A<sub>cp', None, fig_rc21_torsion),
    ('RC/study/lecture-RC-U3-3.html', 'rc33-7-1', '<h3>7.2 橫膈版', '<h3', fig_rc33_wall),
    ('RC/study/lecture-RC-U4-1.html', 'rc41-5-1', '<b>自我檢查（三個都要做）：</b>', '<b>自我檢查（三個都要做）：</b>', fig_rc41_comp),
    ('RC/study/lecture-RC-U4-2.html', 'rc42-2-1', '<b>陷阱：題目給了一組容許值', None, fig_rc42_window),
    ('SS/study/lecture-SS-U1-1.html', 'ss11-8-1', '8.2 SRC 複合柱', '<h3', fig_ss11_built),
    ('SS/study/lecture-SS-U1-2.html', 'ss12-9-1', '<b>陷阱 A-18', None, fig_ss12_mech),
    ('SS/study/lecture-SS-U1-3.html', 'ss13-5-1', '<h3>5.2 \\(', '<h3', fig_ss13_axis),
    ('SS/study/lecture-SS-U2-1.html', 'ss21-6-1', '為什麼 H 型鋼強軸不必擔心', None, fig_ss21_tee),
]

JOBS = [
    ('SD/study/lecture-SD-U1-3.html', 'sd13-4-1', '<b>三個容易混的分母', fig_sd13),
    ('SD/study/lecture-SD-U2-3.html', 'sd23-1-1', '<b>位能為什麼是', fig_sd23),
    ('SD/study/lecture-SD-U1-2.html', 'sd12-5-1', '<b>單位位移法為什麼可靠', fig_sd12),
    ('SD/study/lecture-SD-U2-2.html', 'sd22-6-1', '<b>四個理由（', fig_sd22),
    ('SS/study/lecture-SS-U1-2.html', 'ss12-5-1', '<b>陷阱 A-13', fig_ss12_cb),
    ('SS/study/lecture-SS-U1-2.html', 'ss12-6-1', '<b>又是三段式', fig_ss12_cv),
    ('SS/study/lecture-SS-U1-2.html', 'ss12-8-1', '<b>陷阱 A-17', fig_ss12_weak),
    ('RC/study/lecture-RC-U4-1.html', 'rc41-3-1', '<b>單位制換算：三個係數', fig_rc41),
    ('SM/study/lecture-SM-U2-3.html', 'sm23-1-1', '換個寫法就是穩定數</b>', fig_sm23),
]
def main():
    for path, fid, anchor, tag, fn in [(a, b, c, None, d) for a, b, c, d in JOBS] + JOBS2:
        h = open(path, encoding='utf-8').read(); svg, cap = fn()
        block = f'<!--FIG:{fid}-->\n<div class="fig">\n{svg}\n<div class="cap">{cap}</div>\n</div>\n<!--/FIG:{fid}-->'
        pat = re.compile(rf'<!--FIG:{fid}-->.*?<!--/FIG:{fid}-->', re.S)
        if pat.search(h):
            h2 = pat.sub(lambda m: block, h); act = '替換'
        else:
            assert h.count(anchor) == 1, (path, anchor, h.count(anchor))
            k = h.index(anchor)
            i = h.rfind(tag, 0, k + len(tag)) if tag else max(h.rfind('<div class=', 0, k), h.rfind('<p>', 0, k), h.rfind('<p ', 0, k))
            h2 = h[:i] + block + '\n\n' + h[i:]; act = '新增'
            tag2 = f'；新增程式繪製圖 {fid}（scripts/fixes/lecture_added_figs_2026_12.py）'
            if '2026-12-03：' in h2 and '</footer>' in h2:
                j = h2.rindex('</footer>'); h2 = h2[:j].rstrip() + tag2 + '\n' + h2[j:]
            else:
                h2 = h2.replace('</footer>', f'<br>2026-12-03{tag2}\n</footer>')
        if h2 != h: open(path, 'w', encoding='utf-8').write(h2)
        print(act, fid, path)
if __name__ == '__main__':
    main()
