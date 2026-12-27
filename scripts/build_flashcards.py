#!/usr/bin/env python3
"""exam-wiki 五科共用「純文字閃卡」產生器。

用法（在知識庫根目錄）：
  python scripts/build_flashcards.py SS/study/data/flashcards-SS-U1-1-tension.json
  python scripts/build_flashcards.py --repo SS --all        # 該科全部閃卡
  python scripts/build_flashcards.py --repo SS --all --check # 只檢查，不寫檔

資料流：XX/study/data/flashcards-<名稱>.json  →  XX/study/flashcards-<名稱>.html（產出，勿手改）
        本科全部資料檔                        →  XX/study/flashcards-XX-review.html（全科混考衝刺，自動彙整）
各冊頁面都帶著本科各冊的清單（接續下一冊、全科進度），所以指定單檔時也會把同科其他冊與混考頁一起重產。
科目與單元名稱讀 syllabus_taxonomy.json（XX/raw/json/ 副本，找不到再讀根目錄正本），不手打。
樣板：與本檔同目錄的 flashcards_template.html → skill 的 assets/flashcards_template.html。
瀏覽器進度：flashcards_store.js（嵌進頁面）；flashcards_legacy.json 是 2026-12-27 改版前的卡序，只供舊紀錄換算，不要更新它。
只用 Python 標準函式庫。

資料檔欄位：
  unit    必填，子項代號，如 "SS-U1-1"（前兩碼必須等於科目資料夾名）
  part    選填，冊名或範圍，如 "拉力篇"
  date    必填，YYYY-MM-DD
  source  必填，{"href": "textbook-SS-U1-1-tension.html", "label": "教科書講義 上冊：拉力篇"}（href 相對於 study/）
  cards   必填，[{"tag": "必背", "q": "問題", "a": "答案", "why": "理由"}]，另有選填欄位：
          hint  推導起點，翻面前按「提示」才出現；不可直接寫出答案
          sec   來源教材的章節錨點，如 "ch4"；背面會出現「回教科書第 4 章」
          id    卡片代碼。平常不寫（由題目文字算）；題目改字但仍是同一張卡時，填舊代碼以保留瀏覽器裡的進度

題號（SS-2013-3，或本科省略科目的 2013-3）寫在 $ 外面，有題目頁就自動連結。

文字標記（q／a／why／hint 通用）：
  數學式一律寫成 LaTeX，用 $...$ 包起來，頁面以 KaTeX 渲染（study/assets/katex/，離線可用）。
  例：$\\phi P_n = 0.90F_yA_g$、$\\sqrt{f'_c}$、$A_{s,\\min}$。JSON 裡反斜線要寫兩次（"$\\\\phi$"）。
  $ 外面是一般文字，不處理上下標；\\n 換行。
"""
import argparse, json, re, sys
from functools import lru_cache
from html import escape, unescape
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
import study_links
TAG_CLASS = {"必背": "must", "陷阱": "trap", "別賭": "bet", "檢查": "key", "種子": "key", "自推": "key"}
MAX_CARDS, MAX_A, MAX_WHY, MAX_HINT = 20, 70, 150, 60
MATH = re.compile(r"\$[^$]*\$")


def markup(s, repo):
    """$...$ 原樣留給 KaTeX auto-render（只做 HTML 跳脫）；$ 外是一般文字，題號換成題目頁連結（另開分頁）"""
    math = []

    def hide(m):
        math.append(m.group(0))
        return f"\x00{len(math) - 1}\x00"

    t = MATH.sub(hide, escape(s, quote=False).replace("\n", "<br>"))
    t = study_links.link_ids(t, repo, ' target="_blank" rel="noopener"', short_ids=True)[0]
    return re.sub("\x00(\\d+)\x00", lambda m: math[int(m.group(1))], t)


