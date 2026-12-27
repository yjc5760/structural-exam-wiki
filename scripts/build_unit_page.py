#!/usr/bin/env python3
"""build_unit_page.py — 產生單元總覽頁 study/unit-XX-Un-m.html

一頁整合：命題分析（考什麼）＋主要公式給／背分界＋逐題公式用途總表。
取代舊的 study-XX-Un-m.html 與 formula-given-XX-Un-m.html 兩頁。

資料來源
  study/data/unit-XX-Un-m.json   單元資料（人工／Claude 維護：考點群、逐題公式用途、公式卡、逐年備註、文字段落）
  raw/json/question_index.json   題目索引（題數、主副考點、排名、verified 一律由此計算）
  study/data/start-links.json    解題影片（YouTube）→ 題目列 🎬；study/practice/ 有練習卷 PDF → 🖨️（2026-12-25 起，
                                 原本掃本機 解題過程影片/，影片改放 YouTube 後標記全部消失）

                                 觀念影片、動畫版、公式記憶片 → 按鈕列 🎬（2026-12-27 起）
  scripts/lecture_store.js       考題打卡（與講義精選題共用 ew_lec_v1）；scripts/unit_store.js 公式默寫紀錄 ew_un_v1

用法
  python scripts/build_unit_page.py SA-U2-3          # 單一單元
  python scripts/build_unit_page.py --all            # study/data/ 下全部
  python scripts/build_unit_page.py SA-U2-3 --check  # 只檢查不寫檔

檢查（任何一項失敗即中止，不寫檔）
  * 資料檔的題目集合 ＝ 索引中「主考點或副考點為本單元」的題目集合
  * 每題的 f 索引都存在、考點群代號都存在
  * 「給數值」那一類公式（lv=give）必須位於逐年表最後一欄（資料檔 "giveCol": false 時不檢查，
    逐年表也不把最後一欄當成材料／斷面數值欄——SS 的 give 類公式分散在各欄）
  * 公式的 "tb"（選填，"SS-U1-3-interaction#ch8"）：該冊教科書與該章存在。卡片會連到推導與同一章的閃卡
  * 資料檔 "showDesignMethod": true 時，題目列加註索引的 designMethod（SS、RC 是 LRFD／ASD 等；
    SA 是考卷指定的解法）；"designMethodPrefix" 可加前綴（SA 用「指定解法：」）
"""
import argparse, collections, functools, glob, html, json, os, re, sys, datetime

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import study_links

# 2026-11-08 移到知識庫根目錄 scripts/（五科共用）。科目資料夾 ROOT 由 main 決定：
#   在科目資料夾執行（cd SS && python ../scripts/build_unit_page.py SS-U1-1）→ 用目前資料夾；
#   在根目錄執行 → 依單元代號前兩碼（或 --subject）找 <根目錄>/<XX>/。
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TPL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "unit_page_template.html")
ROOT = None
SUBJ_NAME = {"SA": "結構學", "SS": "鋼結構", "RC": "鋼筋混凝土", "SD": "結構動力", "SM": "土壤力學", "MM": "材料力學"}


def subject_root(code=None):
    cwd = os.getcwd()
    if os.path.exists(os.path.join(cwd, "raw/json/question_index.json")):
        return cwd
    if code and os.path.exists(os.path.join(REPO, code, "raw/json/question_index.json")):
        return os.path.join(REPO, code)
    sys.exit("找不到科目資料夾：請在科目資料夾（如 SS/）執行，或給單元代號／--subject")


def yr(mid):
    return int(mid.split("-")[1])


def load_index():
    d = json.load(open(os.path.join(ROOT, "raw/json/question_index.json"), encoding="utf-8"))
    return d["questions"] if isinstance(d, dict) else d


