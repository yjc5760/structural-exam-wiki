"""lecture-SM-U1-2 圖解。數值取自 seepage_calcs.py（與題解對帳）；k2（三層串聯）、k3（流網）沿用 ../U2-1/gen_figs.py 的函式。
用法：python3 gen_figs.py <lecture.html>"""
import sys, os, re, math, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'lecture-SM-U1-1')); sys.path.insert(0, HERE)
from svglib import *
from seepage_calcs import N, GW
_sp = importlib.util.spec_from_file_location('u21_figs', os.path.join(HERE, '..', 'lecture-SM-U2-1', 'gen_figs.py'))
u21 = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(u21)
FIG = {}
BRN, BLU, RED, GRN, ORG, PUR, TEAL = "#6d4c41", "#1565c0", "#c62828", "#2e7d32", "#ef6c00", "#6a1b9a", "#00838f"
SAND, CLAY = "#fff3d6", "#d7ccc8"
def arr(x1, y1, x2, y2, c, mk, sw=2, dash=None):
    return L(x1, y1, x2, y2, c, sw, dash, f' marker-end="url(#{mk})"')
def box(x, y, w, h, lines, fill="#e3f2fd", stroke=BLU):
    s = [R(x - w/2, y - h/2, w, h, fill, stroke, 1.4, ' rx="8"')]
    for i, t_ in enumerate(lines): s.append(T(x, y - (len(lines) - 1)*9 + i*18 + 4, t_, 12.5))
    return "".join(s)
def dia(x, y, w, h, lines):
    s = [PG([(x, y - h/2), (x + w/2, y), (x, y + h/2), (x - w/2, y)], "#fff3e0", ORG, 1.4)]
    for i, t_ in enumerate(lines): s.append(T(x, y - (len(lines) - 1)*9 + i*18 + 4, t_, 12))
    return "".join(s)

def h1():
    """SM-2011-2：圍堰傾斜滲流剖面＋五點水頭堆疊"""
    r = N['11_2']; b = [arrow_defs((("h1r", RED),))]
    U = 30; ox, oy = 150, 310; X = lambda x: ox + x*U; Y = lambda z: oy - z*U
    ct, st = .6, .8; wn = 1.0  # 軸向 (ct, st)，半寬 1 m
    P = lambda s, n: (X(s*ct - n*st), Y(s*st + n*ct))
    s_of = lambda z: z/st
    b.append(T(170, 28, "圍堰剖面（53°，按比例）", 13, "#0d47a1", weight=700))
    b.append(PG([P(0, -wn), P(0, wn), P(3.75, wn), P(3.75, -wn)], "#e0c9a6", BRN, 1.2))
    def ztop(n): return (6 - n*ct)/st
    b.append(PG([P(3.75, -wn), P(3.75, wn), P(ztop(wn), wn), P(ztop(-wn), -wn)], "#b3e5fc", BLU, 1))
    for n in (-wn, wn): b.append(L(*P(-.6, n), *P(ztop(n) + .5, n), "#37474f", 4))
    for s in (1, 2, 3): b.append(L(*P(s, -wn), *P(s, wn), RED, 1.1, "4,3"))
    b.append(L(*P(0, 0), *P(3.75, 0), TEAL, 2)); b.append(arr(*P(1.2, .5), *P(2.6, .5), RED, "h1r", 2.4))
    for k in 'bcde':
        z = r['z'][k]; x, y = P(s_of(z), 0); b.append(C(x, y, 4, PUR)); b.append(T(x + 9, y + 4, k, 13, PUR, "start", 700))
    # 水壓計 a
    xa = X(-3.3); b.append(R(xa - 4, Y(8.3), 8, Y(-.3) - Y(8.3), "#fff", "#546e7a", 1)); b.append(R(xa - 3, Y(8), 6, Y(-.3) - Y(8), "#4fc3f7"))
    b.append(L(xa, Y(-.3), P(0, 0)[0], Y(-.3), "#546e7a", 1.2, "4,3")); b.append(C(xa, Y(8), 4, PUR)); b.append(T(xa + 9, Y(8) + 4, "a（8 m）", 12, PUR, "start", 700))
    b.append(L(X(-4.4), Y(0), X(6.5), Y(0), MUT, .9, "3,4")); b.append(T(X(6.5), Y(0) + 16, "z = 0", 11, MUT, "end"))
    b.append(L(X(-4.4), Y(6), X(1.9), Y(6), BRN, 1.4)); b.append(T(X(-1.2), Y(6) - 6, "地表＝積水面 6 m", 11, BRN))
    b.append(T(X(4.0), Y(1.4), "B 層：L = 3.75 m", 11.5, INK, "start")); b.append(T(X(5.1), Y(4.4), "積水", 11.5, BLU, "start"))
    # 堆疊柱
    b.append(T(600, 28, "總水頭＝位置水頭＋壓力水頭 (m)", 13, "#0d47a1", weight=700)); sc = 28; base = 310
    for j, k in enumerate('abcde'):
        x = 440 + j*68; z, h = r['z'][k], r['h'][k]
        b.append(R(x, base - z*sc, 40, z*sc, "#bcaaa4", BRN, 1)); b.append(R(x, base - h*sc, 40, (h - z)*sc, "#90caf9", BLU, 1))
        b.append(T(x + 20, base - h*sc - 7, f"{h:.3f}".rstrip('0').rstrip('.'), 12.5, INK, weight=700)); b.append(T(x + 20, base + 17, k, 13, PUR, weight=700))
        if z: b.append(T(x + 20, base - z*sc/2 + 4, f"{z}", 11.5, "#3e2723"))
        if h - z > .5: b.append(T(x + 20, base - (h + z)/2*sc + 4, f"{h-z:.3f}".rstrip('0').rstrip('.'), 11.5, "#0d47a1"))
    b.append(L(430, base, 770, base, "#455a64", 1.3))
    b.append(R(500, 334, 12, 10, "#90caf9", BLU, 1)); b.append(T(518, 343, "壓力水頭 u/γ_{w}", 11.5, BLU, "start")); b.append(R(640, 334, 12, 10, "#bcaaa4", BRN, 1)); b.append(T(658, 343, "位置水頭 z", 11.5, BRN, "start"))
    return svg(800, 356, b)

