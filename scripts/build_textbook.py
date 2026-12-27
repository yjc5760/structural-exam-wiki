#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""教科書講義共用組裝器（2026-12-23 起；五科共用，各資料夾的 build.py 改成薄殼呼叫本檔，範例見 SS）。

  XX/study/figs-src/textbook-XX-Un-m/{textbook.json, chN.html, figs_chN.py, calcs.py}  →  XX/study/textbook-*.html

各資料夾的 build.py 只剩一層薄殼，用法不變：
  cd XX/study/figs-src/textbook-XX-Un-m && python3 build.py all        # 每一冊都輸出到 study/
  python3 build.py <冊 key> [輸出路徑]
也可在根目錄：
  python3 scripts/build_textbook.py XX/study/figs-src/textbook-XX-Un-m all

版面與閱讀功能（2026-12-27 起）：正本是 scripts/textbook.css、textbook_store.js、textbook_app.js，本檔同步到
XX/study/assets/textbook.css、textbook.js。只改樣式或 JS 時，每科任選一冊重跑即可，不必重組全部 HTML。
組裝時自動做的事：正文的「第 N 章」連到本冊／另一冊／他單元教科書；「蓋住重推」每題加 data-k 代碼（瀏覽器進度的鍵）；
第 0 章的種子表、數字小卡、貫穿範例標 data-cs（下冊另附 <template id="tb-seed">）；影片取自 study/data/start-links.json，
分冊的單元用 textbook.json 該冊的 "videos": "關鍵字" 指定哪幾支屬於本冊。
內容沒變時頁首日期沿用舊檔，重跑不會讓 HTML 與 PDF 的日期對不上。
導覽列自動產生：章節、textbook.json 的 nav_links、另一冊；同名的 PDF 與閃卡（flashcards-*）存在才加；
科目有 start.html 才加「從這裡開始」返回列。正文的純文字題號（XX-YYYY-N）自動連到 problems-view。章名裡的 \\(…\\) 數學式保留，由 KaTeX 渲染。
textbook.json 加 "slimSvg": true 時，輸出前用 svg_slim.py 簡化曲線點數（外觀不變，檔案小 1～4 成；選用）。
"""
import datetime, hashlib, html as htm, importlib, json, os, re, sys
from pathlib import Path

sys.dont_write_bytecode = True  # 不在 figs-src 留 __pycache__
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import study_links
import svg_slim

REPO = Path(__file__).resolve().parent.parent
SHARED = {"textbook.css": ("textbook.css",), "textbook.js": ("textbook_store.js", "textbook_app.js")}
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


# ---------- 「第 N 章」連結 ----------
_SKIP = re.compile(
    r"<!--.*?-->|<(svg|script|style|template|a|code|pre|h1|h2|summary|button)\b[^>]*>.*?</\1>"
    r"|\\\(.*?\\\)|\$\$.*?\$\$|<[^>]+>", re.S | re.I)
_BLOCK = re.compile(r"</?(?:p|li|td|th|tr|div|section|h[1-6]|details|summary|table|ul|ol|br)\b", re.I)
_CH = re.compile(r"第\s*(\d+)((?:\s*[、，,～~–—\-－與和及]\s*(?:第\s*)?\d+)*)\s*章")
_BOOK = re.compile(r"((?:[A-Z]{2}-)?U\d+-\d+)\s*(?:的)?(?:教科書|講義)?(?:的)?(?:[上下]冊|[拉壓]力篇|計算篇|概念篇)?(?:的)?\s*$")
_CODE = re.compile(r"(?:規範|解說|世代）|ACI|AISC|ASCE|AASHTO|CNS)(?:\s|\d|-|年版|的)*$")
_GAP = re.compile(r"[\s、，,～~–—\-－與和及]*$")


def chapter_map(study):
    """{單元: {章號: 檔名}}；上下冊章號連續，所以同一個來源資料夾的各冊合在一起查"""
    out = {}
    for p in sorted((study / "figs-src").glob("textbook-*/textbook.json")):
        c = json.loads(p.read_text(encoding="utf-8"))
        m = {int(ch[2:]): v["file"] for v in c["volumes"] for ch in v["chapters"]}
        for u in {c["code"]} | {re.search(r"[A-Z]{2}-U\d+-\d+", v["file"]).group(0) for v in c["volumes"]}:
            out[u] = m
    return out


def link_chapters(src, here, code, cmap, log=None):
    """正文的「第 2 章」「第 3～5 章」→ 章節連結。前面寫了別的單元（U1-1 教科書第 4 章）就連到那一冊；
    規範的章不連；指向所在章自己的不連。回傳 (新 HTML, 連結數)"""
    subj, n, out = code[:2], 0, []
    ctx, last, cur = "", None, None      # ctx 同一段落前文、last 上一個章號引用的單元、cur 目前所在章

    def text(t):
        nonlocal ctx, last, n
        at, res = 0, []
        for m in _CH.finditer(t):
            gap = t[at:m.start()]
            before = (ctx + gap)[-80:]
            b = _BOOK.search(before)
            if b:
                u = b.group(1) if b.group(1)[0] != "U" else f"{subj}-{b.group(1)}"
            elif _CODE.search(before):
                u = "code"
            elif before.endswith("那裡的") and re.search(r"U\d+-\d+", before):
                u = f"{subj}-" + re.findall(r"U\d+-\d+", before)[-1]
            elif last and _GAP.fullmatch(before[last[1]:] if last[1] >= 0 else "x"):
                u = last[0]
            else:
                u = code
            book = cmap.get(u, {})

            def one(x):
                nonlocal n
                f = book.get(int(re.search(r"\d+", x).group(0)))
                k = int(re.search(r"\d+", x).group(0))
                if not f or (f == here and k == cur):
                    return x
                n += 1
                return (f'<a class="cx" href="#ch{k}">{x}</a>' if f == here else
                        f'<a class="cx" href="{f}#ch{k}" target="_blank">{x}</a>')

            s = m.group(0)
            nums = list(re.finditer(r"(?:第\s*)?\d+(?:\s*章)?", s))
            new, k = "", 0
            for x in nums:
                new += s[k:x.start()] + one(x.group(0))
                k = x.end()
            new += s[k:]
            if log is not None:
                log.append((before[-26:], s, u, "<a" in new))
            res += [gap, new]
            ctx = (ctx + gap + s)[-80:]
            last = [u, len(ctx)]
            at = m.end()
        res.append(t[at:])
        grow(t[at:])
        out.append("".join(res))

    def grow(t):
        nonlocal ctx
        full = ctx + t
        ctx = full[-80:]
        if last:
            last[1] -= len(full) - len(ctx)

    at = 0
    for m in _SKIP.finditer(src):
        text(src[at:m.start()])
        s = m.group(0)
        c = re.match(r'<section id="ch(\d+)"', s)
        if c:
            cur = int(c.group(1))
        if _BLOCK.match(s):
            ctx, last = "", None
        elif s[0] != "<":
            grow("式")
        elif m.group(1) and m.group(1).lower() != "svg":
            grow(re.sub(r"<[^>]+>", "", s))
        out.append(s)
        at = m.end()
    text(src[at:])
    return "".join(out), n


# ---------- 蓋住重推的題目代碼、第 0 章小抄 ----------
def question_keys(body):
    """<details> 加 data-k（題目文字的雜湊）。「想知道…」「參考…」不是題目，不加。
    題目改字又想保留瀏覽器裡的紀錄時，在 chN.html 的 <details> 自己寫 data-k="舊代碼" """
    q = re.compile(r"<details([^>]*)>(\s*<summary[^>]*>(.*?)</summary>(.*?)</details>)", re.S)
    plain = lambda s: re.sub(r"<[^>]+>|\s+", "", s)  # noqa: E731
    count = {}
    for m in q.finditer(body):
        count[plain(m.group(3))] = count.get(plain(m.group(3)), 0) + 1
    used = set(re.findall(r'<details[^>]* data-k="([^"]+)"', body))

    def one(m):
        t = plain(m.group(3))
        if "data-k=" in m.group(1) or re.match("想知道|參考", t):
            return m.group(0)
        base = t if count[t] == 1 else t + plain(m.group(4))[:80]
        k, i = hashlib.sha1(base.encode("utf-8")).hexdigest()[:8], 0
        while k in used:
            i += 1
            k = hashlib.sha1(f"{base}{i}".encode("utf-8")).hexdigest()[:8]
        used.add(k)
        return f'<details{m.group(1)} data-k="{k}">{m.group(2)}'

    return q.sub(one, body)


def tag_cheat(ch0):
    """第 0 章的 h3 標 data-cs：seed 種子表、num 數字小卡或符號約定、demo 貫穿全書的範例"""
    def one(m):
        t = re.sub(r"<[^>]+>", "", m.group(2)).strip()
        k = ("seed" if re.search(r"顆種子$", t) else "demo" if "貫穿" in t else
             "num" if re.search(r"小卡|數字卡|要約定|要硬背|符號約定", t) else "")
        return f'<h3{m.group(1)} data-cs="{k}">{m.group(2)}</h3>' if k else m.group(0)
    return re.sub(r"<h3([^>]*)>(.*?)</h3>", one, ch0, flags=re.S)


def cheat_blocks(ch0):
    """data-cs 各節的內容（到下一個 h3 為止），給沒有第 0 章的下冊用"""
    parts = re.split(r"(?=<h3\b)", ch0.rsplit("</section>", 1)[0])
    return "".join(x for x in parts if re.match(r"<h3[^>]* data-cs=", x))


def plain_name(num, short):
    t = re.sub(r"\\\((.*?)\\\)", lambda m: re.sub(r"\\(?:text|mathrm|dfrac|tfrac|frac)|[\\{}$]", "", m[1]), short)
    return f"第 {num} 章 {t}".strip()


def video_links(study, cfg, V):
    """本冊的解說影片與公式記憶片"""
    unit = re.search(r"[A-Z]{2}-U\d+-\d+", V["file"]).group(0)
    u = next((x for x in study_links.units(study.parent) if x.get("id") == unit), {})
    vs = u.get("textbook_videos") or []
    same = [o for o in cfg["volumes"] if unit in o["file"]]
    if len(same) > 1:
        lost = [t for t, _ in vs if not any(o.get("videos") and o["videos"] in t for o in same)]
        if lost and V is same[0]:
            print(f"⚠ {unit} 有影片對不到任何一冊，請在 textbook.json 各冊補 \"videos\" 關鍵字：{'、'.join(lost)}")
        vs = [x for x in vs if V.get("videos") and V["videos"] in x[0]]
    a = lambda h, t: f'<a class="vid" href="{htm.escape(h)}" target="_blank" rel="noopener">🎬 {htm.escape(t)}</a>'  # noqa: E731
    out = ""
    if len(vs) == 1:
        out = a(vs[0][1], "解說影片")
    elif vs:
        out = f"<details><summary>🎬 解說影片（{len(vs)} 集）</summary><div>{''.join(a(h, t) for t, h in vs)}</div></details>"
    f = u.get("formula_video")
    for t, h in ([["公式記憶片", f]] if isinstance(f, str) and f else f or []):
        out += a(h, t if "公式" in t else f"公式記憶片：{t}")
    return out


def sync_shared(study):
    for name, parts in SHARED.items():
        t = "\n".join((REPO / "scripts" / x).read_text(encoding="utf-8").strip() for x in parts) + "\n"
        if name.endswith(".js"):
            t = "/* 由 scripts/build_textbook.py 產生，勿直接改；正本是 scripts/" + "、scripts/".join(parts) + " */\n" + t
        p = study / "assets" / name
        if (p.read_text(encoding="utf-8") if p.exists() else "") != t:
            with open(p, "w", encoding="utf-8", newline="\n") as f:
                f.write(t)
            print(f"assets/{name} 已更新")


def content_sig(page):
    """正文指紋：拿掉介面用的標記，座標取到小數 1 位（不同電腦算圖會差 0.01）。用來決定頁首日期要不要換"""
    t = page[page.find("<main>"):page.find("</main>")]
    t = re.sub(r"<template.*?</template>", "", t, flags=re.S)
    t = re.sub(r'<a class="cx"[^>]*>(.*?)</a>', r"\1", t)
    t = re.sub(r' data-(?:k|cs)="[^"]*"', "", t)
    return re.sub(r"\d+\.\d+", lambda m: f"{float(m[0]):.1f}", re.sub(r"\s+", " ", t))


def build(folder, cfg, V, out=None):
    study = folder.parent.parent
    mods = []
    for ch in V['chapters']:
        if (folder / f'figs_{ch}.py').exists():
            mods.append(importlib.import_module('figs_' + ch))
    body, navs, names = [], [], {}
    for ch in V['chapters']:
        src = (folder / f'{ch}.html').read_text(encoding='utf8')
        src = re.sub(r'\{\{FIG:([\w]+)\|(.*?)\}\}', lambda m: fig_html(m.group(1), m.group(2), mods), src, flags=re.S)
        body.append(escape_math_lt(tag_cheat(src) if ch == 'ch0' else src))
        m = re.search(r'<h2[^>]*>(.*?)</h2>', src, re.S)
        num, short = nav_title(m.group(1) if m else ch)
        names[ch] = plain_name(num, short)
        navs.append(f'<a href="#{ch}">{num} {short}</a>')
    assert '{{FIG:' not in ''.join(body), '還有未解析的 {{FIG:}}'
    # 正文裡的純文字題號自動連到題目頁（2026-12-25 起；避開既有連結、圖、數學式、章名）
    content, nid = study_links.link_ids(question_keys(''.join(body)), study.parent)
    content, nch = link_chapters(content, V['file'], cfg['code'], chapter_map(study))
    first = next(o for o in cfg['volumes'] if 'ch0' in o['chapters'])
    if first is not V:   # 下冊：附上冊第 0 章的種子表、小卡，給「小抄」與「重建卡總覽」用
        ch0 = tag_cheat((folder / 'ch0.html').read_text(encoding='utf8'))
        seeds = re.sub(r'\{\{FIG:.*?\}\}', '', cheat_blocks(ch0), flags=re.S)
        seeds = study_links.link_ids(escape_math_lt(seeds), study.parent)[0]
        seeds = link_chapters(seeds, V['file'], cfg['code'], chapter_map(study))[0]
        content += f'\n<template id="tb-seed" data-from="{first["file"]}#ch0">\n{seeds}</template>'
    links = ''.join(f'<a href="{h}">{t}</a>' for h, t in cfg.get('nav_links', []))
    fc = V['file'].replace('textbook-', 'flashcards-', 1)
    if (study / fc).exists():
        links += f'<a class="fc" href="{fc}">🃏 閃卡</a>'
    pdf = V['file'][:-5] + '.pdf'
    if (study / pdf).exists():
        links += f'<a class="pdf" href="{pdf}" target="_blank">🖨️ 本頁 PDF</a>'
    links += video_links(study, cfg, V)
    for o in cfg['volumes']:
        if o['key'] != V['key']:
            links += f'<a class="vol" href="{o["file"]}">{o.get("nav_label", o["h1"])}</a>'
    back = ''
    if (study.parent / 'start.html').exists():
        back = f'<div id="start-backlink"><a href="../start.html">← 從這裡開始（{cfg["code"][:2]} 學習路徑）</a></div>\n'
    book = V['file'][len('textbook-'):-len('.html')]
    data = study_links.js({'b': book, 'n': names})
    out = Path(out) if out else study / V['file']
    old = out.read_text(encoding='utf8') if out.exists() else ''
    lost = set(re.findall(r'<details[^>]* data-k="([^"]+)"', old)) - set(re.findall(r'<details[^>]* data-k="([^"]+)"', content))
    if lost:
        print(f'⚠ {V["file"]}：{len(lost)} 題的代碼不見了（改字或刪題）；同一題只是改字時，在來源 <details> 加 data-k="舊代碼" 保留紀錄：{"、".join(sorted(lost))}')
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
<link rel="stylesheet" href="assets/textbook.css">
<script src="assets/textbook.js"></script>
<script type="application/json" id="tb-data">{data}</script>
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
    was = re.search(r'<div class="meta">.*?｜(\d{4}-\d\d-\d\d)</div>', old)
    if was and content_sig(old) == content_sig(html):   # 只有介面變：日期沿用，與現有 PDF 一致
        html = html.replace(f'｜{today}</div>', f'｜{was.group(1)}</div>', 1).replace(f'｜{today}</footer>', f'｜{was.group(1)}</footer>', 1)
    sync_shared(study)
    eol = '\r\n' if out.exists() and b'\r\n' in out.read_bytes()[:4096] else '\n'  # 沿用既有檔的換行
    with open(out, 'w', encoding='utf8', newline=eol) as f:
        f.write(html)
    print('wrote', out, len(html), f'題號自動連結 {nid}，章節連結 {nch}')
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