def material_links(unit, subj):
    """起點頁資料 start-links.json 裡本單元的教科書與閃卡 → (導覽列, 按鈕列) HTML；檔案存在才連（2026-12-23 起）"""
    p = os.path.join(ROOT, "study", "data", "start-links.json")
    if not os.path.exists(p):
        return "", ""
    u = next((x for x in json.load(open(p, encoding="utf-8")).get("units", []) if x.get("id") == unit), {})
    nav, btn = "", ""
    for key, name, cls, icon in (("textbook", "教科書", "b-tb", "📗"), ("flashcards", "閃卡", "b-fc", "🃏")):
        for label, href in u.get(key) or []:
            f = os.path.basename(href)
            if not os.path.exists(os.path.join(ROOT, "study", f)):
                continue
            t = html.escape(name if label.strip() in ("", name) else f"{name}：{label}")
            nav += f'<a class="ext" href="{f}">{t} ▶</a>\n  '
            btn += f'<a class="{cls}" href="{f}">{t} {icon}</a>\n  '
    return nav, btn


def video_buttons(unit):
    """按鈕列的觀念影片與公式記憶片（教科書講解影片在教科書頁內）"""
    u = next((x for x in study_links.units(ROOT) if x.get("id") == unit), {})
    out = ""
    for key, name in (("lecture_video", "觀念影片"), ("lecture_anim", "觀念動畫"), ("formula_video", "公式記憶片")):
        v = u.get(key) or []
        for t, h in [["", v]] if isinstance(v, str) else v:
            out += (f'<a class="b-vid" href="{html.escape(h)}" target="_blank" rel="noopener">🎬 {name}'
                    f'{html.escape("：" + t) if t else ""}</a>\n  ')
    return out


@functools.lru_cache(maxsize=None)
def textbook_chapters(book):
    """{章 id: 「第 N 章 標題」}；沒有這一冊就 None。book＝檔名去掉 textbook- 與 .html"""
    p = os.path.join(ROOT, "study", f"textbook-{book}.html")
    if not os.path.exists(p):
        return None
    t = open(p, encoding="utf-8").read()
    ids = re.findall(r'<section[^>]*id="(ch\d+)"', t)
    return {c: f"教科書第 {c[2:]} 章" for c in ids}


@functools.lru_cache(maxsize=None)
def chapter_cards(book):
    """{章 id: [閃卡代碼]}；閃卡與教科書分冊同名"""
    p = os.path.join(ROOT, "study/data", f"flashcards-{book}.json")
    out = {}
    if os.path.exists(p) and os.path.exists(os.path.join(ROOT, "study", f"flashcards-{book}.html")):
        for c in json.load(open(p, encoding="utf-8"))["cards"]:
            out.setdefault(c.get("sec"), []).append(study_links.card_id(c))
    return out


