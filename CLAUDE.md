# 結構工程技師考試知識庫（五科合一）

> 本檔是**身份層**：分工、資料流、資料夾結構、重要規則。五科共用。
> 文中 `XX` 代表科目代碼（`SS`／`RC`／`SA`／`SD`／`SM`），各科專屬設定見 `XX/SUBJECT.md`。

## 專案說明

收錄「專門職業及技術人員高等考試結構工程技師」各科考古題的深度解析知識庫。
原本各科獨立建庫（exam-wiki-SS 等），2026-10-29 起合併為單一知識庫：**架構相同、各科一個資料夾**。
各科逐一從原 repo 搬入（SS 已於 2026-11-08、SA 已於 2026-11-09、RC、SM、SD 已於 2026-11-11 搬入），搬入步驟見下方「科目搬入」。

| 代碼 | 科目 | 資料夾 | 考卷檔名 |
|:---:|------|--------|---------|
| SS | 鋼結構設計 | `SS/` | `SS-YYYY_鋼結構設計.pdf` |
| RC | 鋼筋混凝土設計與預力混凝土設計 | `RC/` | `RC-YYYY_鋼筋混凝土設計與預力.pdf` |
| SA | 結構學 | `SA/` | `SA-YYYY_結構學.pdf` |
| SD | 結構動力分析與耐震設計 | `SD/` | `SD-YYYY_結構動力分析與耐震設計.pdf` |
| SM | 土壤力學與基礎設計 | `SM/` | `SM-YYYY_土壤力學與基礎設計.pdf` |

> 命題大綱另有 `MM`（材料力學），目前未建資料夾。
> 要新增科目：在 `scripts/subject_profiles.json` 補設定後執行 `python scripts/scaffold_subject.py MM`。

- **題目編號格式：** `XX-YYYY-N`（如 `SS-2015-1`、`RC-2020-3`）
- **科目判定：** 指令中題號的前兩碼即科目；只說「解析 2024 年考卷」而未指明科目時，先問是哪一科
- **路徑慣例：** 本文件與 CLAUDE-CODE／SPEC 及 `skills/` 中的 `raw/`、`wiki/`、`study/` 一律指 **`XX/` 底下**的路徑；`scripts/`、`skills/` 指根目錄

**核心工作流程：**
```
在 Cowork 開啟知識庫根目錄（Project）
    ↓
說：「解析 YYYY 年 XX 考卷」（exam-solve skill）
Cowork 讀取 CLAUDE.md + XX/SUBJECT.md + 考卷 PDF + XX/raw/json/question_index.json
  → 建立所有尚無解析的題目資料夾（已有解析者跳過）
  → 從考卷擷取各題附圖，寫題目正本 XX-YYYY-N-problem.md（考卷原文＋判讀清單）
  → 等待你確認「判讀確認，請開始解題」
    ↓
【你做】檢查判讀清單（尤其標「不確定」的項目），確認後告知 Cowork（題目正本凍結）
    ↓
【重要】Cowork 一次只解一題，解完存檔後再繼續下一題
    ↓
盲解比對、勘誤（exam-wiki-pipeline／exam-errata skill）→ 同步 study/problems-view 等下游
    ↓
【你做】人工驗算後通知 Cowork 把 verificationStatus 改為 verified
```

---

## 兩個環境分工

| 環境 | 負責什麼 |
|------|---------|
| **你（使用者）** | 確認題目正本的判讀清單、hand 手寫補充、人工驗算後通知 Cowork 更新 verificationStatus；**git commit 由你自己做** |
| **Cowork** | 解題（SOLVE，**一次一題**）、存檔（.md；需要圖解時以 struct-diagram 產生 figs/）、更新 question_index.json、操作指令（status / reindex / add-method / refresh-dashboard / frequency / analyze / predict / study / find / related / unverified / query，共 12 個，詳見 CLAUDE-CODE.md）、教材 skill（單元總覽、講義、教科書、起點頁…）、直接維護 `wiki/queries/` 與 `study/`、**修正 raw/solutions/methods/ 的公式錯誤**（須驗算＋同步 study＋記 log）。寫完檔就停，列出動到的路徑交給使用者 commit |

---

## 單向資料流（每科各自一套，互不寫入）

