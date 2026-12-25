#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SS-2017-3.py — SS-2017-3 勘誤驗算（可重跑）

建立：2026-12-25（依 SS 題解稽核報告逐項核對後更正）
用法（知識庫根目錄）：python SS/raw/solutions/SS-2017-3/verify_SS-2017-3.py

做法：以條文數值與基本力學獨立重算解析寫出的數值，
      並確認解析已含更正後的內容、不再含已更正的舊敘述；最後印 MISMATCHES: n。
依據：鋼結構容許應力設計法規範及解說（99 年版） §6.2
"""
import os, math

HERE = os.path.dirname(os.path.abspath(__file__))
MD_ALL = open(os.path.join(HERE, "SS-2017-3.md"), encoding="utf-8").read()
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

E, kl, Cc = 2040, 177.9, 128
Fy = 2*math.pi**2*E/Cc**2
Fa = 12*math.pi**2*E/(23*kl**2)
r = kl/Cc
num("Fy 反推", Fy, 2.458, 0.001)
num("Fa（彈性）", Fa, 0.332, 0.0005)
num("Fa/Fy", Fa/Fy, 0.135, 0.0005)
num("誤套非彈性式之 Fa/Fy", (1 - r*r/2)/(5/3 + 3*r/8 - r**3/8), 0.0185, 0.0006)
lacks("0.3313"); lacks("偏保守？")
print(f"MISMATCHES: {bad}")
