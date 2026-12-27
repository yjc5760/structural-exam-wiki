#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""網站部署前檢查（2026-12-27 起；.github/workflows/deploy-pages.yml 在上傳前執行，本機也能跑）

擋下部署的錯誤（結束碼 1）——只放「網站一定會壞」的項目：
  1. 斷鏈：頁面的 href／src 指到不存在的本機檔案（大小寫也要一致；Windows 不分大小寫，GitHub Pages 分）
  2. 頁面是空的或沒寫完（沒有 </html>）
  3. 網站會載入的 JSON 或 JavaScript 語法錯誤（JavaScript 需要 node，沒有就略過）
  4. 檔案裡留著 git 合併衝突標記

只提醒、不擋的警告：
  5. 頁面漏更新：在暫存副本重跑產生器，結果和現有頁面不同（只差日期不算）。教科書需要 scipy、contourpy、sympy，缺套件就略過
  6. 題解與教材不一致：scripts/xcheck.py 的 S（舊值殘留）與 K（公式係數）
  7. 頁內錨點（#…）不存在、Python 腳本語法錯誤

用法（在根目錄）：
    python3 scripts/check_site.py             # 全部檢查，約 30 秒
    python3 scripts/check_site.py --quick     # 只跑 1～4，不跑警告項目
    python3 scripts/check_site.py --tree DIR  # 只檢查 DIR 裡的斷鏈與空頁（部署瘦身後用）
