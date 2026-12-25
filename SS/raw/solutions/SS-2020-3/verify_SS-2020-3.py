#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SS-2020-3.py — SS-2020-3 勘誤驗算（可重跑）

建立：2026-12-25（依 SS 題解稽核報告逐項核對後更正）
用法（知識庫根目錄）：python SS/raw/solutions/SS-2020-3/verify_SS-2020-3.py

做法：以條文數值與基本力學獨立重算解析寫出的數值，
      並確認解析已含更正後的內容、不再含已更正的舊敘述；最後印 MISMATCHES: n。
依據：鋼結構極限設計法規範及解說（99 年版） §7.2、§8.2；考卷第 3 頁參考資料
"""
import os, math

HERE = os.path.dirname(os.path.abspath(__file__))
MD_ALL = open(os.path.join(HERE, "SS-2020-3.md"), encoding="utf-8").read()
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

A = 2*40*2.2 + 35.6*1.2
Zx = 40*2.2*(40 - 2.2) + 1.2*35.6**2/4
Zy = 2.2*40**2/2 + 35.6*1.2**2/4
num("A（考卷 218.7）", A, 218.7, 0.05); num("Zx（考卷 3707）", Zx, 3707, 1); num("Zy（考卷 1773）", Zy, 1773, 1)
tw = lambda x: 0.64/(1 - x)*2 - 0.32
us = lambda x: 1/(1 - x)
true("單曲率 Pu/Pe1 = 0.125 兩式相等", abs(tw(0.125) - us(0.125)) < 1e-9)
true("0.10 台灣較小、0.20 台灣較大", tw(0.10) < us(0.10) and tw(0.20) > us(0.20))
lacks("沒有任何參考公式"); lacks("並未提供任何參考公式"); has("參考資料")
print(f"MISMATCHES: {bad}")