def h3():
    """SM-2018-3 壩底上揚壓力分布"""
    r = N['18_3']; b = [arrow_defs((("h3b", BLU),))]; xs = dict(a=0, b=12.5, c=25, d=37.5, e=50)
    X = lambda x: 90 + x*12.4; base = 110; sc = 3.6
    b.append(R(X(0), 46, 50*12.4, base - 46, "#90a4ae", "#455a64", 1.4)); b.append(T(X(25), 84, "混凝土壩底（z = −1.6 m，寬 50 m）", 13, "#fff", weight=700))
    b.append(R(X(0), base, 50*12.4, 1.6*GW*sc, "#e1f5fe")); b.append(T(X(18.75), base + 32, "靜水 1.6γ_{w} = 15.7", 12, BLU))
    b.append(L(X(0), base + 1.6*GW*sc, X(50), base + 1.6*GW*sc, BLU, 1, "5,4"))
    b.append(PL([(X(xs[k]), base + r['u'][k]*sc) for k in 'abcde'], BLU, 2.8))
    for k in 'abcde':
        y = base + r['u'][k]*sc; b.append(arr(X(xs[k]), y, X(xs[k]), base + 3, BLU, "h3b", 1.6)); b.append(C(X(xs[k]), y, 4, PUR))
        b.append(T(X(xs[k]), y + 19, f"{k}：{r['u'][k]:.1f} kPa", 12.5, INK, weight=700)); b.append(T(X(xs[k]), y + 36, f"過 {r['n'][k]:g} 降，h = {r['h'][k]:.2f}", 11, MUT))
    b.append(T(X(0) - 12, 80, "上游", 12, BLU, "end")); b.append(T(X(50) + 12, 80, "下游", 12, BLU, "start"))
    return svg(800, 340, b)