def plain(s):
    """估計顯示字數：去掉 $、LaTeX 指令與分組符號。"""
    s = re.sub(r"\\(tfrac|frac|sqrt|text|bar|dot|ddot|hat|operatorname|mathrm|,)", "", s)
    s = re.sub(r"\\[A-Za-z]+ ?", "x", s)
    return re.sub(r" {2,}", " ", re.sub(r"[${}_^]", "", s))


# 排版一致性（2026-12-27 起）：變數分式沒包 $、單位斷開、變數誤用 \\text
FRACTION = re.compile(r"(?<![A-Za-z0-9.²³/×·-])\d*(?:\.\d+)?[A-Za-z]{1,3}/(?:\d*[A-Za-z]{1,3}|\d+)(?![A-Za-z0-9²³/(·-])")
UNIT = re.compile(r"tf|kgf|kN|cm|mm|rad|m/s|m/kN|^L/G$")
STYLE = [(r"\\sqrt\{[A-Z]\}[A-Z]{2,}", "根號只包到第一個字母"),
         (r"\\text\{[A-Z]{1,2}\}\^", "是變數，不要用 \\text 寫成正體"),
         (r"\d\$°", "度數寫成 ^\\circ，放在 $...$ 裡面"),
         (r"\d (?:m|s|N|kg|kN|tf)\$", "單位要寫成 \\,\\text{…}")]


def math_issues(s):
    if s.count("$") % 2:
        return "「$」沒有成對"
    outside = re.sub(r"\$[^$]*\$", "", s)
    if re.search(r"[A-Za-z0-9′'][_^]", outside):
        return "有上下標寫在 $...$ 外面（數學式要用 $...$ 包起來）"
    m = FRACTION.search(outside)
    if m and not UNIT.search(m.group(0)):
        return f"「{m.group(0)}」是數學式，要用 $...$ 包起來"
    for pat, why in STYLE:
        m = re.search(pat, s)
        if m:
            return f"「{m.group(0)}」{why}"
    return None


@lru_cache(maxsize=None)
def asset(name):
    for p in (HERE / name, HERE.parent / "assets" / name):
        if p.exists():
            return p.read_text(encoding="utf-8")
    sys.exit(f"找不到 {name}（應與本檔同目錄，或在 skill 的 assets/）")


def fill(d):
    html = asset("flashcards_template.html")
    for k, v in d.items():
        html = html.replace(k, v)
    return html


def card_html(c, n, total, repo, href, secs, deck=None):
    """一張卡。deck＝(冊名, 標題) 時是混考頁：標出出自哪一冊"""
    m = lambda k: markup(c[k], repo)  # noqa: E731
    src = f'<a href="{deck[0]}.html">{escape(deck[1])}</a>' if deck else ""
    hint = (f'<button type="button" class="hintbtn" aria-expanded="false">💡 提示</button>\n<p class="hinttx" hidden>{m("hint")}</p>\n'
            if c.get("hint") else "")
    sec = str(c.get("sec", "")).lstrip("#")
    back = (f'<a class="sec" href="{escape(href)}#{sec}" target="_blank" rel="noopener">📖 回教科書 {escape(secs[sec])}</a>\n'
            if sec in secs else "")
    k = f' data-k="{deck[0]}"' if deck else ""
    return (f'<article class="card {TAG_CLASS.get(c["tag"], "oth")}"{k} data-id="{study_links.card_id(c)}" data-tag="{escape(c["tag"])}" hidden>\n'
            f'<div class="top"><span class="tg">{escape(c["tag"])}</span>{src}<span class="st"></span><span class="num">{n} / {total}</span></div>\n'
            f'<h2>{m("q")}</h2>\n{hint}<div class="back" hidden>\n'
            f'<p class="f">{m("a")}</p>\n<p class="why">{m("why")}</p>\n{back}</div>\n</article>')