```
XX/raw/solutions/XX-YYYY-N/XX-YYYY-N.md          ──→ XX/study/problems-view/XX-YYYY-N.html（scripts/render_problem_view.py）
XX/raw/solutions/XX-YYYY-N/XX-YYYY-N-problem.md  ──→ 同頁「📄 題目正本」區塊（放在解析之前）
XX/raw/json/question_index.json                  ──→ XX/dashboard-data.js（scripts/refresh_dashboard.py）
                                                 ──→ XX/study/unit-XX-Un-m.html（scripts/build_unit_page.py，資料 XX/study/data/unit-*.json）
                                                 ──→ XX/study/frequency-XX.html（scripts/build_frequency.py）
XX/study/data/start-links.json                   ──→ XX/start.html（scripts/build_start.py）
XX/study/data/flashcards-*.json                  ──→ XX/study/flashcards-*.html（scripts/build_flashcards.py；純文字閃卡，2026-12-05 起；同時產生全科混考頁 flashcards-XX-review.html）
XX/raw/solutions/ ＋ question_index              ──→ XX/study/lecture-*、textbook-*（講義，Cowork 維護）
Cowork 查詢、稽核、盲解報告、卡關紀錄            ──→ XX/wiki/queries/（直接存入）
變更紀錄                                         ──→ XX/wiki/queries/log.md（append only）

五科正本（解析 .md、題目正本、question_index、audit-ledger）
＋ 根目錄 concept_vocabulary.json、cross_subject_links.json
                                                 ──→ kb/（全站搜尋、陷阱字典、L3 索引、概念與跨科、可信度）＋ 題目瀏覽頁頁首信任標章
                                                     （scripts/build_kb_index.py；2026-11-28 起）

根目錄 syllabus_taxonomy.json（唯一正本）──→ XX/raw/json/syllabus_taxonomy.json（副本，scripts/sync_taxonomy.py）

考選部考畢試題查詢平臺（wwwq.moex.gov.tw）    ──→ XX/raw/exams/XX-YYYY_<科目名>.pdf（scripts/fetch_exams.py；只新增、不覆蓋，來源記入 log.md）

解題內容唯一來源：XX/raw/solutions/XX-YYYY-N/XX-YYYY-N.md
題意唯一來源：XX/raw/solutions/XX-YYYY-N/XX-YYYY-N-problem.md（尚未建立者以考卷 PDF 為準）
索引資訊唯一來源：XX/raw/json/question_index.json
方法論唯一來源：XX/raw/solutions/methods/（可修正，見規則 1）
命題大綱唯一來源：根目錄 syllabus_taxonomy.json（來自根目錄 命題大綱.pdf）
科目專屬設定唯一來源：scripts/subject_profiles.json ↔ XX/SUBJECT.md（兩者同步維護）
封存：XX/archive/wiki/（舊七層 wiki，唯讀參考、不再維護）
```

> **跨科題目**：題目只放在它所屬考卷的科目資料夾，不要把題目複製到他科；分類也只用本科子項（見「命題大綱分類」）。

---

## 資料夾結構

