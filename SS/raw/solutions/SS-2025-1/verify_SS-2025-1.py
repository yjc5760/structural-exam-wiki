#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SS-2025-1.py — SS-2025-1 勘誤驗算（可重跑）

建立：2026-12-25（依 SS 題解稽核報告逐項核對後更正）
用法（知識庫根目錄）：python SS/raw/solutions/SS-2025-1/verify_SS-2025-1.py

做法：以條文數值與基本力學獨立重算解析寫出的數值，
      並確認解析已含更正後的內容、不再含已更正的舊敘述；最後印 MISMATCHES: n。
依據：鋼結構極限設計法規範及解說（99 年版） 表 4.5-1、§7.2.2
"""
import os, math

HERE = os.path.dirname(os.path.abspath(__file__))
MD_ALL = open(os.path.join(HERE, "SS-2025-1.md"), encoding="utf-8").read()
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

def Lr(ry, X1, X2, FL): return ry*X1/FL*math.sqrt(1 + math.sqrt(1 + X2*FL*FL))

E, G, Fy, Fr = 2040, 810, 2.5, 1.16
bf, tf, hw, tw = 30, 1.5, 42, 1.5; d = hw + 2*tf
Ag = 2*bf*tf + hw*tw; Iy = 2*tf*bf**3/12 + hw*tw**3/12; ry = math.sqrt(Iy/Ag)
Sx = (bf*d**3 - (bf - tw)*hw**3)/12/(d/2); J = (2*bf*tf**3 + (d - tf)*tw**3)/3; Cw = Iy*(d - tf)**2/4
X1 = math.pi/Sx*math.sqrt(E*G*J*Ag/2); X2 = 4*Cw/Iy*(Sx/G/J)**2
num("λrf = 28/√(Fy-Fr)", 28/math.sqrt(Fy - Fr), 24.19, 0.01)
num("Lr (m)", Lr(ry, X1, X2, Fy - Fr)/100, 13.6, 0.05)
num("φbMn (t·m)", 0.9*Fy*(2*bf*tf*(hw/2 + tf/2) + tw*hw**2/4)/100, 58.93, 0.05)
has("24.19"); lacks("15.81")
print(f"MISMATCHES: {bad}")
