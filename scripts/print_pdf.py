#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""print_pdf.py — 把 study/ 的講義、單元總覽、教科書列印成 A4 PDF（五科共用）

依檔名前綴套用既有版面（與各 skill 相同）：
  lecture-*    去掉導覽列、攤平自我測驗、頁尾「XX-Un-m 名稱｜觀念講義　頁/總頁」
  unit-*       scale 0.85、展開命題矩陣（#mxBox）
  textbook-*   展開自我測驗；邊界 14/16/13/13 mm
共同處理：
  - 比欄寬還寬的長算式（.katex-display）等比例縮小，避免右側被裁掉
  - 中文字型改用「靜態 TrueType」的 Noto Sans TC。系統的 fonts-noto-cjk 是 CFF 格式，
    Chrome 會把它拆成幾百個 Type 3 小字型，檔案大好幾倍（2026-12-23 找到的肥大主因）
  - 列印後自動跑 compress_pdf.py 的無損壓縮與驗證
  - KaTeX 沒渲染完、有 .katex-error、圖片載不到，或 PDF 仍用到 CFF 中文字型都會回報
    （描邊文字與表情符號本來就會是 Type 3，不必處理）
  - 目的地已有 PDF 且內容完全相同（每頁文字、連結、畫面）時保留舊檔，不寫新檔。
    PDF 每次列印的位元組都不同，照寫會讓 git 多存一份一樣的內容（2026-12-27）

用法（需要 playwright、pymupdf、pikepdf、fonttools，以及 Chrome）：
  python3 scripts/print_pdf.py SS/study/unit-SS-U1-1.html [更多.html …]   # PDF 存在同一資料夾
  選項：--out 資料夾（另存他處）  --jobs 3  --force（內容相同也重寫）
  在雲端印時，把舊 PDF 放在 HTML 旁邊一起帶過去，才比對得到；只把沒標「未變」的存回。
什麼時候印：平常改版先記在根目錄 PDF待重印.md，累積後一次印（CLAUDE.md 規則 15）。
HTML 旁要有 assets/katex/。第一次執行會下載字型並轉成靜態檔，存在 ~/.local/share/fonts/exam-wiki/。
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile
import urllib.request
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
FONT_URL = "https://raw.githubusercontent.com/google/fonts/main/ofl/notosanstc/NotoSansTC%5Bwght%5D.ttf"
# 放在使用者字型資料夾，頁尾範本（吃不到頁面的 @font-face）才找得到
FONT_DIR = Path(os.environ.get("EXAM_WIKI_FONTS", Path.home() / ".local/share/fonts/exam-wiki"))
FAMILIES = ("Microsoft JhengHei", "微軟正黑體", "Noto Sans TC", "Noto Sans CJK TC", "PingFang TC")
WIDTH = 695  # A4 扣掉左右邊界後的 CSS px

LECTURE_CSS = """
@page{size:A4;margin:14mm 13mm 16mm 13mm}
html,body{background:#fff!important;font-family:"Microsoft JhengHei","Noto Sans CJK TC",sans-serif;font-size:10.2pt;line-height:1.62}
main{max-width:none;padding:0}
header{padding:20px 22px}
header h1{font-size:19pt}header .sub{font-size:10pt}header .meta{font-size:8.5pt}
*{-webkit-print-color-adjust:exact;print-color-adjust:exact}
section{margin-bottom:20px}
h2{font-size:14pt;margin:20px 0 10px;break-after:avoid}
h3{font-size:11.6pt;margin:15px 0 6px;break-after:avoid}
h4{font-size:10.6pt;break-after:avoid}
table{font-size:8.9pt}th,td{padding:4px 6px}
tr{break-inside:avoid}
.fig,.why,.trap,.tens,.comp,.box,.lead{break-inside:avoid}
.fig{padding:10px 8px 6px;margin:12px 0}.fig .cap{font-size:8.6pt}
.why,.trap,.tens,.comp,.lead{padding:9px 13px;margin:11px 0;font-size:9.8pt}
.det{background:#fff;border:1px solid #dfe6ea;border-radius:8px;padding:8px 12px;margin:8px 0;break-inside:avoid}
.sum{font-weight:600;color:#1565c0;margin:0 0 4px}
.det p{border-left:3px solid #e0e0e0;padding-left:10px;color:#455a64;font-size:9.6pt}
footer{font-size:8.5pt;padding:14px}
"""
FLATTEN = """() => {
  document.querySelectorAll('nav').forEach(n => n.remove());
  const swap = (el, tag, cls) => { const n = document.createElement(tag); n.className = cls;
    while (el.firstChild) n.appendChild(el.firstChild); el.replaceWith(n); };
  document.querySelectorAll('summary').forEach(s => swap(s, 'p', 'sum'));
  document.querySelectorAll('details').forEach(d => swap(d, 'div', 'det'));
}"""
SHRINK = """() => { let n = 0;
  document.querySelectorAll('.katex-display').forEach(d => {
    const k = d.querySelector('.katex-html'); if (!k || !d.clientWidth) return;
    const w = Math.max(k.scrollWidth, d.scrollWidth);
    if (w > d.clientWidth + 1) { d.style.fontSize = Math.floor(98 * d.clientWidth / w) + '%'; n++; } });
  return n; }"""


