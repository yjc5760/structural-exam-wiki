#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SS-2019-3.py — SS-2019-3 勘誤驗算（可重跑）

建立：2026-12-25（SS 題解稽核報告 2026-12-25 逐項核對後的勘誤）
用法（知識庫根目錄）：python SS/raw/solutions/SS-2019-3/verify_SS-2019-3.py

做法：以條文數值與基本力學獨立重算解析寫出的數值，
      並確認解析已含更正後的內容、不再含已更正的舊敘述；最後印 MISMATCHES: n。
依據：力平衡；鋼結構容許應力設計法規範（99 年版）§7.2.3
"""
import os, math

HERE = os.path.dirname(os.path.abspath(__file__))
MD_ALL = open(os.path.join(HERE, "SS-2019-3.md"), encoding="utf-8").read()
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

MB=12.0; k=3; RA=MB*2/3/3; RC=MB/3/6
num("RA（向左）",RA,2.67); num("RC（向右）",RC,0.67); num("RB",RA-RC,2.00)
num("繞 C 力矩平衡（應為 0）", RA*9-(RA-RC)*6-MB, 0, 1e-9)
E=2040; Fy=2.5
num("fa/Fa",(12/83.4)/(12*math.pi**2*E/(23*(600/4.56)**2)),0.237,.002)
num("A-B 撓曲比",800/1170/1.5,0.456,.001)
has("= 2.00$ tf"); lacks("R_B = 3.33"); lacks("線性折減")
print(f"MISMATCHES: {bad}")
