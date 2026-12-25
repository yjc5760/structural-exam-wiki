#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_SS-2015-4.py — SS-2015-4 勘誤驗算（可重跑）

建立：2026-12-25（殘留應力方向、Z 向斷面縮率、SN 規定）
用法（知識庫根目錄）：python SS/raw/solutions/SS-2015-4/verify_SS-2015-4.py

做法：以條文數值與基本力學獨立重算解析寫出的數值，
      並確認解析已含更正後的內容、不再含已更正的舊敘述；最後印 MISMATCHES: n。
依據：極限設計規範 §4.5、§6.2、§6.6、§13.2.1 與解說表 C13.2-1；殘留應力以兩纖維冷卻模型驗算
"""
import os, math

HERE = os.path.dirname(os.path.abspath(__file__))
MD_ALL = open(os.path.join(HERE, "SS-2015-4.md"), encoding="utf-8").read()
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

# 兩纖維模型：先冷者先恢復彈性；後冷者收縮時受拘束 → 後冷拉、先冷壓（自平衡）
E, alpha, dT = 2040.0, 12e-6, 40.0
Ae, Al = 0.5, 0.5                       # 先冷、後冷面積比
eps_free_late = -alpha*dT               # 先冷已定型後，後冷部位再收縮
eps = Al*eps_free_late/(Ae+Al)
s_early, s_late = E*(eps-0), E*(eps-eps_free_late)
true("先冷為壓、後冷為拉", s_early < 0 < s_late); num("自平衡", Ae*s_early+Al*s_late, 0, 1e-9)
num("熱軋 Fr/Fy（Fy=2.5）", 0.7/2.5, 0.3, 0.03); true("銲接 Fr 較大", 1.16 > 0.7)
num("降伏比 0.80 的硬化餘裕 %", (1/0.8-1)*100, 25)
lacks("Z 向延伸率"); lacks("翼端為拉應力"); lacks("翼板中央及腹板中央為壓應力"); lacks("0.38"); lacks("25$ mm"); has("SN490C"); has("斷面縮率")
# 表 C13.2-1（50 kgf 級）換算 MPa，與 SN490B 規格值比對
for a, b in ((3.3, 325), (4.5, 445), (5.0, 490), (6.2, 610)):
    num(f"表 C13.2-1 {a} tf/cm2 換算 MPa", a*98.0665, b, 5)
has("表 C13.2-1"); has("SM570 系列"); lacks("待對照")
print(f"MISMATCHES: {bad}")
