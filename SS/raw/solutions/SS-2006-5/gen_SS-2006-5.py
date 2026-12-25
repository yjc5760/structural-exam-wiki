#!/usr/bin/env python3
"""
SS-2006-5 箱型柱－H 型鋼梁抗彎接頭細部、未設連續板之破壞情形 — 圖解腳本（概念題）

用法：
    python3 gen_SS-2006-5.py [輸出目錄]

尺寸為示範（柱 □600×600×28、梁 H600×200×11×17、隔板 20 mm），依比例繪製；
柱壁變形以兩端固定板條受集中力的撓曲線計算後放大，只看形狀不看量值。
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "..", "..", "skills", "struct-diagram", "scripts"))
from structdraw import Canvas, C, compose

OUT = sys.argv[1] if len(sys.argv) > 1 else "figs"
TAG = "SS-2006-5"

# ── 示範尺寸（mm） ──
BC, TC = 600.0, 28.0            # 箱型柱外寬、板厚
D, BF, TW, TF = 600.0, 200.0, 11.0, 17.0
TD = 20.0                       # 連續板（內橫隔板）厚
GAP = 8.0                       # 梁翼板根部間隙
STEEL, CUT = "#E8ECF2", "#C9D2DF"
WELD = C["load"]


def rect(cv, x0, y0, x1, y1, fill=STEEL, stroke=C["member"], w=1.4):
    cv.polygon([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fill=fill, stroke=stroke, w=w)


def hline(cv, x0, y0, x1, y1, color=C["text"], w=1.6, dash=None):
    """像素座標直線"""
    d = f' stroke-dasharray="{dash}"' if dash else ""
    cv.parts.append(f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="{color}" stroke-width="{w}"{d}/>')


def leader(cv, tip, elbow, end, brk=None, color=C["text"]):
    """箭頭線：tip 為模型座標；elbow、end 為像素座標；brk＝折斷點（折斷箭頭指向開槽側板件）"""
    tx, ty = cv.P(tip)
    pts = [end, elbow] + ([brk] if brk else []) + [(tx, ty)]
    cv.parts.append('<polyline points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) + f'" fill="none" stroke="{color}" stroke-width="1.5"/>')
    x0, y0 = pts[-2]; a = math.atan2(ty - y0, tx - x0)
    p = [(tx, ty)] + [(tx - 10*math.cos(a) + s*3.6*math.sin(a), ty - 10*math.sin(a) - s*3.6*math.cos(a)) for s in (1, -1)]
    cv.parts.append('<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in p) + f'" fill="{color}"/>')


def bevel(cv, x, y, side, color=WELD):
    """單斜口開槽銲符號：垂直邊恆在左、斜邊在右。side=+1 畫在基線下（箭頭側）、−1 畫在基線上（另側）"""
    hline(cv, x, y, x, y + side*16, color, 2.2); hline(cv, x, y, x + 14, y + side*16, color, 2.2)


def fillet(cv, x, y, side, color=WELD):
    """填角銲符號：垂直邊恆在左"""
    cv.parts.append(f'<polygon points="{x},{y} {x},{y+side*15} {x+15},{y}" fill="none" stroke="{color}" stroke-width="2.2"/>')


def backing(cv, x, y, side, color=WELD):
    """背襯板符號：矩形，畫在開槽符號的對側"""
    yy = y if side > 0 else y - 9
    cv.parts.append(f'<rect x="{x-3}" y="{yy}" width="20" height="9" fill="none" stroke="{color}" stroke-width="2"/>')


def flag(cv, x, y, color=WELD):
    """工地銲：基線與箭頭線轉折處的實心小旗"""
    hline(cv, x, y, x, y - 24, color, 2)
    cv.parts.append(f'<polygon points="{x},{y-24} {x+15},{y-18} {x},{y-12}" fill="{color}"/>')


def tail(cv, x, y, s, right=True):
    k = 1 if right else -1
    hline(cv, x, y, x + k*10, y - 9); hline(cv, x, y, x + k*10, y + 9)
    cv.text_px(x + k*16, y, s, 12.5, C["text"], "start" if right else "end")


def fig1_detail():
    s = 0.55
    cv = Canvas(1360, 740, sx=s, ox=620, oy=355)          # 原點：柱右側外面、梁深中央
    cv.panel("立面細部（沿梁腹板中心剖切）", "示範尺寸：柱 □600×600×28、梁 H600×200×11×17、隔板 20 mm；依比例繪製")
    # 箱型柱：左右柱壁剖面
    y0, y1 = -520, 470
    for x in (-BC, -TC):
        rect(cv, x, y0, x + TC, y1, CUT)
    for yy in (y0, y1):                                    # 折斷線
        cv.poly([(-BC - 25, yy), (-BC*0.56, yy), (-BC*0.52, yy + 22), (-BC*0.48, yy - 22), (-BC*0.44, yy), (25, yy)], C["muted"], 1.2)
    cv.text((-BC/2, 405), "箱型柱", 15, C["text"], weight="700")
    # 連續板（內橫隔板）
    yf = D/2 - TF/2
    for sg in (1, -1):
        rect(cv, -BC + TC, sg*yf - TD/2, -TC, sg*yf + TD/2, "#CDE6DF", C["bmd"], 1.8)
        # 三面 CJP（以左側柱壁示意）、第四面 ESW（右側柱壁）
        cv.polygon([(-BC + TC, sg*yf - TD/2 - 4), (-BC + TC + 20, sg*yf - TD/2), (-BC + TC, sg*yf + TD/2 + 4)], WELD)
        rect(cv, -TC - 24, sg*yf - TD/2 - 1, -TC, sg*yf + TD/2 + 1, "#E9A79F", WELD, 1)
        for e in (1, -1):
            rect(cv, -TC - 24, sg*yf + e*(TD/2 + 1), -TC, sg*yf + e*(TD/2 + 13), C["member2"], C["member"], 0.8)
    cv.text((-BC/2, yf + 30), "連續板（內橫隔板）", 13, C["bmd"], weight="700")
    cv.text((-BC/2, -yf - 32), "連續板（內橫隔板）", 13, C["bmd"], weight="700")
    cv.text((-BC/2, 0), "節點域", 15, C["accent"], weight="700")
    cv.text((-BC/2, -40), "（兩片柱側壁承剪）", 12, C["accent"])
    # 梁
    xb, xe = 12.0, 520.0
    r = 38.0                                               # 扇形孔
    web = [(xb + r*math.sin(math.pi/2*k/12), D/2 - TF - r*math.cos(math.pi/2*k/12)) for k in range(13)]
    pts = web + [(xe, D/2 - TF), (xe, -D/2 + TF)] + [(x, -y) for x, y in reversed(web)]
    cv.polygon(pts, "#F4F6FA", C["member"], 1.4)
    for sg in (1, -1):
        top, bot = (D/2, D/2 - TF) if sg > 0 else (-D/2 + TF, -D/2)
        # 翼板端部單斜口（兩翼板都由上方施銲：根部在下緣、開口朝上）
        cv.polygon([(GAP, bot), (GAP + TF*0.70, top), (xe, top), (xe, bot)], STEEL, C["member"], 1.4)
        cv.polygon([(0, bot), (GAP, bot), (GAP + TF*0.70, top + 3), (0, top + 5)], WELD)
        rect(cv, 0, bot - 9, 34, bot, C["member2"], C["member"], 1)          # 背襯板
    cv.poly([(xe, D/2 + 35), (xe, 40), (xe + 14, 22), (xe - 14, -22), (xe, -40), (xe, -D/2 - 35)], C["muted"], 1.2)
    cv.text((330, -190), "H 型鋼梁", 15, C["text"], weight="700")
    # 剪力板＋高強度螺栓
    rect(cv, 0, -215, 118, 215, "#DCE3EE", C["compr"], 1.8)
    cv.polygon([(0, -215), (9, -215), (9, 215), (0, 215)], WELD)
    for k in range(6):
        cv.circle((68, -175 + 70*k), 11, fill="#FFFFFF", stroke=C["compr"], w=2)
        cv.dot((68, -175 + 70*k), 2.4, fill=C["compr"], w=0)
    # ── 銲接符號 ──
    # A 上翼板：箭頭指開槽側 → 符號在基線下方；背襯板在上方
    Y = 140; leader(cv, (GAP + 5, D/2 + 3), (740, Y), (920, Y), brk=(690, Y + 24))
    flag(cv, 740, Y); bevel(cv, 830, Y, 1); backing(cv, 830, Y, -1); tail(cv, 920, Y, "CJP（單斜口）＋背襯板")
    cv.text_px(936, Y + 20, "銲後 UT；導銲板切除磨平", 12, C["muted"], "start")
    cv.text_px(860, Y - 40, "A　梁上翼板—柱壁", 13.5, WELD, weight="700")
    # B 下翼板：由下方引線（背襯側為箭頭側）→ 開槽符號在基線上方
    Y = 630; leader(cv, (GAP + 5, -D/2 - 9), (740, Y), (920, Y), brk=(690, Y - 24))
    flag(cv, 740, Y); bevel(cv, 830, Y, -1); backing(cv, 830, Y, 1); tail(cv, 920, Y, "CJP（單斜口）＋背襯板")
    cv.text_px(940, Y + 34, "B　梁下翼板—柱壁（由上方施銲；開槽在另側，符號畫在基線上方）", 13.5, WELD, weight="700")
    # C 剪力板－柱壁：雙面填角、工廠銲（無旗）
    Y = 300; leader(cv, (6, 130), (930, Y), (1060, Y))
    fillet(cv, 985, Y, 1); fillet(cv, 985, Y, -1); tail(cv, 1060, Y, "工廠銲（無旗）")
    cv.text_px(935, Y - 30, "C　剪力板—柱壁：兩面填角銲", 13.5, WELD, "start", weight="700")
    # D 螺栓、扇形孔、背襯板
    leader(cv, (79, -35), (920, 405), (935, 405), color=C["compr"])
    cv.text_px(943, 405, "D　梁腹板—剪力板：高強度螺栓（工地鎖緊，傳剪力）", 13.5, C["compr"], "start", weight="700")
    leader(cv, (32, D/2 - TF - 14), (920, 222), (935, 222), color=C["muted"])
    cv.text_px(943, 222, "腹板扇形孔：讓翼板銲道與背襯板通過", 12.5, C["muted"], "start")
    leader(cv, (32, -D/2 - 5), (920, 580), (935, 580), color=C["muted"])
    cv.text_px(943, 580, "背襯板（緊貼柱壁外側，不必切除）", 12.5, C["muted"], "start")
    # E、F 隔板銲接
    Y = 175; leader(cv, (-BC + TC + 8, yf + TD/2 + 3), (200, Y), (60, Y))
    bevel(cv, 115, Y, 1); backing(cv, 115, Y, -1)
    cv.text_px(24, Y - 50, "E　隔板三面—柱壁：CJP", 13, WELD, "start", weight="700")
    cv.text_px(24, Y - 30, "（工廠，封板前施銲）", 12.5, C["text"], "start")
    Y = 610; leader(cv, (-TC - 12, -yf - TD/2 - 14), (240, Y), (200, Y)); tail(cv, 200, Y, "ESW", right=False)
    cv.text_px(24, Y + 28, "F　隔板第四面—柱壁：", 13, WELD, "start", weight="700")
    cv.text_px(24, Y + 48, "電熱熔渣銲（封板後施銲，", 12.5, C["text"], "start")
    cv.text_px(24, Y + 67, "上下以擋板圍成熔池）", 12.5, C["text"], "start")
    path = os.path.join(OUT, f"{TAG}-fig-1-detail.svg")
    compose([cv], cols=1,
            title="圖 1　箱型柱－H 型鋼梁抗彎接頭：翼板 CJP 傳彎矩、剪力板＋螺栓傳剪力、柱內隔板正對梁翼板",
            sub="符號規則：實心小旗＝工地銲、空心圓＝全周銲；基線下方＝箭頭側、上方＝另側；折斷箭頭指向開斜口的板件（梁翼板）",
            note="背襯板在柱壁外側、隔板在柱壁內側，中間隔著整片柱壁，隔板不能當翼板銲道的背襯板",
            path=path)
    return path


def strip(xi, a):
    """兩端固定板條（長 1）在 a 處受單位集中力的撓度（相對值，最大約 1/192）"""
    b = 1 - a
    if xi <= a: return b*b*xi*xi*(3*a - xi*(3*a + b))/6
    return a*a*(1 - xi)**2*(3*b - (1 - xi)*(3*b + a))/6


def fig2_failure():
    W, H = 460, 560
    ps = []
    # (a) 立面：受拉側外凸、受壓側內凹
    cv = Canvas(W, H, sx=0.30, ox=215, oy=265)
    cv.panel("(a) 柱壁面外彎曲（立面剖切）", "變形由兩端固定板條撓曲線計算後放大")
    ys = [-560 + 1120*k/160 for k in range(161)]
    amp = 95*192
    dfl = lambda y: amp*(strip((y + 560)/1120, (300 + 560)/1120) - strip((y + 560)/1120, (-300 + 560)/1120))*1.35
    for x in (-BC, 0): cv.line((x, -640), (x, 640), C["ghost"], 1.4, dash="5 4")
    cv.line((-BC, -640), (-BC, 640), C["member"], 6)
    cv.poly([(0, -640)] + [(dfl(y), y) for y in ys] + [(0, 640)], C["deform"], 6)
    for sg, col, lab in ((1, C["tension"], "T"), (-1, C["compr"], "C")):
        yy = sg*300; x0 = dfl(yy)
        cv.line((x0 + 10, yy), (x0 + 420, yy), C["member"], 7, cap="butt")
        if sg > 0: cv.arrow((x0 + 420, yy + 55), (x0 + 640, yy + 55), col, 3.4)
        else: cv.arrow((x0 + 640, yy - 55), (x0 + 420, yy - 55), col, 3.4)
        cv.math((x0 + 530, yy + sg*115), f"{lab} = M/(d − t_{{f}})", 13, col)
    cv.text((60, 510), "受拉側：柱壁被拉凸", 13, C["tension"], "start", weight="700")
    cv.text((60, -510), "受壓側：柱壁被壓凹", 13, C["compr"], "start", weight="700")
    cv.text((60, -575), "側壁局部降伏、壓潰", 12, C["compr"], "start")
    cv.text((-BC/2, 0), "柱內無隔板", 13.5, C["text"], weight="700")
    cv.text((-BC/2, -60), "柱壁只能靠", 12, C["muted"]); cv.text((-BC/2, -105), "面外彎曲傳力", 12, C["muted"])
    ps.append(cv)
    # (b) 平面：翼板應力向兩側緣集中
    cv = Canvas(W, H, sx=0.36, ox=165, oy=300)
    cv.panel("(b) 受拉翼板處的平面", "柱壁中間軟、兩側有柱側壁撐住")
    h2 = BC/2
    n = 60
    w = lambda y: 78*192*strip((y + h2)/BC, 0.5)
    cv.poly([(0, -h2), (-300, -h2)], C["member"], 6); cv.poly([(0, h2), (-300, h2)], C["member"], 6)
    cv.line((0, -h2), (0, h2), C["ghost"], 1.4, dash="5 4")
    cv.poly([(w(-h2 + BC*k/n), -h2 + BC*k/n) for k in range(n + 1)], C["deform"], 6)
    bf2 = 200.0                                            # 示意：翼板寬 400
    cv.polygon([(w(-bf2 + 2*bf2*k/n) + 12, -bf2 + 2*bf2*k/n) for k in range(n + 1)] + [(430, bf2), (430, -bf2)], STEEL, C["member"], 1.4)
    cv.text((285, 0), "梁翼板", 13.5, C["text"], weight="700")
    # 應力分布：柱壁愈軟處（撓度大）分到的力愈小
    sig = lambda y: 1/(0.35 + w(y)/w(0))
    sm = sig(bf2)
    xb = 545
    pts = [(xb, -bf2)] + [(xb + 130*sig(-bf2 + 2*bf2*k/n)/sm, -bf2 + 2*bf2*k/n) for k in range(n + 1)] + [(xb, bf2)]
    cv.polygon(pts, C["fill_t"], C["tension"], 1.6)
    cv.text((xb + 75, bf2 + 55), "翼板應力", 13, C["tension"], weight="700")
    cv.text((xb + 75, -bf2 - 55), "兩側緣較大", 12.5, C["tension"])
    cv.text((-160, 0), "箱內無隔板", 13, C["text"], weight="700")
    for sg in (1, -1): cv.text((-300, sg*(h2 + 48)), "柱側壁（硬）", 12, C["muted"], "start")
    cv.text((w(0) + 30, h2 - 30), "柱壁中央（軟）外凸", 12, C["deform"], "start")
    cv.arrow((w(0) + 60, h2 - 60), (w(0)*0.95, 60), C["deform"], 1.4, head=7)
    ps.append(cv)
    # (c) 交會區剪力變形＋銲道開裂
    cv = Canvas(W, H, sx=0.32, ox=260, oy=265)
    cv.panel("(c) 節點域菱形變形與銲道開裂", "剪力變形放大繪製")
    g = 0.20; hp = 300.0
    P = lambda x, y: (x + g*max(-hp, min(hp, y)), y)
    for x in (-BC, 0): cv.line((x, -580), (x, 580), C["ghost"], 1.3, dash="5 4")
    cv.polygon([P(-BC, -hp), P(0, -hp), P(0, hp), P(-BC, hp)], C["fill_s"], C["sfd"], 2.6)
    for x in (-BC, 0):
        cv.poly([(x - g*hp, -580), P(x, -hp), P(x, hp), (x + g*hp, 580)], C["member"], 5)
    cv.line(P(-BC, -hp), P(0, hp), C["sfd"], 1.4, dash="6 4"); cv.line(P(-BC, hp), P(0, -hp), C["sfd"], 1.4, dash="6 4")
    cv.math((-BC/2, 130), "γ_{panel}", 17, C["sfd"], weight="700")
    cv.text((-BC/2, -130), "過度剪力變形", 13, C["sfd"], weight="700")
    for yy, col in ((hp, C["tension"]), (-hp, C["compr"])):
        x0 = P(0, yy)[0]
        cv.line((x0 + 16, yy), (x0 + 400, yy), C["member"], 7, cap="butt")
    cv.line((P(0, hp)[0] + 16, 0), (P(0, hp)[0] + 400, 0), C["muted"], 1, dash="8 4 2 4")
    x0 = P(0, hp)[0]
    cv.arrow((x0 + 210, hp + 55), (x0 + 400, hp + 55), C["tension"], 3.2)
    x1 = P(0, -hp)[0]; cv.arrow((x1 + 400, -hp - 55), (x1 + 210, -hp - 55), C["compr"], 3.2)
    cv.poly([(x0 + 4, hp - 26), (x0 + 13, hp - 10), (x0 + 3, hp + 4), (x0 + 13, hp + 24)], C["load"], 3)
    cv.circle((x0 + 8, hp), 46, stroke=C["load"], w=2)
    cv.text((x0 + 60, hp + 135), "CJP 根部開裂、脆斷", 13, C["load"], "start", weight="700")
    ps.append(cv)
    path = os.path.join(OUT, f"{TAG}-fig-2-failure.svg")
    compose(ps, cols=3,
            title="圖 2　未設連續板：柱壁面外彎曲 → 翼板應力集中於兩側緣、銲道根部開裂；節點域剪力變形過大",
            sub="梁端負彎矩：上翼板受拉、下翼板受壓；地震反復作用時兩者互換",
            note="箱型柱的硬點是兩片側壁，應力集中在翼板兩側緣；H 型柱的硬點是腹板，集中在翼板中央，兩者不要混淆",
            path=path)
    return path


FIGURES = [
    (fig1_detail, "§3 (一)", "漏畫內隔板；翼板畫成填角銲；工地銲與全周銲符號混用；把隔板當背襯板"),
    (fig2_failure, "§3 (二)", "只寫文字不畫圖；以為受壓側是柱壁受面內壓力挫屈；應力集中位置套用 H 型柱"),
]

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for fn, section, catches in FIGURES:
        print(f"{os.path.basename(fn()):<34} {section:<20} 攔：{catches}")
