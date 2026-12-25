#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SS-2017-2.py — SS-2017-2 勘誤驗算（可重跑）

建立：2026-12-25（依 SS 題解稽核報告逐項核對後更正）
用法（知識庫根目錄）：python SS/raw/solutions/SS-2017-2/verify_SS-2017-2.py

做法：以條文數值與基本力學獨立重算解析寫出的數值，
      並確認解析已含更正後的內容、不再含已更正的舊敘述；最後印 MISMATCHES: n。
依據：鋼結構極限設計法規範及解說（99 年版） §10.3.5、§10.3.6；鋼結構容許應力設計法規範及解說（99 年版） 表 10.3-1、表 10.3-2、表 C10.3-2
"""
import os, math

HERE = os.path.dirname(os.path.abspath(__file__))
MD_ALL = open(os.path.join(HERE, "SS-2017-2.md"), encoding="utf-8").read()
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

num("A490 摩阻／承壓 X", 1.47/2.80, 0.52, 0.01)
num("F10T 摩阻／承壓 X", 1.41/2.68, 0.53, 0.01)
num("M20 預拉力 16.5 tf (kN)", 16.5*9.80665, 162, 0.5)
num("M22 預拉力 19.9 tf (kN)", 19.9*9.80665, 195, 0.5)
has("1.41 tf/cm² | 1.87 tf/cm² | 2.68"); has("§10.3.6"); lacks("2.81"); lacks("| 設計法 | LRFD |")
print(f"MISMATCHES: {bad}")