def ensure_fonts():
    out = [FONT_DIR / f"NotoSansTC-{n}.ttf" for n in ("Regular", "Bold")]
    if all(p.exists() for p in out):
        return out
    FONT_DIR.mkdir(parents=True, exist_ok=True)
    src = Path(tempfile.mkdtemp()) / "NotoSansTC-var.ttf"
    urllib.request.urlretrieve(FONT_URL, src)
    jobs = [subprocess.Popen([sys.executable, "-m", "fontTools.varLib.instancer", str(src),
                              f"wght={w}", "--update-name-table", "-o", str(p)],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            for w, p in zip((400, 700), out)]
    if any(j.wait() for j in jobs):
        sys.exit("字型轉換失敗：請確認已安裝 fonttools")
    return out


def chrome():
    for p in ("/usr/bin/google-chrome", "/usr/bin/chromium"):
        if Path(p).exists():
            return p
    return None  # 用 Playwright 內建的 Chromium


def fontnames(data):
    import pymupdf
    d = pymupdf.open(stream=data, filetype="pdf")
    return "".join(d.xref_get_key(x, "FontName")[1] for x in range(1, d.xref_length())).encode()


def same(old, new):
    """兩份 PDF 的頁數、每頁尺寸、文字、連結與 100 dpi 畫面都相同才回傳 True。"""
    import pymupdf
    try:
        a, b = (pymupdf.open(stream=x, filetype="pdf") for x in (old, new))
        if a.page_count != b.page_count:
            return False
        for p, q in zip(a, b):
            if p.rect != q.rect or p.get_text() != q.get_text():
                return False
            u, v = ([(l["kind"], l.get("uri"), l.get("page"), l.get("nameddest"), str(l["from"])) for l in r.get_links()] for r in (p, q))
            if u != v or p.get_pixmap(dpi=100).samples != q.get_pixmap(dpi=100).samples:
                return False
        return True
    except Exception:  # noqa: BLE001 舊檔壞掉或讀不了就當作不同，照常寫新檔
        return False


def one(job):
    src, dst, force = job
    from playwright.sync_api import sync_playwright
    import compress_pdf
    kind = src.name.split("-")[0]
    notes = []
    reg, bold = ensure_fonts()
    face = "".join(
        f'@font-face{{font-family:"{f}";font-weight:{r};src:url("{p.as_uri()}")}}'
        for f in FAMILIES for r, p in (("100 500", reg), ("501 900", bold)))
    # 算式裡的中文（\\text{…}）KaTeX 字型沒有，會退回系統的 CFF 明體；指定同一套黑體
    face += '.katex{font-family:KaTeX_Main,"Noto Sans TC",serif}'
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=chrome())
        pg = b.new_page(viewport={"width": round(WIDTH / 0.85) if kind == "unit" else WIDTH, "height": 1000})
        pg.emulate_media(media="print")
        pg.on("requestfailed", lambda r: notes.append("載入失敗 " + r.url.split("/")[-1]))
        pg.goto(src.resolve().as_uri())
        if "katex" in src.read_text(encoding="utf-8"):
            pg.wait_for_function("document.querySelectorAll('.katex').length > 0", timeout=30000)
            pg.wait_for_timeout(500)
        pg.add_style_tag(content=face)
        kw = {"margin": dict(top="14mm", bottom="16mm", left="13mm", right="13mm")}
        if kind == "lecture":
            pg.evaluate(FLATTEN)
            pg.add_style_tag(content=LECTURE_CSS)
            name = pg.evaluate("(document.querySelector('header h1')||document.querySelector('h1')).textContent")
            unit = re.search(r"[A-Z]{2}-U\d+-\d+", src.name).group(0)
            name = re.sub(rf"{unit}", "", name).replace("觀念講義", "").strip(" 　｜|—－-：:")
            kw.update(display_header_footer=True, header_template="<span></span>", footer_template=(
                '<div style="width:100%;text-align:center;font-size:8px;color:#78909c;font-family:Noto Sans TC,Noto Sans CJK TC">'
                f'{unit} {name}｜觀念講義　<span class="pageNumber"></span> / <span class="totalPages"></span></div>'))
        elif kind == "unit":
            pg.evaluate("()=>{const m=document.getElementById('mxBox'); if(m) m.open=true;}")
            kw = {"scale": 0.85}
        else:
            pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
        pg.evaluate("document.fonts.ready.then(()=>1)")
        pg.wait_for_timeout(300)
        shrunk = pg.evaluate(SHRINK)
        err = pg.evaluate("document.querySelectorAll('.katex-error').length")
        if err:
            notes.append(f"KaTeX 錯誤 {err}")
        data = pg.pdf(format="A4", print_background=True, **kw)
        b.close()
    small = compress_pdf.squeeze(data)
    bad, _ = compress_pdf.verify(data, small)
    if bad:
        notes.append("壓縮驗證未過，保留未壓縮版：" + bad)
        small = data
    if b"CJK" in fontnames(small):
        notes.append("仍有文字退回 Noto CJK（CFF）字型，檔案會偏大")
    info = f"縮小長算式 {shrunk}" if shrunk else ""
    if not force and dst.exists() and same(dst.read_bytes(), small):
        return dst, dst.stat().st_size, (info + "  未變，保留舊檔").strip(), notes
    dst.write_bytes(small)
    return dst, len(small), info, notes


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("html", nargs="+", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--force", action="store_true", help="內容與舊 PDF 相同也重寫")
    a = ap.parse_args()
    for h in a.html:
        if h.name.split("-")[0] not in ("lecture", "unit", "textbook"):
            sys.exit(f"{h.name}：只支援 lecture-／unit-／textbook- 頁")
    ensure_fonts()
    if a.out:
        a.out.mkdir(parents=True, exist_ok=True)
    jobs = [(h, (a.out or h.parent) / (h.stem + ".pdf"), a.force) for h in a.html]
    bad = 0
    with ProcessPoolExecutor(a.jobs) as ex:
        for dst, size, info, notes in ex.map(one, jobs):
            bad += bool(notes)
            print(f"{size/1048576:6.2f} MB  {dst.name}  {info}{'  ⚠️ ' + '；'.join(notes) if notes else ''}", flush=True)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
