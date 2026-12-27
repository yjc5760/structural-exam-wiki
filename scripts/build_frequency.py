#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_frequency.py  (subject-frequency-map v1.3)
================================================
產生「全科出題頻率熱圖」單一自包含 HTML：study/frequency-XX.html

一句話：把整科的題目攤在「所有子項 × 所有考年」的格子上，回答「整科該從哪裡開始讀」。

用法（一律在知識庫根目錄執行）：
    python scripts/build_frequency.py            # 自動偵測科目並產頁
    python scripts/build_frequency.py --check    # 只對帳與印摘要，不寫檔

設計鐵律：
    頁面上出現的每個數字都由本檔從 question_index.json 算出，一律不手打、不憑印象。
    科目名稱、子項名稱、單元劃分一律取自 syllabus_taxonomy.json。
    要改頁面內容 → 改本檔再重跑，不要手改產出的 HTML。

v1.1（2026-10-08）相對 v1.0 的變更：
    - 前／後半期比較：每個子項算「前半考年 vs 後半考年」主考點數，標示升溫／退燒／持平，
      並另排一次「後半期排名」——抓出全期排名低估、近年其實很熱的子項（例：SA-U3-2）。
    - 「冷凍」子項（後半期 0 題主考點）取代空泛的「哪些可以不讀：無」，並註明是否仍以副考點出現。
    - 「只剩一個月」改用後半期前三名；「近年趨勢」列出實際領先的子項，不再是固定文案。
    - 熱圖可點：點格子／點子項名稱 → 下方詳情面板列出題號（連 problems-view/）、標籤、
      驗證狀態、解題影片；手機也能用（原本只有 title hover）。
    - 熱圖加每年合計列、十字準線高亮、前後半分界線；自訂 tooltip。
    - 排名表可點欄位排序；新增「前→後半」「後半排名」欄；教材欄偵測 study/decks/ 的記憶片與
      解題過程影片/ 的單元影片、題目影片。
    - 頁面上的複算指令改指本檔（舊版指向不存在的 skills/ 路徑）。

v1.2（2026-10-29）：教材欄改偵測 unit-XX-Un-m.html（單元總覽，整合舊的命題分析＋給／背分界兩頁），
    子項名稱連結改指單元總覽；教材標籤由「命題分析／講義／給／背／記憶片」改為「單元總覽／講義／記憶片」。
  2026-12-25：教材標籤加「教科書／閃卡」（分冊各一顆）；影片改讀 study/data/start-links.json 的 YouTube 連結。
    匯入同資料夾的 study_links.py。

v1.3（2026-12-27，FREQ-REVIEW）：
    - 點選不再重繪熱圖；手機保留子項名稱（兩行）、開頁先捲到最近年份；年份欄頭可點，列出整份考卷。
    - 題目列補「練習卷」與打卡（與講義、單元總覽共用 ew_lec_v1）；文字裡的子項代號都可點。
    - 排名表加「目前空窗」與「久未出」標記（附回測：久未出的子項隔年並沒有比較常出現）。
    - 覆蓋率模擬器、熱圖依熱度排序、盲點雷達（讀閃卡、公式默寫、考題打卡的既有紀錄）、設計法走向。
    - 「已驗證」由概況移到頁尾，概況改放後半期前三名集中度。
