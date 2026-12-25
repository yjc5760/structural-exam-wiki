#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SS-2007-4.py — SS-2007-4 勘誤驗算（可重跑）

建立：2026-12-25（依 SS 題解稽核報告逐項核對後更正）
用法（知識庫根目錄）：python SS/raw/solutions/SS-2007-4/verify_SS-2007-4.py

做法：以條文數值與基本力學獨立重算解析寫出的數值，
      並確認解析已含更正後的內容、不再含已更正的舊敘述；最後印 MISMATCHES: n。
依據：鋼結構極限設計法規範及解說（99 年版） 圖 C4.3-2（有側移對位圖）
"""
import os, math

HERE = os.path.dirname(os.path.abspath(__file__))
MD_ALL = open(os.path.join(HERE, "SS-2007-4.md"), encoding="utf-8").read()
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

def Ks(GA, GB):
    """有側移對位圖精確式（二分法）"""
    f = lambda K: (GA*GB*(math.pi/K)**2 - 36)/(6*(GA + GB)) - (math.pi/K)/math.tan(math.pi/K)
    a, b = 1.0001, 20.0
    for _ in range(200):
        m = (a + b)/2
        if f(a)*f(m) <= 0: b = m
        else: a = m
    return a

num("G_D", 37.50/28.33, 1.324, 0.001)
num("K_AD", Ks(10, 1.3237), 1.97, 0.01)
num("K_FH", Ks(1.412, 0.3704), 1.27, 0.01)
has("1.324"); lacks("K_{FH} = 1.28")
print(f"MISMATCHES: {bad}")