```
（知識庫根目錄）
├── README.md                ← 冷啟動導覽（五科總覽）
├── CLAUDE.md                ← 本檔（身份層）
├── CHANGELOG.md             ← 根目錄／跨科變更紀錄（append only）
├── CLAUDE-CODE.md           ← 12 個指令 Runbook
├── CLAUDE-SPEC.md           ← 格式／命名／完成標準
├── index.html               ← 五科入口頁（GitHub Pages 首頁）
├── syllabus_taxonomy.json   ← ⭐ 命題大綱分類正本（XX-Un-m）
├── concept_vocabulary.json  ← 受控概念字典：同義標籤歸併、上位概念（只供搜尋與反查，不改 tags）
├── cross_subject_links.json ← 跨科脈絡：只記單元對單元，題目層關聯由腳本自動算
├── clause_texts/            ← 規範條文原文（標題、本文、公式、頁碼），供條文反查；格式見 CLAUDE-SPEC「條文原文檔」
├── PDF待重印.md             ← 改了但還沒重印的教材 PDF 清單（規則 15）
├── kb/                      ← 五科知識索引頁（只由 scripts/build_kb_index.py 產生，不手改）
├── 命題大綱.pdf              ← 考選部命題大綱原件
├── scripts/                 ← 五科共用腳本（各科資料夾不再放副本）
│   ├── subject_profiles.json   ← 科目專屬設定（考卷檔名、designMethod、常見圖解）
│   ├── scaffold_subject.py     ← 建立新科目骨架（不覆蓋既有檔）
│   ├── refresh_dashboard.py    ← 「更新儀表板資料」
│   ├── sync_taxonomy.py        ← 命題大綱正本 → 各科副本
│   ├── xcheck.py ＋ xcheck_ignore.json ← 題解與 study/ 教材的數值一致性掃描（python scripts/xcheck.py XX 或 all）；已核對沒問題的項目記在 .json
│   ├── check_site.py           ← 網站部署前檢查（斷鏈、空頁、JSON／JavaScript 語法會擋；頁面漏更新、教材與題解不一致只提醒）
│   ├── extract_figure.py       ← 從考卷 PDF 擷取附圖
│   ├── fetch_exams.py          ← 從考選部考畢試題查詢平臺下載新年度考卷（使用者在自己電腦執行）
│   ├── study_links.py          ← 教材、解題影片、練習卷的對照（共用模組，其他產生器匯入；影片以 start-links.json 為準）
│   ├── render_problem_view.py  ← 題解 .md → study/problems-view/（--fix-ui XX：全科補手機／列印樣式與頁首工具列）
│   ├── build_unit_page.py ＋ unit_page_template.html ← 單元總覽
│   ├── unit_store.js           ← 公式默寫紀錄讀寫（嵌進單元總覽與起點頁，唯一正本）；考題打卡共用 lecture_store.js
│   ├── redo_pick.js            ← 考題打卡選單（寫對／寫錯原因），講義、單元總覽、熱圖、起點頁共用；錯題重寫的排程規則在 lecture_store.js
│   ├── dash_store.js           ← 題庫儀表板「已練習／需複習」讀寫（同步成各科 study/assets/dash.js，也嵌進起點頁備份）
│   ├── build_frequency.py      ← 全科出題頻率熱圖
│   ├── build_start.py ＋ parse_links.py ＋ start.css ← 起點頁
│   ├── build_flashcards.py ＋ flashcards_template.html ← 單元純文字閃卡與全科混考頁
│   ├── flashcards_store.js     ← 閃卡進度讀寫（嵌進閃卡頁與起點頁，唯一正本）；flashcards_legacy.json 是舊紀錄換算用的凍結卡序，不可更新
│   ├── build_textbook.py       ← 教科書組裝（各 textbook-XX-Un-m/build.py 是薄殼，呼叫本檔）；並把下面三個正本同步到各科 study/assets/
│   ├── textbook.css ＋ textbook_store.js ＋ textbook_app.js ← 教科書共用樣式、進度讀寫、閱讀功能的唯一正本（不改 study/assets/ 的副本）
│   ├── add_material_links.py   ← 講義補教材／影片連結、題號連結，並把下面三個正本同步到各科 study/assets/（依 start-links.json）
│   ├── lecture.css ＋ lecture_store.js ＋ lecture_app.js ← 講義共用樣式、進度讀寫、閱讀功能的唯一正本（不改 study/assets/ 的副本）
│   ├── print_pdf.py ＋ compress_pdf.py ← 教材列印 A4 PDF（內容與舊檔相同就不換檔）、無損壓縮（需在有 playwright、pymupdf 的環境跑）
│   ├── audit_classification.py ← 主副分類稽核
│   ├── build_kb_index.py       ← 五科知識索引（kb/）＋題目瀏覽頁信任標章
│   └── templates/dashboard-index.html ← 五科共用儀表板樣板
├── skills/                  ← 配套 Cowork Skills 原始碼與 .skill 打包檔（五科通用）
│
├── SS/ RC/ SA/ SD/ SM/      ← 各科資料夾，結構相同：
│   ├── SUBJECT.md               ← 科目層設定＋科目 CHANGELOG
│   ├── README.md · 檔案架構索引表.md
│   ├── index.html · dashboard-data.js   ← 科目儀表板
│   ├── start.html               ← 起點頁（有做的科目）
│   ├── scripts/                 ← 只放本科一次性腳本（如 fixes/），共用腳本在根目錄
│   ├── raw/                     ← 原始資料（預設唯讀，例外見規則 1）
│   │   ├── exams/               ← XX-YYYY_<科目名>.pdf
│   │   ├── json/                ← question_index.json ✏️、concepts.json（備查）、syllabus_taxonomy.json（副本）
│   │   └── solutions/
│   │       ├── XX-YYYY-N/       ← 🔒 證據（.md、-problem.md 僅限規則 1 條件）
│   │       └── methods/         ← ✏️ 方法論
│   ├── study/                   ← unit-／lecture-／textbook-／frequency- 教材、data/、problems-view/、assets/katex/
│   ├── wiki/queries/            ← 稽核／盲解／查詢報告、卡關紀錄、log.md
│   └── archive/wiki/            ← 🗄️ 舊七層 wiki（唯讀參考）
```

