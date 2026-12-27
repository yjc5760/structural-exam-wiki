#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
xcheck.py v4 — 題解與教材一致性掃描（2026-12-27 改版：衍生層改為 study/ 的現行教材）

做法：教材裡凡是能確定「在講哪一題」的段落（同段、同一列、同一張圖說，或只提到那一題的小區塊／小節標題），
把段落中的數字拿去和該題的正本比對。正本＝raw/solutions/XX-YYYY-N/ 的解析 .md（不含頁尾修正日期）＋題目正本。

  🔴 S 舊值殘留  正本找不到這個數字，但它出現在該題「修正日期」記的舊值（舊 → 新）裡，也就是題解改過、教材沒跟上
  🟠 V 符號不符  教材寫「符號 = 數值」，該題正本有同一符號，數值卻差 0.6%～30%，而且正本找不到教材這個數值
  🟡 N 近似值    正本找不到，但有差 0.6%～3% 的值；多半是教材自己取的有效位數不同（只列在 --all）
  ⚪ 其餘找不到的數字只計數：教材自己的推導、延伸例都會落在這裡，不算缺陷

段落自己寫明是舊值、誤讀、陷阱的（舊解、誤、錯、若用…）不列。
已核對過、確定沒問題的項目記在 scripts/xcheck_ignore.json，不再出現；教材那一段改寫後會重新列出。

用法（在根目錄）：
    python3 scripts/xcheck.py XX              # 單科，印出 S 與 V
    python3 scripts/xcheck.py all --all       # 五科，連 N 一起列
    python3 scripts/xcheck.py XX -o out.md    # 寫檔
    python3 scripts/xcheck.py all --strict    # 有 S 就以代碼 1 結束（部署前檢查用）
