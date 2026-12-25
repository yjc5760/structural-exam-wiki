# SD — 結構動力分析與耐震設計考古題知識庫

> 本資料夾是「結構技師考試知識庫」五科之一（原獨立 repo `exam-wiki-SD`，2026-11-11 搬入）。
> 流程、規則、指令、格式見根目錄 `CLAUDE.md`／`CLAUDE-CODE.md`／`CLAUDE-SPEC.md`；SD 專屬設定（單位與符號慣例、解題邏輯框架、分類軸現況）與歷次變更見 **`SUBJECT.md`**。

**科目：** 專門職業及技術人員高等考試結構工程技師 — 結構動力分析與耐震設計
**收錄範圍：** 2002–2026 年（民國 91–115 年），共 103 題（題目正本全數建立；目前全部 unverified，待人工複核）
**題目編號：** SD-YYYY-N（如 SD-2018-1 = 2018年第1題）

---

## 這個資料庫是什麼

每道考古題都有一份 **深度解析**（LaTeX 公式、逐步計算、陷阱說明），解析由 AI 完成並做過盲解比對，人工驗算通過後才標 verified。讀書以 `study/`（單元總覽、觀念講義、教科書、閃卡、題目瀏覽頁）為準；第一次使用先開 `start.html`。
每題另有題目正本（考卷原文＋判讀清單，`SD-YYYY-N-problem.md`）。

> wiki/ 只保留 `wiki/queries/`（稽核報告、變更紀錄 log.md）；舊 wiki 各層已封存於 `archive/wiki/`，不再維護、內容未經全面核對。

| 你要做什麼 | 怎麼做 |
|-----------|--------|
| 解一份新考卷 | 對 **Cowork** 說「解析 YYYY 年 SD 考卷」（exam-solve skill） |
| 勘誤／盲解比對 | 「勘誤 SD-YYYY-N」（exam-errata）、「跑 SD-U1-3 第 n 批」（exam-wiki-pipeline） |
| 單元教材 | 「更新 SD-U2-2 單元總覽」「生成 SD-U2-2 講義」「把 SD-U1-3 寫成教科書」「做 SD-U1-3 閃卡」 |
| 查詢知識 / 跨題分析 | 對 **Cowork** 直接提問 |

---

## 快速導航

| 我想找... | 去哪找 |
|----------|-------|
| **從哪裡開始讀** | **`start.html`**（學習路徑、各單元教材與影片） |
| **視覺化瀏覽題庫** | **雙擊 `index.html`**（題庫搜尋篩選、考點統計、進度追蹤） |
| 特定題目的解析 | `raw/solutions/SD-YYYY-N/SD-YYYY-N.md` |
| 題目渲染頁（公式／附圖可讀） | `study/problems-view/SD-YYYY-N.html` |
| 單元總覽（考什麼、公式給／背、每題要背哪幾條） | `study/unit-SD-UN-n.html`（+ 同名 `.pdf`；U1-1、U1-2、U1-3、U2-2、U2-3、U3-1、U3-2；資料檔 `study/data/unit-SD-UN-n.json`，`python ../scripts/build_unit_page.py SD-UN-n` 產生）。舊的命題分析、給／背分界兩頁已封存於 `archive/study/` |
| 單元觀念講義 | `study/lecture-SD-UN-n.html`（+ 同名 `.pdf`；7 個子項全部有。圖由程式依數值繪製：`study/figs-src/lecture-SD-UN-n/gen_figs.py`，執行後就地換掉頁面的圖；共用樣式在 `study/assets/lecture.css`） |
| 單元教科書（公式推導） | `study/textbook-SD-UN-n.html`（+ 同名 `.pdf`；7 個子項；原始檔 `study/figs-src/textbook-SD-UN-n/`，`python3 build.py all` 產生） |
| 必記重點閃卡 | `study/flashcards-SD-UN-n.html`（7 個子項） |
| 限時練習卷 | `study/practice/`（目錄 `精選題索引.md`） |
| 全科出題頻率熱圖 | `study/frequency-SD.html` |
| 稽核報告 | `wiki/queries/`（目錄 `index.md`） |
| 操作紀錄 | `wiki/queries/log.md` |
| 舊 wiki 各層（2026-11-01 封存，唯讀參考） | `archive/wiki/`（見 `archive/README.md`） |
| 搬入前的原 repo 規則檔 | `archive/exam-wiki-SD-root/` |