def h4():
    """三題開挖繞流：同一比例畫流徑"""
    b = [arrow_defs((("h4r", RED),))]; sc = 17; top = 76; Y = lambda z: top + z*sc
    notes = ["砂層整段都算", "黏土不導水，只從砂層頂 2 m 起算", "最高流線（考卷指定）"]
    for j, w in enumerate(N['walls']):
        ox = 14 + j*264; xw = ox + 118; W = 236
        b.append(T(ox + 118, 26, w['id'], 13.5, "#0d47a1", weight=700)); b.append(T(ox + 118, 46, notes[j], 11.5, MUT))
        bot = 15.4
        b.append(R(ox, Y(0), xw - ox, Y(bot) - Y(0), SAND)); b.append(R(xw, Y(w['e']), W - 118, Y(bot) - Y(w['e']), SAND))
        if j == 1: b.append(R(ox, Y(0), xw - ox, Y(2) - Y(0), CLAY, BRN, .8)); b.append(T(ox + 36, Y(1.5) + 5, "黏土", 11, INK))
        b.append(L(ox, Y(0), xw, Y(0), BRN, 1.6)); b.append(L(xw, Y(w['e']), ox + W, Y(w['e']), BRN, 1.6))
        b.append(L(ox, Y(w['w']), xw - 4, Y(w['w']), BLU, 1.4, "6,4")); b.append(R(xw - 3, Y(-.4), 6, Y(w['t']) - Y(-.4), "#37474f"))
        b.append(PL([(xw - 12, Y(w['s'])), (xw - 12, Y(w['t']) + 9), (xw + 12, Y(w['t']) + 9)], RED, 2.4)); b.append(arr(xw + 12, Y(w['t']) + 9, xw + 12, Y(w['e']) + 2, RED, "h4r", 2.4))
        mid = (w['s'] + w['t'])/2
        b.append(T(xw - 20, Y(mid) + (4 if j != 1 else 0), f"{w['t']-w['s']:g} m", 12, RED, "end", 700)); b.append(T(xw + 22, Y((w['e'] + w['t'])/2) + 4 + (4 if j == 1 else 0), f"{w['t']-w['e']:g} m", 12, RED, "start", 700))
        b.append(T(ox + W - 6, Y(0) + 14, f"Δh = {w['dh']:g} m", 12, BLU, "end", 700))
        b.append(T(ox + 118, Y(bot) + 24, f"i = {w['dh']:g} / {w['L']:g} = {w['i']:.3f}", 12.5, INK, weight=700))
        b.append(T(ox + 118, Y(bot) + 44, f"i_{{cr}} / i = {w['icr']:.3f} / {w['i']:.3f} = {w['icr']/w['i']:.2f}", 12.5, RED if w['icr']/w['i'] < 1.5 else GRN, weight=700))
    return svg(806, 400, b)

def h5():
    """坡降的分母：sinθ 與 tanθ"""
    b = [arrow_defs((("h5r", RED),))]; th = math.radians(30); ox, oy = 90, 220; Lg = 300
    x2, y2 = ox + Lg*math.cos(th), oy - Lg*math.sin(th)
    b.append(PG([(ox, oy), (x2, y2), (x2, y2 + 60), (ox, oy + 60)], "#e1f5fe")); b.append(L(ox, oy, x2, y2, BLU, 2.4))
    b.append(L(ox, oy, x2, oy, MUT, 1, "4,4")); b.append(L(x2, oy, x2, y2, RED, 2.2)); b.append(T(x2 + 10, (oy + y2)/2 + 4, "Δh = L sinθ", 12.5, RED, "start", 700))
    mx, my = (ox + x2)/2, (oy + y2)/2
    b.append(arr(mx + 60, my - 34 - 24, mx - 28, my + 16 - 24, RED, "h5r", 2.4)); b.append(T(mx - 34, my - 26, "流向", 12, RED, "end")); b.append(T(mx + 40, my + 34, "沿流線長 L", 12.5, BLU, weight=700))
    b.append(T(ox + 54, oy - 9, "30°", 12, MUT)); b.append(T((ox + x2)/2, oy + 18, "水平距離 L cosθ", 12, MUT)); b.append(T(200, 34, "自由水面（u = 0，所以 h = z）", 13, "#0d47a1", weight=700))
    b.append(box(610, 90, 270, 62, ["i = Δh / L = sin30° = 0.500", "分母沿流線量 ✓"], "#e8f5e9", GRN)); b.append(box(610, 180, 270, 62, ["Δh / 水平距離 = tan30° = 0.577", "Dupuit 近似，傾角大時高估 ✗"], "#ffebee", RED))
    return svg(800, 296, b)

def h6():
    """向上滲流：σ′ 隨 i 線性降到 0"""
    b = []; ox, oy, w, H = 90, 250, 430, 190; X = lambda i: ox + i/1.1*w; Y = lambda s: oy - s/1.1*H
    b += [L(ox, oy, ox + w + 10, oy, "#455a64", 1.4), L(ox, oy, ox, oy - H - 10, "#455a64", 1.4)]
    for v in (0, .25, .5, .75, 1): b.append(T(X(v), oy + 18, f"{v:g}", 11, MUT)); b.append(T(ox - 8, Y(v) + 4, f"{v:g}", 11, MUT, "end")); b.append(L(X(v), oy, X(v), oy - H, "#eceff1", 1))
    b.append(PL([(X(0), Y(1)), (X(1), Y(0))], BLU, 3)); b.append(T(ox + w/2, oy + 40, "i / i_{cr}", 13, INK)); b.append(T(ox - 6, oy - H - 20, "σ′ / (γ′z)", 13, INK, "start"))
    for nm, r_, c in (("SM-2020-2", 1/4.42, GRN), ("SM-2017-4", 1/2.33, ORG), ("SM-2010-3", .75/.835, RED)):
        b.append(C(X(r_), Y(1 - r_), 5.5, c)); b.append(T(X(r_) + 10, Y(1 - r_) - (22 if r_ > .8 else 7), f"{nm}　{1/r_:.2f}", 12, c, "start", 700))
    b.append(C(X(1), Y(0), 5.5, INK)); b.append(T(X(1), oy + 36, "砂湧：σ′ = 0", 12, INK, "middle", 700))
    b.append(box(662, 110, 220, 92, ["向上滲流力 j = iγ_{w}", "每 1 m³ 土抵掉這麼多重量", "σ′ = (γ′ − iγ_{w})z"], "#e3f2fd", BLU)); b.append(box(662, 214, 220, 62, ["點旁數字＝i_{cr}/i", "是安全係數，不是坡降"], "#fff8e1", ORG))
    return svg(800, 304, b)

