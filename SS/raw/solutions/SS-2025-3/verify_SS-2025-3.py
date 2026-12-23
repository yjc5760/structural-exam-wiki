#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify_SS-2025-3.py — SS-2025-3 數值與規範敘述驗算（可重跑）
建立：2026-12-23（落實檢查）。用法（知識庫根目錄）：python SS/raw/solutions/SS-2025-3/verify_SS-2025-3.py
規範：極限設計法 7.2。
"""
import math, os
MD_ALL = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "SS-2025-3.md"), encoding="utf-8").read()
MD = "\n".join(l for l in MD_ALL.splitlines() if "修正日期" not in l)   # 修正紀錄會引用舊值，略過
bad = 0


def num(name, val, claim, tol):
    """claim 為解析裡的字串；重算值要相符，且字串要出現在解析中"""
    global bad
    ok = abs(val - float(claim.replace("{,}", "").replace(",", ""))) <= tol and claim in MD
    bad += not ok
    print("OK " if ok else "NG ", name, round(val, 4), claim)


def text(name, s, want=True):
    global bad
    ok = (s in MD) == want
    bad += not ok
    print("OK " if ok else "NG ", name)


d, bf, tw, tf, Ix, Fy, Fr, Lb, Lp = 70.0, 30.0, 1.3, 2.4, 197000.0, 3.5, 0.7, 3.0, 3.4
Sx = Ix / (d / 2)
Z1 = (bf * d ** 2 - (bf - tw) * (d - 2 * tf) ** 2) / 4                       # 封閉式
Z2 = 2 * bf * tf * (d - tf) / 2 + tw * (d - 2 * tf) ** 2 / 4                 # 分塊
assert abs(Z1 - Z2) < 1e-6 and Lb < Lp
Mp, Mr = Fy * Z1, (Fy - Fr) * Sx
num("Sx", Sx, "5{,}628.6", 0.05); num("Zx", Z1, "6{,}248.8", 0.05)
num("Mp = Mn", Mp, "21{,}871", 0.6); num("Mp (tf·m)", Mp / 100, "218.7", 0.05)
num("Mr", Mr, "15{,}760", 0.6); num("Mr (tf·m)", Mr / 100, "157.6", 0.05)
num("φbMn（參考）", 0.9 * Mp, "19{,}684", 0.6)
# 殘留應力愈大，Lr 愈長：Lr = (ry X1/FL) sqrt(1 + sqrt(1 + X2 FL²))
Lr = lambda FL: 1 / FL * math.sqrt(1 + math.sqrt(1 + 2.0 * FL ** 2))
assert Lr(Fy - Fr) > Lr(Fy)
text("Lr 變長、非彈性範圍變寬", "$L_r$ 隨之變長")
text("舊：縮短了非彈性 LTB 的範圍", "縮短了非彈性", want=False)
print(f"MISMATCHES: {bad}")
