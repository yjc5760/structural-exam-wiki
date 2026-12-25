#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""svg_slim.py — 簡化教材內嵌 SVG 的曲線點數，外觀不變（2026-12-25 起；五科共用，選用）

產圖腳本把曲線（連水平直線也一樣）取樣成幾百個點，SVG 常佔 HTML 的八成。這裡在輸出前：
  1. <path>（只含 M／L／Z）、<polyline>、<polygon> 刪掉多餘的點（RDP），偏離原線不超過 TOL px
  2. 相鄰、樣式相同、邊緣相接的四邊形長條（影響線、彎矩圖的塗色）合併成一個 <polygon>
  3. 有箭頭標記（marker）的元素不動，同一張圖裡其他曲線照樣簡化（2026-12-25）
座標本身不四捨五入，文字、直線、圓、箭頭都不動；含曲線指令（C、A…）的 <path> 原樣保留。

用法：
  教科書：textbook.json 加 "slimSvg": true，scripts/build_textbook.py 組裝時自動套用
  講義等手寫 HTML：python3 scripts/svg_slim.py XX/study/lecture-XX-Un-m.html […]   # 就地改寫，可重複執行
"""
import re
import sys

TOL = 0.06  # px；約一般螢幕像素的 1/16
NUM = r'-?\d+(?:\.\d+)?'
PT = re.compile(rf'({NUM})[ ,]({NUM})')
SUB = re.compile(rf'M{NUM}[ ,]{NUM}(?: ?L{NUM}[ ,]{NUM})*(?: ?Z)?')


def rdp(pts, tol=TOL):
    """pts：[(x 字串, y 字串)]；回傳保留的點（原字串，頭尾必留）"""
    if len(pts) < 3:
        return pts
    v = [(float(x), float(y)) for x, y in pts]
    keep, stack = {0, len(v) - 1}, [(0, len(v) - 1)]
    while stack:
        a, b = stack.pop()
        (x0, y0), (x1, y1) = v[a], v[b]
        dx, dy = x1 - x0, y1 - y0
        q = dx * dx + dy * dy
        worst, k = tol, None
        for i in range(a + 1, b):
            px, py = v[i][0] - x0, v[i][1] - y0
            t = max(0, min(1, (px * dx + py * dy) / q)) if q else 0  # 到線段的距離，折返的點不會被刪
            d = ((px - t * dx) ** 2 + (py - t * dy) ** 2) ** .5
            if d > worst:
                worst, k = d, i
        if k is not None:
            keep.add(k)
            stack += [(a, k), (k, b)]
    return [pts[i] for i in sorted(keep)]


def _path(m):
    d = m[2]
    if not re.fullmatch(rf'(?:{SUB.pattern}\s*)+', d):
        return m[0]
    out = []
    for s in SUB.findall(d):
        out.append('M' + ' L'.join(f'{x},{y}' for x, y in rdp(PT.findall(s))) + (' Z' if s.endswith('Z') else ''))
    new = ' '.join(out)
    return m[1] + (new if len(new) < len(d) else d) + m[3]


def _points(m):
    p = PT.findall(m[2])
    q = rdp(p)
    return m[0] if len(q) == len(p) else m[1] + ' '.join(f'{x},{y}' for x, y in q) + m[3]


STRIP = re.compile(r'<polygon points="([^"]*)"([^>]*)/>')


def _merge_strips(svg):
    """[底0, 頂0, 頂1, 底1] 接 [底1, 頂1, 頂2, 底2] → 一個多邊形"""
    out, pos, run = [], 0, None  # run = [樣式, 底點列, 頂點列, 原字串]

    def flush():
        nonlocal run
        if run:
            sty, bot, top, raw, n = run
            out.append(raw if n == 1 else '<polygon points="%s"%s/>' % (
                ' '.join(f'{x},{y}' for x, y in rdp(top) + rdp(bot[::-1])), sty))
            run = None

    for m in STRIP.finditer(svg):
        gap = svg[pos:m.start()]
        p = PT.findall(m[1])
        quad = len(p) == 4 and 'stroke="none"' in m[2] and 'marker' not in m[2]
        if run and gap == '' and quad and m[2] == run[0] and p[0] == run[1][-1] and p[1] == run[2][-1]:
            run[1].append(p[3]); run[2].append(p[2]); run[3] += m[0]; run[4] += 1
        else:
            flush()
            out.append(gap)
            if quad:
                run = [m[2], [p[0], p[3]], [p[1], p[2]], m[0], 1]
            else:
                out.append(m[0])
        pos = m.end()
    flush()
    out.append(svg[pos:])
    return ''.join(out)


def slim_svg(svg):
    # 標記會畫在頂點上，帶標記的元素不能刪點；標記由 <g> 或 <style> 套用時分不出是誰的，整張不動
    if re.search(r'<(?:g|svg)\b[^>]*marker-|<style\b[^<]*marker', svg):
        return svg
    svg = _merge_strips(svg)
    svg = re.sub(r'(<path\b(?![^>]*marker)[^>]*?\sd=")([^"]*)(")', _path, svg)
    return re.sub(r'(<poly(?:line|gon)\b(?![^>]*marker)[^>]*?\spoints=")([^"]*)(")', _points, svg)


def slim_html(html):
    return re.sub(r'<svg\b.*?</svg>', lambda m: slim_svg(m[0]), html, flags=re.S)


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for f in sys.argv[1:]:
        s = open(f, encoding='utf-8', newline='').read()
        t = slim_html(s)
        if t != s:
            open(f, 'w', encoding='utf-8', newline='').write(t)
        print(f'{f}：{len(s) // 1024} → {len(t) // 1024} K 字元')