警告項目自己出錯（缺套件、產生器中斷）也只會變成警告，不會擋部署。
"""
import argparse, concurrent.futures, glob, json, os, re, shutil, subprocess, sys, tempfile, warnings
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit

sys.dont_write_bytecode = True
warnings.filterwarnings("ignore", category=SyntaxWarning)  # 舊腳本字串裡的反斜線寫法，不影響執行
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SUBJ = ["SS", "RC", "SA", "SD", "SM"]
CI = os.environ.get("GITHUB_ACTIONS") == "true"
# 不是網站頁面：模板、圖稿來源、工具；archive/ 是封存頁，不擋
NOT_PAGE = re.compile(r"(?:^|/)(?:scripts|skills|figs-src|audit-tools|exports|archive|assets/katex|\.\w+)/|(?:^|/)study/practice/[^/]+\.html$")
TEXT = (".html", ".js", ".css", ".json", ".md", ".py", ".yml", ".svg", ".txt")
DATE = re.compile(r"20\d\d-\d\d-\d\d")


def read(p):
    with open(p, encoding="utf-8", errors="replace") as f:
        return f.read()


def tracked(root):
    """git 記錄的檔名（大小寫以 git 為準）＋尚未加入的新檔；不在 git 裡就直接走訪資料夾"""
    try:
        r = subprocess.run(["git", "-C", root, "-c", "safe.directory=*", "ls-files", "-z", "-c", "-o", "--exclude-standard"],
                           capture_output=True, env={**os.environ, "GIT_OPTIONAL_LOCKS": "0"})
        fs = [f for f in r.stdout.decode("utf-8", "replace").split("\0") if f]
    except OSError:
        fs = []
    return sorted({f for f in fs if os.path.isfile(os.path.join(root, f))}) or walk(root)


def walk(root):
    out = []
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d not in (".git", ".work", "node_modules")]
        out += [os.path.relpath(os.path.join(dp, f), root).replace("\\", "/") for f in fn]
    return sorted(out)


class Links(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links, self.ids, self.js, self.buf = [], set(), [], None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.ids |= {a[k] for k in ("id", "name") if a.get(k)}
        for k in ("href", "src", "data-src", "poster"):
            if a.get(k) and tag != "base":
                self.links.append((self.getpos()[0], a[k].strip()))
        if tag == "script" and not a.get("src") and (a.get("type") or "text/javascript") in ("text/javascript", "application/javascript"):
            self.buf = (self.getpos()[0], [])

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)

    def handle_data(self, d):
        if self.buf:
            self.buf[1].append(d)

    def handle_endtag(self, tag):
        if tag == "script" and self.buf:
            self.js.append((self.buf[0], "".join(self.buf[1])))
            self.buf = None


def check_pages(root, files, err, warn):
    """斷鏈、空頁；回傳內嵌 JavaScript 供語法檢查"""
    have = set(files)
    low = {f.lower(): f for f in files}
    dirs = {os.path.dirname(f) for f in files if f.endswith("/index.html") or f == "index.html"}
    pages = [f for f in files if f.endswith(".html") and not NOT_PAGE.search(f)]
    ids, todo, js, miss, n = {}, [], [], [], 0
    code = "".join(read(os.path.join(root, f)) for f in files if f.endswith(".js") and not NOT_PAGE.search(f))  # 有些錨點由程式在開頁時產生
    for f in pages:
        t = read(os.path.join(root, f))
        if len(t) < 200 or "</html>" not in t[-2000:].lower():
            err.append((f, 1, "頁面是空的或沒寫完（找不到 </html>）"))
            continue
        p = Links()
        p.feed(t)
        p.close()
        ids[f] = p.ids
        todo.append((f, p.links))
        js += [(f, ln, s) for ln, s in p.js]
    for f, links in todo:
        for ln, u in links:
            s = urlsplit(u) if not re.match(r"[A-Za-z][\w+.-]*:|//", u) else None
            if s is None or "${" in u or "{{" in u:
                continue
            n += 1
            path = unquote(s.path)
            if path:
                q = os.path.normpath(os.path.join(os.path.dirname(f), path)).replace("\\", "/")
                q = "" if q == "." else q
                if q in dirs and (path.endswith("/") or q == ""):
                    q = (q + "/index.html").lstrip("/")
                if q not in have and q not in dirs:
                    err.append((f, ln, f"斷鏈：{u}" + (f"（大小寫不同，實際檔名 {low[q.lower()]}）" if q.lower() in low else "")))
                    continue
            else:
                q = f
            a = unquote(s.fragment)
            if a and q in ids and a not in ids[q] and not re.search(r"[=&/]", a) and a not in code:
                miss.append((f, ln, u, q, a))
    text = {q: read(os.path.join(root, q)) for q in {m[3] for m in miss}}
    for f, ln, u, q, a in miss:  # 頁內程式或資料裡有這個字串，就當作開頁時才產生
        if q == f and text[q].count(a) < 2 or q != f and a not in text[q]:
            warn.append((f, ln, f"錨點不存在：{u}"))
    print(f"頁面 {len(pages)} 個、本機連結 {n:,} 條")
    return js


NODE = """const vm=require('vm'),fs=require('fs');const out=[];
for(const [f,l,s] of JSON.parse(fs.readFileSync(0,'utf8'))){try{new vm.Script(s,{filename:'x.js'})}
catch(e){const m=/x\\.js:(\\d+)/.exec(e.stack||'');out.push([f,l+(m?+m[1]-1:0),String(e.message)])}}
console.log(JSON.stringify(out));"""


def check_syntax(files, js, err, warn):
    for f in files:
        if not f.endswith(TEXT) or f.startswith("exports/"):
            continue
        t = read(os.path.join(ROOT, f))
        m = re.search(r"^(?:<{7}|>{7}) \S", t, re.M)
        if m:
            err.append((f, t.count("\n", 0, m.start()) + 1, "留有 git 合併衝突標記"))
        elif f.endswith(".json"):
            try:
                json.loads(t.lstrip("\ufeff"))
            except ValueError as e:
                (err if re.search(r"(?:^|/)(?:study|kb|raw/json)/", f) else warn).append((f, getattr(e, "lineno", 1), f"JSON 語法錯誤：{e}"))
        elif f.endswith(".py"):
            try:
                compile(t.lstrip("\ufeff"), f, "exec", dont_inherit=True)
            except (SyntaxError, ValueError) as e:
                warn.append((f, getattr(e, "lineno", 1) or 1, f"Python 語法錯誤：{e}"))
        elif f.endswith(".js") and not NOT_PAGE.search(f) and not re.search(r"^\s*(?:import|export)\s", t, re.M):
            js.append((f, 1, t))
    node = shutil.which("node")
    if not node:
        print("找不到 node，略過 JavaScript 語法檢查")
        return
    seen, uniq = set(), []
    for f, ln, s in js:
        if s not in seen:
            seen.add(s)
            uniq.append((f, ln, s))
    r = subprocess.run([node, "-e", NODE], input=json.dumps(uniq), capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        warn.append(("scripts/check_site.py", 1, f"JavaScript 語法檢查沒跑成：{r.stderr.strip()[-200:]}"))
        return
    err += [(f, ln, f"JavaScript 語法錯誤：{m}") for f, ln, m in json.loads(r.stdout)]
    print(f"JavaScript {len(uniq)} 段")


def has(*mods):
    import importlib.util as u
    return all(u.find_spec(m) for m in mods)


def check_stale(files, warn):
    """在暫存副本重跑產生器，和現有頁面比（日期不計）"""
    def run(cwd, *cmd):
        r = subprocess.run([sys.executable, "-B", *cmd], cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                           env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1", "TZ": "Asia/Taipei"})
        if r.returncode:
            tail = (r.stderr or r.stdout).strip().split("\n")[-1][:200]
            warn.append((cmd[0].replace("\\", "/"), 1, f"產生器沒跑成（{' '.join(cmd[1:3])}）：{tail}"))

    with tempfile.TemporaryDirectory() as tmp:
        for f in files:
            d = os.path.join(tmp, f)
            os.makedirs(os.path.dirname(d), exist_ok=True)
            if f.endswith(TEXT):
                shutil.copyfile(os.path.join(ROOT, f), d)
            else:
                open(d, "wb").close()  # 圖檔與 PDF 只需要「存在」
        md, tb = has("markdown"), has("numpy", "scipy", "contourpy", "sympy")
        if not md:
            print("沒有 markdown 套件，略過題目瀏覽頁的更新檢查")
        if not tb:
            print("沒有 scipy／contourpy／sympy，略過教科書的更新檢查")

        def subject(s):
            ids = [os.path.basename(p)[:-5] for p in sorted(glob.glob(os.path.join(tmp, s, "study/problems-view", s + "-*.html")))]
            if md and ids:
                run(tmp, "scripts/render_problem_view.py", *ids)
            run(tmp, "scripts/build_unit_page.py", "--subject", s, "--all")
            run(tmp, "scripts/build_flashcards.py", "--repo", s, "--all")
            run(os.path.join(tmp, s), "../scripts/build_frequency.py")
        books = sorted(glob.glob(os.path.join(tmp, "*/study/figs-src/textbook-*/build.py"))) if tb else []
        with concurrent.futures.ThreadPoolExecutor(os.cpu_count() or 2) as ex:
            list(ex.map(lambda b: run(tmp, os.path.relpath(b, tmp), "all"), books))
            list(ex.map(subject, SUBJ))
            list(ex.map(lambda s: run(tmp, "scripts/build_start.py", "--repo", s), SUBJ))
        run(tmp, "scripts/refresh_dashboard.py", "--all")
        run(tmp, "scripts/build_kb_index.py")

        def norm(p):
            return DATE.sub("", read(p)).replace("\r\n", "\n").rstrip()
        n = 0
        for f in walk(tmp):
            if not f.endswith((".html", ".js", ".json", ".css")):
                continue
            n += 1
            src = os.path.join(ROOT, f)
            if not os.path.exists(src):
                warn.append((f, 1, "漏更新：產生器會多產生這一頁，網站上還沒有"))
            elif norm(src) != norm(os.path.join(tmp, f)):
                a, b = norm(src).split("\n"), norm(os.path.join(tmp, f)).split("\n")
                i = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
                warn.append((f, i + 1, "漏更新：和用現有資料重新產生的結果不同，請重跑對應的產生器"))
        print(f"更新檢查比對 {n:,} 個檔")


def check_xcheck(warn):
    sys.path.insert(0, HERE)
    import xcheck
    known = json.loads(read(xcheck.IGNORE)) if os.path.exists(xcheck.IGNORE) else {}
    n = 0
    for s in SUBJ:
        rows, st = xcheck.scan(s)
        n += st["nums"]
        for r in rows:
            if r["kind"] in "SK" and r["key"] not in known:
                warn.append((r["file"], r["line"], f"{xcheck.NAME[r['kind']][2:]}：{r['q']} {r['raw']}，{r['note']}"))
    print(f"一致性掃描比對 {n:,} 個數字")


def report(err, warn):
    esc = lambda s: s.replace("%", "%25").replace("\r", "").replace("\n", "%0A")
    for name, tag, rows in (("錯誤", "error", err), ("警告", "warning", warn)):
        for f, ln, m in rows[:60]:
            print(f"{name}  {f}:{ln}  {m}")
        if len(rows) > 60:
            print(f"{name}  …另有 {len(rows) - 60} 項")
        if CI:
            for f, ln, m in rows[:10]:  # GitHub 每步最多顯示 10 則
                print(f"::{tag} file={f},line={ln}::{esc(m)}")
    print(f"\n結果：{len(err)} 個錯誤、{len(warn)} 個警告" + ("（有錯誤，停止部署）" if err and CI else ""))
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as g:
            g.write(f"### 網站檢查：{len(err)} 個錯誤、{len(warn)} 個警告\n\n")
            for name, rows in (("❌ 錯誤（擋下部署）", err), ("⚠️ 警告（不擋）", warn)):
                if rows:
                    g.write(f"**{name}**\n\n" + "".join(f"- `{f}:{ln}` {m}\n" for f, ln, m in rows[:200]) + "\n")


def main():
    ap = argparse.ArgumentParser(description="網站部署前檢查")
    ap.add_argument("--quick", action="store_true", help="只跑會擋部署的項目")
    ap.add_argument("--tree", metavar="DIR", help="只檢查 DIR 裡的斷鏈與空頁")
    a = ap.parse_args()
    err, warn = [], []
    if a.tree:
        check_pages(os.path.abspath(a.tree), walk(a.tree), err, warn)
        warn = []
    else:
        files = tracked(ROOT)
        check_syntax(files, check_pages(ROOT, files, err, warn), err, warn)
        if not a.quick:
            for fn, arg in ((check_stale, (files, warn)), (check_xcheck, (warn,))):
                try:
                    fn(*arg)
                except Exception as e:  # 警告項目壞掉不能擋部署
                    warn.append(("scripts/check_site.py", 1, f"{fn.__name__} 沒跑完：{type(e).__name__}: {e}"))
    report(err, warn)
    return 1 if err else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