這是分診清單，不是判官：每一筆都要打開正本核對過再改教材。
"""
import argparse, bisect, collections, functools, glob, hashlib, json, os, re, sys
from html.parser import HTMLParser

sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SUBJ = ["SS", "RC", "SA", "SD", "SM"]
IGNORE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "xcheck_ignore.json")
QID = re.compile(r"(?<![A-Za-z0-9])(?:SS|RC|SA|SD|SM)-20\d\d-\d(?!\d)")
FOOT = re.compile(r"\s*[*>_ ]*(?:修正日期|勘誤)")
# 段落自己說這是舊值／錯的示範：不列
SKIP = re.compile(r"舊|誤|錯|漏|忘|陷阱|假如|如果|若|改為|改成|當年|考卷印|不是|✗|❌")


def read(p):
    with open(p, encoding="utf-8", errors="replace") as f:
        return f.read()


# ── 教材 HTML → 段落 ─────────────────────────────────────────
BLOCK = set("p li tr h1 h2 h3 h4 h5 h6 div figcaption summary table section details ul ol figure svg body main article thead tbody blockquote pre dl dt dd header footer nav aside button".split())
CELL = {"td", "th", "text"}


class Node:
    __slots__ = ("tag", "kids", "line", "up", "_ids")

    def __init__(self, tag, line, up):
        self.tag, self.kids, self.line, self.up, self._ids = tag, [], line, up, None

    def text(self):
        return "".join(k.text() + "\n" if isinstance(k, Node) else k[1] for k in self.kids if isinstance(k, Node) or k[0] == "t")

    def own(self):
        return self.text() if self.tag in ("tr", "svg") else "".join(k[1] for k in self.kids if not isinstance(k, Node) and k[0] == "t")

    def ids(self):
        if self._ids is None:
            s = set()
            for k in self.kids:
                s |= k.ids() if isinstance(k, Node) else {k[1]} if k[0] == "id" else set(QID.findall(k[1]))
            self._ids = s
        return self._ids


class Tree(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.root = self.cur = Node("root", 1, None)
        self.skip = 0
        self.feed(text)

    def put(self, kind, s):
        self.cur.kids.append((kind, s))

    def handle_starttag(self, t, attrs):
        if t in ("script", "style"):
            self.skip += 1
            return
        href = dict(attrs).get("href") or ""
        m = QID.search(href) if "problems-view" in href else None
        if m:
            self.put("id", m.group(0))
        if t == "br":
            self.put("t", "\n")
        if t in CELL:
            self.put("t", " ｜ ")
        if t not in BLOCK:
            return
        if t in ("p", "li", "tr") and self.cur.tag == t:
            self.cur = self.cur.up
        n = Node(t, self.getpos()[0], self.cur)
        self.cur.kids.append(n)
        self.cur = n

    def handle_endtag(self, t):
        if t in ("script", "style"):
            self.skip = max(0, self.skip - 1)
            return
        if t in CELL:
            self.put("t", " ")
        if t not in BLOCK:
            return
        n = self.cur
        while n and n.tag != t:
            n = n.up
        if n and n.up:
            self.cur = n.up

    def handle_data(self, d):
        if not self.skip:
            self.put("t", d)


def html_blocks(path):
    """(行號, 文字, 題號集合)：題號取自段落本身；沒有就往上找 4,000 字內的小區塊，再沒有就用小節標題；標題的題號一律併入"""
    out, heads = [], []

    def walk(n):
        nonlocal heads
        if n.tag == "footer":
            return
        if re.fullmatch(r"h\d", n.tag):
            lv = int(n.tag[1])
            heads = [h for h in heads if h[0] < lv] + [(lv, n.ids())]
        t = n.own()
        if re.search(r"\d", t):
            q, a = set(n.ids()), n
            while not q and a.up and a.up.tag not in ("root", "body", "main", "article"):
                a = a.up
                if len(a.text()) > 4000:
                    break
                q = set(a.ids())
            hq = next((h for _, h in reversed(heads) if h), set())
            if q or hq:
                out.append((n.line, t, q or hq, hq))
        if n.tag in ("tr", "svg"):
            return
        for k in n.kids:
            if isinstance(k, Node):
                walk(k)

    walk(Tree(read(path)).root)
    return out


def json_blocks(path):
    """閃卡與單元總覽的資料檔：每個字串一段；同一物件有 id 或只提到一題時歸到那一題"""
    raw = read(path)
    out = []

    def walk(o, q):
        if isinstance(o, dict):
            here = {o["id"]} if isinstance(o.get("id"), str) and QID.fullmatch(o["id"]) else set()
            here |= set(QID.findall(" ".join(v for v in o.values() if isinstance(v, str)))) if len(o) < 12 else set()
            for v in o.values():
                walk(v, here or q)
        elif isinstance(o, list):
            for v in o:
                walk(v, q)
        elif isinstance(o, str) and re.search(r"\d", o):
            # 行號：用字串開頭在原檔的位置估
            i = raw.find(json.dumps(o, ensure_ascii=False)[1:41])
            for s in re.split(r"</(?:p|li|tr|div|h\d)>", o):
                t = re.sub(r"<[^>]+>", " ", s)
                ids = set(QID.findall(s)) or q
                if ids:
                    out.append((raw.count("\n", 0, i) + 1 if i >= 0 else 1, t, ids, set()))

    walk(json.loads(raw), set())
    return out


# ── 數字與符號 ───────────────────────────────────────────────
NUM = re.compile(r"(?<![\w.])(\d+(?:\.\d+)?)(?:\s*(?:\\times|×|\\cdot)\s*10\^\{?(-?\d+)\}?)?(?!\d|\.\d)")
FRAC = re.compile(r"\\[dt]?frac\{\s*(\d+(?:\.\d+)?)\s*\}\{\s*(\d+(?:\.\d+)?)\s*\}|(?<![\w.])(\d+)/(\d+)(?![\w.])")
UNIT = [1, 10, 100, 1e3, 1e4, 1e5, 1e6, .1, .01, 1e-3, 1e-4, 1e-5, 1e-6, 9.81, 98.1, .0981, 2, .5]
UNIT += [1 / 9.81, 1 / 98.1, 1 / .0981]


def clean(t):
    """去掉題號、日期、年份、條號與千分位，剩下的數字才是物理量"""
    t = QID.sub(" ", t)
    t = re.sub(r"20\d\d-\d\d-\d\d|(?<!\d)20\d\d-\d(?!\d)|(?<![\d.])(?:9\d|1[01]\d)\s*(?=年|、\s*(?:9\d|1[01]\d)\s*[年、])", " ", t)
    t = t.replace("{,}", ",").replace("\\!", "").replace("\\,", " ").replace("\\;", " ").replace("−", "-").replace("–", "-")
    t = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", t)
    return re.sub(r"§\s*[\d.]+(?:\([\w.]+\))*|#[\da-fA-F]{3,8}|(?:式|表|圖|Fig\.?|Table)\s*\(?[\d.]+(?:-\d+)?\)?|(?<![\d.])(?:19|20)\d\d(?![\d.])", " ", t)


def nums(t):
    for m in NUM.finditer(t):
        s, e = m.group(1), int(m.group(2) or 0)
        if abs(e) > 30:
            continue
        d = len(s.split(".")[1]) if "." in s else 0
        sig = len(s.replace(".", "").lstrip("0")) if "." in s else len(s.rstrip("0")) or 1
        yield float(s) * 10.0 ** e, 0.5 * 10.0 ** (e - d), m.group(0), m.start(), sig


SYM = re.compile(r"((?:\\[A-Za-z]+|[A-Za-zαβγδεθλμνξρσφψωΔΣΩ])[A-Za-z]{0,3}(?:'|′|\^\*|\^\{[*']\})?"
                 r"(?:_\{(?:[^{}]|\{[^{}]*\})*\}|_\\?[A-Za-z0-9]+|_)?(?:'|′|\^\*|\^\{[*']\})?)\s*&?\s*(?==|≈|\\approx|\\simeq|＝)")
EQ = re.compile(r"(?:=|≈|\\approx|\\simeq|＝)\s*(?:\\?\s|&|\\mathbf\{|\\boxed\{|\*\*|\{)*[-+]?\s*(?=\d)")
SEG = re.compile(r"\\\\|\\q?quad|[；。，、\n｜∣|$]|\\\)|\\\(|\\Rightarrow|\\implies|⇒|⟹|→|,\s")
OPER = re.compile(r"[\s}]*(?:\\times|\\cdot|×|\*|/|\\left|\(|\+|-|[A-Za-z]_|\\sqrt|√|\\[dt]?frac|\^|÷|\\div|\\pi|\\phi|\\gamma)")


def norm(s):
    s = re.sub(r"\\(?:text|mathrm|mathbf|rm|bar|overline)\b", "", s)
    return re.sub(r"[\\{}\s,_'′*^]", "", s)


def pairs(t):
    """每段等式的 (符號, 數值原文)：只取等號後面就是數值、而且後面不再接運算的"""
    for seg in SEG.split(t):
        ms = list(SYM.finditer(seg))
        for m in EQ.finditer(seg):
            n = NUM.match(seg, m.end())
            if ms and n and not OPER.match(seg, n.end()):
                yield norm(ms[0].group(1)), n.group(0)


# ── 正本 ─────────────────────────────────────────────────────
ARROW = r"(?:→|➜|⟶|\\to|改為|改成|更正為|應為)"
OLD1 = re.compile(r"((?<![\w.])\d+(?:\.\d+)?)[^\d→；;。]{0,25}?" + ARROW + r"[^\d；;。]{0,25}?(\d+(?:\.\d+)?)")
OLDL = re.compile(r"((?:(?<![\w.])\d+(?:\.\d+)?\s*[／/、]\s*)+\d+(?:\.\d+)?)[^\d→；;。]{0,12}" + ARROW)
OLD2 = re.compile(r"(?:原誤\w{0,2}|原寫|原為|原列|舊寫|舊值|舊解|舊答|誤寫|誤作|誤植|誤為)[^\d；;。）]{0,20}(\d+(?:\.\d+)?)")


class Proof:
    """一題的正本：所有數字、符號 → 數值、修正紀錄裡的舊值"""

    def __init__(self, q):
        body, foot = [], []
        for p in glob.glob(os.path.join(ROOT, q[:2], "raw/solutions", q, "*.md")):
            for l in read(p).split("\n"):
                (foot if FOOT.match(l) else body).append(l)
        t = clean("\n".join(body))
        vals = [(v, tol) for v, tol, *_ in nums(t)]
        for m in FRAC.finditer(t):
            a, b = float(m[1] or m[3]), float(m[2] or m[4])
            if b:
                vals.append((a / b, 1e-9))
        self.vals = sorted(vals)
        self.keys = [v for v, _ in self.vals]
        self.sym = collections.defaultdict(set)
        for s, raw in pairs(t):
            self.sym[s].add(next(nums(raw))[0])
        self.old = set()
        for l in foot:
            l = clean(l).replace("**", "").replace("$", "")
            self.old |= {m[1] for m in OLD1.finditer(l) if m[1] != m[2]} | {m[1] for m in OLD2.finditer(l)}
            for m in OLDL.finditer(l):
                self.old |= set(re.findall(r"\d+(?:\.\d+)?", m[1]))

    def has(self, v, tol, strict=False):
        """容許四捨五入與 10 的次方、kgf↔N 換算；strict＝只容許四捨五入與 10 的次方（用在已知是舊值的數字）"""
        for k in UNIT[:13] if strict else UNIT:
            x, t = v * k, tol * k * 1.02 + (0 if strict else v * k * .0006)
            i = bisect.bisect_left(self.keys, x - t - x * .006)
            while i < len(self.keys) and self.keys[i] <= x + t + x * .006:
                if abs(self.keys[i] - x) <= (t if strict else max(t, self.vals[i][1] * 1.02)):
                    return True
                i += 1
        return False

    def near(self, v):
        i = bisect.bisect_left(self.keys, v)
        c = [k for k in self.keys[max(0, i - 1):i + 1] if k and .006 < abs(v / k - 1) < .03]
        return min(c, key=lambda k: abs(v - k)) if c else None


@functools.lru_cache(None)
def proof(q):
    return Proof(q) if os.path.isdir(os.path.join(ROOT, q[:2], "raw/solutions", q)) else None


# ── 公式係數（全科層級）──────────────────────────────────────
COEF = re.compile(r"(?<![\w.^{])(\d+(?:\.\d+)?)\s*(?:\\lambda(?:_\w)?|λ|\s)*(\\sqrt\{(?:[^{}]|\{[^{}]*\})*\}|\\rho_\{?\w+\}?\^\{1/3\}|√f′c|√f'c|ρw\^\(1/3\))"
                  r"|(?<![\w.^{])(\d+(?:\.\d+)?)\s*(/)\s*(\\sqrt\{F_\{?y\w?\}?\})")


def coefs(t):
    t = t.replace("\\dfrac", "\\frac").replace("\\tfrac", "\\frac").replace("\\!", "").replace("\\,", " ").replace("−", "-")
    t = re.sub(r"\\frac\{(\d+(?:\.\d+)?)\}\{(\\sqrt\{F_\{?y\w?\}?\})\}", r"\1/\2", t)
    for m in COEF.finditer(t):
        atom = m[2] or "/" + m[5]
        atom = {"√f′c": "\\sqrt{f'_c}", "√f'c": "\\sqrt{f'_c}", "ρw^(1/3)": "\\rho_w^{1/3}"}.get(atom, atom)
        atom = re.sub(r"_\{(\w)\}", r"_\1", re.sub(r"\s", "", atom))
        if re.search(r"[A-Za-z]", atom.replace("sqrt", "").replace("frac", "")):
            yield m[1] or m[3], atom, m.start(), t


def sources(s):
    """(顯示路徑, 段落)：現行教材＋方法論。單元總覽與閃卡讀資料檔（HTML 由它產生）"""
    b = os.path.join(ROOT, s)
    for pat, fn in [("study/lecture-*.html", html_blocks), ("study/textbook-*.html", html_blocks),
                    ("study/data/unit-*.json", json_blocks), ("study/data/flashcards-*.json", json_blocks),
                    ("raw/solutions/methods/**/*.md", md_blocks)]:
        for p in sorted(glob.glob(os.path.join(b, pat), recursive=True)):
            yield os.path.relpath(p, ROOT).replace("\\", "/"), p, fn


def md_blocks(path):
    out, head = [], set()
    for i, l in enumerate(read(path).split("\n"), 1):
        if FOOT.match(l):
            continue
        q = set(QID.findall(l))
        if l.startswith("#"):
            head = q
        if re.search(r"\d", l) and (q or head):
            out.append((i, l, q or head, head))
    return out


def scan(s):
    rows, stat = [], collections.Counter()
    ev = collections.defaultdict(collections.Counter)
    for p in glob.glob(os.path.join(ROOT, s, "raw/solutions", s + "-*", "*.md")):
        for v, atom, _, _ in coefs("\n".join(l for l in read(p).split("\n") if not FOOT.match(l))):
            ev[atom][float(v)] += 1

    def add(kind, rel, line, q, raw, note, ctx):
        ctx = re.sub(r"\s+", " ", ctx).strip()
        key = hashlib.sha1("|".join([kind, rel, raw, re.sub(r"\W", "", ctx)]).encode()).hexdigest()[:10]
        rows.append(dict(kind=kind, file=rel, line=line, q=q, raw=raw, note=note, ctx=ctx, key=key))

    for rel, path, fn in sources(s):
        stat["files"] += 1
        text = "\n".join(l for l in read(path).split("\n") if not FOOT.match(l))
        if path.endswith(".json"):
            text = text.replace("\\\\", "\\")
        for v, atom, pos, t in coefs(text):
            have = ev.get(atom)
            if not have or float(v) in have:
                continue
            c = min(have, key=lambda k: abs(k - float(v)))
            nd = min(len(x.split(".")[1]) if "." in x else 0 for x in (v, f"{c:g}"))
            if abs(round(float(v), nd) - round(c, nd)) < 1e-9 or "AISC" in t[max(0, pos - 25):pos]:  # 只是位數取得不同，或在講外國規範
                continue
            if c and abs(float(v) / c - 1) < .05 and have[c] >= 2:
                add("K", rel, t.count("\n", 0, pos) + 1, "", v, f"題解的 {atom} 係數是 {c:g}（{have[c]} 處），沒有 {v}", t[max(0, pos - 40):pos + 50])
        for line, t, q, hq in fn(path):
            q = sorted(x for x in q if proof(x))
            if not q or len(q) > 4:
                continue
            t = clean(t)
            pr = [proof(x) for x in sorted(set(q) | {x for x in hq if proof(x)})]
            sy = {raw: a for a, raw in pairs(t)}
            stat["blocks"] += 1
            fr = []  # 分數的分子分母：分數值在正本裡就算對上
            for m in FRAC.finditer(t):
                a, b = float(m[1] or m[3]), float(m[2] or m[4])
                if a and b and any(p.has(a / b, a / b * 1e-4) for p in pr):
                    fr.append(m.span())
            for v, tol, raw, pos, sig in nums(t):
                if sig < 2 or v == 0:
                    continue
                stat["nums"] += 1
                if any(a <= pos < b for a, b in fr):
                    continue
                old = any(raw in p.old for p in pr) and not any(p.has(v, tol, True) for p in pr)
                if not old and any(p.has(v, tol) for p in pr):
                    continue
                stat["miss"] += 1
                ctx = t[max(0, pos - 60):pos + len(raw) + 30]
                if SKIP.search(t[max(0, pos - 40):pos + len(raw) + 15]):
                    continue
                if old:
                    add("S", rel, line, "、".join(q), raw, "正本的修正紀錄裡，這是改掉的舊值", ctx)
                    continue
                if sig < 3:
                    continue
                a = sy.get(raw)
                if a and len(a) > 1:
                    c = {w for p in pr for w in p.sym.get(a, ()) if w and .77 < v / w < 1.3}
                    if c and len(c) <= 3:
                        add("V", rel, line, "、".join(q), raw, f"正本 {a} = " + "、".join(f"{w:g}" for w in sorted(c)), ctx)
                        continue
                n = [w for w in (p.near(v) for p in pr) if w]
                if n:
                    add("N", rel, line, "、".join(q), raw, f"正本最接近的是 {n[0]:g}", ctx)
    return rows, stat


NAME = {"S": "🔴 S 舊值殘留", "K": "🔴 K 公式係數不同", "V": "🟠 V 符號不符", "N": "🟡 N 近似值"}


def main():
    ap = argparse.ArgumentParser(description="題解與教材一致性掃描")
    ap.add_argument("subject", help="科目代碼或科目資料夾；all＝五科")
    ap.add_argument("--all", action="store_true", help="連 N（近似值）一起列")
    ap.add_argument("-o", "--out", help="寫成 Markdown 檔")
    ap.add_argument("--strict", action="store_true", help="有 S 或 K 時以代碼 1 結束")
    ap.add_argument("--no-ignore", action="store_true", help="連已核對過的一起列")
    a = ap.parse_args()
    name = os.path.basename(os.path.normpath(a.subject)).upper()
    todo = SUBJ if name == "ALL" else [name]
    if any(not os.path.isdir(os.path.join(ROOT, s, "study")) for s in todo):
        sys.exit(f"找不到科目資料夾：{a.subject}")
    known = {} if a.no_ignore or not os.path.exists(IGNORE) else json.loads(read(IGNORE))
    L, bad = [], 0
    for s in todo:
        rows, st = scan(s)
        if not st["nums"]:
            sys.exit(f"{s}：沒有讀到任何可比對的教材段落，掃描沒有意義")
        hid = [r for r in rows if r["key"] in known]
        rows = [r for r in rows if r["key"] not in known]
        cnt = collections.Counter(r["kind"] for r in rows)
        bad += cnt["S"] + cnt["K"]
        L += [f"## {s}", "", f"比對 {st['files']} 個教材檔、{st['blocks']:,} 段、{st['nums']:,} 個數字；"
              f"S {cnt['S']}、K {cnt['K']}、V {cnt['V']}、N {cnt['N']}（N 另用 --all 列出）；已核對略過 {sum(r['kind'] != 'N' for r in hid)}。", ""]
        for k in "SKVN" if a.all else "SKV":
            for r in (r for r in rows if r["kind"] == k):
                L += [f"- **{NAME[k]}**　`{r['file']}:{r['line']}`　{r['q']}　**{r['raw']}**　{r['note']}　`[{r['key']}]`", f"  > {r['ctx']}"]
        L.append("")
    txt = "\n".join(L)
    if a.out:
        with open(a.out, "w", encoding="utf-8", newline="\n") as f:
            f.write(f"# 題解與教材一致性掃描（{'、'.join(todo)}）\n\n工具：`scripts/xcheck.py` v4。分診清單，逐筆核對正本後才改教材。\n\n" + txt)
        print(f"報告已寫入 {a.out}")
    else:
        print(txt)
    if a.strict and bad:
        sys.exit(1)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
