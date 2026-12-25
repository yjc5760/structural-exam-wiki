# -*- coding: utf-8 -*-
"""講義圖共用工具（2026-12-25）：函數 → 精簡取樣的 SVG 點列，並填進 tmpl/*.svg 範本。

做法：曲線先密集計算，再用 RDP 刪掉偏離原線不到 TOL px 的點，直線段只剩兩端點。
範本是該圖的 SVG，座標軸、文字、標示點直接寫在裡面；曲線的位置寫成 {{名稱}}，由 gen_figs.py 計算。
"""
import math
import os
import re
import sys

TOL = 0.05  # px


def rdp(p, tol=TOL):
    if len(p) < 3:
        return list(p)
    keep, stack = {0, len(p) - 1}, [(0, len(p) - 1)]
    while stack:
        a, b = stack.pop()
        (x0, y0), (x1, y1) = p[a], p[b]
        dx, dy = x1 - x0, y1 - y0
        q, worst, k = dx * dx + dy * dy, tol, None
        for i in range(a + 1, b):
            ux, uy = p[i][0] - x0, p[i][1] - y0
            t = max(0, min(1, (ux * dx + uy * dy) / q)) if q else 0
            d = math.hypot(ux - t * dx, uy - t * dy)
            if d > worst:
                worst, k = d, i
        if k is not None:
            keep.add(k)
            stack += [(a, k), (k, b)]
    return [p[i] for i in sorted(keep)]


def lin(a, b, n=600):
    return [a + (b - a) * i / n for i in range(n + 1)]


def n2(v):
    s = f'{v:.2f}'.rstrip('0').rstrip('.')
    return '0' if s == '-0' else s


def path(pts, close=False):
    """<path d="…"> 用"""
    return 'M' + ' L'.join(f'{n2(x)} {n2(y)}' for x, y in rdp(pts)) + (' Z' if close else '')


def points(pts):
    """<polyline>／<polygon points="…"> 用"""
    return ' '.join(f'{n2(x)},{n2(y)}' for x, y in rdp(pts))


def near(name, got, want, tol):
    """圖上寫死的標示值要和計算值相符，否則停下"""
    if abs(got - want) > tol:
        raise SystemExit(f'✗ {name}：計算 {got:.4g}，圖上 {want:.4g}')


def fill(here, name, curves):
    s = open(os.path.join(here, 'tmpl', name + '.svg'), encoding='utf-8').read().strip()
    for k, v in curves.items():
        if '{{%s}}' % k not in s:
            raise SystemExit(f'✗ {name}.svg 沒有 {{{{{k}}}}}')
        s = s.replace('{{%s}}' % k, v)
    left = re.findall(r'\{\{\w+\}\}', s)
    if left:
        raise SystemExit(f'✗ {name}.svg 還有未填的 {left}')
    return s


def main(here, figs):
    """python3 gen_figs.py 只計算與核對；--write 寫回同名講義的 <!--FIG:名稱--> 之後"""
    out = {k: fill(here, k, fn()) for k, fn in figs.items()}
    if '--write' not in sys.argv:
        print('✓ 計算與核對通過：', '、'.join(out))
        return
    p = os.path.join(here, '..', '..', os.path.basename(here) + '.html')
    h = open(p, encoding='utf-8', newline='').read()
    for k, v in out.items():
        h, n = re.subn(rf'(<!--FIG:{k}-->)<svg\b.*?</svg>', lambda m: m[1] + v, h, flags=re.S)
        if n != 1:
            raise SystemExit(f'✗ 講義裡 <!--FIG:{k}--> 有 {n} 處')
    open(p, 'w', encoding='utf-8', newline='').write(h)
    print('✓ 已寫回', os.path.basename(p), len(out), '張')
