#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""lecture-SM-U3-1.html 的 2 張計算曲線圖（圖 1-1、6-1；2026-12-25 重寫，原始腳本沒有留存）

python3 gen_figs.py          計算曲線並核對圖上標示值
python3 gen_figs.py --write  寫回 ../../lecture-SM-U3-1.html

座標軸、文字、力的箭頭與標示點寫在 tmpl/*.svg。
其餘 10 張圖沒有計算曲線，直接在講義 HTML 的 <svg> 裡修改。
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
from curvekit import lin, main, near, path  # noqa: E402


def k_vs_disp():
    """φ = 30°；K 由 K0 以指數漸近到 Ka／Kp（示意形狀），橫軸 Δ/H（%），縱軸 log2 K"""
    X, Y = lambda d: 230 + 82 * d, lambda K: 215 - 75 * math.log2(K)
    k0, ka, kp = .5, 1 / 3, 3.0
    act = lambda d: ka + (k0 - ka) * math.exp(-d / .0833)
    pas = lambda d: kp - (kp - k0) * math.exp(-d / 1.1667)
    return dict(active=path([(X(-d), Y(act(d))) for d in lin(0, 1.5, 1500)]),
                passive=path([(X(d), Y(pas(d))) for d in lin(0, 6.3, 1500)]))


def coulomb_wedge():
    """H = 6、γ = 18、φ = 30°、δ = 20°、α = 10°、θ = 6°；β 由 35° 掃到 80°"""
    r = math.radians
    H, g, ph, de, al, th = 6.0, 18.0, r(30), r(20), r(10), r(6)

    def Pa(beta):
        b = r(beta)
        xD = H * math.tan(th)
        xB = (H - xD * math.tan(al)) / (math.tan(b) - math.tan(al))
        W = g * abs(xD * xB * math.tan(b) - xB * H) / 2
        return W * math.sin(b - ph) / math.cos(b - ph - de + th)

    c = [(b, Pa(b)) for b in lin(35, 80, 900)]
    b, p = max(c, key=lambda t: t[1])
    near('Pa,max', p, 94.4, .1)
    near('βcr', b, 51.3, .1)
    a = math.pi / 2 + th                                # 與 Coulomb 公式對照
    q = math.sqrt(math.sin(ph + de) * math.sin(ph - al) / (math.sin(a - de) * math.sin(a + al)))
    ka = math.sin(a + ph) ** 2 / (math.sin(a) ** 2 * math.sin(a - de) * (1 + q) ** 2)
    near('Ka', ka, .291, .001)
    near('½γH²Ka', g * H * H * ka / 2, p, .1)
    return dict(pa=path([(710 + 5 * (v - 35), 300 - 2.027 * w) for v, w in c]))


if __name__ == '__main__':
    main(HERE, dict(k_vs_disp=k_vs_disp, coulomb_wedge=coulomb_wedge))