> 共用腳本的執行位置：在**根目錄**執行並帶科目（`python scripts/build_unit_page.py SS-U1-1`、
> `python scripts/build_start.py --repo SS`），或在**科目資料夾**執行（`cd SS && python ../scripts/build_frequency.py`）。
> 兩種都可以；各腳本開頭的說明寫明參數。

---

## wiki 封存（2026-11-08 起五科一律適用）

舊的七層 wiki（concepts／problems／philosophy／methods／diagnosis／failure-modes／materials／code-ref、traps、topics、index.md、by-year.md）
是 AI 一次生成、與正本重複，且未持續核對（SS 2026-11-01 掃描發現 45 項錯誤，見 `SS/wiki/queries/觀念方法頁掃描-SS-2026-11-01.md`），
每次勘誤又多一份同步負擔，因此**各科只保留 `wiki/queries/`**，其餘搬到 `XX/archive/wiki/` 封存：

- 封存內容唯讀、不再維護、不再 compile，引用前必須與正本核對
- 讀書以 `study/`（題目瀏覽頁、單元總覽、觀念講義、教科書）為準；題解正本為 `raw/solutions/`；方法論正本為 `raw/solutions/methods/`
- 會寫 wiki 的指令（ingest、compile-all、lint、add-concept）停用
- 變更紀錄由 `wiki/log.md` 改為 `wiki/queries/log.md`（搬移時原檔整份移過去，內容不改）

**科目搬入**（RC、SA、SD、SM 從原 repo 搬來時；執行步驟見 `skills/exam-subject-migrate/SKILL.md`，說「把 exam-wiki-XX 搬進來」即會載入）：
1. 只搬檔案、不帶 git 歷史；原 repo 與其 GitHub Pages 舊網址先維持不動
2. 原 repo 的 `wiki/` 除 `queries/` 外整批移到 `XX/archive/wiki/`；`wiki/log.md` 移為 `wiki/queries/log.md`
3. 原 repo 的通用腳本若比根目錄新，先比對再併入根目錄 `scripts/`，科目資料夾不留副本
4. 原 repo 根目錄的 CLAUDE*.md 存參考副本於 `XX/archive/<原repo名>-root/`，本科專屬規則寫進 `XX/SUBJECT.md`
   - 跑 `python scripts/audit_classification.py XX XX`：主副分類指向他科的題目，列出改歸本科子項的建議，**經使用者確認後**才改 `question_index.json`（記 log）
5. 搬完逐檔比對、在新位置重跑該科腳本，再交給使用者 commit

---

## 命題大綱分類

> topicId 格式：`XX-Un-m`（U = 單元號，m = 子項號），合法值以根目錄 `syllabus_taxonomy.json` 為準，
> 各科子項表見 `XX/SUBJECT.md` §2。
> `primaryTopicId` 填最主要考點；跨子項時用 `secondaryTopicIds` 列出。

**分類原則（五科一律）：** `primaryTopicId`、`secondaryTopicIds` **只能填本科子項**，不引用他科的單元。題目涉及他科觀念時，歸到本科最接近的子項（例：SS 的耐震接頭 → SS-U1-4、強柱弱梁 P-M → SS-U1-3、My／Mp 形狀因子 → SS-U2-1）。
（SS 自 2026-10-30、五科自 2026-11-08 起。理由：頻率熱圖、單元總覽、分類稽核都只認本科子項，他科代號會被排除或報錯。）
`python scripts/audit_classification.py XX XX` 會把指向他科的主副分類列為問題。

---

## 規範版本（五科一律，2026-11-14 起）

**考古題一律依「現行最新版台灣規範」解題，不依考試年份當時的規範。**

