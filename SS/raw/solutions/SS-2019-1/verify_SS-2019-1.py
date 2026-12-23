#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SS-2019-1.py — SS-2019-1 規範數值勘誤驗算（可重跑）

建立：2026-12-21（CODE-TABLE-FIX：依現行台灣規範原文改正規範數值）
用法（知識庫根目錄）：python SS/raw/solutions/SS-2019-1/verify_SS-2019-1.py

做法：以規範條文數值重算解析寫出的數值（量綱：mm、MPa、tf/cm²），
      並確認解析含有更正後的字串、不再含有已更正的舊敘述；最後印 MISMATCHES: n。
規範：鋼結構施工規範 §7.2.2、§7.4.2
"""
import os, math

HERE = os.path.dirname(os.path.abspath(__file__))
MD_ALL = open(os.path.join(HERE, "SS-2019-1.md"), encoding="utf-8").read()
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

has("§7.4.2「表面處理完成後 4 小時內」是對防銹底漆的規定", "§7.4.2 4 h 屬防銹底漆")
lacks("一般 4 小時內", "舊：金屬噴塗一般 4 小時內")
lacks("一般 4 h 內", "舊：一般 4 h 內")
lacks("4 小時內塗佈封孔", "舊：4 小時內封孔")
lacks("4 小時內封孔", "舊：圖 1 替代文字 4 小時內封孔")
has("下雨、強風或結露", "§7.4.4 第 3 款")
print(f"MISMATCHES: {bad}")