def build(unit, check=False):
    dpath = os.path.join(ROOT, "study/data", f"unit-{unit}.json")
    D = json.load(open(dpath, encoding="utf-8"))
    subj = unit.split("-")[0]
    qs = load_index()
    byid = {q["moduleId"]: q for q in qs}
    years = sorted({yr(q["moduleId"]) for q in qs})
    pri_ids = {q["moduleId"] for q in qs if q.get("primaryTopicId") == unit}
    sec_ids = {q["moduleId"] for q in qs if unit in (q.get("secondaryTopicIds") or [])}
    errs = []

    data_ids = [q["id"] for q in D["Q"]]
    if len(set(data_ids)) != len(data_ids):
        errs.append("資料檔有重複題號")
    missing = (pri_ids | sec_ids) - set(data_ids)
    extra = set(data_ids) - (pri_ids | sec_ids)
    if missing:
        errs.append(f"索引有、資料檔沒有：{sorted(missing)}")
    if extra:
        errs.append(f"資料檔有、索引不屬本單元：{sorted(extra)}")
    nF = len(D["F"])
    for q in D["Q"]:
        if q["cl"] not in D["clusters"]:
            errs.append(f"{q['id']} 考點群 {q['cl']} 不存在")
        bad = [i for i in q["f"] if not 0 <= i < nF]
        if bad:
            errs.append(f"{q['id']} 公式索引越界 {bad}")
    gcol = len(D["mxCols"]) - 1
    for i, f in enumerate(D["F"]):
        if D.get("giveCol", True) and f["lv"] == "give" and f["c"] != gcol:
            errs.append(f"F[{i}] give 類必須放在最後一欄 c={gcol}")
        if not 0 <= f["c"] <= gcol:
            errs.append(f"F[{i}] 欄位 c={f['c']} 越界")
        if f.get("tb"):
            book, ch = (f["tb"].split("#") + [""])[:2]
            if ch not in (textbook_chapters(book) or {}):
                errs.append(f"F[{i}] tb＝{f['tb']}：沒有這一冊或這一章")
    codes = [study_links.formula_id(f) for f in D["F"]]
    if len(set(codes)) != nF:
        errs.append("公式名稱重複（默寫紀錄會混在一起）")
    if set(map(int, D["MXR"])) != set(years):
        errs.append("MXR 逐年備註的年份與索引考年不一致")
    if errs:
        print(f"[{unit}] 檢查失敗：\n  " + "\n  ".join(errs))
        return False

    # ---- 由索引計算的欄位 ----
    videos = study_links.solution_videos(ROOT, unit)
    for q in D["Q"]:
        x = byid[q["id"]]
        q["pri"] = 1 if q["id"] in pri_ids else 0
        q["secCat"] = "" if q["pri"] else f"{x['primaryTopicId'].split('-',1)[1]} {x.get('primaryTopicName','')}".strip()
        q["ver"] = 1 if x.get("verificationStatus") == "verified" else 0
        q["video"] = videos.get(q["id"], [])
        q["pr"] = study_links.practice_pdf(ROOT, q["id"])
        if D.get("showDesignMethod"):
            dm = x.get("designMethod", "")
            q["dm"] = D.get("designMethodPrefix", "") + dm if dm else ""

    for f, k in zip(D["F"], codes):
        f["k"] = k
        if f.get("tb"):
            book, ch = f["tb"].split("#")
            ids = chapter_cards(book).get(ch)
            if ids:
                f["fc"] = [f"flashcards-{book}.html#c={','.join(ids)}", len(ids)]
            f["tb"] = [f"textbook-{book}.html#{ch}", textbook_chapters(book)[ch]]

    cnt = collections.Counter(x["primaryTopicId"] for x in qs if x.get("primaryTopicId"))
    rank = sorted(cnt.values(), reverse=True).index(cnt[unit]) + 1
    pri_years = {yr(i) for i in pri_ids}
    recent = years[-6:]
    rq = [i for i in pri_ids if yr(i) in recent]
    ry = {yr(i) for i in rq}
    pos = (f'<div class="k"><b>#{rank}</b><span>全科出題排名（{len(cnt)} 子項）</span></div>'
           f'<div class="k"><b>{len(pri_ids)}</b><span>主考點題數（＋副考點 {len(sec_ids)}）</span></div>'
           f'<div class="k"><b>{len(pri_years)}/{len(years)}</b><span>有出題的考年</span></div>'
           f'<div class="k"><b>{len(ry)}/6</b><span>近 6 考年（{recent[0]}–{str(recent[-1])[2:]}）共 {len(rq)} 題</span></div>')

    nver = sum(q["ver"] for q in D["Q"])
    rep = {
        "UNIT": unit, "SUBJ": subj, "SUBJ_NAME": SUBJ_NAME.get(subj, subj), "NAME": D["name"], "SHORT": D["short"],
        "DATE": D.get("date") or datetime.date.today().isoformat(), "POS": pos,
        "NPRI": str(len(pri_ids)), "NSEC": str(len(sec_ids)), "NALL": str(len(D["Q"])), "NCAT": str(len(D["clusters"])),
        "NQ": str(len(qs)), "NY": str(len(years)), "Y0": str(years[0]), "Y1": str(years[-1]),
        "DRIFT": D["drift"], "DRIFT_NOTE": D.get("driftNote", ""), "TYPE": D["type"], "RISK": D["risk"],
        "JUDGE": D["judge"], "JUDGE_MORE": D.get("judgeMore", ""), "STRATEGY": D["strategy"], "THREE": D["three"],
        "FOOTER": D.get("footer", ""), "BASE_NOTE": D.get("baseNote", ""),
        "VER_NOTE": f"本單元已驗證 {nver} 題。" if nver else "本單元目前沒有 verificationStatus＝verified 的題目。",
        "MXHEAD": "".join(f"<th>{html.escape(c)}</th>" for c in D["mxCols"]),
    }
    rep["TB_NAV"], rep["TB_BTN"] = material_links(unit, subj)
    rep["VID_BTN"] = video_buttons(unit)
    rep["STORE"] = "\n".join(open(os.path.join(os.path.dirname(TPL), s), encoding="utf-8").read().strip()
                             for s in ("lecture_store.js", "redo_pick.js", "unit_store.js"))
    rep["BACKUP"] = ('<a href="../start.html#backup">💾 備份進度</a>'
                     if os.path.exists(os.path.join(ROOT, "start.html")) else "")
    js = {k: D[k] for k in ("Q", "F", "clusters", "MXR", "mxCols")}
    js.update(base=D.get("base", []), baseShort=D.get("baseShort", "基本式"), mxNote=D.get("mxNote", ""),
              refAreaYears=D.get("refAreaYears", 0), NY=len(years), giveCol=D.get("giveCol", True),
              dmPre=D.get("designMethodPrefix", ""))
    rep["DATA"] = json.dumps(js, ensure_ascii=False).replace("</", "<\\/")
    out = open(TPL, encoding="utf-8").read()
    for k, v in rep.items():
        out = out.replace("{{" + k + "}}", v)
    if not os.path.exists(os.path.join(ROOT, "study", f"lecture-{unit}.html")):
        # 尚無觀念講義：拿掉導覽列與按鈕列的講義連結，避免死連結
        out = re.sub(r'\s*<a [^>]*href="lecture-' + re.escape(unit) + r'\.(?:html|pdf)"[^>]*>.*?</a>', "", out)
    if not os.path.exists(os.path.join(ROOT, "start.html")):
        # 本科還沒有起點頁 start.html：拿掉返回列，避免死連結（2026-11-09 SA 搬入時加）
        out = re.sub(r'<style>@media print\{#start-backlink.*?</div>', "", out, count=1, flags=re.S)
    left = re.findall(r"\{\{[A-Z_]+\}\}", out)
    if left:
        print(f"[{unit}] 模板有未替換的欄位：{sorted(set(left))}")
        return False
    msg = (f"[{unit}] OK  主 {len(pri_ids)}＋副 {len(sec_ids)}＝{len(D['Q'])} 題｜排名 #{rank}｜"
           f"公式 {nF} 條｜影片 {sum(bool(q['video']) for q in D['Q'])}｜練習卷 {sum(bool(q['pr']) for q in D['Q'])}｜已驗證 {nver}")
    dst = os.path.join(ROOT, "study", f"unit-{unit}.html")
    if os.path.exists(dst):
        gone = set(re.findall(r'"k": "([0-9a-f]{4,16})"', open(dst, encoding="utf-8").read())) - set(codes)
        if gone:
            print(f'[{unit}] 提醒：公式代碼 {sorted(gone)} 消失，瀏覽器裡的默寫紀錄會對不上；只是改名的話，在該公式加 "id": "舊代碼"')
    if check:
        print(msg + "（--check，未寫檔）")
        return True
    open(dst, "w", encoding="utf-8", newline="\n").write(out)
    print(msg + f" → {os.path.relpath(dst, ROOT)}")
    return True


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("unit", nargs="?")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--subject", help="科目代碼（在根目錄執行 --all 時需要）")
    a = ap.parse_args()
    ROOT = subject_root(a.subject or (a.unit.split("-")[0] if a.unit else None))
    units = ([os.path.basename(p)[5:-5] for p in sorted(glob.glob(os.path.join(ROOT, "study/data/unit-*.json")))]
             if a.all else [a.unit])
    if not units or units == [None]:
        ap.error("請指定單元（如 SA-U2-3）或 --all")
    ok = all([build(u, a.check) for u in units])
    sys.exit(0 if ok else 1)
