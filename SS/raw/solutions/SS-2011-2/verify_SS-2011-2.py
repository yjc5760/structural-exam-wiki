#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SS-2011-2.py — SS-2011-2 勘誤驗算（可重跑）

建立：2026-12-25（依 SS 題解稽核報告逐項核對後更正）
用法（知識庫根目錄）：python SS/raw/solutions/SS-2011-2/verify_SS-2011-2.py

做法：以條文數值與基本力學獨立重算解析寫出的數值，
      並確認解析已含更正後的內容、不再含已更正的舊敘述；最後印 MISMATCHES: n。
依據：以微分方程 tan(kL)/(kL) = n/(n-1) 獨立求解
"""
import os, math

HERE = os.path.dirname(os.path.abspath(__file__))
MD_ALL = open(os.path.join(HERE, "SS-2011-2.md"), encoding="utf-8").read()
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

def x(n):
    f = lambda t: math.tan(t)/t - n/(n - 1)
    a, b = 0.01, 1.5707
    for _ in range(200):
        m = (a + b)/2
        if f(m) < 0: a = m
        else: b = m
    return a
s = [n*(x(n)/math.pi)**2 for n in (2, 4)]
num("架(I) ΣPcr/(π²EI/L²)", s[0], 0.275, 0.001)
num("架(II) ΣPcr/(π²EI/L²)", s[1], 0.289, 0.001)
num("比值", s[0]/s[1], 0.952, 0.002)
has("0.275"); has("0.289")
print(f"MISMATCHES: {bad}")
