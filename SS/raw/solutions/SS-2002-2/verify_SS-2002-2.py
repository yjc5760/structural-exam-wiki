#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SS-2002-2.py — SS-2002-2 勘誤驗算（可重跑）

建立：2026-12-25（SS 題解稽核報告 2026-12-25 逐項核對後的勘誤）
用法（知識庫根目錄）：python SS/raw/solutions/SS-2002-2/verify_SS-2002-2.py

做法：以條文數值與基本力學獨立重算解析寫出的數值，
      並確認解析已含更正後的內容、不再含已更正的舊敘述；最後印 MISMATCHES: n。
依據：鋼結構容許應力設計法規範（99 年版）§7.2.1(3)、§7.2.3
"""
import os, math

HERE = os.path.dirname(os.path.abspath(__file__))
MD_ALL = open(os.path.join(HERE, "SS-2002-2.md"), encoding="utf-8").read()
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

num("20bf/√Fy cm",20*30/math.sqrt(2.5),379,1); num("1400/((d/Af)Fy) cm",1400/((30.3/45)*2.5),832,1)
Ma=1.65*1373/100; Msw=.097*14**2/8; num("Ma",Ma,22.655,.001); num("Pa",(Ma-Msw)/3.5,5.79,.005)
lacks("137900"); lacks("：內插；"); has("0.60F_y")
print(f"MISMATCHES: {bad}")
