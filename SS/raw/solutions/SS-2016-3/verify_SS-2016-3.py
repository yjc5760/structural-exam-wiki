#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SS-2016-3.py — SS-2016-3 勘誤驗算（可重跑）

建立：2026-12-25（殘留應力來源方向、曲線段數）
用法（知識庫根目錄）：python SS/raw/solutions/SS-2016-3/verify_SS-2016-3.py

做法：以條文數值與基本力學獨立重算解析寫出的數值，
      並確認解析已含更正後的內容、不再含已更正的舊敘述；最後印 MISMATCHES: n。
依據：殘留應力自平衡；切線模數理論
"""
import os, math

HERE = os.path.dirname(os.path.abspath(__file__))
MD_ALL = open(os.path.join(HERE, "SS-2016-3.md"), encoding="utf-8").read()
# 頁尾修正紀錄會引用舊值，比對時略過
MD = "\n".join(l for l in MD_ALL.splitlines() if not l.startswith(("*修正日期", "*本次修正")))
bad = 0
def num(name, val, claim, tol=0.05):
    global bad
    ok = abs(val - claim) <= tol
    bad += (not ok)
    print(f"{'OK ' if ok else 'NG '} {name}: 重算 {val:.4g} vs 解析 {claim}")
def true(name, ok):
    global bad
    bad += (not ok)
    print(f"{'OK ' if ok else 'NG '} {name}")
def has(s, name=""):
    true(f"含「{name or s[:40]}」", s in MD)
def lacks(s, name=""):
    true(f"已無「{name or s[:40]}」", s not in MD)

E, Fy = 2040.0, 2.5; Fr = Fy/4; FPL = Fy-Fr
num("FPL", FPL, 1.875, 1e-9); L1 = math.pi*math.sqrt(E/FPL); num("L/r 1", L1, 103.6)
num("L/r 2", L1/math.sqrt(27), 19.9); Fm = FPL+(Fy+Fr-FPL)/3
num("中間塊增量", Fy+Fr-FPL, 1.25, 1e-9); num("Fmax", Fm, 2.29, 0.005); num("L/r 3", math.pi*math.sqrt(E/27/Fm), 18.0)
has("後冷部位受拉、先冷部位受壓"); has("焊縫鄰近區域受拉"); lacks("先冷部位受拉"); lacks("三段式"); lacks("沒有乘 3")
print(f"MISMATCHES: {bad}")
