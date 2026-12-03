#!/usr/bin/env python3
"""一次性：把 lecture-SM-U2-1 的範圍改回命題大綱子項「淺基礎之支承力與沉陷量」。
- 舊版（淺基礎＋滲流）先存到 SM/archive/study/lecture-SM-U2-1_with-seepage_2026-12-03.html
- 移除 §4–§6（水頭、滲流、抽水）與各彙整節的滲流項目，節次重編
- §0 全景改寫（新圖 k0 由本腳本繪製）、對照表改列現行主 4 題＋副 6 題（題數由 question_index.json 算）
用法（知識庫根目錄）：python3 SM/scripts/fixes/2026-12-03_rescope_lecture_SM-U2-1.py
不可重跑（偵測到已改版就停）。"""
import re, json, os, sys
from collections import Counter
P = 'SM/study/lecture-SM-U2-1.html'
ARC = 'SM/archive/study/lecture-SM-U2-1_with-seepage_2026-12-03.html'
s = open(P, encoding='utf-8').read()
if '<section id="s6">' not in s or '水頭三兄弟：右端的全部基礎' not in s:
    sys.exit('已是改版後的檔案，停止')

def R(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (old[:60], c)
    s = s.replace(old, new)
def cut(a, b):
    """刪除從字串 a 起、到字串 b 之前"""
    global s
    i = s.index(a); j = s.index(b, i)
    s = s[:i] + s[j:]

# ── 0. 封存舊版（相對連結改指回 study/） ──
if not os.path.exists(ARC):
    old = s
    for pre in ('assets/', 'problems-view/', 'practice/', 'lecture-SM-'):
        old = old.replace(f'href="{pre}', f'href="../../study/{pre}').replace(f'src="{pre}', f'src="../../study/{pre}')
    old = old.replace('<main>', '<main>\n<div class="trap"><b>封存版（2026-12-03）</b>：這是 lecture-SM-U2-1 改版前「淺基礎＋滲流」合併的版本，唯讀、不再維護；現行講義見 <a href="../../study/lecture-SM-U2-1.html">study/lecture-SM-U2-1.html</a>。</div>', 1)
    open(ARC, 'w', encoding='utf-8').write(old)

# ── 題數（由索引算） ──
qs = json.load(open('SM/raw/json/question_index.json', encoding='utf-8'))['questions']
T = 'SM-U2-1'
pri = sorted(q['moduleId'] for q in qs if q.get('primaryTopicId') == T)
sec = sorted(q['moduleId'] for q in qs if T in (q.get('secondaryTopicIds') or []))
assert pri == ['SM-2009-2', 'SM-2010-4', 'SM-2017-3', 'SM-2020-4'], pri
assert sec == ['SM-2003-2', 'SM-2004-4', 'SM-2011-1', 'SM-2011-3', 'SM-2016-3', 'SM-2016-4'], sec
cnt = Counter(q.get('primaryTopicId') for q in qs)
rank = sorted(cnt.values(), reverse=True).index(cnt[T]) + 1
pct = f'{100 * len(pri) / len(qs):.1f}'
recent = [q for q in pri if 2021 <= int(q[3:7]) <= 2026]
assert not recent
def ql(q, btn=False):
    b = f'<a class="pdfbtn" href="practice/{q}-practice.pdf" target="_blank" title="開啟練習卷 PDF（可直接列印）">🖨️ 練習卷</a>' if btn else ''
    return f'<a class="qlink" href="problems-view/{q}.html" target="_blank">{q}</a>' + b
BTN = lambda q: ql(q, True).split('</a>', 1)[1]
for q in pri + sec: assert os.path.exists(f'SM/study/problems-view/{q}.html'), q
for q in ('SM-2016-4', 'SM-2003-2', 'SM-2009-2', 'SM-2010-4', 'SM-2017-3'): assert os.path.exists(f'SM/study/practice/{q}-practice.pdf'), q

# ── 1. 標題、導覽 ──
R('<title>SM-U2-1 淺基礎承載力・沉陷量・與土中的水 — 觀念講義</title>', '<title>SM-U2-1 淺基礎之承載力與沉陷量 — 觀念講義</title>')
R('<h1>SM-U2-1　淺基礎承載力・沉陷量・與土中的水</h1>', '<h1>SM-U2-1　淺基礎之承載力與沉陷量</h1>')
cut('<p class="sub">', '</header>')
R('</header>', f'''<p class="sub">本子項現行主考點 {len(pri)} 題、副考點 {len(sec)} 題。舊版一併收錄的 6 題滲流與降水題已歸 SM-U1-2／U1-3／U1-4／U2-3，2026-12-03 起本講義只講淺基礎；舊版存於 archive/study/</p>
<p class="meta">土壤力學與基礎設計 · 命題大綱第二單元第 1 子項 · 觀念講義（練題前讀）· 主考點 {len(pri)} 題、副考點 {len(sec)} 題，主考點佔全科 {pct}%，命題排名第 {rank}</p>
</header>''')
cut('<a href="#s0">§0 全景</a>', '<span style="flex:1"></span>')
R('<span style="flex:1"></span>', '''<a href="#s0">§0 全景</a>
<a href="#s1">§1 承載力公式</a>
<a href="#s2">§2 淨 vs 總</a>
<a href="#s3">§3 沉陷量</a>
<a href="#s4">§4 決策流程</a>
<a href="#s5">§5 考點對照</a>
<a href="#s6">§6 陷阱總表</a>
<a href="#s7">§7 自我檢測</a>
<a href="#s7b">§7.5 因果鏈</a>
<a href="#s8">★ 練題順序</a>
<span style="flex:1"></span>''', 1)

# ── 2. §0 全景（新圖 k0：2×2 定位圖） ──
def k0():
    W, H = 860, 420; o = []
    def t(x, y, txt, size=12.5, c='#263238', anc='start', bold=False):
        o.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{c}" text-anchor="{anc}"' + (' font-weight="bold"' if bold else '') + f'>{txt}</text>')
    def box(x, y, w, h, fill, stroke):
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="{fill}" stroke="{stroke}" stroke-width="1.4"/>')
    x0, y0, cw, ch, gx, gy = 150, 62, 340, 150, 14, 14
    cols = [('飽和黏土（短期，φ = 0）', '#1565c0'), ('砂土（c = 0）', '#ef6c00')]
    rows = [('會不會壞', '承載力', '#c62828'), ('會沉多少', '沉陷量', '#2e7d32')]
    for j, (name, col) in enumerate(cols): t(x0 + j * (cw + gx) + cw / 2, 44, name, 14, col, 'middle', True)
    for i, (a, b, col) in enumerate(rows):
        yc = y0 + i * (ch + gy) + ch / 2
        t(74, yc - 6, a, 14, col, 'middle', True); t(74, yc + 14, f'（{b}）', 12.5, col, 'middle')
    cells = [
        [('#ffebee', '#ef9a9a', ['q_u = c_u·N_c + q', '與基礎寬 B 無關；水位在基礎面下不影響', '難在定義：淨或總、N_c 取 5.14 或 5.7', '主：SM-2020-4、SM-2010-4、SM-2009-2']),
         ('#ffebee', '#ef9a9a', ['q_u 由 0.5·γ·B·N_γ 主導', '與 B 成正比：基礎愈大愈不會壞', '水位在基礎面下 B 以內要修正 γ', '主：SM-2017-3（平鈑試驗放大）'])],
        [('#e8f5e9', '#a5d6a7', ['壓密沉陷：S_c = C_c·H/(1+e_0)·log(σ′_f /σ′_0)', '要先有應力增量 Δσ；NC 與 OC 公式不同', '要幾年到幾十年才沉完', '副：SM-2003-2、SM-2011-3']),
         ('#e8f5e9', '#a5d6a7', ['立即沉陷：平鈑試驗 × 尺寸修正', 'S_F = S_P·[2B_F /(B_F + B_P)]²，上限 4 倍', '砂土基礎幾乎都由這一格控制', '主：SM-2017-3（沉陷量控制）'])]]
    for i in range(2):
        for j in range(2):
            fill, st, lines = cells[i][j]; x = x0 + j * (cw + gx); y = y0 + i * (ch + gy)
            box(x, y, cw, ch, fill, st)
            t(x + 14, y + 30, lines[0], 13.5, '#263238', 'start', True)
            for k, ln in enumerate(lines[1:-1]): t(x + 14, y + 56 + k * 21, ln, 12.5, '#37474f')
            t(x + 14, y + ch - 14, lines[-1], 12.5, '#6a1b9a', 'start', True)
    t(W / 2, H - 16, '每一題先定位到某一格，再選公式；偏心／傾斜載重（副：SM-2016-3、SM-2016-4）是在承載力那一列再修正 B′ 與傾斜因數', 12, '#607d8b', 'middle')
    body = '\n'.join(o).replace('_u', '<tspan baseline-shift="sub" font-size="72%">u</tspan>').replace('_c', '<tspan baseline-shift="sub" font-size="72%">c</tspan>')
    for a in ('_γ', '_0', '_f', '_F', '_P'):
        body = body.replace(a, f'<tspan baseline-shift="sub" font-size="72%">{a[1]}</tspan>')
    return f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" font-family="Noto Sans TC,Microsoft JhengHei,sans-serif" role="img">\n{body}\n</svg>'

cut('<section id="s0">', '<section id="s1">')
R('<section id="s1">', f'''<section id="s0">
<h2>§0　全景：淺基礎只問兩件事</h2>

<div class="lead">
淺基礎的每一題都在問同一組對立：<b>土會不會被擠出來</b>（承載力，強度問題），以及<b>還沒壞之前會沉多少</b>（沉陷量，變形問題）。
兩者用的是完全不同的公式，而且<b>控制設計的常常不是承載力</b> —— 砂土基礎加大後承載力跟著變大，沉陷卻先碰到容許值。
拿到題目先分這兩件事，再分土是黏土還是砂土，公式就只剩一條可選。
</div>

<!--FIG:k0-->
<div class="fig">
{k0()}
<div class="cap">圖 0-1　本子項的定位圖：兩列是「強度／變形」，兩欄是「黏土／砂土」。主考點 {len(pri)} 題與副考點中的計算題都落在這四格裡。<b>這張圖攔的錯：</b>把黏土的結論（\\(q_u\\) 與 \\(B\\) 無關）搬到砂土，或以為承載力過關就不必再看沉陷。</div>
</div>

<h3>把題目放到這張圖上</h3>

<table>
<thead><tr><th style="width:20%">問什麼</th><th style="width:30%">子問題</th><th>題目</th></tr></thead>
<tbody>
<tr><td rowspan="2"><b style="color:#c62828">承載力</b><br>會不會壞</td>
<td>\\(q_u\\)、\\(q_a\\)、淨與總、安全性判定</td><td>SM-2020-4、SM-2010-4、SM-2009-2（主）</td></tr>
<tr><td>偏心與傾斜載重：有效寬度 \\(B'\\)、傾斜修正</td><td>SM-2016-3、SM-2016-4（副，主戰場 SM-U3-2 擋土牆）</td></tr>
<tr><td rowspan="2"><b style="color:#2e7d32">沉陷量</b><br>會沉多少</td>
<td>砂土：平鈑載重試驗、尺寸修正</td><td>SM-2017-3（主）</td></tr>
<tr><td>黏土：應力增量 → 壓密沉陷</td><td>SM-2003-2、SM-2011-3（副，主戰場 SM-U1-3 壓密）</td></tr>
<tr><td><b>綜合論述</b></td><td>基礎型式、調查與監測、名詞解釋</td><td>SM-2004-4、SM-2011-1（副）</td></tr>
</tbody>
</table>

<div class="why">
<b>失分不在公式，在定義。</b>
承載力的公式其實只有一條，難的是：淨還是總、短期還是長期、水位在哪裡（§1、§2）。
沉陷量的公式也只有兩條，難的是：這是砂土還是黏土、放大規則用哪一條、正常壓密還是過壓密（§3）。
這正是這個子項容易「會做卻拿不到分」的原因。
</div>

<div class="trap">
<b>本講義不再包含滲流。</b>水頭、流網、管湧、抽水引致沉陷屬於 SM-U1-2 土壤滲透、SM-U1-4 土體內應力、SM-U1-3 壓密與 SM-U2-3 開挖；
本子項只在一個地方用到水 —— 地下水位對承載力的修正（§1.4）。
</div>
</section>

<section id="s1">''')

# ── 3. §3.2 末尾補一個指路框（副考點的兩種題型） ──
R('''一般建築物的壓密沉陷落在數公分到十幾公分，若算出零點幾公分或一公尺，多半是這裡出錯。
</div>
</section>''', f'''一般建築物的壓密沉陷落在數公分到十幾公分，若算出零點幾公分或一公尺，多半是這裡出錯。
</div>

<div class="lead">
<b>兩種副考點題型，推導在別的講義：</b><br>
・由應力增量算黏土壓密沉陷（過壓密時 \\(C_s\\)、\\(C_c\\) 分段；SM-2011-3 的應力增量用 2:1 法）—— {ql('SM-2003-2')}、{ql('SM-2011-3')}，見 <a href="lecture-SM-U1-3.html">SM-U1-3 講義</a> §4。<br>
・偏心與傾斜載重下的承載力（有效寬度 \\(B'=B-2e\\)、傾斜修正因數）—— {ql('SM-2016-3')}、{ql('SM-2016-4')}，見 <a href="lecture-SM-U3-2.html">SM-U3-2 講義</a> §5。
</div>
</section>''')

# ── 4. 刪 §4–§6；§7 → §4 ──
cut('<section id="s4">', '<section id="s7">')
R('<section id="s7">\n<h2>§7　解題決策流程</h2>', '<section id="s4">\n<h2>§4　解題決策流程</h2>')
cut('<h3>7.1　左端：承載力與沉陷量</h3>', '<div class="fig">')
R('σ′ 要先由 §4 §5 算出', 'σ′ 要先算出（有效應力）')
R('左端的分岔只有兩層：', '分岔只有兩層：')
cut('<h3>7.2　右端：水頭與滲流</h3>', '<section id="s8">')
R('<section id="s8">', '</section>\n\n<section id="s8">') if not s[:s.index('<section id="s8">')].rstrip().endswith('</section>') else None

# ── 5. §8 → §5 對照表 ──
cut('<section id="s8">', '<section id="s9">')
R('<section id="s9">', f'''<section id="s5">
<h2>§5　歷屆題 × 觀念對照表</h2>

<p>主分類 {len(pri)} 題（2009、2010、2017、2020），近 6 個考年（2021～2026）沒有出題；另有 {len(sec)} 題以本子項為<b>副</b>分類。題數依 <code>question_index.json</code>。</p>

<h3>5.1　主分類（{len(pri)} 題）</h3>
<table>
<thead><tr><th style="width:12%">題號</th><th style="width:7%">考年</th><th style="width:10%">問什麼</th><th style="width:44%">核心模型／公式</th><th>本講義對應節次</th></tr></thead>
<tbody>
<tr><td>{ql('SM-2009-2')}</td><td>2009</td><td style="color:#c62828">承載力</td><td>部分代償式筏基、淨承載力反推 \\(D_f\\)、Terzaghi 抗隆起、上舉檢核</td><td>§1.2、§2.1、§2.2</td></tr>
<tr><td>{ql('SM-2010-4')}</td><td>2010</td><td style="color:#c62828">承載力</td><td>\\(\\phi=0\\) 承載力、淨容許承載力、水位下降對長短期的影響</td><td>§1.2、§1.4、§2</td></tr>
<tr><td>{ql('SM-2017-3')}</td><td>2017</td><td>兩者</td><td>平鈑載重試驗、砂土尺寸效應（承載力與沉陷兩條不同公式）、承載力控制 vs 沉陷量控制</td><td>§1.1、§3.1</td></tr>
<tr><td>{ql('SM-2020-4')}</td><td>2020</td><td style="color:#c62828">承載力</td><td>\\(S_u=q_u/2\\)、Terzaghi 條形 \\(N_c=5.7\\)、淨載重比較、自行假設 FS</td><td>§1.2、§1.5、§2</td></tr>
</tbody>
</table>

<h3>5.2　副分類（{len(sec)} 題，主戰場在別的子項）</h3>
<table>
<thead><tr><th style="width:12%">題號</th><th style="width:7%">考年</th><th style="width:18%">主分類</th><th>本子項在該題扮演什麼</th><th style="width:16%">先讀</th></tr></thead>
<tbody>
<tr><td>{ql('SM-2003-2')}</td><td>2003</td><td>SM-U1-3 壓密</td><td>應力增量 → 過壓密黏土的壓密沉陷（跨過預壓密應力時 \\(C_s\\)、\\(C_c\\) 分段）</td><td>§3.2；SM-U1-3 §4</td></tr>
<tr><td>{ql('SM-2004-4')}</td><td>2004</td><td>SM-U2-4 基礎型式</td><td>軟弱地盤儲油槽：承載力檢核與差異沉陷是選擇基礎型式與預壓工法的依據</td><td>§1、§3</td></tr>
<tr><td>{ql('SM-2011-1')}</td><td>2011</td><td>SM-U1-5 強度特性</td><td>名詞解釋中的「角變位」：差異沉陷的容許指標</td><td>§3</td></tr>
<tr><td>{ql('SM-2011-3')}</td><td>2011</td><td>SM-U1-3 壓密</td><td>2:1 應力分布（含積分平均）求 \\(\\Delta\\sigma\\)，再算過壓密黏土沉陷</td><td>§3.2；SM-U1-3 §4</td></tr>
<tr><td>{ql('SM-2016-3')}</td><td>2016</td><td>SM-U3-2 擋土結構</td><td>加勁擋土結構底面的承載力檢核：偏心距、有效寬度、傾斜修正因數</td><td>§1；SM-U3-2 §5</td></tr>
<tr><td>{ql('SM-2016-4')}</td><td>2016</td><td>SM-U3-2 擋土結構</td><td>擋土牆基底：Meyerhof 承載力公式＋有效寬度＋傾斜修正因數</td><td>§1.3；SM-U3-2 §5</td></tr>
</tbody>
</table>

<h3>5.3　考點群出現次數（主＋副）</h3>
<table>
<thead><tr><th style="width:34%">考點群</th><th style="width:12%">題數</th><th>代表題</th></tr></thead>
<tbody>
<tr><td>承載力公式與容許承載力</td><td><b>5</b></td><td>SM-2020-4、SM-2010-4、SM-2009-2（主）；SM-2016-3、SM-2016-4（副）</td></tr>
<tr><td>淨 vs 總、代償式基礎</td><td><b>3</b></td><td>SM-2009-2、SM-2010-4、SM-2020-4</td></tr>
<tr><td>黏土壓密沉陷（含應力增量）</td><td>2</td><td>SM-2003-2、SM-2011-3（副）</td></tr>
<tr><td>偏心／傾斜載重：有效寬度與傾斜修正</td><td>2</td><td>SM-2016-3、SM-2016-4（副）</td></tr>
<tr><td>砂土沉陷與平鈑試驗尺寸效應</td><td>1</td><td>SM-2017-3</td></tr>
<tr><td>抗隆起與上舉檢核</td><td>1</td><td>SM-2009-2（另見 SM-U2-3 講義）</td></tr>
</tbody>
</table>
</section>

<section id="s9">''')

# ── 6. §9 → §6 陷阱：留原 2–15 列 ──
a = s.index('<section id="s9">'); b = s.index('</section>', a)
blk = s[a:b]
rows = re.findall(r'<tr><td>(\d+)</td>.*?</tr>', blk, flags=re.S)
def keep_trap(m):
    n = int(m.group(1))
    return re.sub(r'^<tr><td>\d+</td>', f'<tr><td>{n - 1}</td>', m.group(0)) if 2 <= n <= 15 else ''
blk2 = re.sub(r'<tr><td>(\d+)</td>.*?</tr>\n?', keep_trap, blk, flags=re.S)
assert len(re.findall(r'<tr><td>\d+</td>', blk2)) == 14 and len(rows) == 26
blk2 = blk2.replace('<section id="s9">\n<h2>§9　陷阱總表', '<section id="s6">\n<h2>§6　陷阱總表')
s = s[:a] + blk2 + s[b:]
R('Skempton：\\(C_c=0.009(LL-10)\\)。<span style="color:#c62828">SM-2015-4</span>', 'Skempton：\\(C_c=0.009(LL-10)\\)。<span style="color:#c62828">SM-2015-4（現歸 SM-U1-3）</span>')

# ── 7. §10 → §7 自我檢測：留 1–7、13 ──
a = s.index('<section id="s10">'); b = s.index('</section>', a)
blk = s[a:b]
def keep_q(m):
    n = int(m.group(1))
    if n <= 7: return m.group(0)
    if n == 13: return m.group(0).replace('<summary>13　', '<summary>8　').replace('（§1.4、§6）', '（§1.4、§3.2）')
    return ''
blk2 = re.sub(r'<details><summary>(\d+)　.*?</details>\n*', keep_q, blk, flags=re.S)
assert blk2.count('<details>') == 8
blk2 = blk2.replace('<section id="s10">\n<h2>§10　自我檢測', '<section id="s7">\n<h2>§7　自我檢測')
s = s[:a] + blk2.rstrip() + '\n' + s[b:]

# ── 8. §10.5 → §7.5 因果鏈：留 ①② ──
R('<section id="s10b">\n<h2>§10.5　因果鏈重列</h2>', '<section id="s7b">\n<h2>§7.5　因果鏈重列</h2>')
R('四條鏈，考前唸過一遍比重看公式有效。', '兩條鏈，考前唸過一遍比重看公式有效。')
cut('<div class="why"><b>③ 抽水為什麼造成地層下陷</b>', '</section>\n<section id="s11">')

# ── 9. §11 → §8 練題順序 ──
a = s.index('<section id="s11">'); b = s.index('</section>', a)
blk = s[a:b]
def card(n_old):
    m = re.search(r'<h4>' + n_old + r' .*?</div>\n', blk, flags=re.S); assert m, n_old
    return m.group(0)
c1, c2, c3 = card('①'), card('②'), card('③')
c1 = c1.replace('<h4>① ', '<h4>④ '); c2 = c2.replace('<h4>② ', '<h4>③ '); c3 = c3.replace('<h4>③ ', '<h4>② ')
assert '§6（有效應力與壓密）' in c3 and '投報率是六題裡最高的' in c3
c3 = c3.replace('§2（淨 vs 總）、§6（有效應力與壓密）全部串起來', '§2（淨 vs 總）、§3.2（有效應力與壓密）全部串起來').replace('投報率是六題裡最高的', '投報率是四題裡最高的')
new = f'''<section id="s8">
<h2>★ §8　練題順序：主考點 4 題全做，再加 2 題延伸</h2>

<div class="lead">
本子項主考點只有 {len(pri)} 題，不必挑，<b>全部做</b>；重點是順序。先用最單純的一題把承載力流程走順，再做觀念鏈題與反算題，最後做需要自己從圖上建模的沉陷題。
副考點裡挑兩題補上主考點沒練到的兩個考點群（偏心／傾斜載重、黏土壓密沉陷實算）。
</div>

<h3>主考點（建議順序）</h3>

<h4>① {ql('SM-2020-4')}（2020）— 暖身：承載力完整流程</h4>
<div class="box">
<b>為什麼先做它</b>：\\(S_u=q_u/2\\) → \\(N_c\\) 選版 → 淨載重比較 → 自設 FS 判定，一條線走到底，沒有分支。§1.5 有完整手算可對照。<br>
<b>先讀</b>：§1.2、§1.5、§2<br>
<b>做完要能回答</b>：① 為什麼條形基礎未給修正係數時取 \\(N_c=5.7\\)？② 混凝土厚度等於埋深時，淨壓力多了哪一項？③ 題目沒給 FS，要怎麼下「安全與否」的結論？
</div>

{c3}
{c2}
{c1}
<h3>延伸（副考點，補兩個缺口）</h3>

<h4>⑤ {ql('SM-2016-4')}（2016）— 偏心與傾斜載重下的承載力{BTN('SM-2016-4')}</h4>
<div class="box">
<b>為什麼選它</b>：主考點四題的載重都是垂直且對心；真實的擋土牆基底既偏心又傾斜，要用有效寬度 \\(B'\\) 與傾斜修正因數。只做承載力那一小題即可。<br>
<b>先讀</b>：§1.3；<a href="lecture-SM-U3-2.html">SM-U3-2 講義</a> §5
</div>

<h4>⑥ {ql('SM-2003-2')}（2003）— 黏土壓密沉陷實算{BTN('SM-2003-2')}</h4>
<div class="box">
<b>為什麼選它</b>：§3.2 的公式在主考點四題裡沒有一題實際算過；這題從應力增量一路算到過壓密黏土的沉陷量。<br>
<b>先讀</b>：§3.2；<a href="lecture-SM-U1-3.html">SM-U1-3 講義</a> §4
</div>

<h3>考點群涵蓋度（誠實版）</h3>

<table>
<thead><tr><th style="width:34%">考點群</th><th style="width:14%">是否涵蓋</th><th>說明</th></tr></thead>
<tbody>
<tr><td>基本承載力完整流程（含自設 FS）</td><td style="color:#2e7d32"><b>有</b></td><td>①</td></tr>
<tr><td>承載力公式（\\(\\phi=0\\)）、\\(N_c\\) 選版</td><td style="color:#2e7d32"><b>有</b></td><td>①②③</td></tr>
<tr><td>淨 vs 總、代償式基礎</td><td style="color:#2e7d32"><b>有</b></td><td>②③</td></tr>
<tr><td>地下水位對承載力的影響</td><td style="color:#2e7d32"><b>有</b></td><td>②（論述題形式）</td></tr>
<tr><td>抗隆起與上舉檢核</td><td style="color:#2e7d32"><b>有</b></td><td>③（深入版在 SM-U2-3 講義）</td></tr>
<tr><td>砂土沉陷與尺寸效應</td><td style="color:#2e7d32"><b>有</b></td><td>④</td></tr>
<tr><td>偏心／傾斜載重</td><td style="color:#e65100"><b>延伸</b></td><td>⑤；本講義 §1.3 只講形狀與深度修正，偏心與傾斜的講解在 SM-U3-2 講義 §5</td></tr>
<tr><td>黏土壓密沉陷、應力增量</td><td style="color:#e65100"><b>延伸</b></td><td>⑥；2:1 法與 OC 分段在 SM-U1-3 講義 §4</td></tr>
<tr><td>砂土 \\(c=0\\) 的承載力三項完整計算（\\(N_q\\)、\\(N_\\gamma\\)、水位加權）</td><td style="color:#c62828"><b>無</b></td><td>主考點四題沒有直接代 \\(N_q\\)、\\(N_\\gamma\\) 的計算；§1.1、§1.4 的公式要自己代一次數字練手</td></tr>
</tbody>
</table>

<h3>練這幾題的正確方法</h3>
<ol>
<li><b>先定位，再列式。</b>每個小題先在 §0 的圖上找到格子，寫出要用哪條公式、用淨還是總、短期還是長期。這一步做對就贏了七成。</li>
<li><b>每個中間量都做量級檢查。</b>\\(N_c\\) 在 5～7；壓密沉陷數公分；承載力 FS 在 2～4。<b>錯誤要在中途抓到。</b></li>
<li><b>算完先問還有沒有別的破壞模式。</b>承載力過關後看沉陷；代償式基礎再看隆起與上舉。</li>
<li><b>回到 §6 陷阱總表圈選。</b>六題做完應該圈掉 10 條以上；沒圈到的那幾條回對應章節再讀一次。</li>
</ol>
'''
s = s[:a] + new + s[b:]

# ── 10. footer ──
R('<br>2026-12-03：對照表加註索引對帳', '<br>2026-12-03：對照表加註索引對帳<br>2026-12-03 改版：範圍改回命題大綱子項「淺基礎之支承力與沉陷量」——移除原 §4–§6（水頭、滲流、抽水）與各彙整節的滲流項目，節次重編（決策流程 §4、對照表 §5、陷阱 §6、自我檢測 §7、練題順序 §8）；§0 全景改寫並新增定位圖（scripts/fixes/2026-12-03_rescope_lecture_SM-U2-1.py）；對照表改列現行主 4 題＋副 6 題。舊版存 archive/study/lecture-SM-U2-1_with-seepage_2026-12-03.html')

# ── 檢查 ──
body = re.sub(r'<svg.*?</svg>', '', s, flags=re.S)
left = sorted(set(re.findall(r'[^<>\n]{0,18}(?:右端|左端|§\s?(?:9|10|11)\b|流網|管湧|滲流)[^<>\n]{0,18}', body)))
ids = re.findall(r'<section id="([^"]+)"', s)
assert ids == ['s0', 's1', 's2', 's3', 's4', 's5', 's6', 's7', 's7b', 's8'], ids
assert s.count('<section') == s.count('</section>'), (s.count('<section'), s.count('</section>'))
open(P, 'w', encoding='utf-8').write(s)
print('OK', len(s), 'figs', s.count('class="fig"'), 'FIG markers', re.findall(r'<!--FIG:(\w+)-->', s))
print('殘留字樣：'); [print('  ', x) for x in left]