@lru_cache(maxsize=None)
def sections(repo, href):
    """來源教材的章節：{"ch4": "第 4 章　標題"}；外部網址或沒有章節就空的"""
    p = repo / "study" / href
    if href.startswith("http") or not p.exists():
        return {}
    out = {}
    for i, h in re.findall(r'<section id="([\w-]+)">\s*<h2[^>]*>(.*?)</h2>', p.read_text(encoding="utf-8"), re.S):
        t = unescape(re.sub(r"<[^>]+>", "", h)).strip()
        if len(plain(t)) > 40:   # 太長只留主標
            t = re.split(r"[：—（]", t)[0]
        out[i] = re.sub(r"\\\((.*?)\\\)", r"$\1$", t)   # 標題裡的數學式交給 KaTeX
    return out


def write(dest, html, check, errs):
    same = dest.exists() and dest.read_text(encoding="utf-8") == html
    if check:
        if not same:
            errs.append(f"{dest.name} 與資料檔不同步（重跑本腳本）" if dest.exists() else f"{dest.name} 尚未產生")
    elif not same:
        dest.write_text(html, encoding="utf-8", newline="\n")
    return "檢查" if check else ("未變動" if same else "已寫入")


@lru_cache(maxsize=None)
def taxonomy(repo):
    for p in (repo / "raw/json/syllabus_taxonomy.json", repo.parent / "syllabus_taxonomy.json"):
        if p.exists():
            return json.loads(p.read_text(encoding="utf-8"))
    sys.exit("找不到 syllabus_taxonomy.json")


def nav_links(repo, unit, name, src):
    """頁首互連：同單元的其他閃卡、單元總覽、講義、教科書（來源已在副標連結，不重複）；資料同起點頁"""
    m = study_links.materials(repo, unit)
    out = []
    for k, t in (("flashcards", "🃏 閃卡"), ("textbook", "📗 教科書"), ("lecture", "📘 觀念講義"), ("unit", "🔍 單元總覽")):
        for lab, f in m.get(k, []):
            if f not in (f"{name}.html", src):
                out.append(f'<a href="{escape(f)}">{t}{"：" + escape(lab) if lab else ""}</a>')
    return f'<nav class="links">{"".join(out)}</nav>\n' if out else ""


