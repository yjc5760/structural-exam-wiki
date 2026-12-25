#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SS-2012-2.py — SS-2012-2 勘誤驗算（可重跑）

建立：2026-12-25（側撐間距 170ry/√Fy 更正為 170ry/Fy）
用法（知識庫根目錄）：python SS/raw/solutions/SS-2012-2/verify_SS-2012-2.py

做法：以條文數值與基本力學獨立重算解析寫出的數值，
      並確認解析已含更正後的內容、不再含已更正的舊敘述；最後印 MISMATCHES: n。
依據：極限設計規範 13.6.1、13.6.7、7.2.4 式 (7.2-13)
"""
import os, math

HERE = os.path.dirname(os.path.abspath(__file__))
MD_ALL = open(os.path.join(HERE, "SS-2012-2.md"), encoding="utf-8").read()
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

num("170/3.3", 170/3.3, 51.5); num("170/2.5", 170/2.5, 68.0); num("170/3.5", 170/3.5, 48.6)
num("AISC 341-10 0.086E/Fy", 0.086*2040/3.5, 50.1)
num("Lpd = 170ry/Fy 之 M1/M2", (170-250)/150, -0.53, 0.005)
num("均勻彎矩 Lpd 係數", 250-150, 100)
true("本國略嚴", 170/3.5 < 0.086*2040/3.5)
has("170r_y/F_y"); has("1.25 倍"); has("45 mm 以下"); has("最大層間變位角")
lacks(r"170r_y/\sqrt{F_y}"); lacks("93.6"); lacks("107.5"); lacks("90.9r_y"); lacks("√Fy")
print(f"MISMATCHES: {bad}")