def h7():
    b = [arrow_defs((("h7k", "#455a64"),))]; k = lambda *a: arr(*a, "#455a64", "h7k", 1.6); ln = lambda p: PL(p, "#455a64", 1.6)
    cx = 400
    b.append(box(cx, 32, 440, 38, ["① 定基準面，寫出上、下游邊界的總水頭 h → Δh"])); b.append(k(cx, 51, cx, 74))
    b.append(dia(cx, 110, 230, 70, ["水怎麼流？"]))
    b.append(k(cx - 115, 110, 232, 110)); b.append(T(262, 100, "一維", 11.5, MUT)); b.append(box(130, 110, 200, 50, ["直線流：逐層阻力 H/k", "v 相同，Δh 按阻力分"], "#e8f5e9", GRN))
    b.append(k(cx + 115, 110, 568, 110)); b.append(T(538, 100, "繞擋土壁", 11.5, MUT)); b.append(box(670, 110, 200, 50, ["沿壁最短流徑", "L = 外側下行＋內側上行"], "#ede7f6", PUR))
    b.append(k(cx, 145, cx, 178)); b.append(T(cx + 8, 166, "有流網", 11.5, MUT, "start")); b.append(box(cx, 206, 210, 54, ["數 N_{f}（流槽）、N_{d}（降數）", "每降 Δh/N_{d}"], "#fff8e1", ORG))
    b.append(k(130, 135, 130, 178)); b.append(box(130, 206, 200, 54, ["斜流：L 沿流線", "A 垂直流向"], "#e8f5e9", GRN))
    b.append(k(670, 135, 670, 178)); b.append(box(670, 206, 200, 54, ["i = Δh/L", "i_{cr} = γ′/γ_{w}"], "#ede7f6", PUR))
    b.append(k(130, 233, 130, 276)); b.append(k(cx, 233, cx, 276)); b.append(k(670, 233, 670, 276))
    b.append(box(130, 302, 200, 50, ["v = ki", "q = kiA，Q = qt"], "#e3f2fd", BLU)); b.append(box(cx, 302, 210, 50, ["q = kΔh·N_{f}/N_{d}", "u = (h − z)γ_{w}"], "#e3f2fd", BLU)); b.append(box(670, 302, 200, 50, ["規範 8.8.3：1.5／2.0", "黏土層下有砂 → 加檢上舉"], "#e3f2fd", BLU))
    b.append(ln([(130, 327), (130, 384)])); b.append(k(130, 384, 178, 384)); b.append(k(cx, 327, cx, 361)); b.append(ln([(670, 327), (670, 384)])); b.append(k(670, 384, 622, 384))
    b.append(box(cx, 384, 440, 42, ["檢查：換一層或換一個公式再算一次；單位統一成 m 與 s"], "#ede7f6", PUR))
    return svg(800, 416, b)

FIG.update(h1=h1(), k2=u21.k2(), h5=h5(), k3=u21.k3(), h3=h3(), h6=h6(), h4=h4(), h7=h7())

def inject(path):
    s = open(path, encoding='utf-8').read()
    for k_, v in FIG.items():
        tag = f'<!--FIG:{k_}-->'
        if s.count(tag) != 1: raise SystemExit(f'marker {tag} count = {s.count(tag)}')
        s = re.sub(re.escape(tag) + r'\s*<svg\b.*?</svg>', lambda m: tag + '\n' + v, s, flags=re.S)
    open(path, 'w', encoding='utf-8', newline='').write(s); print('injected', len(FIG))

if __name__ == '__main__':
    if len(sys.argv) > 1: inject(sys.argv[1])
    else: print('ok', len(FIG))