def build(data_file, check=False):
    data_file = Path(data_file).resolve()
    name = data_file.stem
    errs, warns = [], []
    if not name.startswith("flashcards-") or data_file.parent.name != "data" or data_file.parent.parent.name != "study":
        sys.exit(f"{data_file}：資料檔必須是 XX/study/data/flashcards-<名稱>.json")
    repo = data_file.parents[2]
    d = json.loads(data_file.read_text(encoding="utf-8"))
    for k in ("unit", "date", "source", "cards"):
        if not d.get(k):
            errs.append(f"缺欄位 {k}")
    if errs:
        return report(name, errs, warns)
    unit, subj = d["unit"], d["unit"].split("-")[0]
    if subj != repo.name:
        errs.append(f"unit {unit} 的科目 {subj} 與資料夾 {repo.name} 不符（卡片只放本科資料夾）")
    subj_name = unit_name = None
    for s in taxonomy(repo)["subjects"]:
        if s["id"] == subj:
            subj_name = s["name"]
            unit_name = next((i["name"] for u in s["units"] for i in u["items"] if i["id"] == unit), None)
    if not subj_name or not unit_name:
        errs.append(f"syllabus_taxonomy.json 沒有 {unit}")
    src = d["source"]
    if not src.get("href") or not src.get("label"):
        errs.append("source 需要 href 與 label")
    elif not src["href"].startswith("http") and not (repo / "study" / src["href"]).exists():
        warns.append(f"source.href 找不到檔案：study/{src['href']}")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(d["date"])):
        errs.append("date 需為 YYYY-MM-DD")
    cards = d["cards"]
    if len(cards) > MAX_CARDS:
        warns.append(f"共 {len(cards)} 張，超過 {MAX_CARDS} 張；閃卡要少而精，考慮拆冊或刪減")
    secs = sections(repo, src.get("href", "")) if not errs else {}
    seen, ids, out = set(), {}, []
    for n, c in enumerate(cards, 1):
        miss = [k for k in ("tag", "q", "a", "why") if not str(c.get(k, "")).strip()]
        if miss:
            errs.append(f"第 {n} 張缺 {'、'.join(miss)}")
            continue
        if c["q"] in seen:
            errs.append(f"第 {n} 張問題重複")
        seen.add(c["q"])
        cid = study_links.card_id(c)
        if not re.fullmatch(r"[0-9a-z]{4,16}", cid):
            errs.append(f"第 {n} 張 id「{cid}」只能用 4～16 個小寫英數字")
        if cid in ids:
            errs.append(f"第 {n} 張與第 {ids[cid]} 張的卡片代碼相同（題目太像，改寫或加 id）")
        ids[cid] = n
        if c.get("sec") and str(c["sec"]).lstrip("#") not in secs:
            errs.append(f"第 {n} 張 sec「{c['sec']}」在 {src.get('href')} 找不到這個章節")
        if len(plain(c.get("hint", ""))) > MAX_HINT:
            warns.append(f"第 {n} 張提示 {len(plain(c['hint']))} 字，超過 {MAX_HINT}")
        for k in ("q", "a", "why", "hint"):
            bad = math_issues(c.get(k, ""))
            if bad:
                (errs if "成對" in bad else warns).append(f"第 {n} 張 {k}：{bad}")
        if len(plain(c["a"])) > MAX_A:
            warns.append(f"第 {n} 張答案 {len(plain(c['a']))} 字，超過 {MAX_A}；答案要一行默寫得出來")
        if len(plain(c["why"])) > MAX_WHY:
            warns.append(f"第 {n} 張理由 {len(plain(c['why']))} 字，超過 {MAX_WHY}")
        if len(c["tag"]) > 4:
            warns.append(f"第 {n} 張標籤「{c['tag']}」超過 4 字")
        if not errs:
            out.append(card_html(c, n, len(cards), repo, src["href"], secs))
    if errs:
        return report(name, errs, warns)
    part = d.get("part", "")
    title = f"{unit} {part}閃卡"
    ext = ' target="_blank" rel="noopener"' if src["href"].startswith("http") else ""
    sub = (f'{escape(subj_name)}｜{escape(unit_name)}｜必記重點 {len(cards)} 張｜內容整理自 '
           f'<a href="{escape(src["href"])}"{ext}>{escape(src["label"])}</a>｜{d["date"]}')
    back = (f'<a class="bk" href="../start.html">← 從這裡開始（{subj} 學習路徑）</a><br>\n'
            if (repo / "start.html").exists() else "")
    dest = repo / "study" / f"{name}.html"
    gone = set(re.findall(r'data-id="(\w+)"', dest.read_text(encoding="utf-8"))) - set(ids) if dest.exists() else set()
    if gone:
        warns.append(f"這幾個卡片代碼不見了：{'、'.join(sorted(gone))}。刪卡就不用理會；若只是題目改字，在那張卡加 \"id\": \"舊代碼\" 保留瀏覽器裡的進度")
    state = write(dest, fill({
        "{{TITLE}}": escape(f"{title}｜{subj_name}"), "{{H1}}": escape(title), "{{SUB}}": sub, "{{BACK}}": back,
        "{{LINKS}}": nav_links(repo, unit, name, src["href"]),
        "{{GEN}}": f"由 scripts/build_flashcards.py 從 study/data/{data_file.name} 產生，勿手改",
        "{{RESET}}": '<button id="reset" type="button" class="sm">清除這一冊的紀錄</button>',
        "{{CFG}}": study_links.js({"review": False, "deck": name, "reviewHref": f"flashcards-{subj}-review.html", "decks": study_links.flashcard_decks(repo)}),
        "{{STORE}}": asset("flashcards_store.js"), "<!--CARDS-->": "\n".join(out)}), check, errs)
    tags = {}
    for c in cards:
        tags[c["tag"]] = tags.get(c["tag"], 0) + 1
    print(f"{name}: {len(cards)} 張（{'、'.join(f'{k} {v}' for k, v in tags.items())}）→ {repo.name}/study/{dest.name}［{state}］")
    return report(name, errs, warns)


