#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""教科書講義共用組裝器（2026-12-23 起；五科共用，各資料夾的 build.py 改成薄殼呼叫本檔，範例見 SS）。

  XX/study/figs-src/textbook-XX-Un-m/{textbook.json, chN.html, figs_chN.py, calcs.py}  →  XX/study/textbook-*.html

各資料夾的 build.py 只剩一層薄殼，用法不變：
  cd XX/study/figs-src/textbook-XX-Un-m && python3 build.py all        # 每一冊都輸出到 study/
  python3 build.py <冊 key> [輸出路徑]
也可在根目錄：
  python3 scripts/build_textbook.py XX/study/figs-src/textbook-XX-Un-m all

導覽列自動產生：章節、textbook.json 的 nav_links、另一冊；同名的 PDF 與閃卡（flashcards-*）存在才加；
科目有 start.html 才加「從這裡開始」返回列。正文的純文字題號（XX-YYYY-N）自動連到 problems-view。章名裡的 \\(…\\) 數學式保留，由 KaTeX 渲染。
textbook.json 加 "slimSvg": true 時，輸出前用 svg_slim.py 簡化曲線點數（外觀不變，檔案小 1～4 成；選用）。
"""
import datetime, importlib, json, os, re, sys
from pathlib import Path

sys.dont_write_bytecode = True  # 不在 figs-src 留 __pycache__
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import study_links
import svg_slim

CSS = r'''
:root{
  --ac:#1565c0; --ac2:#e3f2fd; --tension:#2e7d32; --tension2:#e8f5e9;
  --comp:#c62828; --comp2:#ffebee; --warn:#ef6c00; --warn2:#fff3e0;
  --key:#6a1b9a; --key2:#f3e5f5;
  --bg:#f6f7f4; --card:#fff; --ink:#1f2a30; --mut:#5b6e78; --bd:#d9e0e4;
}
*{box-sizing:border-box}
html{font-size:18px}
body{margin:0;font-family:"Microsoft JhengHei","Noto Sans CJK TC","Noto Sans TC",-apple-system,sans-serif;
  background:var(--bg);color:var(--ink);line-height:1.9}
header{background:linear-gradient(135deg,#1b5e20,#2e7d32 55%,#558b2f);color:#fff;padding:38px 28px 30px}
header.c{background:linear-gradient(135deg,#7f0000,#b71c1c 55%,#c62828)}
header.a{background:linear-gradient(135deg,#0d47a1,#1565c0 55%,#1e88e5)}
header.k{background:linear-gradient(135deg,#4a148c,#6a1b9a 55%,#8e24aa)}
header h1{margin:0 0 10px;font-size:1.7rem;letter-spacing:.5px;line-height:1.4}
header .sub{opacity:.95;font-size:1.02rem;margin:0;max-width:880px}
header .meta{margin-top:14px;font-size:.85rem;opacity:.85}
nav{position:sticky;top:0;z-index:20;background:#fff;border-bottom:2px solid var(--bd);
  padding:9px 14px;display:flex;flex-wrap:wrap;gap:7px;box-shadow:0 2px 6px rgba(0,0,0,.05)}
nav a{text-decoration:none;color:var(--ac);font-size:.86rem;padding:4px 12px;border-radius:15px;background:var(--ac2)}
nav a:hover{background:var(--ac);color:#fff}
nav a.vol{background:#fff3e0;color:#e65100}
nav a.pdf{background:#eceff1;color:#455a64}
nav a.fc{background:#f3e5f5;color:#6a1b9a}
nav .katex{font-size:1em}
#start-backlink{font-size:14px;line-height:1.6;padding:8px 16px;background:#2f4a5e}
#start-backlink a{color:#fff;text-decoration:none}
#totop{position:fixed;right:18px;bottom:18px;z-index:30;width:44px;height:44px;border-radius:50%;background:#37474f;color:#fff;
  text-align:center;line-height:44px;font-size:1.1rem;text-decoration:none;opacity:.8;box-shadow:0 2px 8px rgba(0,0,0,.25)}
[id^=ch]{scroll-margin-top:64px}
main{max-width:940px;margin:0 auto;padding:26px 20px 90px}
section{margin-bottom:60px}
h2{font-size:1.45rem;border-left:8px solid var(--ac);padding:4px 0 4px 14px;margin:56px 0 20px;line-height:1.45;background:#fff;border-radius:0 8px 8px 0}
h2.t{border-color:var(--tension)} h2.c{border-color:var(--comp)} h2.k{border-color:var(--key)}
h3{font-size:1.18rem;margin:38px 0 12px;color:#0d47a1;border-bottom:2px solid #e3e8eb;padding-bottom:4px}
h3.t{color:#1b5e20} h3.c{color:#b71c1c}
h4{font-size:1.05rem;margin:26px 0 8px;color:#37474f}
p{margin:12px 0}
b.g{color:var(--tension)} b.b{color:var(--ac)} b.r{color:var(--comp)}
.kw{display:inline-block;background:var(--key2);color:var(--key);font-weight:700;padding:0 8px;border-radius:6px;margin:0 2px}
.lead{font-size:1.04rem;background:#fff;border:1px solid var(--bd);border-left:6px solid var(--ac);
  border-radius:0 12px 12px 0;padding:16px 20px;margin:18px 0}
.box{background:var(--card);border:1px solid var(--bd);border-radius:12px;padding:16px 20px;margin:18px 0}
.why,.trap,.check,.seed{border-radius:0 12px 12px 0;padding:14px 19px;margin:18px 0}
.why{background:var(--key2);border:1px solid #ce93d8;border-left:6px solid var(--key)}
.why>b:first-child{color:var(--key)}
.trap{background:var(--warn2);border:1px solid #ffcc80;border-left:6px solid var(--warn)}
.trap>b:first-child{color:#e65100}
.check{background:#e8f5e9;border:1px solid #a5d6a7;border-left:6px solid var(--tension)}
.check>b:first-child{color:#1b5e20}
.seed{background:#fffde7;border:2px solid #fbc02d;border-radius:14px;text-align:center}
.seed-h{font-weight:700;color:#f57f17;font-size:1.05rem}
.derive{background:#fff;border:1px solid var(--bd);border-radius:12px;padding:12px 20px;margin:18px 0}
.derive p{margin:10px 0}
.st{display:inline-block;min-width:1.8em;text-align:center;background:var(--ac);color:#fff;border-radius:7px;
  font-weight:700;font-size:.9rem;padding:0 6px;margin-right:8px}
.rebuild{background:#fff;border:3px dashed var(--key);border-radius:16px;padding:14px 22px;margin:24px 0}
.rb-h{font-weight:700;color:var(--key);font-size:1.08rem;margin-bottom:4px}
.rebuild ol{margin:6px 0}
.tg{display:inline-block;font-size:.78rem;font-weight:700;padding:1px 9px;border-radius:10px;vertical-align:2px;color:#fff}
.tg.must{background:#c62828} .tg.half{background:#ef6c00} .tg.give{background:#2e7d32}
.sd{display:inline-block;font-weight:700;color:#fff;border-radius:8px;padding:0 9px}
.sd.t{background:var(--tension)} .sd.w{background:var(--warn)} .sd.c{background:var(--comp)} .sd.k{background:var(--key)} .sd.b{background:var(--ac)}
.fig{background:#fff;border:1px solid var(--bd);border-radius:12px;padding:18px 14px 12px;margin:24px 0;overflow-x:auto}
.fig>svg{display:block;margin:0 auto;max-width:100%;height:auto}
.fig svg text{font-family:"Microsoft JhengHei","Noto Sans CJK TC","Noto Sans TC",sans-serif}
.fig .cap{font-size:.9rem;color:var(--mut);text-align:left;margin:12px 6px 0;line-height:1.7}
table{width:100%;border-collapse:collapse;margin:18px 0;font-size:.95rem;background:#fff}
th,td{border:1px solid var(--bd);padding:9px 11px;text-align:left;vertical-align:top}
th{background:#eceff1;font-weight:700}
ul,ol{margin:10px 0 10px 4px;padding-left:26px}
li{margin:6px 0}
ol.big>li,ul.big>li{margin:10px 0}
.note{font-size:.88rem;color:var(--mut)}
details{background:#fff;border:1px solid var(--bd);border-radius:10px;padding:12px 16px;margin:14px 0}
summary{cursor:pointer;font-weight:700;color:var(--ac)}
details[open] summary{margin-bottom:8px}
details>p{border-left:4px solid #c5e1a5;padding-left:14px;margin:8px 0}
.katex{font-size:1.08em}
.katex-display{margin:16px 0!important;overflow-x:auto;overflow-y:hidden;padding:4px 0}
.chmap td:first-child{text-align:center;font-weight:700}
footer{text-align:center;color:var(--mut);font-size:.85rem;padding:28px;border-top:1px solid var(--bd)}
@media print{
  html{font-size:12pt}
  body{background:#fff}
  nav,#start-backlink,#totop{display:none}
  header{-webkit-print-color-adjust:exact;print-color-adjust:exact;padding:24px 22px}
  main{max-width:none;padding:0 4mm}
  h2{break-before:page;break-after:avoid;margin-top:0}
  main>section:first-child>h2{break-before:auto}
  h3,h4{break-after:avoid}
  .fig,table,.why,.trap,.check,.derive,.rebuild,.seed,details{break-inside:avoid}
  details{border:1px dashed #bbb}
  details>*{display:block}
  .fig,.why,.trap,.check,.tg,.sd,.kw,.st,.seed{-webkit-print-color-adjust:exact;print-color-adjust:exact}
  @page{size:A4;margin:14mm 13mm 16mm}
}
/* 手機與窄視窗：章節列改單列左右滑、表格自己捲動；限 screen，不影響列印 */
@media screen and (max-width:760px){
  html{font-size:16px}
  body{line-height:1.8}
  header{padding:22px 16px 18px}
  header h1{font-size:1.35rem}
  nav{flex-wrap:nowrap;overflow-x:auto;padding:8px 10px;-webkit-overflow-scrolling:touch}
  nav a{flex:0 0 auto;white-space:nowrap}
  main{padding:14px 12px 80px}
  h2{font-size:1.25rem;margin-top:36px}
  table{display:block;overflow-x:auto}
  th,td{min-width:5.5em;padding:7px 8px}
  .lead,.box,.why,.trap,.check,.derive,.rebuild,details{padding-left:13px;padding-right:13px}
  .fig{padding:12px 8px 10px}
  .fig>svg{min-width:560px}
  main p{overflow-x:auto;overflow-y:hidden;padding:1px 0}
  .katex{position:relative}  /* KaTeX 的隱藏朗讀文字是絕對定位，沒有這行會把整頁撐寬 */
}
'''


def fig_html(name, cap, mods):
    for m in mods:
        if name in m.ALL:
            return f'<div class="fig" id="{name}">\n{m.ALL[name]()}\n<div class="cap">{cap}</div>\n</div>'
    raise KeyError(f'找不到圖 {name}：請在 figs_chN.py 的 ALL 加入')


def nav_title(h2):
    """「第 5 章　\\(C_b\\)：彎矩梯度…」→ ('5', '\\(C_b\\)')"""
    t = re.sub(r'<[^>]+>', '', h2).strip()
    num = re.match(r'第\s*(\d+)\s*章', t)
    short = t.split('　', 1)[-1].split('：')[0].strip()
    return (num.group(1) if num else ''), short or t


def escape_math_lt(src):
    """數學式裡的 < 後面緊接字母時（如 \\(c<d'\\)），瀏覽器會當成標籤吃掉後文；改成 &lt;（2026-12-25 起）"""
    return re.sub(r'\\\(.*?\\\)|\$\$.*?\$\$', lambda m: m[0] if '</' in m[0] else re.sub(r'<(?=[A-Za-z])', '&lt;', m[0]), src, flags=re.S)


def build(folder, cfg, V, out=None):
    study = folder.parent.parent
    mods = []
    for ch in V['chapters']:
        if (folder / f'figs_{ch}.py').exists():
            mods.append(importlib.import_module('figs_' + ch))
    body, navs = [], []
    for ch in V['chapters']:
        src = (folder / f'{ch}.html').read_text(encoding='utf8')
        src = re.sub(r'\{\{FIG:([\w]+)\|(.*?)\}\}', lambda m: fig_html(m.group(1), m.group(2), mods), src, flags=re.S)
        body.append(escape_math_lt(src))
        m = re.search(r'<h2[^>]*>(.*?)</h2>', src, re.S)
        num, short = nav_title(m.group(1) if m else ch)
        navs.append(f'<a href="#{ch}">{num} {short}</a>')
    assert '{{FIG:' not in ''.join(body), '還有未解析的 {{FIG:}}'
    # 正文裡的純文字題號自動連到題目頁（2026-12-25 起；避開既有連結、圖、數學式、章名）
    content, nid = study_links.link_ids(''.join(body), study.parent)
    links = ''.join(f'<a href="{h}">{t}</a>' for h, t in cfg.get('nav_links', []))
    fc = V['file'].replace('textbook-', 'flashcards-', 1)
    if (study / fc).exists():
        links += f'<a class="fc" href="{fc}">🃏 閃卡</a>'
    pdf = V['file'][:-5] + '.pdf'
    if (study / pdf).exists():
        links += f'<a class="pdf" href="{pdf}" target="_blank">🖨️ 本頁 PDF</a>'
    for o in cfg['volumes']:
        if o['key'] != V['key']:
            links += f'<a class="vol" href="{o["file"]}">{o.get("nav_label", o["h1"])}</a>'
    back = ''
    if (study.parent / 'start.html').exists():
        back = f'<div id="start-backlink"><a href="../start.html">← 從這裡開始（{cfg["code"][:2]} 學習路徑）</a></div>\n'
    today = datetime.date.today().isoformat()
    theme = V.get('theme', 'a')
    hcls = f' class="{theme}"' if theme in ('c', 'a', 'k') else ''
    html = f'''<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{V['title']}</title>
<link rel="stylesheet" href="assets/katex/katex.min.css">
<script defer src="assets/katex/katex.min.js"></script>
<script defer src="assets/katex/auto-render.min.js"
  onload="renderMathInElement(document.body,{{delimiters:[{{left:'$$',right:'$$',display:true}},{{left:'\\\\(',right:'\\\\)',display:false}}],throwOnError:false}});document.body.dataset.katex='done';"></script>
<style>{CSS}</style>
</head>
<body id="top">
{back}<header{hcls}>
<h1>{V['h1']}</h1>
<p class="sub">{V.get('sub', '')}</p>
<div class="meta">{cfg.get('meta', '')}｜{today}</div>
</header>
<nav>{''.join(navs)}{links}</nav>
<main>
{content}
</main>
<a id="totop" href="#top" title="回到頂部" aria-label="回到頂部">↑</a>
<footer>{cfg['code']} 教科書講義（{V['h1']}）｜由 scripts/build_textbook.py 從 study/figs-src/textbook-{cfg['code']}/ 組裝；圖全部由 figs_ch*.py 依 calcs.py 數值以程式繪製｜{today}</footer>
</body>
</html>
'''
    if cfg.get('slimSvg'):
        html = svg_slim.slim_html(html)
    out = Path(out) if out else study / V['file']
    eol = '\r\n' if out.exists() and b'\r\n' in out.read_bytes()[:4096] else '\n'  # 沿用既有檔的換行
    with open(out, 'w', encoding='utf8', newline=eol) as f:
        f.write(html)
    print('wrote', out, len(html), f'題號自動連結 {nid}')
    return out


def main(folder, argv):
    folder = Path(folder).resolve()
    sys.path.insert(0, str(folder))
    out = Path(argv[1]).resolve() if len(argv) > 1 else None
    os.chdir(folder)
    cfg = json.loads(Path('textbook.json').read_text(encoding='utf8'))
    key = argv[0] if argv else cfg['volumes'][0]['key']
    vols = cfg['volumes'] if key == 'all' else [v for v in cfg['volumes'] if v['key'] == key]
    if not vols:
        sys.exit(f"textbook.json 沒有冊 {key}（可用：{'、'.join(v['key'] for v in cfg['volumes'])}、all）")
    for V in vols:
        build(folder, cfg, V, out if key != 'all' else None)


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2:])