- 適用：解題（exam-solve）、勘誤（exam-errata）、盲解比對（exam-wiki-audit）、講義與單元總覽中的計算例。
- **題目指定舊版台灣規範時也一樣**（例：92 年考卷寫「依民國 92 年 1 月 1 日生效之結構混凝土設計規範」、110 年考卷寫「依內政部 110 年公布規範或土木 401-100」）：主線仍用現行最新台灣規範，在 §5 註明題目指定版本與現行版的差異、以及是否影響答案。
- **唯一例外：題目明確指定外國規範**——RC 指定 **ACI**、SS 指定 **AISC**——才依題目指定的規範（含版本）解題。
- **題目印出的舊規範式子也換成現行規範**（2026-11-14 使用者指示）：
  - 照題目用（題意資料）：幾何尺寸、材料強度、載重大小與作用位置、鋼筋規格與面積、斷面性質表，以及題目直接給的數值參數（如 $L_p$、$L_r$、$C_b$、有效預力），以及每小題問的是哪個量（標稱／設計）。
  - 改用現行台灣規範：題目印出的規範公式、係數、強度折減因數 $\phi$、載重組合與載重因數、容許值、規範表格與限制值——即使考卷印在題目或「提示」裡也一樣。例（2026-12-25 使用者決定）：考卷印 $E_c=15{,}000\sqrt{f'_c}$ → 改用 112 年版 §19.2.2.1(b) 的 $12{,}000\sqrt{f'_c}$；考卷直接給 $E_c$ 或 $n$ 的**數值**則是題意資料，照用。
  - §5 列出題目印出的式子與現行規範的差異，必要時附「照考卷式子」算出的對照值。題目正本 `-problem.md` 仍照錄考卷原式（證據不改）。
  - **容許值的例外（2026-11-14 使用者決定）**：考卷給的**容許值**若在現行規範允許範圍內（比現行規範嚴，或落在現行規範某一類別的範圍內，如 RC 預力構材 U／T／C 類），視為題目的設計條件**照用**，§5 註明它在現行規範屬哪一類、須補哪些檢核（例：T 類要做開裂斷面撓度、持續載重 $0.45f'_c$）；超出現行規範上限才改用現行上限。理由：現行規範對容許值多半給範圍或分類而非單一值，合規的考卷值換掉反而改變題意。（例：RC-2007-4 容許拉應力 $3\sqrt{f'_c}$ 屬現行 T 類 → 照用；RC-2021-4 $1.6\sqrt{f'_c}$ 比 U 類嚴 → 照用。）
- 各科現行規範名稱與版本見 `XX/SUBJECT.md` §7（SA 無設計規範）；規範改版時先更新 §7，再逐題處理受影響的解析。
- 2026-11-14 以前完成的解析多依考試年份規範撰寫，**不主動整批重解**；之後在勘誤、盲解比對或補題時遇到，就依本節改寫，並在頁尾修正日期寫明「改依現行台灣規範（<規範名稱與版本>）」。
- 解析 §6「依最新規範對照」的舊做法（主線用當年規範、§6 列新規範）停止新增；改寫時把 §6 的現行規範結果升為主線，原當年規範的答案降為 §5 對照。

---

## 重要規則

1. **`XX/raw/` 目錄下所有檔案一律不可修改**，僅以下五處例外：
   - `XX/raw/json/question_index.json`（索引唯一人工維護處）
   - `XX/raw/json/syllabus_taxonomy.json`（**只能**由 `scripts/sync_taxonomy.py` 從根目錄正本覆寫，不可手改）
   - `XX/raw/solutions/methods/`（方法論文件，可修正公式錯誤與單位標註）
   - `XX/raw/solutions/XX-YYYY-N/XX-YYYY-N.md`（**個別題目解析，僅限「解析勘誤」**，見下方條件）
   - `XX/raw/solutions/XX-YYYY-N/XX-YYYY-N-problem.md`（**題目正本**，見下方條件）

   > **為什麼 methods/ 是例外**：本規則要保護的是**證據**（考卷、AI 解析、驗證過的答案），
   > 這些一旦被改就失去可追溯性。但 `raw/solutions/methods/` 存的是**可維護的知識整理**，
   > 發現公式或係數錯誤時，必須改這個來源才算根治。
   >
   > **修改 methods/ 的三個條件（缺一不可）**：
   > ① 修正前先做**數值驗算**（邊界代入、量綱檢查、與驗證解答交叉比對），不可憑印象改；
   > ② 若 `study/` 講義或單元資料（`study/data/unit-*.json`）引用同一公式，一併更正；
   > ③ 在該科 `wiki/queries/log.md` 記錄**改了什麼、為什麼、怎麼驗證的**。
   >
   > **為什麼「解析勘誤」是例外**：本規則要保護的是**可追溯性**，不是保護錯誤。
   > `raw/solutions/XX-YYYY-N/XX-YYYY-N.md` 是解題內容的**唯一正本**，
   > `study/problems-view/` 由它生成 —— 只改下游副本，下次重新渲染會被蓋回錯誤版本，等於錯誤永久留存。
   >
   > ⚠️ **教訓（SS，2026-07-30／08-22）**：VERIFY 已查出 `SS-2013-2.md` 的量級筆誤，卻因舊條文
   > 「不在例外內」而不敢修；該檔後續被查出把考卷原文「柱 CD 為**靠桿**」讀成「鉸接」，挫屈載重高估約 3 倍。
   > **規則不該讓已知錯誤留在正本裡。**
   >
   > **修改 `XX-YYYY-N.md` 的四個條件（缺一不可）**（執行步驟見 `skills/exam-errata/SKILL.md`）：
   > ① **回考卷原文**：以 `raw/exams/` 的 PDF 為準重新判讀題意與圖說（有題目正本者先核對題目正本）。
   >    ⚠️ 考卷常為 Adobe-CNS1 CID 字型，`pdftotext` **抽不到中文**，公式與附表也常以影像嵌入；
   >    支承符號、鉸接圓圈、尺寸線只能目視 —— 必須轉圖（300–450 dpi）**逐頁目視判讀**；
   > ② **數值獨立重算**：每個數字以程式重算，並做量綱檢查與雙路徑交叉驗算，不可憑印象改；
   >    驗算腳本存為該題資料夾的 `verify_XX-YYYY-N.py`（可重跑、最後印 `MISMATCHES: n`，2026-11-28 起），不再用完即丟；
   > ③ **同步全部下游**：`study/problems-view/`（`scripts/render_problem_view.py`）、該題 `figs/`（重跑 `gen_XX-YYYY-N.py`）、
   >    `raw/json/question_index.json`（tags）、`dashboard-data.js`、`study/` 講義與 `study/data/unit-*.json`（重跑 `scripts/build_unit_page.py`），PDF 依規則 15（內容有錯立刻重印，其餘記進 `PDF待重印.md`），
   >    最後重跑 `python scripts/build_kb_index.py`（kb/ 與信任標章）；
   > ④ 在該科 `wiki/queries/log.md` 記錄**改了什麼、為什麼錯、怎麼驗證的**，並在 .md 頁尾加「修正日期」。
   >
   > **題目正本 `XX-YYYY-N-problem.md` 的條件**（建立流程見 `skills/exam-solve`、`skills/exam-problem-split`）：
   > 依「一律轉圖目視、先盲讀」寫成；判讀清單每項標「圖上依據」與「把握」，不確定項排前面；
   > 建立時頭表「判讀狀態」為**待確認**，經使用者確認後改**已確認**並凍結，`question_index.json` 同步 `problemStatus`（draft／confirmed）。
   > 凍結後要改，須回考卷原圖重判、記 log，並重驗所有依該題意寫成的解析與講義。
   > 本檔只寫考卷有什麼（原文逐字、公式／附表照錄、圖面文字），**不寫解法**；解析 §1 與它衝突時以題目正本為準、勘誤解析。
   >
   > **不在例外內（仍完整受保護）**：`raw/exams/`（考卷原件；新年度考卷由 `scripts/fetch_exams.py` 新增或使用者放入，既有檔一律不覆蓋）、同資料夾的
   > `-fig-*.png`／`-fig-*-vector.svg`／`-chart-*.png`／`-eqn-*.png`／`-hand-*.png`（考卷擷取圖與使用者截圖，皆為證據）、
   > 使用者放入的補充筆記 `*.pdf`。勘誤只准動 `.md` 正本與 Cowork 自己生成的 `gen_XX-YYYY-N.py`、`verify_XX-YYYY-N.py`、`figs/`（SS 的舊 `*-viz.html` 已停用刪除）。
   >
   > **驗證狀態連動**：解析一經勘誤，該題 `verificationStatus` 必須退回 `unverified`，
   > 由使用者人工複核後才可改回 `verified`。

2. **`verifiedSolution` 是最終答案，不可質疑或重新計算**
   > 界線：本條保護的是**已人工驗算確認**（`verificationStatus = "verified"`）的答案。
   > 當使用者明示要求勘誤、或該題已退回 `unverified` 時，本條不阻止重新計算。
3. **各科 `wiki/queries/log.md` 只可 append，不可刪除已有紀錄**；影響多科或根目錄的變更記在根目錄 `CHANGELOG.md`
4. **wiki/ 只保留 `queries/`，由 Cowork 直接維護**；舊 wiki 在 `archive/wiki/`，唯讀、不再修改
5. **`verificationStatus` 只有使用者人工複核後才可改為 `verified`**（Cowork 不得自行改）
6. 題號連結使用 `[[XX-YYYY-N]]`（Obsidian 相容；儀表板閱讀器會導向 `study/problems-view/`）
7. **study/ 頁面一律由正本產生**：單元總覽改 `study/data/unit-*.json` 後重跑腳本、起點頁改 `study/data/start-links.json` 後重跑腳本、閃卡改 `study/data/flashcards-*.json` 後重跑腳本，不手改產出的 HTML
8. **格式與命名規範見 CLAUDE-SPEC.md；操作指令（12 項）見 CLAUDE-CODE.md，全部由 Cowork 執行**
9. **一個指令只動一科**：除非使用者明說跨科（例：「五科一起更新儀表板」），不要順手修改他科資料夾
10. **科目專屬設定改兩處**：改 designMethod 允許值、常見圖解等時，`scripts/subject_profiles.json` 與 `XX/SUBJECT.md` 必須同步
11. **共用的東西只放一份**：腳本放根目錄 `scripts/`、skill 放根目錄 `skills/`；科目資料夾不放副本，科目差異寫成參數或 `SUBJECT.md` 設定
12. **skill 以 repo `skills/` 為正本**：使用者帳號安裝的 skill 是全域生效的副本（所有對話、所有科目共用）。
    改 skill 一律改 `skills/<name>/` 並重新打包 `skills/<name>.skill`，**同時把更新過的 `.skill` 檔直接傳到對話裡**
    （檔案卡片，使用者點開按「Save skill」即可安裝），不要只叫使用者自己去 repo 找檔重裝；
    在帳號端直接改過的 skill（例如經由對話中的儲存卡片），要同步寫回 `skills/`，兩邊不可分岔
13. **規範版本一律用現行最新台灣規範**（題目指定 ACI／AISC 才例外），細節見上方「規範版本」一節
14. **知識索引只由正本編譯**（2026-11-28 起）：`kb/` 與題目瀏覽頁的信任標章只由 `scripts/build_kb_index.py` 產生，不手改；
    信任狀態由 audit-ledger 與 `verificationStatus` 推得，不另存欄位。同義標籤補進 `concept_vocabulary.json`（不回頭改舊 tags）；
    跨科脈絡只寫在 `cross_subject_links.json`（單元層），不寫進題解或分類；規範條文代碼寫在 `question_index.json` 的 `codeClauses`，
    **只填對照過規範原文的條號**，勘誤或依現行規範改寫解析時順手補（SS、RC、SD、SM 已於 2026-12-25 整批核對回填一次）
15. **教材 PDF 累積後一次重印**（2026-12-27 起；適用 `study/` 的 lecture-／textbook-／unit- PDF）：每次重印，git 都會永久多存一份完整 PDF，所以改完 HTML **預設不重印**，改在根目錄 `PDF待重印.md` 記一行。
    - **立刻重印（只印受影響的那幾份）**：PDF 上有會讓人學錯的內容（答案、公式、數值、單位、規範條文、圖畫錯）；新教材還沒有 PDF；PDF 打不開、缺字、缺圖或版面壞掉；使用者要求，或說要印出來讀。
    - **記進清單，之後一起印**：補充段落、文字潤飾、新增圖或例題、題數與年份統計、樣式改版。
    - **不必印也不必記**：只影響螢幕的改動（導覽列、連結、互動功能、進度、頁首日期），印出來沒有差別。
    - **整批重印的時機**：使用者說「重印 PDF」，或清單累積到約 20 份、且教材近期沒有要再改時，提議一次印完。同一輪工作不論改幾次，都等全部改完才印一次。印完把該列從清單刪除。
    - 用 `scripts/print_pdf.py` 印，舊 PDF 要放在 HTML 旁邊；標「未變，保留舊檔」的不必存回。交付訊息寫明哪些 PDF 已重印、哪些記在清單。
