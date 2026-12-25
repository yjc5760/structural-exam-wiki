#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""lecture-SM-U2-3.html 的 2 張計算曲線圖（圖 3-1、3-2；2026-12-25 重寫，原始腳本沒有留存）

python3 gen_figs.py          計算曲線並核對圖上標示值
python3 gen_figs.py --write  寫回 ../../lecture-SM-U2-3.html

曲線由荷重積分而得；座標軸、文字、標示點寫在 tmpl/*.svg。
其餘 11 張圖沒有計算曲線，直接在講義 HTML 的 <svg> 裡修改。
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
from curvekit import lin, main, near, points  # noqa: E402


def cum(f, h):
    """梯形法累積積分"""
    out = [0.0]
    for a, b in zip(f, f[1:]):
        out.append(out[-1] + (a + b) / 2 * h)
    return out


def bisect(f, a, b):
    for _ in range(60):
        m = (a + b) / 2
        a, b = (m, b) if (f(a) > 0) == (f(m) > 0) else (a, m)
    return (a + b) / 2


def free_vs_fixed():
    """砂 γ = 18、φ = 30°（Ka = 1/3、Kp = 3）；H = 6 m、地錨在 1 m。30 px/m"""
    H, za, ka, kp, g = 6.0, 1.0, 1 / 3, 3.0, 18.0
    pH, dk = ka * g * H, (kp - ka) * g
    zE = H + pH / dk                                    # 零淨壓力點 E
    net = lambda z: ka * g * z if z <= H else pH - dk * (z - H)

    def solve(L, T):
        z = lin(0, L, 3000)
        h = z[1]
        P = cum([net(v) for v in z], h)
        V = [(T if v >= za else 0) - q for v, q in zip(z, P)]
        M = cum(V, h)
        return z, M, cum(cum(M, h), h)

    def integ(L, w):
        z = lin(0, L, 3000)
        return cum([net(v) * w(v) for v in z], z[1])[-1]

    # 自由端：對地錨 ΣM = 0 解 D，ΣF = 0 解 T
    D1 = bisect(lambda d: integ(H + d, lambda v: v - za), 1, 5)
    T1 = integ(H + D1, lambda v: 1)
    # 固定端（Blum）：上段簡支梁得 E 點反力，下段對樁尖取矩得 x
    R = integ(zE, lambda v: v - za) / (zE - za)
    T2 = integ(zE, lambda v: 1) - R
    x = math.sqrt(6 * R / dk)
    L2 = zE + x
    near('自由端 D', D1, 2.31, .005)
    near('固定端 D（x 加長 20%）', zE - H + 1.2 * x, 4.27, .01)

    out = {}
    for k, x0, L, T, y_tip in (('free', 80, H + D1, T1, 65.2 - 80), ('fix', 550, L2, T2, 0)):
        z, M, y = solve(L, T)
        near(k + ' Mmax', max(M), 130 if k == 'free' else 95, 1)
        if k == 'fix':
            near('固定端負彎矩', min(M), -78, 1)
        Y = lambda v: 78 + 30 * v
        # 變位：∬M，扣剛體位移使地錨處為 0、樁尖為 y_tip（示意比例）
        s = -.0485 if k == 'free' else -.0583
        i = min(range(len(z)), key=lambda j: abs(z[j] - za))
        rot = (y_tip - s * (y[-1] - y[i])) / (L - z[i])
        out['defl_' + k] = points([(x0 + s * (w - y[i]) + rot * (v - z[i]), Y(v)) for v, w in zip(z, y)])
        ax = x0 + 155
        out['pa_' + k] = points([(ax, Y(0)), (ax + .62 * pH, Y(H)), (ax, Y(zE)), (ax, Y(L)), (ax, Y(zE))])
        out['pp_' + k] = points([(ax, Y(zE)), (ax + .62 * net(L), Y(L)), (ax, Y(L))])
        out['m_' + k] = points([(x0 + 300 + .5 * m, Y(v)) for v, m in zip(z, M)])
    return out


def sm2005_1():
    """SM-2005-1：H = 9 m、γs = 18、φ = 32°、c = 45 kPa、地錨 1.5 m。27 px/m"""
    H, za, g, c = 9.0, 1.5, 18.0, 45.0
    pa = math.tan(math.radians(45 - 16)) ** 2 * g * H
    pn, Pa = 4 * c - g * H, pa * H / 2
    b = 2 * (H - za)                                    # pn·D(H−za+D/2) = Pa(2H/3−za)
    D = (-b + math.sqrt(b * b + 8 * Pa * (2 * H / 3 - za) / pn)) / 2
    T = Pa - pn * D
    near('D', D, 5.47, .005)
    near('T', T, 125.5, .1)
    Y = lambda z: 62 + 27 * z
    z = [H * i / 1800 for i in range(1801)] + [H + D * i / 200 for i in range(1, 201)]
    P = lambda v: pa * v * v / (2 * H) if v <= H else Pa - pn * (v - H)
    I = lambda v: pa * v ** 3 / (6 * H) if v <= H else pa * H * H / 6 + Pa * (v - H) - pn * (v - H) ** 2 / 2
    M = [T * max(0, v - za) - I(v) for v in z]
    near('Mmax', max(M), 375.5, .2)
    near('Mmax 位置', z[M.index(max(M))], 6.74, .01)
    near('樁尖 M', M[-1], 0, .01)
    v1 = [(632 + .55 * P(v), Y(v)) for v in z if v <= za]
    v2 = [(632 + .55 * (P(v) - T), Y(v)) for v in z if v >= za]
    return dict(v=points([(632, Y(0))] + v1 + v2), m=points([(790 + .3 * m, Y(v)) for v, m in zip(z, M)]))


if __name__ == '__main__':
    main(HERE, dict(free_vs_fixed=free_vs_fixed, sm2005_1=sm2005_1))