"""

import argparse
import collections
import glob
import json
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import study_links

HERE = os.path.dirname(os.path.abspath(__file__))
STORES = ("lecture_store.js", "redo_pick.js", "unit_store.js", "flashcards_store.js")   # 進度讀寫的唯一正本，只嵌入、不另寫

MODULE_RE = re.compile(r"^([A-Z]{2})-(\d{4})-(\d+)$")


# ------------------------------------------------------------------ 讀檔
def load_index(path):
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    return d["questions"] if isinstance(d, dict) else d


def load_taxonomy(path, subject):
    """回傳 (科目全名, [(子項id, 子項名, 單元id)], {單元id: 單元名})"""
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    subj = next((s for s in d.get("subjects", []) if s["id"] == subject), None)
    if subj is None:
        sys.exit(f"錯誤：syllabus_taxonomy.json 裡找不到科目 {subject}。"
                 f"現有科目：{[s['id'] for s in d.get('subjects', [])]}")
    items, unames = [], {}
    for u in subj.get("units", []):
        unames[u["id"]] = u.get("name", u["id"])
        for it in u.get("items", []):
            items.append((it["id"], it["name"], u["id"]))
    return subj.get("name", subject), items, unames


def detect_subject(questions):
    codes = collections.Counter(m.group(1) for q in questions
                                for m in [MODULE_RE.match(q["moduleId"])] if m)
    if not codes:
        sys.exit("錯誤：無法從 moduleId 判斷科目代碼（預期格式 XX-YYYY-N）。")
    if len(codes) > 1:
        print(f"⚠️  索引裡出現多個科目代碼 {dict(codes)}，取最多的那個。")
    return codes.most_common(1)[0][0]


def yr(mid):
    m = MODULE_RE.match(mid)
    return int(m.group(2)) if m else None


def qno(mid):
    m = MODULE_RE.match(mid)
    return int(m.group(3)) if m else None


def rel(path, start):
    return os.path.relpath(path, start).replace(os.sep, "/")


# ------------------------------------------------------------------ 教材偵測
FULL = {"unit", "lecture", "textbook", "flashcards"}


def scan_materials(study_dir, out_dir, tids):
    """掃描 study/，回傳 {子項id: {kind: 相對連結}}。不硬編任何清單。"""
    have = {t: {} for t in tids}
    for t in tids:
        # 單元總覽、講義看檔案在不在；教科書、閃卡（可分冊）由 start-links.json 取標籤（2026-12-25 起）
        for kind, v in study_links.materials(os.path.dirname(os.path.abspath(study_dir)), t).items():
            have[t][kind] = [[lab, rel(os.path.join(study_dir, fn), out_dir)] for lab, fn in v]
        # 記憶片：study/ 或 study/decks/（檔名含中文主題，用 glob）
        deck = sorted(glob.glob(os.path.join(study_dir, f"{t}_*記憶片.pdf"))
                      + glob.glob(os.path.join(study_dir, "decks", f"{t}_*記憶片.pdf")))
        if deck:
            have[t]["deck"] = [["", rel(deck[0], out_dir)]]
    return have


def scan_videos(video_dir, out_dir, tids, qids):
    """解題過程影片/<資料夾>/video/*.mp4
       資料夾名＝題號 → 題目影片；資料夾名以子項id開頭（後接空白或 -n）→ 單元影片。"""
    topic_v = {t: [] for t in tids}
    q_v = {}
    if not os.path.isdir(video_dir):
        return topic_v, q_v
    for d in sorted(os.listdir(video_dir)):
        full = os.path.join(video_dir, d)
        if not os.path.isdir(full):
            continue
        mp4s = sorted(glob.glob(os.path.join(full, "video", "*.mp4")))
        if not mp4s:
            continue
        href = rel(mp4s[0], out_dir)
        if d in qids:
            q_v[d] = [["本機檔", href]]
            continue
        # 最長前綴優先（避免 XX-U1-1 吃到 XX-U1-12）
        for t in sorted(tids, key=len, reverse=True):
            if re.match(re.escape(t) + r"(\s|-\d|$)", d):
                title = d[len(t):].strip(" -_") or d
                topic_v[t].append({"name": d, "title": title, "href": href})
                break
    return topic_v, q_v


# ------------------------------------------------------------------ 進度、配分、考卷原檔、分類軸
def store_js():
    """進度讀寫程式與打卡選單；缺任何一份就回空字串，頁面改為不顯示打卡與盲點雷達"""
    ps = [os.path.join(HERE, n) for n in STORES]
    if not all(os.path.exists(p) for p in ps):
        return ""
    return "\n".join(open(p, encoding="utf-8").read().strip() for p in ps)


def scan_progress(root, tids):
    """{子項id: {"decks": [閃卡冊], "must": [必背公式代碼]}}：盲點雷達算「我的熟度」用"""
    out = {t: {"decks": [], "must": []} for t in tids}
    for d in study_links.flashcard_decks(root):
        for t in tids:
            if re.match(r"flashcards-" + re.escape(t) + r"(-|$)", d["k"]):
                out[t]["decks"].append(d)
    for p in glob.glob(os.path.join(root, "study/data/unit-*.json")):
        t = os.path.basename(p)[5:-5]
        if t in out:
            with open(p, encoding="utf-8") as f:
                out[t]["must"] = [study_links.formula_id(x) for x in json.load(f).get("F", []) if x.get("lv") == "must"]
    return out


def scan_points(root, qids):
    """{題號: 配分}，讀題目正本的「配分」列；有任何一題讀不到就回空字典（頁面不顯示分數）"""
    out = {}
    for q in qids:
        p = os.path.join(root, "raw/solutions", q, f"{q}-problem.md")
        m = None
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                m = re.search(r"\|\s*配分\s*\|[^|\d]*(\d+)", f.read())
        if not m:
            return {}
        out[q] = int(m.group(1))
    return out


def scan_exams(root, subject, years, out_dir):
    """{年: 考卷原檔 PDF 的相對連結}"""
    out = {}
    for y in years:
        v = sorted(glob.glob(os.path.join(root, "raw/exams", f"{subject}-{y}_*.pdf")))
        if v:
            out[y] = rel(v[0], out_dir)
    return out


def method_axis(subject, questions):
    """(分類軸名稱, [值，依 subject_profiles.json 的順序], 判準說明)；索引沒有 designMethod 就回 None"""
    used = collections.Counter(q.get("designMethod") for q in questions if q.get("designMethod"))
    if not used:
        return None
    p, prof = os.path.join(HERE, "subject_profiles.json"), {}
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            prof = json.load(f)["subjects"].get(subject, {})
    order = [m for m in prof.get("methods", []) if m in used]
    return prof.get("methodAxis", "設計法"), order + [m for m in used if m not in order], prof.get("methodNotes", "")


def is_due(hits, cur, n_years):
    """久未出：平均四年內至少考一次，卻已連續 3 個考年以上沒當主考點"""
    return hits * 4 >= n_years and cur >= 3


def backtest_due(root):
    """五科回測「久未出」：回到過去每一年套同一條規則，看隔年有沒有出現。
       回傳 (次數, 隔年出現的比例%, 同一批子項平常的出現率%)；樣本不到 30 次回 None"""
    n = hit = 0
    base = 0.0
    for p in sorted(glob.glob(os.path.join(root, "../*/raw/json/question_index.json"))):
        years, seen = set(), collections.defaultdict(set)
        for q in load_index(p):
            if yr(q["moduleId"]):
                years.add(yr(q["moduleId"]))
                seen[q.get("primaryTopicId")].add(yr(q["moduleId"]))
        ys = sorted(years)
        for i in range(len(ys) // 2 - 1, len(ys) - 1):   # 至少累積前半期的資料才判斷
            for s in seen.values():
                h = [y for y in ys[:i + 1] if y in s]
                if h and is_due(len(h), i - ys.index(h[-1]), i + 1):
                    n += 1
                    hit += ys[i + 1] in s
                    base += len(h) / (i + 1)
    return (n, round(hit / n * 100), round(base / n * 100)) if n >= 30 else None


# ------------------------------------------------------------------ 統計
def drift_label(p, early, late):
    if p == 0:
        return "none"
    if late == 0:
        return "frozen"
    if early == 0:
        return "new"
    d = late - early
    if d >= 3:
        return "up"
    if d <= -3:
        return "down"
    return "flat"


def analyse(questions, items, unames, materials, topic_v, q_v, views, root, progress, points):
    years = sorted({yr(q["moduleId"]) for q in questions} - {None})
    recent6 = years[-6:]
    half = len(years) // 2
    early_y, late_y = years[:half], years[half:]
    total = len(questions)
    tids = [t for t, _, _ in items]

    per_year_total = collections.Counter(yr(q["moduleId"]) for q in questions)
    uniform = len(set(per_year_total.values())) == 1
    per_year = per_year_total[years[0]] if uniform else None

    grid = {t: {y: {"p": [], "s": []} for y in years} for t in tids}
    orphan = collections.Counter()
    Q = {}
    for q in sorted(questions, key=lambda q: (yr(q["moduleId"]) or 0, qno(q["moduleId"]) or 0)):
        y, mid = yr(q["moduleId"]), q["moduleId"]
        pt = q.get("primaryTopicId")
        if pt in grid:
            grid[pt][y]["p"].append(mid)
        else:
            orphan[pt] += 1
        secs = [t for t in (q.get("secondaryTopicIds") or []) if t in grid]
        for t in secs:
            grid[t][y]["s"].append(mid)
        Q[mid] = {"y": y, "n": qno(mid), "p": pt, "s": secs,
                  "tags": (q.get("tags") or [])[:6],
                  "v": q.get("verificationStatus") == "verified",
                  "view": mid in views, "vid": q_v.get(mid, []),
                  "pr": study_links.practice_pdf(root, mid), "dm": q.get("designMethod") or ""}
        if points:
            Q[mid]["pt"] = points[mid]

    pri = collections.Counter(q.get("primaryTopicId") for q in questions)
    sec = collections.Counter(t for q in questions for t in (q.get("secondaryTopicIds") or []))
    ordered = [(k, v) for k, v in pri.most_common() if k in grid]
    rank = {k: i + 1 for i, (k, _) in enumerate(ordered)}

    rows = []
    for tid, name, uid in items:
        hits = [y for y in years if grid[tid][y]["p"]]
        best, run, span, past = 0, [], None, 0
        for y in years:
            if y in hits:
                if run and years[0] not in run:
                    past = max(past, len(run))   # 兩次出題之間的空窗（不含最早一次之前）
                if len(run) > best:
                    best, span = len(run), (run[0], run[-1])
                run = []
            else:
                run.append(y)
        if len(run) > best:
            best, span = len(run), (run[0], run[-1])
        cur = len(years) - 1 - years.index(hits[-1]) if hits else None
        early = sum(len(grid[tid][y]["p"]) for y in early_y)
        late = sum(len(grid[tid][y]["p"]) for y in late_y)
        late_s = sum(len(grid[tid][y]["s"]) for y in late_y)
        late_s_years = [y for y in late_y if grid[tid][y]["s"]]
        pos = collections.Counter(qno(m) for y in years for m in grid[tid][y]["p"])
        mats = materials.get(tid, {})
        rows.append({
            "id": tid, "short": tid.split("-", 1)[1], "name": name, "unit": uid,
            "p": pri.get(tid, 0), "s": sec.get(tid, 0),
            "share": round(pri.get(tid, 0) / total * 100, 1) if total else 0.0,
            "rank": rank.get(tid), "hit": len(hits), "last": (hits[-1] if hits else None),
            "gap": best, "gapSpan": list(span) if span else None,
            "cur": cur, "past": past, "due": bool(late and is_due(len(hits), cur, len(years))),
            "decks": progress[tid]["decks"], "must": progress[tid]["must"],
            "r6h": sum(1 for y in recent6 if grid[tid][y]["p"]),
            "r6q": sum(len(grid[tid][y]["p"]) for y in recent6),
            "early": early, "late": late, "lateS": late_s, "lateSYears": late_s_years,
            "drift": drift_label(pri.get(tid, 0), early, late),
            "pos": {str(k): v for k, v in sorted(pos.items())},
            "mat": mats, "vids": topic_v.get(tid, []),
            "qvids": sum(1 for y in years for m in grid[tid][y]["p"] if m in q_v),
            "cells": [{"p": grid[tid][y]["p"], "s": grid[tid][y]["s"]} for y in years],
        })

    late_order = sorted([r for r in rows if r["late"] > 0], key=lambda r: (-r["late"], -r["p"]))
    for i, r in enumerate(late_order):
        r["lateRank"] = i + 1
    for r in rows:
        r.setdefault("lateRank", None)

    maxP = max((len(c["p"]) for r in rows for c in r["cells"]), default=1) or 1
    maxA = max((len(c["p"]) + len(c["s"]) for r in rows for c in r["cells"]), default=1) or 1

    unit_tot, unit_early, unit_late = collections.Counter(), collections.Counter(), collections.Counter()
    unit_items = collections.defaultdict(list)
    for r in rows:
        unit_tot[r["unit"]] += r["p"]
        unit_early[r["unit"]] += r["early"]
        unit_late[r["unit"]] += r["late"]
        unit_items[r["unit"]].append(r)

    return {
        "years": years, "recent6": recent6, "early": early_y, "late": late_y,
        "total": total, "rows": rows, "Q": Q,
        "perYear": per_year, "uniform": uniform, "maxP": maxP, "maxA": maxA,
        "ordered": ordered, "lateOrder": late_order,
        "unitTot": dict(unit_tot), "unitEarly": dict(unit_early), "unitLate": dict(unit_late),
        "unitItems": dict(unit_items), "unames": unames, "orphan": dict(orphan),
        "lateTotal": sum(r["late"] for r in rows), "earlyTotal": sum(r["early"] for r in rows),
        "nVerified": sum(1 for q in Q.values() if q["v"]),
        "nQvid": len([1 for q in Q.values() if q["vid"]]),
        "nTvid": sum(len(v) for v in topic_v.values()),
    }


# ------------------------------------------------------------------ 對帳
def check(A):
    errs, warns = [], []
    rows = A["rows"]
    cell_p = sum(len(c["p"]) for r in rows for c in r["cells"])
    if cell_p + sum(A["orphan"].values()) != A["total"]:
        errs.append(f"熱圖主考點格子總和 {cell_p} ＋ 孤兒 {sum(A['orphan'].values())} "
                    f"≠ 題庫總題數 {A['total']}")
    for r in rows:
        if sum(len(c["p"]) for c in r["cells"]) != r["p"]:
            errs.append(f"{r['id']} 列總和 ≠ 主考點數 {r['p']}")
        if sum(len(c["s"]) for c in r["cells"]) != r["s"]:
            errs.append(f"{r['id']} 副考點列總和不符")
        if r["last"] and A["years"].index(r["last"]) + r["cur"] != len(A["years"]) - 1:
            errs.append(f"{r['id']} 目前空窗 {r['cur']} 與最後出現 {r['last']} 對不上")
        if r["early"] + r["late"] != r["p"]:
            errs.append(f"{r['id']} 前半 {r['early']} ＋ 後半 {r['late']} ≠ {r['p']}")
    if sum(A["unitTot"].values()) != cell_p:
        errs.append("單元小計加總 ≠ 主考點總數")
    if A["earlyTotal"] + A["lateTotal"] != cell_p:
        errs.append("前半＋後半 ≠ 主考點總數")
    if A["orphan"]:
        warns.append(f"索引有 taxonomy 沒有的 primaryTopicId：{A['orphan']}"
                     f"（未畫進熱圖，頁面會顯示紅色警告框）")
    return errs, warns


# ------------------------------------------------------------------ 版型
CSS = """<style>
:root{--ac:#1565c0;--ac2:#e3f2fd;--bg:#f7f9fb;--card:#fff;--ink:#263238;--mut:#78909c;--bd:#e0e6ea;--warn:#c62828;
--up:#c62828;--up2:#ffebee;--dn:#546e7a;--dn2:#eceff1;--hot:#ef6c00}
*{box-sizing:border-box}body{margin:0;font-family:"Microsoft JhengHei","Noto Sans TC",sans-serif;background:var(--bg);color:var(--ink);line-height:1.6}
header{background:linear-gradient(135deg,#0d47a1,#1976d2);color:#fff;padding:28px 24px}
header h1{margin:0 0 6px;font-size:1.5em}header p{margin:0;opacity:.85;font-size:.92em}
nav{position:sticky;top:0;z-index:20;background:#fff;border-bottom:2px solid var(--bd);padding:8px 16px;display:flex;flex-wrap:wrap;gap:6px}
nav a{text-decoration:none;color:var(--ac);font-size:.88em;padding:5px 10px;border-radius:16px;background:var(--ac2)}
nav a:hover{background:var(--ac);color:#fff}
main{max-width:1240px;margin:0 auto;padding:20px 16px 60px}
h2{font-size:1.25em;border-left:5px solid var(--ac);padding-left:10px;margin:26px 0 14px}
h3{font-size:1.05em;margin:34px 0 10px;padding-bottom:5px;border-bottom:2px solid var(--ac2);scroll-margin-top:56px}
code{background:#eceff1;border-radius:4px;padding:0 4px;font-size:.92em}
.role{background:#fffde7;border:1px solid #ffe082;border-left:5px solid #f9a825;border-radius:8px;padding:12px 16px;font-size:.88em;margin-bottom:12px}
.role b{color:#e65100}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px}
.kpi{background:var(--card);border:1px solid var(--bd);border-radius:10px;padding:14px;text-align:center}
.kpi .n{font-size:1.8em;font-weight:700;color:var(--ac);line-height:1.3}.kpi .l{font-size:.82em;color:var(--mut)}
.kpi.hot .n{color:var(--hot)}
.insight{display:grid;gap:10px;margin-top:14px}
.ins{background:#fff;border:1px solid var(--bd);border-left:5px solid var(--hot);border-radius:8px;padding:10px 14px;font-size:.9em}
.ins.cold{border-left-color:var(--dn)}
.ins b.k{color:var(--hot)}.ins.cold b.k{color:var(--dn)}
.note{font-size:.85em;color:var(--mut);background:#fff;border:1px dashed var(--bd);border-radius:8px;padding:10px 14px;margin-top:12px}
.tw{overflow-x:auto;background:#fff;border:1px solid var(--bd);border-radius:10px;padding:10px}
table{border-collapse:collapse;width:100%;background:#fff;font-size:.88em}
th,td{border:1px solid var(--bd);padding:6px 8px;text-align:left;vertical-align:middle}
th{background:var(--ac2)}
td.num,th.num{text-align:center;font-variant-numeric:tabular-nums}
#hm{width:auto;min-width:100%}
#hm td,#hm th{border:1px solid #eceff1;padding:0;text-align:center}
#hm th.rowh{text-align:left;padding:4px 8px;white-space:nowrap;background:#fff;position:sticky;left:0;z-index:3;border-right:2px solid var(--bd);cursor:pointer}
#hm th.rowh:hover,#hm th.rowh.hl{background:#fff3e0}
#hm th.rowh .dr{font-size:.75em;margin-left:4px}
#hm th.yr{font-size:.72em;font-weight:600;color:var(--mut);background:#fff;padding:3px 0;min-width:28px}
#hm th.yr.r6{background:#fff8e1;color:#e65100}
#hm th.yr.hl{background:#ffe0b2;color:#bf360c}
#hm .split{border-left:3px solid #90a4ae !important}
#hm td.c{width:28px;height:28px;font-size:.78em;font-weight:700;cursor:pointer;transition:box-shadow .1s}
#hm td.c.empty{cursor:default}
#hm td.c.r6{outline:1px solid #ffcc80;outline-offset:-1px}
#hm td.c:not(.empty):hover{box-shadow:inset 0 0 0 2px #ff9800}
#hm td.c.sel{box-shadow:inset 0 0 0 3px #e65100 !important}
#hm td.tot{background:#fff;color:#0d47a1;font-weight:700;min-width:42px;font-size:.8em}
#hm tr.usep td{background:#f2f5f8;height:6px;padding:0;border:none}
#hm tr.foot th,#hm tr.foot td{background:#fafbfc;font-size:.72em;color:var(--mut);font-weight:600;height:24px}
#hm tr.half td{font-size:.72em;color:var(--mut);background:#fafbfc;padding:2px 0;height:20px}
.sec-dot{position:absolute;right:2px;bottom:2px;width:5px;height:5px;border-radius:50%;background:#ef6c00}
.cellwrap{position:relative;width:100%;height:100%;display:flex;align-items:center;justify-content:center}
#tip{position:fixed;pointer-events:none;z-index:50;background:#263238;color:#fff;font-size:.8em;padding:6px 10px;border-radius:6px;max-width:320px;display:none;line-height:1.5;box-shadow:0 2px 8px rgba(0,0,0,.2)}
#tip .h{color:#ffcc80;font-weight:700}
.legend{display:flex;flex-wrap:wrap;gap:14px;align-items:center;font-size:.84em;color:var(--mut);margin:10px 0 0}
.sw{display:inline-block;width:20px;height:16px;border:1px solid #cfd8dc;vertical-align:middle;margin-right:4px}
.btns{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0;align-items:center}
.fbtn{border:1px solid var(--bd);background:#fff;border-radius:18px;padding:6px 14px;cursor:pointer;font-size:.88em;font-family:inherit}
.fbtn.on{background:var(--ac);color:#fff;border-color:var(--ac)}
.hint{font-size:.82em;color:var(--mut)}
#detail{margin-top:12px;background:#fff;border:2px solid #ffcc80;border-radius:10px;padding:12px 16px;display:none}
#detail h4{margin:0 0 8px;font-size:1em;display:flex;justify-content:space-between;align-items:center;gap:10px}
#detail .x{border:none;background:#eceff1;border-radius:50%;width:26px;height:26px;cursor:pointer;font-size:.9em}
.ql{list-style:none;margin:0;padding:0}
.ql li{padding:6px 0;border-bottom:1px dashed #eceff1;display:flex;flex-wrap:wrap;gap:6px;align-items:center;font-size:.88em}
.ql li:last-child{border:none}
.ql .qid{font-weight:700;font-variant-numeric:tabular-nums;min-width:86px}
.ql a.qid{color:var(--ac);text-decoration:none}.ql a.qid:hover{text-decoration:underline}
.b{font-size:.72em;border-radius:9px;padding:1px 7px;white-space:nowrap;display:inline-block}
.b-p{background:#1565c0;color:#fff}.b-s{background:#ffe0b2;color:#e65100}
.b-v{background:#e8f5e9;color:#1b5e20}.b-u{background:#f5f5f5;color:#9e9e9e}
.b-t{background:#eceff1;color:#546e7a}
a.b-vid{background:#fce4ec;color:#ad1457;text-decoration:none}a.b-vid:hover{background:#ad1457;color:#fff}
.sub{font-size:.82em;color:var(--mut);margin:10px 0 4px;font-weight:700}
.bar{display:inline-block;height:13px;border-radius:3px;vertical-align:middle;background:var(--ac)}
.bar2{display:inline-block;height:13px;border-radius:3px;vertical-align:middle;background:#ffcc80}
.tag{font-size:.72em;border-radius:9px;padding:1px 7px;margin:1px 3px 1px 0;white-space:nowrap;display:inline-block}
a.tag{text-decoration:none}
.t-y{background:#e8f5e9;color:#1b5e20}a.t-y:hover{background:#1b5e20;color:#fff}
.t-n{background:#fafafa;color:#bdbdbd}
.t-v{background:#fce4ec;color:#ad1457;cursor:pointer;border:none;font-family:inherit}.t-v:hover{background:#ad1457;color:#fff}
.dr-up,.dr-new{color:var(--up);font-weight:700}.dr-down,.dr-frozen{color:var(--dn);font-weight:700}.dr-flat{color:#9e9e9e}
#rank th.sk{cursor:pointer;user-select:none;white-space:nowrap}
#rank th.sk:hover{background:#bbdefb}
#rank th.sk::after{content:" ⇅";color:#90caf9;font-size:.8em}
#rank th.sk.asc::after{content:" ▲";color:var(--ac)}#rank th.sk.desc::after{content:" ▼";color:var(--ac)}
#rank tr.frozen td{background:#f5f7f8;color:#78909c}
/* v1.3：可點的欄頭、打卡、模擬器、雷達、設計法 */
#hm th.yr[data-yi]{cursor:pointer}#hm th.yr[data-yi]:hover{background:#ffe0b2;color:#bf360c}
#hm th.sel{box-shadow:inset 0 0 0 3px #e65100}
button:focus-visible,a:focus-visible,input:focus-visible,#hm th:focus-visible{outline:3px solid #ffb300;outline-offset:-1px}
.jump{color:var(--ac);text-decoration:none;font-weight:700}.jump:hover{text-decoration:underline}
a.b-pr{background:#e0f2f1;color:#00695c;text-decoration:none}a.b-pr:hover{background:#00695c;color:#fff}
.tk{font-family:inherit;font-size:.74rem;font-weight:600;line-height:1.5;cursor:pointer;border:1px solid #cfd8dc;background:#fff;color:#546e7a;border-radius:6px;padding:2px 7px;white-space:nowrap}
.tk[data-g="1"]{background:#fff3e0;border-color:#ffb74d;color:#a63a00}.tk[data-g="2"]{background:#e8f5e9;border-color:#a5d6a7;color:#1b5e20}
.due{background:#fff3e0;color:#a63a00;border-radius:9px;padding:1px 6px;font-size:.85em;white-space:nowrap}
.me{background:#e8f5e9;border:1px solid #a5d6a7;border-radius:10px;padding:9px 14px;margin-top:12px;font-size:.88em}
#radar{background:#fff;border:1px solid var(--bd);border-left:5px solid #c62828;border-radius:10px;padding:12px 16px;margin-top:12px}
#radar h4,#sim h4{margin:0 0 6px;font-size:1em}#radar p,#sim p{margin:6px 0;font-size:.86em;color:#546e7a}
.meter{display:inline-block;width:90px;height:10px;border-radius:4px;background:#eceff1;overflow:hidden;vertical-align:middle;margin-right:6px}
.meter i{display:block;height:100%;background:#2e7d32}
#hm.rd tr.r-hot th.rowh{background:#ffebee;border-left:5px solid #c62828}#hm.rd tr.r-mid th.rowh{background:#fff8e1;border-left:5px solid #f9a825}
#hm.rd tr.r-ok td{opacity:.35}#hm.rd tr.r-ok th.rowh{color:#90a4ae}
#hm .rk{font-size:.72em;margin-left:5px;font-weight:700}
#sim{background:#fff;border:1px solid var(--bd);border-radius:10px;padding:14px 16px}
.picks{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(270px,100%),1fr));gap:6px;margin:10px 0}
.picks label{display:flex;gap:7px;align-items:baseline;border:1px solid var(--bd);border-radius:8px;padding:6px 10px;font-size:.86em;cursor:pointer}
.picks label:has(:checked){background:var(--ac2);border-color:#90caf9}.picks small{margin-left:auto;color:#607d8b;white-space:nowrap}
.simk{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px;margin:12px 0}
.simk>div{background:var(--bg);border-radius:8px;padding:10px 12px;font-size:.82em;color:#546e7a}
.simk b{display:block;font-size:1.7em;line-height:1.35;color:#0d47a1}.simk b small{font-size:.55em;font-weight:600;color:#546e7a}
.yrs{display:flex;gap:2px;align-items:flex-end;margin:8px 0 2px}
.yrs button{flex:1 1 0;min-width:0;max-width:34px;border:0;background:none;padding:3px 0;cursor:pointer;font-family:inherit;font-size:.7rem;font-weight:600;line-height:1.4;color:#607d8b}
.yrs button:hover{background:#fff3e0}.yrs i{display:block;height:9px;margin:0 1px 2px;border-radius:2px;background:#dfe5e9}.yrs i.on{background:#1565c0}
.go{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:.86em}
.mb{display:block;height:9px;border-radius:0 4px 4px 0;background:#1565c0;margin:2px 0;min-width:1px}.mb.e{background:#90caf9}
.dmb{border:0;background:none;padding:0;font:inherit;font-weight:700;color:var(--ac);cursor:pointer;text-align:left}.dmb:hover{text-decoration:underline}
[hidden]{display:none!important}
.ubar{display:flex;height:14px;border-radius:4px;overflow:hidden;min-width:160px;background:#eceff1}
.ubar span{display:block;height:100%}
.zero{background:#fce4ec !important}
footer{text-align:center;color:var(--mut);font-size:.8em;padding:20px}
@media(max-width:760px){#hm td.c{width:22px;height:24px;font-size:.7em}#hm th.rowh{padding:3px 6px;font-size:.8em;line-height:1.25}
 #hm th.rowh .nm{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;white-space:normal;width:7.4em;font-weight:400}
 #heat{padding:0}.tw table:not(#hm){min-width:640px}
 header{padding:20px 16px}nav{flex-wrap:nowrap;overflow-x:auto}nav a{flex:0 0 auto}main{padding:16px 10px 50px}
 .yrs button{font-size:.56rem}}
@media print{nav,.btns,#detail,#tip,.hint,#radar,.me,#s-sim,#sim{display:none !important}body{background:#fff}.tw{border:none;padding:0}
 #hm td.c{-webkit-print-color-adjust:exact;print-color-adjust:exact}h3{break-after:avoid}}
</style>"""

JS = r"""<script>
__STORE__
const D = __DATA__;
const YEARS = D.years, R6 = new Set(D.recent6), SPLIT = D.late[0];
const DR = {up:['▲','升溫'],new:['★','新出現'],down:['▼','退燒'],frozen:['❄','冷凍'],flat:['＝','持平'],none:['','—']};
const N = YEARS.length, LAST = YEARS[N-1], HAS = typeof LC!=='undefined';
let MODE = 'p', SEL = null, ORD = 'syl', RADAR = false;
const RI = Object.fromEntries(D.rows.map((r,i)=>[r.id,i]));
const sum = a => a.reduce((x,y)=>x+y,0);
const byLate = D.rows.map((r,i)=>i).filter(i=>D.rows[i].late).sort((a,b)=>D.rows[a].lateRank-D.rows[b].lateRank);
/* 熱門＝後半期由多到少累計到七成為止（模擬器的「覆蓋七成」與雷達用同一組） */
const HOT = (()=>{const out=[];let s=0;for(const i of byLate){if(s>=0.7*D.lateTotal)break;out.push(i);s+=D.rows[i].late;}return out;})();
const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));

function shade(v, max){
  if(!v) return '#f7fafc';
  const t = Math.min(1, v / max), a=[227,242,253], b=[13,71,161];
  const c=a.map((x,i)=>Math.round(x+(b[i]-x)*(0.25+0.75*t)));
  return `rgb(${c[0]},${c[1]},${c[2]})`;
}
function fg(v, max){ return (!v) ? '#cfd8dc' : ((v/max)>0.45 ? '#fff' : '#0d47a1'); }
const val = c => MODE==='p' ? c.p.length : c.p.length + c.s.length;

function order(){
  const ix = D.rows.map((r,i)=>i);
  if(ORD==='syl') return ix;
  const k = ORD==='late' ? r=>[r.late,r.p] : r=>[r.r6q,r.late];
  return ix.sort((a,b)=>{const x=k(D.rows[a]),y=k(D.rows[b]);return y[0]-x[0]||y[1]-x[1]||a-b;});
}
function drawHeat(){
  const max = MODE==='p' ? D.maxP : D.maxA;
  const sp = y => y===SPLIT ? ' split' : '';
  let h = '<table id="hm"'+(RADAR?' class="rd"':'')+'><thead><tr><th class="rowh" style="cursor:default">子項</th>';
  YEARS.forEach((y,i)=>{ h += `<th class="yr${R6.has(y)?' r6':''}${sp(y)}" data-yi="${i}" tabindex="0" role="button" aria-label="${y} 年整份考卷" title="點一下看 ${y} 年整份考卷">${String(y).slice(2)}</th>`; });
  h += '<th class="yr" style="min-width:42px">合計</th></tr></thead><tbody>';
  let lastUnit = null;
  const colTot = YEARS.map(()=>0);
  order().forEach(ri=>{
    const r = D.rows[ri], pg = RADAR ? PG[ri] : null;
    if(ORD==='syl' && lastUnit && r.unit!==lastUnit) h += `<tr class="usep"><td colspan="${YEARS.length+2}"></td></tr>`;
    lastUnit = r.unit;
    const tot = MODE==='p' ? r.p : (r.p + r.s);
    const dr = DR[r.drift];
    h += `<tr data-ri="${ri}"${pg?` class="r-${pg.lv}"`:''}><th class="rowh" data-ri="${ri}" tabindex="0" role="button" title="${esc(r.name)}：點一下看全部題目"><b>${r.short}</b> <span class="nm">${esc(r.name)}</span>`
       + (dr[0] ? `<span class="dr dr-${r.drift}" title="前半 ${r.early} 題 → 後半 ${r.late} 題（${dr[1]}）">${dr[0]}</span>` : '')
       + (pg ? `<span class="rk">${LV[pg.lv][0]}${pg.m===null?'':' '+Math.round(pg.m*100)+'%'}</span>` : '') + '</th>';
    r.cells.forEach((c,i)=>{
      const v = val(c), y = YEARS[i];
      colTot[i] += v;
      h += `<td class="c${R6.has(y)?' r6':''}${sp(y)}${v?'':' empty'}" data-ri="${ri}" data-yi="${i}" style="background:${shade(v,max)};color:${fg(v,max)}">`
         + `<div class="cellwrap">${v||''}${(MODE==='p'&&c.s.length)?'<span class="sec-dot"></span>':''}</div></td>`;
    });
    h += `<td class="tot">${tot||'0'}</td></tr>`;
  });
  h += `<tr class="foot"><th class="rowh" style="cursor:default">每年合計</th>`
     + colTot.map((v,i)=>`<td class="${sp(YEARS[i]).trim()}">${v}</td>`).join('')
     + `<td>${colTot.reduce((a,b)=>a+b,0)}</td></tr>`;
  const eN = D.early.length, lN = D.late.length;
  h += `<tr class="half"><th class="rowh" style="cursor:default;font-size:.72em;color:#78909c">前／後半期</th>`
     + `<td colspan="${eN}">◀ 前半 ${D.early[0]}–${D.early[eN-1]}（${D.earlyTotal} 題）</td>`
     + `<td colspan="${lN}" class="split">後半 ${D.late[0]}–${D.late[lN-1]}（${D.lateTotal} 題）▶</td><td></td></tr>`;
  h += '</tbody></table>';
  const x = $('heat').scrollLeft;
  $('heat').innerHTML = h;
  $('heat').scrollLeft = x;
  markSel();

  let lg = '';
  for(let v=0; v<=max; v++) lg += `<span><span class="sw" style="background:${shade(v,max)}"></span>${v} 題</span>`;
  lg += (MODE==='p' ? '<span>🟠 右下角橘點 ＝ 該年該子項還有副考點</span>' : '<span>此模式的格值 ＝ 主考點 ＋ 副考點</span>');
  lg += `<span>黃框 ＝ 近 ${D.recent6.length} 考年</span><span>粗灰線 ＝ 前／後半期分界</span>`;
  lg += '<span>▲升溫 ★新出現 ▼退燒 ❄冷凍（後半期 0 題）</span>';
  $('lg').innerHTML = lg;
}

/* 選取框只切換 class，不重繪熱圖 */
function markSel(){
  document.querySelectorAll('#hm .sel').forEach(e=>e.classList.remove('sel'));
  if(!SEL) return;
  const q = SEL.t==='c' ? `td.c[data-ri="${SEL.ri}"][data-yi="${SEL.yi}"]` : SEL.t==='r' ? `th.rowh[data-ri="${SEL.ri}"]` : SEL.t==='y' ? `th.yr[data-yi="${SEL.yi}"]` : '';
  const e = q && document.querySelector('#hm '+q); if(e) e.classList.add('sel');
}
function hl(ri, yi, on){
  document.querySelectorAll('#hm .hl').forEach(e=>e.classList.remove('hl'));
  if(!on) return;
  const th = document.querySelector(`#hm th.yr[data-yi="${yi}"]`); if(th) th.classList.add('hl');
  const rh = document.querySelector(`#hm th.rowh[data-ri="${ri}"]`); if(rh) rh.classList.add('hl');
}
function tipFor(r, yi){
  const c = r.cells[yi], y = YEARS[yi];
  const ids = c.p.map(m=>`${m}（第${D.Q[m].n}題）`).concat(c.s.map(m=>`(副) ${m}`));
  return `<span class="h">${r.short} · ${y}</span><br>` + (ids.length ? ids.join('<br>') + '<br><span style="opacity:.7">點一下看題目</span>' : '無');
}
function bindHeat(){
  const tip = $('tip'), hm = $('heat');
  hm.addEventListener('mousemove', e=>{
    const td = e.target.closest('td.c');
    if(!td){ tip.style.display='none'; hl(0,0,false); return; }
    const ri=+td.dataset.ri, yi=+td.dataset.yi;
    hl(ri, yi, true);
    tip.innerHTML = tipFor(D.rows[ri], yi);
    tip.style.display='block';
    const x = Math.min(e.clientX+14, window.innerWidth - tip.offsetWidth - 8);
    const y = e.clientY + 16 + tip.offsetHeight > window.innerHeight ? e.clientY - tip.offsetHeight - 10 : e.clientY + 16;
    tip.style.left = x+'px'; tip.style.top = y+'px';
  });
  hm.addEventListener('mouseleave', ()=>{ tip.style.display='none'; hl(0,0,false); });
  hm.addEventListener('click', e=>{
    const td = e.target.closest('td.c'), rh = e.target.closest('th.rowh[data-ri]'), yh = e.target.closest('th.yr[data-yi]');
    if(td && !td.classList.contains('empty')) showCell(+td.dataset.ri, +td.dataset.yi);
    else if(rh) showRow(+rh.dataset.ri);
    else if(yh) showYear(+yh.dataset.yi);
  });
  hm.addEventListener('keydown', e=>{
    if((e.key==='Enter'||e.key===' ') && e.target.matches('th[role=button]')){ e.preventDefault(); e.target.click(); }
  });
}

const TICK = ['⬜ 未寫','⚠️ 卡關','✅ 寫對'];
function setTick(b){ const g = LC.x(b.dataset.q); b.textContent = RP.label(b.dataset.q, TICK); b.dataset.g = g; b.setAttribute('aria-label', b.dataset.q+' 目前：'+b.textContent.replace(/^\S+\s*/,'')+'，按一下打卡'); }
function qItem(m, role){
  const q = D.Q[m];
  const idh = q.view ? `<a class="qid" href="problems-view/${m}.html" target="_blank">${m}</a>` : `<span class="qid">${m}</span>`;
  let h = `<li>${idh}<span class="b ${role==='p'?'b-p':'b-s'}">${role==='p'?'主考點':'副考點'}</span>`
        + `<span style="color:#78909c;font-size:.9em">第 ${q.n} 題</span>`;
  if(role==='s'){ const pr = D.rows.find(r=>r.id===q.p); if(pr) h += `<span style="color:#78909c;font-size:.85em">主＝${pr.short}</span>`; }
  if(role==='y'){
    const pr = D.rows[RI[q.p]];
    h = `<li>${idh}<span style="color:#607d8b;font-size:.9em">第 ${q.n} 題${q.pt?`・${q.pt} 分`:''}</span>`
      + (pr ? `<span class="b b-p">主 ${pr.short} ${esc(pr.name)}</span>` : '')
      + q.s.map(t=>`<span class="b b-s" title="${esc(D.rows[RI[t]].name)}">副 ${D.rows[RI[t]].short}</span>`).join('');
  }
  if(HAS) h += `<button type="button" class="tk" data-q="${m}"></button>`;
  if(q.view) h += `<a class="b b-t" style="text-decoration:none" href="problems-view/${m}.html" target="_blank">📄 解析</a>`;
  if(q.v) h += '<span class="b b-v">✓ 已驗證</span>';
  h += q.vid.map(v=>`<a class="b b-vid" href="${encodeURI(v[1])}" target="_blank" rel="noopener" title="${esc(v[0])}">🎬 解題影片</a>`).join('');
  if(q.pr) h += `<a class="b b-pr" href="${encodeURI(q.pr)}" target="_blank" title="考卷原題＋作答紙">🖨️ 練習卷</a>`;
  h += q.tags.map(t=>`<span class="b b-t">${esc(t)}</span>`).join('');
  if(!q.view) h += '<span style="font-size:.78em;color:#bdbdbd">（尚無 problems-view 頁）</span>';
  return h + '</li>';
}
let RET = null;   // 從頁面別處點進來時，關閉後回到原位
function openDetail(title, body){
  if($('detail').style.display!=='block') RET = scrollY;
  $('detail').innerHTML = `<h4><span>${title}</span><button class="x" onclick="closeDetail()" aria-label="關閉">✕</button></h4>${body}`;
  $('detail').style.display = 'block';
  $('detail').querySelectorAll('.tk').forEach(b=>{ setTick(b); b.onclick = ()=>RP.open(b, b.dataset.q, ()=>{ setTick(b); refresh(); }); });
  markSel();
  $('detail').scrollIntoView({behavior:'smooth', block:'nearest'});
}
function closeDetail(){ SEL=null; $('detail').style.display='none'; markSel(); if(RET!==null) scrollTo({top:RET, behavior:'smooth'}); RET=null; }
const PAPER = Object.keys(D.Q).reduce((o,m)=>{ (o[D.Q[m].y] = o[D.Q[m].y]||[]).push(m); return o; }, {});
function showYear(yi){
  SEL = {t:'y', yi};
  const y = YEARS[yi], v = PAPER[y], np = v.filter(m=>D.Q[m].pr).length;
  openDetail(`${y} 年（民國 ${y-1911} 年）整份考卷`,
    '<div class="go">' + (D.exam[y] ? `<a class="jump" href="${encodeURI(D.exam[y])}" target="_blank">🖨️ 考卷原檔 PDF（整份，模擬考用）</a>` : '')
    + `<span class="hint">${v.length} 題，其中 ${np} 題另有附作答紙的練習卷</span></div>`
    + '<ul class="ql">' + v.map(m=>qItem(m,'y')).join('') + '</ul>');
}
function showCell(ri, yi){
  SEL = {t:'c', ri, yi};
  const r = D.rows[ri], c = r.cells[yi];
  openDetail(`${r.short} ${esc(r.name)} · ${YEARS[yi]} 年`,
    '<ul class="ql">' + c.p.map(m=>qItem(m,'p')).join('') + c.s.map(m=>qItem(m,'s')).join('') + '</ul>'
    + `<div class="hint" style="margin-top:6px">點左側子項名稱可看這個子項 ${YEARS.length} 年的全部題目</div>`);
}
const LBL = {unit:'單元總覽',lecture:'講義',textbook:'教科書',flashcards:'閃卡',deck:'記憶片'};
function matTags(r){
  return Object.keys(LBL).map(m=> r.mat[m]
     ? r.mat[m].map((x,i,v)=>`<a class="tag t-y" href="${encodeURI(x[1])}" target="_blank" title="${LBL[m]}${x[0]?'：'+esc(x[0]):''}">${LBL[m]}${v.length>1?'①②③④⑤⑥'[i]:''}</a>`).join('')
     : m==='deck' ? '' : `<span class="tag t-n">${LBL[m]}</span>`).join('');
}
function showRow(ri){
  SEL = {t:'r', ri};
  const r = D.rows[ri];
  const P = r.cells.flatMap(c=>c.p), S = r.cells.flatMap(c=>c.s);
  const dr = DR[r.drift];
  let b = `<div style="font-size:.88em;margin-bottom:6px">主考點 <b>${r.p}</b> 題、副考點 <b>${r.s}</b> 題｜前半 ${r.early} → 後半 ${r.late}`
        + (dr[0] ? ` <span class="dr-${r.drift}">${dr[0]} ${dr[1]}</span>` : '') + `｜教材：${matTags(r)}</div>`;
  if(r.vids.length) b += '<div class="sub">🎬 單元講解影片</div><ul class="ql">'
      + r.vids.map(v=>`<li><a class="b b-vid" href="${encodeURI(v.href)}" target="_blank">▶ 播放</a>${esc(v.title)}</li>`).join('') + '</ul>';
  b += `<div class="sub">主考點（${P.length}）</div><ul class="ql">` + (P.map(m=>qItem(m,'p')).join('') || '<li>無</li>') + '</ul>';
  if(S.length) b += `<div class="sub">副考點（${S.length}）——這個子項是別題的工具</div><ul class="ql">` + S.map(m=>qItem(m,'s')).join('') + '</ul>';
  openDetail(`${r.short} ${esc(r.name)}`, b);
}
function setMode(m, btn){
  MODE = m;
  document.querySelectorAll('#modebtns .fbtn').forEach(b=>b.classList.remove('on'));
  btn.classList.add('on');
  drawHeat();
}
function setOrd(m, btn){
  ORD = m;
  document.querySelectorAll('#ordbtns .fbtn').forEach(b=>b.classList.toggle('on', b===btn));
  drawHeat();
}
/* 文字裡的子項代號：沒有單元總覽的開題目清單 */
document.addEventListener('click', e=>{
  const a = e.target.closest('[data-row]'); if(a){ e.preventDefault(); showRow(+a.dataset.row); return; }
  const b = e.target.closest('[data-dm]'); if(b) showDm(b.dataset.dm);
});
function showDm(k){
  SEL = null;
  const v = Object.keys(D.Q).filter(m=>D.Q[m].dm===k).reverse();
  openDetail(`${esc(D.axis)}：${esc(k)}（${v.length} 題，新→舊）`, '<ul class="ql">' + v.map(m=>qItem(m,'y')).join('') + '</ul>');
}

// ---------------- 我的進度與盲點雷達（只讀閃卡、公式默寫、考題打卡的既有紀錄）
const LV = {hot:['🚨','熱門而且未熟'], mid:['🟡','熱門，讀到一半'], ok:['✅','已熟'], low:['','不在熱門範圍']};
let PG = [];
function calcPG(){
  if(!HAS){ PG = []; return; }
  FC.migrate(D.rows.flatMap(r=>r.decks));
  PG = D.rows.map((r,i)=>{
    const all = r.cells.flatMap(c=>c.p), rq = all.filter(m=>R6.has(D.Q[m].y)), ids = rq.length ? rq : all;
    const x = LC.stat('', [], ids), f = UN.stat(r.id, r.must);
    const c = r.decks.reduce((o,d)=>{ const s = FC.stat(d.k, d.ids); ['n','seen','ok','due'].forEach(k=>o[k]+=s[k]); return o; }, {n:0,seen:0,ok:0,due:0});
    const mem = Math.max(f.n ? f.ok/f.n : -1, c.n ? c.ok/c.n : -1), part = [];
    if(x.xn) part.push(x.xok/x.xn);
    if(mem>=0) part.push(mem);
    const m = part.length ? sum(part)/part.length : null, hot = HOT.includes(i);
    return {x, f, c, m, r6:!!rq.length, any: x.xok+x.xbad+f.ok+f.bad+c.seen>0,
      lv: m!==null && m>=0.7 ? 'ok' : !hot ? 'low' : m>=0.3 ? 'mid' : 'hot'};
  });
}
const ulink = r => r.mat.unit ? `<a class="jump" href="${encodeURI(r.mat.unit[0][1])}" target="_blank">${r.short}</a>` : `<a class="jump" href="#s-heat" data-row="${RI[r.id]}">${r.short}</a>`;
function drawMe(){
  if(!HAS) return;
  const any = PG.some(p=>p.any), todo = HOT.filter(i=>PG[i].lv!=='ok');
  $('me').innerHTML = any
    ? `📍 <b>我的進度</b>：後半期最熱的 ${HOT.length} 個子項裡，還有 <b>${todo.length}</b> 個沒讀熟${todo.length ? '：'+todo.map(i=>ulink(D.rows[i])).join('、') : ''}。<a class="jump" href="#s-heat" data-radar="1">🚨 開盲點雷達</a>`
    : '📍 <b>我的進度</b>：這個瀏覽器還沒有紀錄。刷閃卡、在單元總覽標公式默寫，或在這頁點年份替考題打卡後，<a class="jump" href="#s-heat" data-radar="1">🚨 盲點雷達</a>會標出又熱門又還沒熟的子項。';
  $('me').querySelector('[data-radar]').onclick = ()=>setRadar(true);
}
function drawRadar(){
  $('radar').hidden = !RADAR;
  if(!RADAR) return;
  const v = D.rows.map((r,i)=>i).filter(i=>D.rows[i].late && PG[i].lv!=='ok')
    .map(i=>[i, D.rows[i].late/D.lateTotal*(1-(PG[i].m||0))]).sort((a,b)=>b[1]-a[1]||D.rows[a[0]].lateRank-D.rows[b[0]].lateRank).slice(0,5);
  $('radar').innerHTML = '<h4>🚨 接下來先讀這幾個（後半期佔比 × 還沒熟的比例）</h4>'
    + (v.length ? '<div class="tw" style="border:0;padding:0"><table><thead><tr><th>子項</th><th class="num">後半期佔比</th><th>我的熟度</th><th>紀錄</th><th>去讀</th></tr></thead><tbody>'
    + v.map(([i])=>{ const r=D.rows[i], p=PG[i], m=Math.round((p.m||0)*100);
      const rec = [p.x.xn?`${p.r6?'近 6 考年':'歷屆'}題寫對 ${p.x.xok}/${p.x.xn}${p.x.xbad?`，卡關 ${p.x.xbad}`:''}`:'', p.c.n?`閃卡秒答 ${p.c.ok}/${p.c.n}${p.c.due?`，到期 ${p.c.due}`:''}`:'', p.f.n?`必背公式 ${p.f.ok}/${p.f.n}${p.f.bad?`，待重背 ${p.f.bad}`:''}`:''].filter(Boolean).join('｜');
      return `<tr><td style="min-width:130px">${LV[p.lv][0]} <a class="jump" href="#s-heat" data-row="${i}">${r.short}</a> ${esc(r.name)}</td><td class="num">${Math.round(r.late/D.lateTotal*100)}%</td><td style="white-space:nowrap"><span class="meter"><i style="width:${m}%"></i></span>${m}%</td><td style="font-size:.9em;min-width:150px">${rec}</td><td style="min-width:120px">${matTags(r)}</td></tr>`; }).join('')
    + '</tbody></table></div>' : '<p>後半期考過的子項都已讀熟。</p>')
    + `<p>熟度＝「考題寫對的比例」與「記憶的比例」平均；記憶取閃卡秒答、必背公式默寫正確兩者較高的一個，只用其中一種也不吃虧。考題算近 6 考年的主考點題，沒有就算歷屆。70% 以上算已熟，30% 以下算未熟；熱門＝後半期題數累計到七成的 ${HOT.length} 個子項。</p>`
    + '<p>紀錄只存在這個瀏覽器，和講義、閃卡、單元總覽共用同一份；換裝置用<a class="jump" href="../start.html#backup">起點頁的「💾 進度備份」</a>。</p>';
}
function setRadar(on){
  RADAR = on;
  $('rdbtn').classList.toggle('on', on); $('rdbtn').setAttribute('aria-pressed', on);
  calcPG(); drawHeat(); drawRadar(); drawMe();
}
function refresh(){ if(!HAS) return; calcPG(); drawMe(); if(RADAR){ drawHeat(); drawRadar(); } drawSim(); }

// ---------------- 覆蓋率模擬器：拿歷屆考卷回推，不是預測
let PICK = new Set(), STRICT = false;
const H0 = location.hash;
const hitQ = (m,S) => { const q = D.Q[m]; return S.has(RI[q.p]) && (!STRICT || q.s.every(t=>S.has(RI[t]))); };
const PRE = {two: ()=>byLate.slice(0,3), seventy: ()=>HOT, warm: ()=>byLate, mine: ()=>PG.flatMap((p,i)=>p.lv==='ok'?[i]:[]), none: ()=>[]};
function setPick(ix, save){ PICK = new Set(ix); document.querySelectorAll('.picks input').forEach(c=>c.checked = PICK.has(+c.value)); drawSim(save!==false); }
function drawPicks(){
  const ix = [...byLate, ...D.rows.map((r,i)=>i).filter(i=>D.rows[i].p && !D.rows[i].late)];
  $('picks').innerHTML = ix.map(i=>{ const r = D.rows[i]; return `<label><input type="checkbox" value="${i}"><span><b>${r.short}</b> ${esc(r.name)}</span><small>後半 ${r.late} 題</small></label>`; }).join('');
  $('picks').onchange = e=>{ const i = +e.target.value; e.target.checked ? PICK.add(i) : PICK.delete(i); drawSim(true); };
  $('strict').onchange = e=>{ STRICT = e.target.checked; drawSim(); };
}
/* 同樣挑 k 個，但每年只看考前 12 個考年的題數來挑：不偷看答案的命中數 */
function walk(k){
  return D.recent6.map(y=>{ const yi = YEARS.indexOf(y), cnt = D.rows.map((r,i)=>[i, sum(r.cells.slice(Math.max(0,yi-12), yi).map(c=>c.p.length)), sum(r.cells.slice(0,yi).map(c=>c.p.length))]);
    const S = new Set(cnt.sort((a,b)=>b[1]-a[1]||b[2]-a[2]).slice(0,k).map(c=>c[0]));
    return PAPER[y].filter(m=>hitQ(m,S)).length; });
}
function drawSim(save){
  const per = YEARS.map(y=>{ const v = PAPER[y], h = v.filter(m=>hitQ(m,PICK)); return {y, n:v.length, h:h.length, pt:sum(h.map(m=>D.Q[m].pt||0)), v}; });
  const f1 = v => (Math.round(v*10)/10).toFixed(1), avg = (ys,k) => sum(per.filter(p=>ys.includes(p.y)).map(p=>p[k]))/ys.length;
  const pts = D.pts ? ys => `，配分 ${Math.round(avg(ys,'pt'))} 分` : ()=>'';
  const rs = [...PICK].map(i=>D.rows[i]), k = PICK.size;
  if(!k){ $('simout').innerHTML = '<p>先勾選子項，或按上面的預設組合。</p>'; }
  else {
    const mn = Math.min(...per.map(p=>p.h)), bad = per.filter(p=>p.h===mn).map(p=>p.y).reverse();
    const qs = new Set(rs.flatMap(r=>r.cells.flatMap(c=>c.p))), w = walk(k);
    const cards = sum(rs.flatMap(r=>r.decks.map(d=>d.ids.length)));
    const kit = [[rs.filter(r=>r.mat.lecture).length,'份講義'],[sum(rs.map(r=>(r.mat.textbook||[]).length)),'冊教科書'],[cards,'張閃卡'],[sum(rs.map(r=>r.vids.length)),'支單元影片'],[[...qs].filter(m=>D.Q[m].vid.length).length,'題有解題影片'],[[...qs].filter(m=>D.Q[m].pr).length,'題有練習卷']].filter(x=>x[0]);
    $('simout').innerHTML = `<div class="simk"><div><b>${f1(avg(D.recent6,'h'))} <small>／ ${f1(avg(D.recent6,'n'))} 題</small></b>近 6 考年平均每卷命中${pts(D.recent6)}${STRICT?'（從嚴）':`。副考點也要在範圍內的話剩 ${f1(sum(D.recent6.map(y=>PAPER[y].filter(m=>PICK.has(RI[D.Q[m].p])&&D.Q[m].s.every(t=>PICK.has(RI[t]))).length))/D.recent6.length)} 題`}</div>`
      + `<div><b>${mn} <small>題</small></b>最慘的一年：${bad.slice(0,4).join('、')}${bad.length>4?` 等 ${bad.length} 年`:''}</div>`
      + `<div><b>${k} <small>個子項</small></b>${kit.map(x=>x[0]+' '+x[1]).join('、')}</div></div>`
      + '<div class="yrs" aria-label="每年命中題數">' + per.map((p,i)=>`<button type="button" data-yi="${i}" title="${p.y} 年命中 ${p.h}/${p.n} 題${D.pts?`，配分 ${p.pt} 分`:''}，點一下看考卷" aria-label="${p.y} 年命中 ${p.h}/${p.n} 題">${'<i></i>'.repeat(p.n-p.h)}${'<i class="on"></i>'.repeat(p.h)}${String(p.y).slice(2)}</button>`).join('') + '</div>'
      + `<p>一格一題，藍色是命中。後半期平均 ${f1(avg(D.late,'h'))} 題${pts(D.late)}；全部 ${N} 年平均 ${f1(avg(YEARS,'h'))} 題${pts(YEARS)}。</p>`
      + (D.pts ? '<p>⚠️ 配分是<b>上限</b>：命中的題每題都拿滿分才有這個分數，要及格得預留失分。</p>' : '')
      + `<p>⚠️ 這是拿已經知道的考卷回推，數字偏樂觀。同樣挑 ${k} 個、但每年只用考前 12 年的資料挑「題數最多的」，近 6 考年平均命中 <b>${f1(sum(w)/w.length)}</b> 題，最少 ${Math.min(...w)} 題。</p>`
      + '<h4 style="margin-top:12px">開始讀</h4>' + rs.sort((a,b)=>(a.lateRank||99)-(b.lateRank||99)).map(r=>`<div style="font-size:.88em;margin:4px 0">${ulink(r)} ${esc(r.name)}　${matTags(r)}</div>`).join('');
    $('simout').querySelectorAll('[data-yi]').forEach(b=>b.onclick=()=>showYear(+b.dataset.yi));
  }
  if(save===true) try{ history.replaceState(null, '', k ? '#sim='+rs.map(r=>r.short).join(',') : location.pathname+location.search); }catch(e){}
}

// ---------------- 排名表（可排序）
const COLS = [
  {k:'rank',  h:'#', f:r=>r.rank||99, num:1, def:'asc'},
  {k:'id',    h:'子項', f:r=>r.id, def:'asc'},
  {k:'p',     h:'主', f:r=>r.p, num:1},
  {k:'bar',   h:'主＋副題量'},
  {k:'s',     h:'副', f:r=>r.s, num:1},
  {k:'share', h:'佔全科', f:r=>r.share, num:1},
  {k:'drift', h:'前→後半', f:r=>r.late-r.early, num:1},
  {k:'lateRank', h:'後半<br>排名', f:r=>r.lateRank||99, num:1, def:'asc'},
  {k:'hit',   h:'出現<br>年數', f:r=>r.hit, num:1},
  {k:'gap',   h:'最長<br>空窗', f:r=>r.gap, num:1},
  {k:'cur',   h:'目前<br>空窗', f:r=>r.cur===null?99:r.cur, num:1},
  {k:'last',  h:'最後<br>出現', f:r=>r.last||0, num:1},
  {k:'r6',    h:'', f:r=>r.r6q, num:1},
  {k:'pos',   h:'常見題號位置'},
  {k:'mat',   h:'現有教材', f:r=>Object.keys(r.mat).length + r.vids.length/100},
];
let SORT = {k:'rank', dir:'asc'};
function drawRank(){
  COLS.find(c=>c.k==='r6').h = `近 ${D.recent6.length}<br>考年`;
  const maxA = Math.max(1, ...D.rows.map(r=>r.p+r.s));
  const col = COLS.find(c=>c.k===SORT.k);
  const sorted = [...D.rows].sort((a,b)=>{
    const x = col.f(a), y = col.f(b);
    const d = (x<y?-1:x>y?1:0) * (SORT.dir==='asc'?1:-1);
    return d || ((a.rank||99)-(b.rank||99));
  });
  let h = '<table><thead><tr>' + COLS.map(c=>{
    const cls = [c.num?'num':'', c.f?'sk':'', SORT.k===c.k?SORT.dir:''].filter(Boolean).join(' ');
    return `<th class="${cls}"${c.f?` data-k="${c.k}"`:''}>${c.h}</th>`;
  }).join('') + '</tr></thead><tbody>';
  sorted.forEach(r=>{
    const ri = D.rows.indexOf(r);
    const w = r.p/maxA*150, w2 = r.s/maxA*150;
    const pos = Object.entries(r.pos).map(([k,v])=>`第${k}題×${v}`).join('、') || '—';
    const nm = r.mat.unit
        ? `<a href="${encodeURI(r.mat.unit[0][1])}" target="_blank" style="color:var(--ac);text-decoration:none"><b>${r.short}</b> ${esc(r.name)}</a>`
        : `<b>${r.short}</b> ${esc(r.name)}`;
    const dr = DR[r.drift];
    const nv = r.vids.length + r.qvids;
    const vt = nv ? `<button class="tag t-v" onclick="showRow(${ri})" title="單元影片 ${r.vids.length} 支、題目解題影片 ${r.qvids} 支">🎬 影片 ${nv}</button>` : '';
    h += `<tr class="${r.p===0?'zero':''}${r.drift==='frozen'?' frozen':''}"><td class="num">${r.p? (r.rank||'') : '—'}</td>`
      + `<td>${nm}</td><td class="num"><b>${r.p}</b></td>`
      + `<td><span class="bar" style="width:${w}px"></span><span class="bar2" style="width:${w2}px"></span></td>`
      + `<td class="num">${r.s}</td><td class="num">${r.share}%</td>`
      + `<td class="num">${r.early} → ${r.late}<br><span class="dr-${r.drift}" style="font-size:.85em">${dr[0]} ${dr[1]}</span></td>`
      + `<td class="num">${r.lateRank||'—'}${r.lateRank && r.rank && r.rank - r.lateRank >= 3 ? ' <span class="dr-up">↑</span>' : ''}</td>`
      + `<td class="num">${r.hit}/${YEARS.length}</td>`
      + `<td class="num">${r.gap?`${r.gap} 年<br><span style="font-size:.82em;color:#90a4ae">${r.gapSpan[0]}–${r.gapSpan[1]}</span>`:'—'}</td>`
      + `<td class="num">${r.cur===null?'—':r.cur?`${r.cur} 年`:'0'}${r.due?`<br><span class="due" title="以前最長隔 ${r.past} 年">🔔 久未出</span>`:r.drift==='frozen'?'<br><span class="dr-frozen" style="font-size:.85em">❄ 冷凍</span>':''}</td>`
      + `<td class="num">${r.last||'—'}</td>`
      + `<td class="num">${r.r6h}/${D.recent6.length}<br><span style="font-size:.82em;color:#90a4ae">${r.r6q} 題</span></td>`
      + `<td style="font-size:.82em;color:#78909c">${pos}</td><td>${matTags(r)}${vt}</td></tr>`;
  });
  h += '</tbody></table>';
  $('rank').innerHTML = h;
  document.querySelectorAll('#rank th.sk').forEach(th=>th.onclick=()=>{
    const k = th.dataset.k, c = COLS.find(x=>x.k===k);
    SORT = SORT.k===k ? {k, dir: SORT.dir==='asc'?'desc':'asc'} : {k, dir: c.def||'desc'};
    drawRank();
  });
}
calcPG(); drawHeat(); bindHeat(); drawRank(); drawMe(); drawPicks();
if(!HAS) document.querySelectorAll('[data-prog]').forEach(e=>e.hidden = true);
$('heat').scrollLeft = 99999;   // 窄螢幕先看最近的年份
(()=>{ const m = /^#sim=(.+)$/.exec(location.hash), S = m ? decodeURIComponent(m[1]).split(',') : null;
  setPick(S ? D.rows.flatMap((r,i)=>S.includes(r.short)&&r.p?[i]:[]) : PRE.seventy(), false);
  if(S) $('s-sim').scrollIntoView();
  if(H0==='#radar' && HAS){ setRadar(true); $('s-heat').scrollIntoView(); } })();
addEventListener('storage', refresh); addEventListener('pageshow', e=>{ if(e.persisted) refresh(); });
</script>"""


def build_html(subject, subj_name, A, today, script_rel, exams, axis, points, bt):
    rows, years, N = A["rows"], A["years"], A["total"]
    ordered, late_order = A["ordered"], A["lateOrder"]
    E, L = A["early"], A["late"]
    eT, lT = A["earlyTotal"], A["lateTotal"]
    by_id = {r["id"]: r for r in rows}
    appeared = sum(1 for r in rows if r["p"] > 0)
    top = ordered[0] if ordered else (None, 0)
    topN = lambda n: [k for k, _ in ordered[:n]]
    sumN = lambda n: sum(v for _, v in ordered[:n])
    pct = lambda a, b: round(a / b * 100, 1) if b else 0
    span = lambda ys: f"{ys[0]}–{ys[-1]}"
    zero = [r for r in rows if r["p"] == 0]
    frozen = [r for r in rows if r["drift"] == "frozen"]
    rising = sorted([r for r in rows if r["drift"] in ("up", "new")], key=lambda r: -(r["late"] - r["early"]))
    falling = sorted([r for r in rows if r["drift"] == "down"], key=lambda r: (r["late"] - r["early"]))
    tools = sorted([r for r in rows if r["s"] > r["p"]], key=lambda r: -r["s"])[:4]
    under = [r for r in rows if r["rank"] and r["lateRank"] and r["rank"] - r["lateRank"] >= 3
             and r["late"] >= max(3, lT * 0.08)]
    r6_order = sorted([r for r in rows if r["r6q"]], key=lambda r: (-r["r6q"], -r["r6h"]))
    r6T = sum(r["r6q"] for r in rows)
    idx = {r["id"]: i for i, r in enumerate(rows)}

    def ln(r):   # 子項代號 → 單元總覽；沒有單元總覽就在本頁開題目清單，不留死連結
        if r["mat"].get("unit"):
            return f'<a class="jump" href="{r["mat"]["unit"][0][1]}" target="_blank">{r["short"]}</a>'
        return f'<a class="jump" href="#s-heat" data-row="{idx[r["id"]]}">{r["short"]}</a>'

    nm = lambda r: f'{ln(r)} {r["name"]}'

    # ---- 重點觀察（全部由資料生成）----
    ins = []
    for r in under:
        ins.append(f'<div class="ins">🔥 <b class="k">全期排名低估了 {r["short"]}</b>：{nm(r)} {len(years)} 年總數只排第 {r["rank"]}，'
                   f'但後半期（{span(L)}）以 {r["late"]} 題排第 <b>{r["lateRank"]}</b>——前半期 {r["early"]} 題、後半期 {r["late"]} 題。'
                   f'只看總排名會把它排得太後面。</div>')
    for r in rising:
        if r in under:
            continue
        ins.append(f'<div class="ins">▲ <b class="k">{r["short"]} 升溫</b>：{nm(r)} 前半期 {r["early"]} 題 → 後半期 {r["late"]} 題，'
                   f'近 {len(A["recent6"])} 考年出現 {r["r6h"]} 年、共 {r["r6q"]} 題。</div>')
    for r in frozen:
        s_note = (f'但仍以<b>副考點</b>出現在 {"、".join(map(str, r["lateSYears"]))}——它變成別題的第一步，'
                  f'觀念要懂、不必專門練。' if r["lateS"] else '後半期連副考點都沒有。')
        ins.append(f'<div class="ins cold">❄ <b class="k">{r["short"]} 冷凍</b>：{nm(r)} 最後一次當主考點是 {r["last"]} 年，'
                   f'後半期（{span(L)}）0 題；{s_note}</div>')
    for r in falling:
        ins.append(f'<div class="ins cold">▼ <b class="k">{r["short"]} 退燒</b>：{nm(r)} 前半期 {r["early"]} 題 → 後半期 {r["late"]} 題。</div>')
    due = sorted([r for r in rows if r["due"]], key=lambda r: -r["cur"])
    if due:
        ins.append('<div class="ins">🔔 <b class="k">常考、久未出</b>：'
                   + "、".join(f'{nm(r)}（{r["hit"]} 個考年考過，已 {r["cur"]} 年沒當主考點，以前最長隔 {r["past"]} 年）' for r in due)
                   + '。' + (f'別把它當成「今年該出了」：五科回測 {bt[0]} 次，久未出的子項隔年出現 {bt[1]}%，同一批子項平常是 {bt[2]}%，沒有比較高。意思是<b>基本題要會，不必加碼</b>。'
                             if bt and bt[1] <= bt[2] else
                             f'五科回測 {bt[0]} 次，久未出的子項隔年出現 {bt[1]}%，同一批子項平常是 {bt[2]}%。' if bt else '') + '</div>')
    ins_html = '<div class="insight">' + "".join(ins) + '</div>' if ins else ""

    # ---- 單元權重列 ----
    ur = ""
    palette = ["#1565c0", "#42a5f5", "#90caf9", "#bbdefb", "#e3f2fd"]
    for uid, name in A["unames"].items():
        t = A["unitTot"].get(uid, 0)
        ue, ul = A["unitEarly"].get(uid, 0), A["unitLate"].get(uid, 0)
        its = A["unitItems"].get(uid, [])
        segs = "".join(f'<span title="{r["short"]} {r["name"]}：{r["p"]} 題" style="width:{pct(r["p"], N)}%;background:{palette[i % len(palette)]}"></span>'
                       for i, r in enumerate(its))
        ur += (f'<tr><td><b>{uid}</b> {name}</td><td class="num">{t}</td><td class="num">{pct(t, N)}%</td>'
               f'<td class="num">{pct(ue, eT)}% → <b>{pct(ul, lT)}%</b></td>'
               f'<td><div class="ubar">{segs}</div></td>'
               f'<td style="font-size:.85em">{"、".join(ln(r) + " " + r["name"] + "（" + str(r["p"]) + "）" for r in its)}</td></tr>\n')
    tot_sorted = sorted(A["unitTot"].items(), key=lambda kv: -kv[1])
    if len(tot_sorted) >= 2 and tot_sorted[-1][1] > 0:
        hi, lo = tot_sorted[0], tot_sorted[-1]
        unit_note = (f'📌 換算成投資：最重的 <b>{hi[0]}</b>（{hi[1]} 題）是最輕的 <b>{lo[0]}</b>（{lo[1]} 題）的 '
                     f'<b>{round(hi[1] / lo[1], 1)} 倍</b>。')
    else:
        unit_note = "📌 各單元題數分布請見上表。"
    moved = sorted(A["unames"], key=lambda u: -abs(pct(A["unitLate"].get(u, 0), lT) - pct(A["unitEarly"].get(u, 0), eT)))
    if moved:
        u = moved[0]
        a, b = pct(A["unitEarly"].get(u, 0), eT), pct(A["unitLate"].get(u, 0), lT)
        if abs(b - a) >= 5:
            unit_note += f'　變動最大的是 <b>{u}</b>：佔比從前半期 {a}% {"升" if b > a else "降"}到後半期 {b}%。'
    if zero:
        unit_note += f'　另外 <b>{"、".join(r["short"] for r in zero)}</b> {len(years)} 個考年 0 題。'

    # ---- 讀書順序表（全部由資料生成）----
    chain = lambda ids: " → ".join(ln(by_id[i]) for i in ids)
    n5 = min(5, len(ordered))
    full5 = sum(1 for i in topN(n5) if FULL <= set(by_id[i]["mat"]))
    late3 = late_order[:3]
    late3_sum = sum(r["late"] for r in late3)
    read = ""
    if ordered:
        read += (f'<tr><td><b>時間充裕，要拿高分</b></td><td>{chain(topN(n5))}</td>'
                 f'<td>全期前 {n5} 名，合計 {sumN(n5)} 題、佔 {pct(sumN(n5), N)}%'
                 f'{f"；其中 {full5} 個的單元總覽、講義、教科書、閃卡都已備齊" if full5 else ""}。</td></tr>\n')
    if late3:
        read += (f'<tr><td><b>只剩一個月</b></td><td>'
                 + "、".join(f'{ln(r)}（後半 {r["late"]} 題）' for r in late3) + '</td>'
                 f'<td>改用<b>後半期</b>（{span(L)}）排名：三者合計 {late3_sum}／{lT} 題、佔 {pct(late3_sum, lT)}%。'
                 f'比全期前三名更貼近現在的出題口味。</td></tr>\n')
    if tools:
        read += ('<tr><td><b>想補「每題都用得到」的基本功</b></td><td>'
                 + "、".join(f'{ln(r)}（主 {r["p"]}／副 {r["s"]}）' for r in tools) + '</td>'
                 '<td>副考點多於主考點——切到「主＋副」模式這幾列會變深，是別題的入口。</td></tr>\n')
    if r6_order:
        top2 = r6_order[:2]
        read += (f'<tr><td><b>想跟上近年走向</b></td><td>'
                 + "、".join(f'{ln(r)}（{r["r6q"]} 題／{r["r6h"]} 年）' for r in r6_order[:3]) + '</td>'
                 f'<td>近 {len(A["recent6"])} 考年（{span(A["recent6"])}）共 {r6T} 題，'
                 f'前兩名就佔 {sum(r["r6q"] for r in top2)} 題（{pct(sum(r["r6q"] for r in top2), r6T)}%）。'
                 f'看熱圖黃框那 {len(A["recent6"])} 欄可驗證。</td></tr>\n')
    if zero:
        read += (f'<tr><td><b>可以跳過</b></td><td>{"、".join(ln(r) for r in zero)}</td>'
                 f'<td>{len(years)} 年 0 題主考點。</td></tr>\n')
    if frozen:
        read += (f'<tr><td><b>放到最後（不是跳過）</b></td><td>'
                 + "、".join(f'{ln(r)}（最後 {r["last"]}）' for r in frozen) + '</td>'
                 f'<td>後半期 0 題主考點。'
                 + "".join(f'{r["short"]} 仍有 {r["lateS"]} 次副考點，觀念不能丟；' for r in frozen if r["lateS"])
                 + '時間不夠時最先砍的就是這幾個。</td></tr>\n')
    if not zero and not frozen:
        read += ('<tr><td><b>想知道哪些可以不讀</b></td><td>（無）</td>'
                 '<td>每個子項在後半期都還當過主考點，沒有可以整段跳過的。</td></tr>\n')

    # ---- 設計法／題型走向 ----
    dm_html = dm_nav = ""
    if axis:
        name, vals, notes = axis
        qs = list(A["Q"].values())
        cnt = lambda v, ys: sum(1 for q in qs if q["dm"] == v and q["y"] in ys)
        nq = lambda ys: sum(1 for q in qs if q["y"] in ys)
        R6 = A["recent6"]
        body, move = "", []
        for v in vals:
            e, l, s = cnt(v, E), cnt(v, L), cnt(v, R6)
            pe, pl = pct(e, nq(E)), pct(l, nq(L))
            move.append((pl - pe, v, pe, pl))
            body += (f'<tr><td><button type="button" class="dmb" data-dm="{v}">{v}</button></td><td class="num">{e} 題<br>{pe}%</td><td class="num"><b>{l} 題<br>{pl}%</b></td>'
                     f'<td class="num">{s} 題<br>{pct(s, nq(R6))}%</td><td style="min-width:140px"><span class="mb e" style="width:{pe}%"></span><span class="mb" style="width:{pl}%"></span></td></tr>\n')
        d, v, pe, pl = max(move, key=lambda x: abs(x[0]))
        small = len(vals) > 4
        dm_note = (f'變動最大的是「{v}」：佔比從前半期 {pe}% {"升" if d > 0 else "降"}到後半期 {pl}%。' if abs(d) >= 5
                   else '前後半期的佔比變動都不到 5 個百分點，沒有明顯走向。')
        if small:
            dm_note += '題數只有個位數的列，差一兩題就會讓百分比跳動，看題數比看百分比可靠。'
        dm_nav = f'<a href="#s-dm">{name}走向</a>'
        dm_html = f"""
<h3 id="s-dm">{name}走向</h3>
<div class="tw">
<table>
<thead><tr><th>{name}</th><th class="num">前半 {span(E)}</th><th class="num">後半 {span(L)}</th><th class="num">近 {len(R6)} 考年</th><th>前半（淺）／後半（深）佔比</th></tr></thead>
<tbody>
{body}</tbody>
</table>
</div>
<div class="note">📌 {dm_note}點名稱可列出那些題目。<br>分類取自題庫索引的 <code>designMethod</code>。{notes}</div>
"""

    col_note = (f'每一欄一定剛好 {A["perYear"]} 題，所以某年某子項考了 2 題，就代表那年別的子項被擠掉了。'
                if A["uniform"] else '最下方「每年合計」就是該年題數，可以直接讀出各子項之間的排擠關係。')
    year_desc = (f'{len(years)} 個考年 × 每年 {A["perYear"]} 題 = {N} 題'
                 if A["uniform"] else f'{len(years)} 個考年、共 {N} 題')
    kpi4 = "／".join(str(A["unitTot"].get(u, 0)) for u in A["unames"])
    kpi4l = "／".join(u.split("-")[-1] for u in A["unames"]) + " 各單元題數"
    hot = late_order[0] if late_order else None

    orphan_html = ""
    if A["orphan"]:
        orphan_html = ('<div class="role" style="background:#ffebee;border-color:#ef9a9a;border-left-color:#c62828">'
                       '⚠️ <b>資料異常</b>：索引裡有 taxonomy 找不到的 <code>primaryTopicId</code>：'
                       + "、".join(f"<code>{k}</code>×{v}" for k, v in A["orphan"].items())
                       + '。這些題目<b>沒有</b>畫進熱圖——請先修正 <code>question_index.json</code> 或 '
                         '<code>syllabus_taxonomy.json</code>。</div>')

    data_json = json.dumps({
        "years": years, "recent6": A["recent6"], "early": E, "late": L,
        "earlyTotal": eT, "lateTotal": lT, "rows": rows, "Q": A["Q"],
        "maxP": A["maxP"], "maxA": A["maxA"], "exam": exams, "pts": bool(points), "axis": axis[0] if axis else "",
    }, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

    return f"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{subject} 全科出題頻率熱圖｜{subj_name}</title>
{CSS}
</head>
<body>
<style>@media print{{#start-backlink{{display:none}}}}</style><div id="start-backlink" style="font:14px/1.6 'Noto Sans TC',system-ui,sans-serif;padding:8px 16px;background:#2f4a5e;color:#fff"><a href="../start.html" style="color:#fff;text-decoration:none">← 從這裡開始（{subject} 學習路徑）</a></div>
<header>
<h1>{subject} {subj_name} — 全科出題頻率熱圖</h1>
<p>{span(years)}，{year_desc}｜資料來源：raw/json/question_index.json｜更新日期 {today}</p>
</header>
<nav>
<a href="#s-sum">出題概況</a><a href="#s-heat">頻率熱圖</a><a href="#s-sim">🎯 覆蓋率模擬器</a><a href="#s-rank">排名總表</a><a href="#s-unit">各單元的權重</a>{dm_nav}<a href="#s-read">讀書順序</a>
</nav>
<main>

{orphan_html}
<div class="role">
📊 <b>這張表只回答一件事：整科該從哪裡開始讀。</b>
它把 {N} 題逐題攤在「{len(rows)} 個子項 × {len(years)} 個考年」的格子上，
並把考年切成前半（{span(E)}）與後半（{span(L)}）比較，讓你同時看到「誰一直重要」與「誰最近才重要」。
各子項的細節（考點結構、公式給／背、逐題要背哪幾條）看該子項的 <code>unit-{subject}-Un-m.html</code> 單元總覽頁。<br>
本頁由 <code>python {script_rel}</code> 從題庫自動產生；題庫或教材更新後重跑即可，請勿手改。
</div>

<h3 id="s-sum">出題概況</h3>
<div class="kpis">
<div class="kpi"><div class="n">{N}</div><div class="l">總題數（{year_desc}）</div></div>
<div class="kpi"><div class="n">{appeared}/{len(rows)}</div><div class="l">曾當過主考點的子項</div></div>
<div class="kpi"><div class="n">{top[1]}</div><div class="l">全期第一 {by_id[top[0]]["short"] if top[0] else "—"} 的題數（佔 {pct(top[1], N)}%）</div></div>
<div class="kpi hot"><div class="n">{hot["late"] if hot else 0}</div><div class="l">後半期第一 {hot["short"] if hot else "—"} 的題數（佔後半 {pct(hot["late"], lT) if hot else 0}%）</div></div>
<div class="kpi"><div class="n">{kpi4}</div><div class="l">{kpi4l}</div></div>
<div class="kpi hot"><div class="n">{pct(late3_sum, lT)}%</div><div class="l">後半期前三名（{"、".join(r["short"] for r in late3)}）合計佔比</div></div>
</div>
<div class="me" id="me" data-prog></div>
{ins_html}

<h3 id="s-heat">頻率熱圖</h3>
<div class="btns" id="modebtns">
  <button class="fbtn on" onclick="setMode('p',this)">只看主考點</button>
  <button class="fbtn" onclick="setMode('a',this)">主考點 ＋ 副考點</button>
</div>
<div class="btns" id="ordbtns">
  <button class="fbtn on" onclick="setOrd('syl',this)">依大綱順序</button>
  <button class="fbtn" onclick="setOrd('late',this)">🔥 依後半期熱度</button>
  <button class="fbtn" onclick="setOrd('r6',this)">📅 依近 {len(A["recent6"])} 考年熱度</button>
  <button class="fbtn" id="rdbtn" data-prog aria-pressed="false" onclick="setRadar(!RADAR)">🚨 盲點雷達</button>
</div>
<div class="btns" style="margin-top:0">
  <span class="hint">👆 點年份看整份考卷；點格子看該年題目；點子項名稱看它 {len(years)} 年的全部題目、影片與教材</span>
</div>
<div class="tw" id="heat"></div>
<div class="legend" id="lg"></div>
<div id="radar" hidden></div>
<div id="detail"></div>
<div id="tip"></div>
<div class="note">
📌 <b>看熱圖的四個切入點</b>：
① <b>橫著看</b>——有連續空白就是空窗年段。
② <b>直著看</b>——{col_note}
③ <b>左右比</b>——粗灰線左邊是前半期、右邊是後半期；子項名稱旁的 ▲／❄ 就是比較結果。
④ <b>切到「主＋副」</b>——整列變深的是「工具型子項」：很少單獨成題，卻是別題的第一步。
</div>

<h3 id="s-sim">🎯 覆蓋率模擬器：只讀這幾個，遇到歷屆考卷能寫幾題？</h3>
<div id="sim">
<div class="btns" style="margin-top:0">
  <button class="fbtn" onclick="setPick(PRE.two())">⚡ 只剩兩週（後半期前 3）</button>
  <button class="fbtn" onclick="setPick(PRE.seventy())">🎯 覆蓋後半期七成</button>
  <button class="fbtn" onclick="setPick(PRE.warm())">📚 排除冷凍</button>
  <button class="fbtn" data-prog onclick="setPick(PRE.mine())">✅ 我已讀熟的</button>
  <button class="fbtn" onclick="setPick([])">清空</button>
</div>
<div class="picks" id="picks"></div>
<label style="font-size:.86em"><input type="checkbox" id="strict"> 從嚴：副考點也都在勾選範圍內才算命中</label>
<div id="simout" role="status"></div>
</div>

<h3 id="s-rank">排名總表</h3>
<div class="hint" style="margin-bottom:6px">點欄位名稱可排序（例如點「後半排名」看現在的強弱順序）</div>
<div class="tw" id="rank"></div>
<div class="note">
藍色＝主考點題數，橘色＝副考點題數。「前→後半」是 {span(E)} 與 {span(L)} 的主考點數比較：
差 3 題以上算升溫／退燒，後半期 0 題算冷凍。「後半排名」旁的 ↑ 代表比全期排名前進 3 名以上。
「目前空窗」是到 {years[-1]} 年為止連續幾個考年沒當主考點；平均四年內至少考一次、卻已空 3 年以上的標 🔔 久未出（常考但最近沒考），後半期完全沒考的標 ❄ 冷凍，兩者不重疊。
「常見題號位置」看得出這個子項是短題還是壓軸長計算題。「現有教材」綠色可點、灰色尚未製作；🎬 點開看影片清單。
</div>

<h3 id="s-unit">各單元的權重</h3>
<div class="tw">
<table>
<thead><tr><th>單元</th><th class="num">主考點題數</th><th class="num">佔全科</th><th class="num">前半 → 後半佔比</th><th>子項組成</th><th>包含的子項（題數）</th></tr></thead>
<tbody>
{ur}</tbody>
</table>
</div>
<div class="note">{unit_note}</div>
{dm_html}
<h3 id="s-read">怎麼用這張表排讀書順序</h3>
<div class="tw">
<table>
<thead><tr><th>如果你…</th><th>先讀哪幾個子項</th><th>理由（可從熱圖直接驗證）</th></tr></thead>
<tbody>
{read}</tbody>
</table>
</div>
<div class="note">
📌 <b>一句話</b>：這張表告訴你「該讀哪裡」，<code>unit-{subject}-Un-m.html</code> 告訴你「那裡該先練哪幾題、哪些公式非背不可」。<br>
⚠️ <b>使用提醒</b>：頻率高不等於一定會再考，冷凍也不等於不會回來——這張表的用途是<b>分配時間</b>，不是預測考題。
押題請看各子項單元總覽頁的「命題風險排序」。
</div>

</main>
<footer>{subject} 全科出題頻率熱圖｜已人工驗證的解析 {A["nVerified"]}/{N} 題｜exam-wiki-{subject}｜統計基準 raw/json/question_index.json（{N} 題／{len(years)} 考年）｜產生器 <code>{script_rel}</code></footer>
{JS.replace('__STORE__', store_js()).replace('__DATA__', data_json)}
</body>
</html>
"""


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--subject", help="科目代碼（SS/RC/SA/SD/SM/MM）。不給就從 moduleId 自動偵測")
    ap.add_argument("--index", default="raw/json/question_index.json")
    ap.add_argument("--taxonomy", default="raw/json/syllabus_taxonomy.json")
    ap.add_argument("--study-dir", default="study")
    ap.add_argument("--video-dir", default="解題過程影片")
    ap.add_argument("--out", help="輸出路徑，預設 <study-dir>/frequency-XX.html")
    ap.add_argument("--date", help="頁面上的更新日期，預設今天")
    ap.add_argument("--check", action="store_true", help="只跑對帳與摘要，不寫檔")
    a = ap.parse_args()
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

    for p in (a.index, a.taxonomy):
        if not os.path.exists(p):
            sys.exit(f"錯誤：找不到 {p}。請在知識庫根目錄執行，或用 --index / --taxonomy 指定。")

    qs = load_index(a.index)
    subject = a.subject or detect_subject(qs)
    subj_name, items, unames = load_taxonomy(a.taxonomy, subject)
    out = a.out or os.path.join(a.study_dir, f"frequency-{subject}.html")
    out_dir = os.path.dirname(out) or "."
    tids = [t for t, _, _ in items]
    qids = {q["moduleId"] for q in qs}
    if not os.path.isdir(a.study_dir):
        print(f"⚠️  找不到 {a.study_dir}/，教材欄位會全部顯示為未製作。")
    materials = scan_materials(a.study_dir, out_dir, tids)
    topic_v, q_v = scan_videos(a.video_dir, out_dir, tids, qids)
    # YouTube 影片（start-links.json）優先；本機影片夾只補清單上沒有的（2026-12-25 起）
    root = os.path.dirname(os.path.abspath(a.study_dir))
    q_v.update({k: v for k, v in study_links.solution_videos(root).items() if k in qids})
    for t, v in study_links.unit_videos(root).items():
        if v and t in topic_v:
            topic_v[t] = [{"name": n, "title": n, "href": h} for n, h in v]
    pv = os.path.join(a.study_dir, "problems-view")
    views = {os.path.splitext(f)[0] for f in os.listdir(pv)} if os.path.isdir(pv) else set()
    points = scan_points(root, sorted(qids))
    if not points:
        print("⚠️  有題目正本讀不到配分，模擬器不顯示分數。")
    if not store_js():
        print("⚠️  找不到進度讀寫程式（" + "、".join(STORES) + "），不顯示打卡與盲點雷達。")
    A = analyse(qs, items, unames, materials, topic_v, q_v, views, root, scan_progress(root, tids), points)

    errs, warns = check(A)
    Y, L, E = A["years"], A["late"], A["early"]
    print(f"科目 {subject} {subj_name}｜{len(Y)} 考年（{Y[0]}–{Y[-1]}）｜{A['total']} 題｜"
          f"{len(items)} 個子項（{sum(1 for r in A['rows'] if r['p'])} 個出現過）")
    print("單元權重：" + "　".join(
        f"{u} {A['unitTot'].get(u, 0)} ({round(A['unitTot'].get(u, 0) / A['total'] * 100, 1)}%)" for u in unames))
    if A["ordered"]:
        print("全期前五：" + "、".join(f"{k.split('-', 1)[1]} {v}" for k, v in A["ordered"][:5])
              + f"　合計 {sum(v for _, v in A['ordered'][:5])} 題")
    print(f"後半期（{L[0]}–{L[-1]}）前五：" + "、".join(f"{r['short']} {r['late']}" for r in A["lateOrder"][:5]))
    print("前→後半：" + "　".join(f"{r['short']} {r['early']}→{r['late']}({r['drift']})" for r in A["rows"]))
    tools = [r for r in A["rows"] if r["s"] > r["p"]]
    print("副>主 的工具型子項：" + ("、".join(f"{r['short']}({r['p']}/{r['s']})" for r in tools) or "無"))
    print("0 題子項：" + ("、".join(r["short"] for r in A["rows"] if r["p"] == 0) or "無"))
    print("冷凍子項（後半期 0 題）：" + ("、".join(f"{r['short']}(最後 {r['last']})" for r in A["rows"] if r["drift"] == "frozen") or "無"))
    due = [r for r in A["rows"] if r["due"]]
    print("久未出（常考、已空 3 年以上）：" + ("、".join(f"{r['short']}(空 {r['cur']}，以前最長 {r['past']})" for r in due) or "無"))
    bt = backtest_due(root)
    if bt:
        print(f"久未出回測（同層各科）：{bt[0]} 次，隔年出現 {bt[1]}%，平常 {bt[2]}%")
    print(f"教材齊全（總覽、講義、教科書、閃卡都有）：{'、'.join(r['short'] for r in A['rows'] if FULL <= set(r['mat'])) or '無'}")
    print(f"影片：單元 {A['nTvid']} 支、題目 {A['nQvid']} 支｜problems-view 頁 {len(views & qids)} 題｜已驗證 {A['nVerified']} 題")

    for w in warns:
        print("⚠️  " + w)
    if errs:
        print("\n❌ 對帳不通過：")
        for e in errs:
            print("   - " + e)
        sys.exit(1)
    print("\n✅ 對帳通過（格子總和＝題庫總題數、每列總和＝該子項題數、前＋後半＝總數、單元小計相符）"
          + ("　※ 有警告，請看上面" if warns else ""))
    if a.check:
        return

    import datetime
    today = a.date or datetime.date.today().isoformat()
    os.makedirs(out_dir, exist_ok=True)
    script_rel = rel(os.path.abspath(__file__), os.getcwd())
    html = build_html(subject, subj_name, A, today, script_rel,
                      scan_exams(root, subject, Y, out_dir), method_axis(subject, qs), points, bt)
    if not os.path.exists(os.path.join(out_dir, "..", "start.html")):
        # 本科還沒有起點頁 start.html：拿掉返回列，避免死連結（2026-11-09 SA 搬入時加）
        html = re.sub(r'<style>@media print\{#start-backlink.*?</div>', "", html, count=1, flags=re.S)
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"\n寫出 {out}（{len(html):,} 字元）")


if __name__ == "__main__":
    main()