> `raw/solutions/methods/` 目前是空的：建庫時殘留的 8 份 RC 方法論已於 2026-12-22 移到 `archive/methods-RC/`。

---

## 檔案地圖

```
SD/
├── README.md          ← 你在這裡
├── SUBJECT.md         ← SD 科目設定（子項表、分類軸現況、單位符號慣例、解題邏輯、CHANGELOG、與根目錄規則的差異）
├── 檔案架構索引表.md · 知識庫使用說明書.md
├── start.html         ← 從這裡開始（起點頁）
├── index.html         ← 離線儀表板 · dashboard-data.js（題庫快照）
├── scripts/           ← 只剩 fixes/（一次性修正、驗算腳本）；講義附圖產生器在 study/figs-src/，共用腳本在根目錄 scripts/
│
├── study/
│   ├── unit-*.html    ← 單元總覽 + .pdf（unit-overview；資料檔 data/unit-*.json）
│   ├── lecture-*.html ← 觀念講義 + .pdf（unit-lecture）
│   ├── textbook-*.html ← 教科書 + .pdf（unit-textbook；原始檔 figs-src/）
│   ├── flashcards-*.html ← 閃卡（unit-flashcards）
│   ├── practice/      ← 限時練習卷
│   ├── frequency-SD.html ← 全科出題頻率熱圖
│   ├── problems-view/ ← 題目渲染頁
│   └── assets/katex/  ← 本機 KaTeX（勿刪）
│
├── raw/               ← 原始資料（預設唯讀；例外見根目錄 CLAUDE.md 規則 1）
│   ├── exams/         ← 考卷 PDF（SD-YYYY_結構動力分析與耐震設計.pdf）＋命題大綱.pdf 副本
│   ├── json/          ← question_index.json ✏️、concepts.json（備查）、syllabus_taxonomy.json（副本）、pdf_*.txt（考卷文字抽取）
│   └── solutions/
│       ├── SD-YYYY-N/ ← 🔒 證據（.md 僅限規則 1 解析勘誤；gen_*.py、figs/ 可重產）
│       └── methods/   ← ✏️ 方法論（目前是空的）
│
├── wiki/queries/      ← 稽核報告、log.md
└── archive/           ← 🗄️ wiki/（舊七層）、study/（舊命題分析、給背）、methods-RC/、scripts/、exam-wiki-SD-root/（原 repo 規則檔）
```

---

## 常用腳本（在知識庫根目錄執行）

```
python scripts/render_problem_view.py SD-2015-1     # 題目瀏覽頁（勘誤後重產單題）
python scripts/refresh_dashboard.py SD              # 更新儀表板資料
python scripts/build_unit_page.py --subject SD --all    # 單元總覽
python scripts/build_start.py --repo SD             # 起點頁
cd SD && python ../scripts/build_frequency.py --check   # 全科頻率對帳
python scripts/xcheck.py SD                         # 跨檔一致性掃描
python scripts/audit_classification.py SD SD        # 主副分類稽核
```

---

## 關鍵規則（避免常見錯誤）

- 年份用**西元**（SD-2018-1，不是 SD-107-1）
- 不產生互動圖 `*-viz.html`；圖解一律用 struct-diagram 產生 `figs/*.svg`
- 公式必須用 LaTeX（`$\omega_n$`、`$\xi$`，不可寫純文字）
- **重量 $W$ 與質量 $m$ 差一個 $g$**；阻尼比 5% 代 0.05；其他單位與符號慣例見 `SUBJECT.md` §3.1
- `designMethod` 是**題型**四值（動力分析／規範計算／概念題／混合），判準見 `SUBJECT.md` §3；`analysisMethod` 另寫方法描述（與解析標頭「分析方法」一致）
- `verificationStatus` 只有人工複核後才改 `verified`
- 主副分類只填 SD 子項（見 `SUBJECT.md` §2）

> 完整規則見根目錄 **CLAUDE.md**、**CLAUDE-SPEC.md**
