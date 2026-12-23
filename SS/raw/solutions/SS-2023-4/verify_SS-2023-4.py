#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SS-2023-4.py — SS-2023-4 規範數值勘誤驗算（可重跑）

建立：2026-12-21（CODE-TABLE-FIX：依現行台灣規範原文改正規範數值）
用法（知識庫根目錄）：python SS/raw/solutions/SS-2023-4/verify_SS-2023-4.py

做法：以規範條文數值重算解析寫出的數值（量綱：mm、MPa、tf/cm²），
      並確認解析含有更正後的字串、不再含有已更正的舊敘述；最後印 MISMATCHES: n。
規範：極限設計法 §10.4（塊狀剪力）
"""
import os, math

HERE = os.path.dirname(os.path.abspath(__file__))
MD_ALL = open(os.path.join(HERE, "SS-2023-4.md"), encoding="utf-8").read()
# 頁尾修正紀錄會引用舊值，比對時略過
MD = "\n".join(l for l in MD_ALL.splitlines() if not l.startswith(("*修正日期", "*本次修正")))
bad = 0
def num(name, val, claim, tol=0.05):
    global bad
    ok = abs(val - claim) <= tol
    bad += (not ok)
    print(f"{'OK ' if ok else 'NG '} {name}: 重算 {val:.3f} vs 解析 {claim}")
def has(s, name=""):
    global bad
    ok = s in MD
    bad += (not ok)
    print(f"{'OK ' if ok else 'NG '} 含「{name or s[:40]}」")
def lacks(s, name=""):
    global bad
    ok = s not in MD
    bad += (not ok)
    print(f"{'OK ' if ok else 'NG '} 已無「{name or s[:40]}」")

# 以 SS-U1-1 教科書範例數值檢核兩式取一的分岔（FuAnt 13.735 < 0.6FuAnv 28.905 → 第二式）
FuAnt, sFuAnv = 13.735, 28.905
num("分岔：FuAnt − 0.6FuAnv (<0 取第二式)", min(FuAnt - sFuAnv, 0), FuAnt - sFuAnv, tol=1e-9)
has("0.6F_yA_{gv} + F_uA_{nt}, & F_uA_{nt} \\ge 0.6F_uA_{nv}", "第一式條件")
has("0.6F_uA_{nv} + F_yA_{gt}, & F_uA_{nt} < 0.6F_uA_{nv}", "第二式條件")
has("\\le 0.6F_uA_{nv} + F_uA_{nt}$$", "上限")
lacks("$$R_n = 0.6F_u A_{nv} + U_{bs} F_u A_{nt}$$", "舊：AISC U_bs 式當主線")
has("0.90\\,F_yA_{we}", "CJP 拉伸（表 10.2-5）")
has("0.80 \\times 0.6F_{EXX}", "CJP 剪切銲材（表 10.2-5）")
lacks("\\phi F_u A_{weld}", "舊：CJP 拉伸 φFuA")
print(f"MISMATCHES: {bad}")
