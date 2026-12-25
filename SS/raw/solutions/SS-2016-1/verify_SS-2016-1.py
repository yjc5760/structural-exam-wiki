#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SS-2016-1.py — SS-2016-1 勘誤驗算（可重跑）

建立：2026-12-25（SS 題解稽核報告 2026-12-25 逐項核對後的勘誤）
用法（知識庫根目錄）：python SS/raw/solutions/SS-2016-1/verify_SS-2016-1.py

做法：以條文數值與基本力學獨立重算解析寫出的數值，
      並確認解析已含更正後的內容、不再含已更正的舊敘述；最後印 MISMATCHES: n。
依據：容許應力設計法、極限設計法規範（99 年版）表 4.5-1；平板彈性挫屈理論
"""
import os, math

HERE = os.path.dirname(os.path.abspath(__file__))
MD_ALL = open(os.path.join(HERE, "SS-2016-1.md"), encoding="utf-8").read()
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

num("ASD 熱軋梁翼板 λr",25/math.sqrt(2.5),15.8); num("LRFD 熱軋梁翼板 λr",37/math.sqrt(2.5-.7),27.6)
has("16/\\sqrt{F_y}"); has("37/\\sqrt{F_y - F_r}"); lacks("公式與 ASD 相同"); lacks("23.9$（兩端固定）"); lacks("並無對應")
print(f"MISMATCHES: {bad}")
