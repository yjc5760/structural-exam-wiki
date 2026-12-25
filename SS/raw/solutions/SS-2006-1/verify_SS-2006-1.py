#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SS-2006-1.py — SS-2006-1 勘誤驗算（可重跑）

建立：2026-12-25（λp、Mcr、Cb 改依本國規範）
用法（知識庫根目錄）：python SS/raw/solutions/SS-2006-1/verify_SS-2006-1.py

做法：以條文數值與基本力學獨立重算解析寫出的數值，
      並確認解析已含更正後的內容、不再含已更正的舊敘述；最後印 MISMATCHES: n。
依據：極限設計規範 表 4.5-1、§7.2.2、§7.2.3 式 (7.2-10)(7.2-11)
"""
import os, math

HERE = os.path.dirname(os.path.abspath(__file__))
MD_ALL = open(os.path.join(HERE, "SS-2006-1.md"), encoding="utf-8").read()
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

num("17/√2.5", 17/2.5**0.5, 10.75, 0.01); num("65/√36 ksi", 65/6, 10.8, 0.05)
num("單位換算 65/√ksi → tf/cm²", 65/(1/0.070307)**0.5, 17.2, 0.1)
cb = lambda r: min(1.75+1.05*r+0.3*r*r, 2.3)
num("Cb(−1)", cb(-1), 1.0, 1e-9); num("Cb(+1)", cb(1), 2.3, 1e-9)
# 兩種 Mcr 寫法相同（任意斷面數值）
E,G,Iy,J,Cw,Lb = 2040.,810.,11300.,350.,1.28e7,1200.
a = math.pi/Lb*math.sqrt(E*Iy*G*J+(math.pi*E/Lb)**2*Iy*Cw); b = math.pi/Lb*math.sqrt(E*Iy*G*J)*math.sqrt(1+math.pi**2*E*Cw/(G*J*Lb**2))
num("Mcr 兩式比", a/b, 1.0, 1e-9)
has(r"\frac{17}{\sqrt{F_y}}"); lacks("雙軸不對稱"); lacks(r"$65/\sqrt{F_y}$） |"); lacks("單位 kgf/cm²）\n")
print(f"MISMATCHES: {bad}")