def build_review(repo, check=False):
    """全科混考頁：把本科各冊的卡收在一頁，預設抽「到期＋弱卡」，沒有就抽「必背＋陷阱」"""
    repo = Path(repo).resolve()
    subj, name, errs = repo.name, f"flashcards-{repo.name}-review", []
    decks, out, total = study_links.flashcard_decks(repo), [], 0
    total = sum(len(k["ids"]) for k in decks)
    for k in decks:
        d = json.loads((repo / f"study/data/{k['k']}.json").read_text(encoding="utf-8"))
        secs = sections(repo, d["source"]["href"])
        for c in d["cards"]:
            out.append(card_html(c, len(out) + 1, total, repo, d["source"]["href"], secs, (k["k"], k["t"])))
    subj_name = next(s["name"] for s in taxonomy(repo)["subjects"] if s["id"] == subj)
    nav = "".join(f'<a href="{k["k"]}.html">🃏 {escape(k["t"])}</a>' for k in decks)
    back = (f'<a class="bk" href="../start.html">← 從這裡開始（{subj} 學習路徑）</a><br>\n' if (repo / "start.html").exists() else "")
    state = write(repo / "study" / f"{name}.html", fill({
        "{{TITLE}}": f"{subj} 全科混考衝刺｜{escape(subj_name)}", "{{H1}}": f"{subj} 全科閃卡混考衝刺",
        "{{SUB}}": f"{escape(subj_name)}｜{len(decks)} 冊 {total} 張混在一起抽。考卷不照章節出，先判斷這題屬於哪個單元也是考點。有到期或忘過的卡先考，沒有就抽「必背＋陷阱」。",
        "{{BACK}}": back, "{{LINKS}}": f'<nav class="links">{nav}</nav>\n', "{{RESET}}": "",
        "{{GEN}}": f"由 scripts/build_flashcards.py 彙整 {subj}/study/data/flashcards-*.json 產生，勿手改",
        "{{CFG}}": study_links.js({"review": True, "decks": decks}),
        "{{STORE}}": asset("flashcards_store.js"), "<!--CARDS-->": "\n".join(out)}), check, errs)
    print(f"{name}: 混考 {len(decks)} 冊 {total} 張 → {subj}/study/{name}.html［{state}］")
    return report(name, errs, [])


def report(name, errs, warns):
    for w in warns:
        print(f"  ⚠ {w}")
    for e in errs:
        print(f"  ✗ {e}")
    return not errs


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("files", nargs="*", help="XX/study/data/flashcards-*.json")
    ap.add_argument("--repo", help="科目資料夾（搭配 --all）")
    ap.add_argument("--all", action="store_true", help="該科全部閃卡資料檔")
    ap.add_argument("--check", action="store_true", help="只檢查，不寫檔；有問題時結束碼 1")
    a = ap.parse_args()
    files = list(a.files)
    if a.all:
        if not a.repo:
            ap.error("--all 需要 --repo XX")
        files += sorted(str(p) for p in (Path(a.repo) / "study/data").glob("flashcards-*.json"))
    if not files:
        ap.error("沒有資料檔")
    files = list(dict.fromkeys(str(Path(f).resolve()) for f in files))
    repos = list(dict.fromkeys(Path(f).parents[2] for f in files))
    if not a.check:   # 各冊頁面互相帶著清單，寫檔時整科一起重產
        files += [p for r in repos for p in sorted(str(x) for x in (r / "study/data").glob("flashcards-*.json")) if p not in files]
    ok = all([build(f, a.check) for f in files])
    if ok and (a.all or not a.check):
        ok = all([build_review(r, a.check) for r in repos])
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
