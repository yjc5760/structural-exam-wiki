# CHANGELOG（根目錄／跨科）

> 影響多科或根目錄的變更記在本檔（只可 append）。
> 2026-11-09 起由 `CLAUDE.md` 末尾移出：CLAUDE.md 每個工作階段都會自動載入，歷史紀錄不必常駐；另可避免盲解比對時被舊勘誤結論污染（見 `exam-wiki-audit`）。

> 各科自己的變更紀錄在 `XX/SUBJECT.md` §9（SS 在獨立 repo 時期的完整紀錄已移至 `SS/SUBJECT.md`）。

| 日期 | 變更 | 原因 |
|------|------|------|
| 2026-10-29 | **五科合併為單一知識庫**：根目錄 CLAUDE／CODE／SOLVE／SPEC／README 改寫為五科通用（`XX` 代號）；SS 專屬內容（CHANGELOG、設計哲學框架、互動圖內容碼）移入 `SS/SUBJECT.md`；依 SS 架構以 `scripts/scaffold_subject.py` 建立 RC／SA／SD／SM 骨架；`syllabus_taxonomy.json` 以根目錄為正本、各科 `raw/json/` 放同步副本；儀表板改為五科共用樣板（`KB_SUBJECT` 驅動）並新增根目錄五科入口頁；`skills/` 與 `xcheck.py` 移至根目錄共用；改為單一 git repo | 五科架構相同、只有考古題不同，分開維護使同一條規則要改五次 |
| 2026-10-29 | **解題與勘誤流程改為 skill**：新增 `skills/exam-solve/`（原 CLAUDE-SOLVE.md 的 SOLVE 流程＋CLAUDE-SPEC.md §4.1 完成檢核）與 `skills/exam-errata/`（規則 1 解析勘誤四條件的執行流程＋xcheck 分診）；CLAUDE-SOLVE.md 改為索引頁，ADD-METHOD 移入 CLAUDE-CODE.md；CLAUDE-CODE.md 新增「由 skill 負責的流程」對照表 | 只在解題／勘誤時才需要的長流程不必每次常駐；規則仍留在 CLAUDE.md，格式仍以 CLAUDE-SPEC.md 為唯一依據 |
| 2026-10-29 | **停用互動圖（`*-viz.html`）**：圖解一律由 `struct-diagram` skill 產生靜態 SVG＋PNG（`figs/`＋`gen_XX-YYYY-N.py`），exam-solve 解完一題後提議、exam-errata 勘誤後重跑；規則 1 的勘誤例外由 `*-viz.html` 改為 `gen_*.py`／`figs/`；SS 既有 19 份 viz 保留為舊檔 | 互動圖與 struct-diagram 功能重疊；靜態圖可重跑、可審核、可進 PDF 與影片管線 |
| 2026-10-29 | **附圖改由 Cowork 從考卷擷取**：新增 `scripts/extract_figure.py`（preview 座標格線找範圍、crop 產生 500 dpi 證據圖＋向量抽取）；exam-solve 階段一改為「擷取 → 判讀清單（使用者確認）→ struct-diagram 重繪」，觸發語改為「判讀確認，請開始解題」 | 免手動截圖；把判讀攤開確認可在解題前攔下判讀錯誤（SS-2013-4 試作：12 項盲讀全數與勘誤後解析一致，另抓到一處公式來源誤記） |
| 2026-11-08 | **SS 由獨立 repo `exam-wiki-SS` 重新搬入**（只搬檔案、不含 git 歷史；舊網站維持上線）；SS 較新的 skills（exam-start-page、unit-textbook、unit-* SKILL.md）、`xcheck.py`、勘誤回報表單併入根目錄；移除已停用的 formula-recall-deck、vha-treasure-map | 10-29 合併後 SS 仍在原 repo 持續更新，兩邊分岔 |
| 2026-11-08 | **根目錄規則整併（以 SS 11-01 以後的規則為準，升為五科通用）**：① wiki 封存（只留 `wiki/queries/`，其餘移 `archive/wiki/`），停用 ingest／compile-all／lint／add-concept（CLAUDE-CODE.md 16 → 12 個指令）；② 記錄檔改為 `wiki/queries/log.md`；③ 規則 1 加第五處例外「題目正本 `-problem.md`」；④ methods 修改條件 ② 與解析勘誤條件 ③ 改為同步 study／problems-view／單元資料；⑤ 規則 5、7 改寫（verified 人工複核、study 頁由正本產生），新增規則 11「共用的東西只放一份」；⑥ 單元總覽、起點頁列為標準教材；⑦ 共用腳本（render_problem_view、build_unit_page、build_frequency、build_start、parse_links、audit_classification）移至根目錄 `scripts/`，`build_unit_page.py` 一併修正 SM／MM 科目名稱對調；⑧ 新增「科目搬入」步驟；scaffold 骨架、skills 同步改寫 | 共用規則與腳本只維護一份；RC／SA／SD／SM 搬入時直接套用 |
| 2026-11-08 | **主副分類只能填本科子項（五科一律）**：原本副分類可掛他科子項，改採 SS 2026-10-30 起的規則；`subject_profiles.json` 各科 `relatedTopics` 清空、scaffold 範本與各科 `SUBJECT.md` §2 同步；「科目搬入」加一步分類稽核 | 頻率熱圖、單元總覽、分類稽核只認本科子項，他科代號會被排除或報錯 |
| 2026-11-08 | **skill 正本與安裝**：帳號裡 8 個 exam-wiki 用 skill（add-to-wiki、exam-wiki-pipeline、exam-problem-split、exam-wiki-audit、exam-practice-sheet、subject-frequency-map、blackboard-solution-video、video-handout）備份進 `skills/`（exam-practice-sheet 改指 structural-exam-wiki、subject-frequency-map 改用根目錄 build_frequency）；新增規則 12「skill 以 repo `skills/` 為正本」 | 帳號安裝版與 repo 版各自演進已分岔，需要單一正本 |
| 2026-11-08 | 新增 `skills/exam-subject-migrate/`：把 SS 搬入的實際流程寫成 skill（盤點→去處對照→複製→規則寫進 SUBJECT.md→分類稽核→重產驗證→收尾），供 RC／SA／SD／SM 搬入時使用 | 讓其他科照同一流程搬入，不必每次重想 |
| 2026-11-09 | **根目錄說明檔精簡**：① 刪除 `CLAUDE-SOLVE.md`（10-29 起只剩轉址表），對照列併入 `CLAUDE-CODE.md`「由 skill 負責的流程」；各科 `SUBJECT.md`、`SS/檔案架構索引表.md`、`scripts/scaffold_subject.py`、`README.md` 的引用同步改指 `skills/exam-solve`；② CHANGELOG 由 `CLAUDE.md` 末尾移為根目錄 `CHANGELOG.md`，規則 3 與資料夾結構同步；寫 CHANGELOG 的 skill（exam-errata、exam-start-page、exam-subject-migrate、exam-wiki-audit、exam-wiki-pipeline、subject-frequency-map、unit-exam-intel）與 `skills/README.md` 改指 `XX/SUBJECT.md` §9／`CHANGELOG.md`，並重新打包；③ `CLAUDE-CODE.md` 刪除 STUDY 子項層級舊規格（七區塊），FREQUENCY 改指 `subject-frequency-map` | CLAUDE.md 常駐內容只留規則；解題流程早已改為 skill，轉址檔與重複段落徒增維護點 |
| 2026-11-09 | **SA 由獨立 repo `exam-wiki-SA` 搬入**（只搬檔案、不含 git 歷史；舊網站維持上線），細節見 `SA/SUBJECT.md` §9；共用腳本跟著修：① `render_problem_view.py` 併入 SA `md2view.py` 的「清單前補空行」（Python-Markdown 不認緊貼文字的清單）與 `**分析法：**` 頁首同步；② `unit_page_template.html` 併入 SA 的頁尾 `mathIn` 修正；③ `unit_page_template.html`／`build_frequency.py` 的「← 從這裡開始（SS 學習路徑）」改用科目代碼，該科沒有 `start.html` 時自動拿掉；④ 根目錄 `index.html` 五科入口改讀 `window[code+'_QUESTIONS']`（SA 暫用原 repo 儀表板 `SA_*`） | ① 會改變 SS 下次重產的結果：SS 98 頁中 81 頁有「文字後緊接清單」，目前渲染成「1. …<br />」純文字，重產後變成真正的清單（本次未重產 SS）；②③ 對 SS 已驗證：單元總覽只多一行 `mathIn(footer)`、頻率熱圖返回列保留 |
| 2026-11-11 | **停用 `unit-exam-intel`、`unit-formula-map`**：兩者已由 `unit-overview`（單元總覽）整合；SS、SA 已無舊 `study-`／`formula-given-` 頁，RC／SD／SM 尚無任何單元頁，故不做轉址頁。移除所有「尚未導入的科目改用舊 skill」的退路說法與轉址說明：`CLAUDE-SPEC.md` 教材表刪 `study-`／`formula-given-` 列；`CLAUDE-CODE.md`、`skills/README.md`（刪兩節）、`skills/unit-overview`、`skills/unit-lecture`（教材互連改為講義↔單元總覽兩顆按鈕，與現行講義一致）、`skills/subject-frequency-map`（分工表、Step 4 偵測表、附錄與 `scripts/` 副本同步為根目錄 v1.2）、五科 `SUBJECT.md` 設計法說明、`scripts/scaffold_subject.py`、`scripts/sync_taxonomy.py` 註解、SS／SA `README.md`、各科 `檔案架構索引表.md`、`SS/知識庫使用說明書.md`；重新打包 `unit-overview`、`unit-lecture`、`subject-frequency-map` 三個 `.skill` | 單元總覽已能產生完整內容，舊 skill 留著會讓新科目走回舊路 |
| 2026-11-11 | **移除 RC／SD／SM 科目資料夾裡的 `scripts/build_frequency.py`**（三份相同的舊版 v1.1，教材欄還在找已停用的 `formula-given-`）；三科 `scripts/` 只有這一檔，整個資料夾移除；三科 `檔案架構索引表.md` 刪掉對應那一行。之後一律用根目錄 `scripts/build_frequency.py`（v1.2，函式為舊版超集） | 規則 11：共用腳本只放根目錄一份 |
| 2026-11-11 | **RC 由獨立 repo `exam-wiki-RC` 搬入**（只搬檔案、不含 git 歷史；舊網站維持上線），細節見 `RC/SUBJECT.md` §9；共用部分跟著修：① `render_problem_view.py` 的 `pre()` 加「引言（> …）後緊接清單補空行」（RC-2009-1；對 SS／SA 全部正本渲染 0 差異）；② `unit_page_template.html` 圖例拿掉已停用的「📊 解析含互動圖」（併入 RC 版，SS／SA 下次重產才會反映）；③ `subject_profiles.json` RC `examFile` 與 `CLAUDE.md` 科目表的 RC 考卷檔名更正為實際的 `RC-YYYY_鋼筋混凝土設計與預力.pdf`；④ 根目錄 `index.html` 註解補 RC（暫用原 repo 儀表板 `RC_*`）；`CLAUDE.md` 專案說明補 RC 搬入日期 | ① 原本會把清單吃進引言；③ 24 份既有考卷都是簡稱檔名，`raw/exams/` 為證據不改名，改設定配合實檔 |
| 2026-11-11 | **`skills/exam-problem-split` 開工說明改為合併後路徑**：§0 改指 `structural-exam-wiki/XX/raw/exams/`、題目瀏覽頁一律用根目錄 `render_problem_view.py`（刪除 `md2view.py`／`gen_problems_view.py` 的分科說明）、規則 1 已在根目錄不用再改、`tagSystem` 補 `problemStatus` 只剩 RC／SD／SM；尚未搬入的科目先停下請使用者搬入；開頭補路徑慣例、exam-solve 改指 `skills/exam-solve/`；§2 證據圖擷取改指根目錄 `extract_figure.py`；重新打包 `.skill` | 原寫法是五科合併前的分科 repo 說法，照做會到舊 repo 找考卷、用已停用的渲染腳本 |
| 2026-11-11 | **SM 由獨立 repo `exam-wiki-SM` 搬入**（只搬檔案、不含 git 歷史；舊網站維持上線），細節見 `SM/SUBJECT.md` §9；共用部分跟著修：① `scripts/subject_profiles.json` SM 的 `methodAxis` 由 scaffold 誤設的「題型：分析計算／設計檢核／概念題／混合」更正為原 repo 實際使用的「分析法：總應力法／有效應力法／概念題／混合」（含判準），`codes` 依封存的 code-ref 補齊；② `audit_classification.py` 解析標頭別名補「分析法」（SM、SA 的標頭都寫 `**分析法：**`，原本整欄沒被比對）——SS、RC 稽核結果不變，SM 0 筆，**SA 新冒出 4 筆**（SA-2010-1～4 索引 `designMethod` 為「待分類」、標頭已寫分析法），未改 SA；③ 根目錄 `index.html` 註解補 SM（暫用原 repo 儀表板 `SM_*`）；`CLAUDE.md` 專案說明補 SM 搬入日期。另更正本表同日「RC／SD／SM 尚無任何單元頁」一句：SM 原 repo 有舊式 `study-SM-*`（8 頁）與 `formula-given-SM-*`（7 頁），尚未改成單元總覽（見 `SM/SUBJECT.md` §10） | ① 不改則 SM 儀表板與單元總覽的篩選選項與 96 題索引值對不上；② 稽核腳本才真的檢查得到 SM／SA 的分析法標頭 |
| 2026-11-11 | **SD 由獨立 repo `exam-wiki-SD` 搬入**（只搬檔案、不含 git 歷史；舊網站維持上線），細節見 `SD/SUBJECT.md` §9；根目錄只改 `index.html` 註解（補 SD，暫用原 repo 儀表板 `SD_*`）與 `CLAUDE.md` 專案說明搬入日期，**共用腳本未改**（`render_problem_view.py`、`build_frequency.py` 原 repo 版都是根目錄的舊版）。搬入時發現、列待使用者決定：① **`scripts/xcheck.py` 在合併後的架構下五科都掃不到 `XX/archive/wiki/`**（註解說舊目錄不存在時改掃封存處，但判斷以執行目錄為準）；原 SD 版以科目資料夾為準，實測 SD A=3、SM A=2、SA A=7、RC A=23、SS A=0——要不要掃已凍結的封存區屬五科通用決定；② SD 索引用 `analysisMethod` 欄位、75 種自由文字，與根目錄 `designMethod` 固定值不合；③ SD `raw/solutions/methods/` 8 份全是 RC 方法論殘留（5 份與 RC 相同、3 份為 RC 舊版），SD 無任何引用 | ① 影響五科稽核結果，不宜由單科搬家順手改；②③ 屬 SD 索引與 raw 內容，須使用者確認 |
| 2026-11-11 | **`scripts/audit_classification.py`：索引同時有 `designMethod` 與 `analysisMethod` 時，解析標頭對照 `analysisMethod`**（SD 分類軸定案時連帶修改，細節見 `SD/SUBJECT.md` §3、§9） | SD 把 99 題歸成四值寫進 `designMethod`、保留原長描述 `analysisMethod`，解析標頭「分析方法」寫的是長描述；不改會有 53 筆誤報。目前只有 SD 兩欄並存，SS／RC／SA／SM 稽核輸出改前改後逐字相同 |

## 2026-11-14 規範版本政策改為「一律用現行最新台灣規範」

- **[RULE]** 根目錄 `CLAUDE.md` 新增「規範版本」一節與重要規則 13：考古題一律依現行最新版台灣規範解題，不依考試年份；題目指定舊版台灣規範時仍用現行版、§5 註明差異；唯一例外為題目明確指定 ACI（RC）或 AISC（SS）。題目明確給定的數值、載重組合、係數、公式仍照題目用。既有解析不整批重解，遇到時依新規則改寫。
- **[SUBJECT]** 五科 `SUBJECT.md` §7 改寫：刪除「以考卷年份適用版本為準」，列出現行版本（RC 建築物混凝土結構設計規範 2023 年版；SD 建築物耐震設計規範及解說 111.10.1 生效；SM 建築物基礎構造設計規範 113.1.1 生效；SS 鋼構造建築物鋼結構設計技術規範 96 年版／99 年部分修正）；RC §8、SD §8 內「依考卷年份」字樣同步。`scripts/subject_profiles.json` codes 同步並加 `_meta.codePolicy`（規則 10）。
- **[SKILL]** `skills/exam-solve`、`exam-errata`、`exam-wiki-audit` 的 SKILL.md 改為現行台灣規範並重新打包 `.skill`；帳號端需重新安裝這三個 skill。
- 使用者指示（2026-11-14 對話）；版本資訊依內政部國土管理署公告、行政院公報查證。備份：裝置工作階段 `~/bk3/`。
- **[RULE] 2026-11-14 補充**：題目印出的舊規範公式、係數、φ、載重組合與載重因數、容許值、規範表格也改用現行台灣規範（考卷印在題目或提示裡也一樣）；照題目用的只限題意資料（幾何、材料強度、載重大小與位置、鋼筋規格與面積、斷面性質表、題目直接給的數值參數如 Lp、Lr、Cb、有效預力）。題目正本仍照錄考卷原式。CLAUDE.md、五科 SUBJECT.md §8 引言、exam-solve／exam-errata／exam-wiki-audit 同步並重新打包。
- **[RULE] 2026-11-14 補充**：重要規則 12 加註——更新 skill 時除寫回 repo `skills/` 並重新打包，還要把更新過的 `.skill` 檔直接傳到對話裡，讓使用者點檔案卡片按「Save skill」安裝。
- **[RULE] 2026-11-14 補充（容許值例外）**：考卷給的容許值若在現行規範允許範圍內（比現行規範嚴，或落在某一類別內，如 RC 預力構材 U／T／C 類）視為題目設計條件照用，§5 註明屬哪一類與須補的檢核；超出現行規範上限才改用現行上限。`CLAUDE.md`「規範版本」、`skills/exam-solve`、`exam-errata`、`exam-wiki-audit` 同步並重新打包 `.skill`。起因：RC-U4-1 批 1 盲解比對（RC-2007-4 的 $3\sqrt{f'_c}$ 屬現行 T 類、RC-2021-4 的 $1.6\sqrt{f'_c}$ 比 U 類嚴），使用者 2026-11-14 對話選定此通則。

## 2026-11-14 — SS、RC 儀表板相容 `KB_*` 變數

- **[FIX]** `SS/index.html`、`RC/index.html` 在載入 `dashboard-data.js` 後加相容段：有 `window.KB_*` 時轉成本科 `SS_*`／`RC_*` 變數。原因：兩頁是搬入前的舊版頁面，只讀科目前綴變數，而 `scripts/refresh_dashboard.py` 寫 `KB_*`；RC 今天重建 `dashboard-data.js` 後儀表板已顯示「找不到 dashboard-data.js」。未改用 `scripts/templates/dashboard-index.html`：兩頁有樣板沒有的功能（起點頁入口、結果列／清除篩選、手機版版面、題解新分頁開啟），改樣板會失去。
- `SS/dashboard-data.js` 改由 `refresh_dashboard.py SS` 重建（內容與索引一致，98 題）；SS 設計法篩選補「塑性分析」。
- 驗證：node 載入 `dashboard-data.js`＋相容段，SS 98 題／7 子項、RC 100 題／14 子項，未知子項 0、tags 空 0、設計法皆在篩選選項內。SA／SD／SM 的 `dashboard-data.js` 仍是科目前綴變數，與各自頁面相符，未動；之後對這三科跑 `refresh_dashboard.py` 前要先加同一段相容碼。

## 2026-11-14 — `render_problem_view.py` 頁首分析法欄位不再覆蓋年份

- **[FIX]** `scripts/render_problem_view.py`：同步 `**分析法：**` 到頁首 `meta2` 時，若該頁頁首尚無分析法欄位（最後一段是「YYYY 年（民國 …）」），改為附加一段，不再把年份覆蓋掉。只影響有 `meta2` 的頁面（目前為 SA）。發現於 SA 一致性整理（SA-2008-3、2008-4、2019-4 三頁已還原重產），詳見 `SA/wiki/queries/log.md` FIX-SA-CONSISTENCY。

## 2026-11-15 audit_classification.py：補「混合」設計法雙向比對

- `scripts/audit_classification.py` 與 `skills/exam-wiki-audit/SKILL.md` 附錄腳本：標頭設計法主值（括號前）含「混合」⇔ 索引為「混合」，不一致即報（原子字串比對放過「WSD / USD 混合」對索引 WSD，RC-2018-4 漏報）；重新打包 `skills/exam-wiki-audit.skill`
- 驗證：五科重跑，SS／RC／SA／SM 0 筆、SD 34 筆皆與修改前相同（無新增誤報）；合成測試（RC-2018-4 索引改 WSD、RC-2004-5 改 USD）兩題皆被報出
- 已知：skill 附錄腳本與 `scripts/` 版本原本就分岔（附錄缺 SD analysisMethod 對照，SD 報 87 筆；scripts 版另有已封存 wiki 的 C/D/E 檢查），本次未合併

## 2026-11-15 起點頁腳本：影片講義支援分集
- `scripts/parse_links.py`：清單「影片講義」段同一單元多行 → `video_handout` 存成 `[[標題, 網址], …]`（標題取檔名去掉單元代號）；只有一份時仍存字串
- `scripts/build_start.py`：`video_handout` 為清單時輸出「影片講義（圖文，N 集）：各集連結」，並逐一檢查相對連結
- 原因：SA 的影片講義每單元分 2–7 集，舊格式只容一份
- 驗證：SS 用新腳本 dry-run 無任何 `~` 變更，重產 `start.html` 與現有檔逐位元組相同
- 同步 `skills/exam-start-page/`（scripts、references/format.md）並重新打包 `skills/exam-start-page.skill`
- 同日追加：觀念講義影片（`lecture_anim`／`lecture_video`）也支援分集，存法與顯示同影片講義；SS 重產仍逐位元組相同

## 2026-11-17 移除版控中各科影片講義並更新 .gitignore（符合 GitHub 倉庫容量限制）
- 依使用者指示，將各科 `*/影片講義/`（共 1,123 份檔案，含 MP4 影片與截圖）自版控移除，改為本地存放不納入 Git。
- `.gitignore` 新增 `**/影片講義/`。
- 同步更新 RC、SA、SD、SM、SS 之 README.md，移除影片講義目錄說明。

## 2026-11-17 blackboard-solution-video：預設改為 Azure TTS 並新增斷點續跑
- `skills/blackboard-solution-video/`：
  - 配音預設改為 Azure TTS `zh-TW-HsiaoChenNeural`（台灣華語女聲），Gemini TTS 轉為備用（避開每日 quota 限制）
  - `tts_azure.py` 加入指數退避重試（最多 5 次）、日誌記錄 `tts_azure.log`，以及 `--resume` 斷點續跑功能
  - 新增 `run_tts_resume.bat` 供使用者一鍵續跑
  - 更新 `SKILL.md`、`references/lessons.md`、`scripts/kit/env.example`
  - 重新打包 `skills/blackboard-solution-video.skill`

## 2026-11-20 起點頁腳本：清單可省略影片段標題
- `scripts/parse_links.py`：
  - 「單元總覽／觀念講義／教科書」段後面直接接 YouTube 行（中間只有分隔線、沒有段標題）時，依序歸為公式記憶影片／觀念講義影片／教科書講解影片
  - 網站根目錄網址（有無結尾斜線）一律轉成 `index.html`
- 原因：SS 新清單把影片段標題換成分隔線，舊版會把影片誤塞進 overview／lecture／textbook；有段標題的舊格式解析結果不變

## 2026-11-21 新增 skill：youtube-upload
- `skills/youtube-upload/`（SKILL.md、scripts/yt_chapters.py）＋ `skills/youtube-upload.skill`；`skills/README.md` 列入「圖與影片」
- 分工：使用者選影片、縮圖、字幕三個檔；Claude 在內建瀏覽器填標題、說明（章節時間碼由 yt_chapters.py 從 timeline.json＋講稿.md 算出）、兒童設定、字幕語言、權限、等檢查、發布並驗證
- 原因：RC-U1-1 上傳時確認原生檔案視窗只能由使用者操作；心算章節時間出錯（F 章 12:32 → 實為 12:12），改由腳本產生

## 2026-11-21～22 RC 講義正確性檢查與「φ 過渡式＋梁須拉力控制」全庫勘誤
- 依據 112 年版《建築物混凝土結構設計規範》表 21.2.2 及 §9.3.3.1，全面修正 φ 過渡式為規範原式（SD420 取 εty = 0.002、分母 0.003，界限 0.005）及非預力梁須拉力控制要求。
- 15 題解析勘誤（答案改變 5 題：RC-2019-1、2024-1、2015-3、2011-3、2011-2），RC-2015-2／2016-1／2019-1 退回 unverified。
- 下游同步：15 題問題視圖、question_index.json、dashboard-data.js、單元總覽（RC-U1-1、U1-2）、講義（lecture-RC-U1-1、U1-2、U3-3、U4-1）修正與 6 份 PDF 重印。

## 2026-11-22 SA 觀念講義 6 份正確性檢查與更正
- 完成 SA-U1-2、U1-3、U2-1、U2-3、U2-4、U3-2 手算範例重算與題解 boxed 答案核對。
- 修正：U2-4 §16 精選③ 最大正彎矩問句、U2-3 轉角個數、U1-2 Pratt 桁架節間數、U3-2 弦剪力反號理由。
- 移除失效之 Keynote 連結、更新過時題數與分類敘述；6 份 PDF 重編。

## 2026-11-22 SS 觀念講義 5 份正確性檢查與修正
- 依檢查報告修正 lecture-SS-U1-1、U1-2、U1-3、U1-4、U2-3：Cv 彈性段係數、ASD Fb 式、包覆型 SRC 強度與勁度係數、塊狀剪力依我國極限設計法規範以大小擇一式為主線、U 值表改我國值 0.90/0.85/0.75。
- 修正 M22 標準孔徑為 24 mm、重繪圖解；相關 Python 繪圖腳本同步更新並重編 5 份 PDF。

## 2026-11-26 五科儀表板站內閱讀器提示修正
- `SS/`、`SA/`、`RC/`、`SM/`、`SD/` 的 `index.html`：首次授權提示「選擇 exam-wiki-XX 資料夾」與選錯資料夾的 alert「請選擇 exam-wiki-XX 資料夾本身」，改為「選擇 XX 科目資料夾」（比照共用樣板 `scripts/templates/dashboard-index.html`）。
- 原因：搬入五科合一 repo 後已無 exam-wiki-XX 資料夾，舊提示會讓使用者選錯；閱讀器實際檢查的是所選資料夾下的 `raw/solutions/`，即科目資料夾。
- 頁面標題、副標、頁尾、匯出 PDF 頁首的 exam-wiki-XX 字樣為名稱標籤，未動。SD 另記於 `SD/SUBJECT.md` §9。

## 2026-11-28 知識庫升級：全站知識索引、信任標章、驗算腳本留存、概念字典與跨科脈絡
- 新增 `scripts/build_kb_index.py`：從五科正本（解析 §2／§3／§3.5、題目正本、question_index、audit-ledger）編譯 `kb/` 六檔——`search.html`（五科全站搜尋，同義詞展開）、`traps.html`（陷阱字典 1,678 條／451 題）、`l3.html`（L3 深層知識 1,695 條／452 題＋L3 熱點）、`concepts.html`（概念字典、跨科脈絡、規範條文反查）、`trust.html`（可信度總覽與人工複核待辦）、`kb-data.js`。根目錄 `index.html` 加入口。
- 489 頁題目瀏覽頁頁首加信任標章（`<!--trust-->…<!--/trust-->`，每頁只動這一行）；狀態由 audit-ledger 與 `verificationStatus` 推得，不另存欄位。首次結果：人工已核 6、盲解一致 293、勘誤已落實 158、分歧已裁定 5、盲解後有修改 26、勘誤後待複驗 1。`render_problem_view.py` 借他題當版型時會拿掉該題標章。
- 新增根目錄 `concept_vocabulary.json`（167 個概念、同義標籤＋上位概念＋搜尋別名，confirmed 全 false 待審）與 `cross_subject_links.json`（5 條單元層跨科脈絡，待審）；兩者只供索引，不改各科 tags 與分類。
- 規則：`CLAUDE.md` 新增規則 14，規則 1 勘誤可動檔案加 `verify_XX-YYYY-N.py`、條件 ② 要求留存驗算腳本、條件 ③ 下游加重跑 build_kb_index；`CLAUDE-SPEC.md` 新增 `codeClauses` 欄位與規範代碼表、`verify_*.py` 格式、tags 沿用字典寫法；`CLAUDE-CODE.md` FIND／UNVERIFIED 補網頁版。
- skills：`exam-errata`（驗算腳本存檔、codeClauses、重跑索引）、`exam-solve`（同）、`exam-wiki-audit`（ledger 更新後重跑索引）改寫並重新打包 `.skill`。
- 正本缺漏（索引照實呈現、未補）：38 題正本沒有陷阱段落、36 題沒有 L3 段落（SA、SD 為主；另 RC-2006-1 的 L3 寫成變數層而非深層知識，未抽取），`--check` 會逐題列出。
- 原因：題庫的知識鎖在單題文章裡無法橫向查；盲解結果只在 ledger 看不到；勘誤驗算程式用完即丟；舊 wiki 已證明手抄副本會脫鉤，所以一律改為由正本編譯的衍生視圖。

## 2026-11-28 新增考卷自動下載：scripts/fetch_exams.py
- 從考選部「考畢試題查詢平臺」（wwwq.moex.gov.tw）下載結構工程技師試題：GET `wFrmExamQandASearch.aspx?y=<年>` 找標籤含「結構工程技師」的類科，以現行六科名稱對得最多者選出高考那場（2002、2003 同年還有檢覈考試，科目名稱不同），再依科目名稱取 `wHandExamQandA_File.ashx?t=Q&code=…&c=…&s=…&q=1`。官網每年的考試／類科／科目代碼都不同，不寫死。
- 存成 `XX/raw/exams/XX-YYYY_<examFile>.pdf`（檔名取自 `scripts/subject_profiles.json`）；既有考卷一律不覆蓋，`--verify` 只比對、不同時官網版另存 `*.moex-YYYYMMDD.pdf`；每份下載在該科 `wiki/queries/log.md` 記來源代碼與 MD5。
- 實頁驗證：2002（091310，略過 091091／091261 檢覈）、2010（099220）、2019（108180）、2024（113190）、2025（114180）、2026（115180）。既有 `SS-2019_鋼結構設計.pdf` 與官網檔同為 158,171 bytes，確認本庫考卷即來自此平台。
- **115 年（2026）結構工程技師試題官網已公布**（考試代碼 115180），本庫尚未收錄。
- Cowork／Claude 沙盒連不到 moex.gov.tw（網路白名單），腳本由使用者在自己電腦執行；`CLAUDE.md`（資料流、資料夾結構、規則 1 註記）、`CLAUDE-CODE.md`（維護段落）、`skills/exam-solve`（開始前第 3 步）同步，重新打包 `exam-solve.skill`。
- 同日：下載流程包成 skill `skills/exam-fetch/`（＋`exam-fetch.skill`）：確認範圍 → 給使用者完整指令 → 驗收檔案、頁數與 log 來源 → 交給 exam-solve；`skills/README.md`、`CLAUDE-CODE.md` 列入。
- 同日：`exam-fetch` 加「computer use 代跑」：device_bash 在 `.work/` 寫批次檔，computer use（檔案總管 click 等級，只雙擊不打字）執行，讀 `.work/fetch.log` 驗收；手動執行改為備案。驗收加「第一頁抬頭目視」。實測下載 115 年五科考卷成功。

## 2026-11-28 五科講義精選題練習卷＋exam-practice-sheet 題首定位修正
- 依 35 份 `XX/study/lecture-XX-Un-m.html` 末節「時間有限就練這 5 題」的 ①–⑤，產生 173 份單題練習卷（35×5，SS-2023-3、SM-2025-3 兩單元共用）：`XX/study/practice/<題號>-practice.html/.pdf`，各科 `study/practice/精選題索引.md` 列出單元→題號→配分→建議時間。
- `skills/exam-practice-sheet`：題首／共用公式區的 y 座標改取該行第一個非空白 span 頂端（原取行 bbox）。行內有高公式（如 SD-2023 第四題 k=16π²）時行 bbox 會往上撐到上一行，造成本題切入上一題最後一行、上一題末行被切掉。重新打包 `exam-practice-sheet.skill`。
- 使用者電腦的 Cowork VM 無 Chromium（playwright 下載被白名單擋），HTML 在本機產生、PDF 於雲端 Chromium 轉印後寫回。
- 同日：35 份 `XX/study/lecture-XX-Un-m.html` 的「精選 5 題」節，①–⑤ 每題題號旁加「🖨️ 練習卷」按鈕（`a.pdfbtn`，連到 `practice/<題號>-practice.pdf`，新分頁開啟可直接列印；列印講義時按鈕隱藏）；`<head>` 加一段 `#pdfbtn-css` 樣式。只動這兩處，重跑會先移除舊按鈕再加。

## 2026-12-03 五科觀念講義優化（35 份）
- 115 年（2026）新題同步進 20 份講義的對照表與題數敘述；5 份加註索引對帳；`.fig svg` CSS 修正 11 份；4 張舊圖標籤修正；新增 9 張程式繪製圖；35 份 PDF 全部重出。
- 新增 `scripts/fixes/lecture_sync_2026.py`、`scripts/fixes/lecture_added_figs_2026_12.py`（一次性、可重跑）。細目見五科 `wiki/queries/log.md` 同日條目。

## 2026-12-03 根目錄 index.html 更新＋SS／SA／SM 儀表板資料補 115 年
- 根目錄 `index.html`：各科卡片下方加「從這裡開始／出題頻率／題庫」三個入口；加五科合計題數與考年範圍；收錄到最新考年的科目標「含 115 年」；SA、SM 的單元數改讀 `XX_UNITS`（原顯示「—」）；註解與頁尾說明更正為現況（SS／RC／SD 為 `KB_*`，SA／SM 仍是原 repo 格式）。
- `SS/dashboard-data.js` 以 `refresh_dashboard.py SS` 重產（98 → 102 題）；`SA/`、`SM/dashboard-data.js` 沿用原格式由索引補 2026-1～4（各 96 → 100 題）。五科入口現為 SS 102／RC 104／SA 100／SD 103／SM 100，合計 509 題、2002–2026。
- 原因：入口頁題數讀各科 `dashboard-data.js`，三科尚未同步 115 年新題，卡片仍顯示舊題數與 2002–2025。
- 同日：五科 `XX/index.html`「原始考卷 PDF（2002–2025）」標題改為 2002–2026 並由題庫考年自動帶出（使用者指示，五科一起改）。
| 2026-12-03 | **五科 `frequency-XX.html` 重產**（`scripts/build_frequency.py` v1.2，五科對帳皆通過）：SA、SM 由 24 考年／96 題更新為 25 考年／100 題（補 115 年 4 題），觀察記在各科 `wiki/queries/log.md`；SS（102 題）、RC（104 題）、SD（103 題）11-29 已含 2026，本次內容不變、只更新頁首日期 | 115 年題目入庫後，SA／SM 的頻率熱圖還停在 2025 |

## 2026-12-05 新增 skill `unit-flashcards`（單元純文字閃卡，五科通用）
- 新增根目錄 `scripts/build_flashcards.py`、`scripts/flashcards_template.html`：`XX/study/data/flashcards-<名稱>.json` → `XX/study/flashcards-<名稱>.html`（單頁自足；`--check` 檢查資料檔與產出是否同步）。
- 新增 `skills/unit-flashcards/`（SKILL.md＋腳本與樣板備份）與 `skills/unit-flashcards.skill`；`skills/README.md` 補說明；根目錄 `CLAUDE.md` 資料流、scripts 清單、規則 7 各補一句閃卡。
- 原因：使用者讀完 SS-U1-1 教科書拉力篇後要一組可保留的必記重點閃卡，試過帶圖版後決定用純文字版，並要求打包成五科通用的 skill。第一份為 SS-U1-1 拉力篇（14 張）。

## 2026-12-05 五科教科書講義純文字閃卡全數產出＋數學式改用 KaTeX LaTeX（38 份、616 張）
- 依 `unit-flashcards` 流程補齊五科其餘教科書講義閃卡：RC 7 份（119 張）、SA 6 份（98 張）、SD 7 份（106 張）、SM 8 份（123 張）、SS 10 份（170 張，含 U1-1 拉力篇），合計 38 份 `XX/study/data/flashcards-*.json` 與對應 `XX/study/flashcards-*.html`。
- 共用腳本 `scripts/build_flashcards.py`、`scripts/flashcards_template.html` 與 `skills/unit-flashcards` 改版：頁面改載入 `study/assets/katex/`（離線可用）以 auto-render 渲染 `$...$`，並檢查 `$` 不成對與 `$` 外上下標；38 份資料檔同步將數學式改寫為 `$...$` LaTeX 並重產 HTML，五科 `--all --check` 全數無錯誤、無警告。
- 尚待處理：各科 `start.html` 尚未加入閃卡入口連結；`SS-U2-3`（與 `U1-4` 概念篇）工地銲接風速門檻教材數字不一致（題解 10 m/s、單元總覽 5 m/s／氣體遮護 2 m/s），待確認後補卡。

## 2026-12-05 五科 start.html 加入閃卡入口
- `scripts/parse_links.py` 新增清單段落「閃卡」（→ `start-links.json` 單元欄位 `flashcards`，標籤沿用教科書檔名尾碼對照，無尾碼為「閃卡」）；`scripts/build_start.py` 在各單元「記公式」欄列出閃卡、頂部統計加「組閃卡」、STEP 4 說明提到閃卡。`skills/exam-start-page/` 腳本備份與 `references/format.md` 同步、重新打包。
- 五科 `study/data/start-links.txt` 末尾加「閃卡」段（使用者 2026-12-05 提供的 38 個 GitHub Pages 連結），合併進 `start-links.json` 並重產 `start.html`；找不到的相對連結 0。
- 順帶：重產時題數依現行 `question_index.json` 更新（如 SS 98 → 102 題）。SM-U1-5 動畫版講義影片標題沿用 JSON 原值（清單版標題空白不同，未覆蓋）。

## 2026-12-20 全庫稽核報告修正（儀表板、題目頁、斷鏈、工具、部署）
- 儀表板：SA／SD／SM `index.html` 補 `KB_* → XX_*` 相容橋接（SA 欄位解析相容 7 欄格式）；`scripts/refresh_dashboard.py` 寫檔前檢查 `index.html` 是否有橋接，沒有就略過並警告（`--all` 不會再把舊頁弄成空白）。五科儀表板在瀏覽器實測題數正常。
- `scripts/render_problem_view.py`：借他題頁當版型時，頁首（`<title>`、`<h1>`、SA `meta2`、SD `sub`、單元／講義按鈕）依索引重設，目標頁不存在就拿掉按鈕（SM 全拿掉時放「回題庫瀏覽」）；新增 `--fix-header` 讓既有頁也能重設。正本裡的相對 `href` 也改指 `../../raw/solutions/<id>/`。以 `--fix-header` 重渲染 115 年 20 頁（只有頁首與 problem.md 連結變動，內文不變）。
- 題目瀏覽頁斷鏈：其餘 420 頁 `<main>` 內 424 個相對連結（`XX-YYYY-N-problem.md`、跨題 `../XX-…/….md`）就地改指 `raw/solutions/`；五科 problems-view 相對 href／src 斷鏈 444 → 0。`SA/raw/solutions/SA-2025-1/figs/SA-2025-1-figures-preview.html` 圖片路徑 `figs/…` → 同層。
- `scripts/xcheck.py`：衍生層資料夾改以 repo 為基準判斷（從根目錄跑 `xcheck.py SS` 原本衍生層 0 檔、A=B=C=0，修正後與在科目資料夾跑一致：A=52、B=1、C=8）；衍生層找不到檔時印警告。
- `scripts/build_kb_index.py`：全站搜尋高亮改為先在原文找命中區段、合併重疊、略過 `$…$` 內的命中再逐段跳脫（搜 mark／lt／amp 不再切壞標籤）；已重跑，`kb/` 重產。
- KaTeX 改本機：五科 173 份練習卷 → `../assets/katex/`；SS／SA／SD／SM `index.html` 與 `scripts/templates/dashboard-index.html` → `study/assets/katex/`；`skills/exam-practice-sheet` 產生器同步改本機並重新打包 `.skill`。
- 起點頁：`SS/study/data/start-links.json` 加 SS-U2-2 單元總覽、`SM/study/data/start-links.json` 加 SM-U2-1 觀念講義，重跑 `build_start.py`。
- `skills/struct-diagram.skill` 依目錄重新打包（排除 `__pycache__`，12 個項目逐檔比對一致）。
- 部署瘦身：新增 `scripts/prune_deploy.py`，`deploy-pages.yml` 上傳前在 CI 副本刪除工具資料夾、`.py`、`raw/solutions` 未被任何頁面或 .md 以檔名引用的 PNG／SVG／PPTX（約 192 MB；HEAD 測試部署包 887 → 約 695 MB），repo 不動；在暫存 worktree 實測刪除前後頁面斷鏈沒有增加。講義／教科書 PDF（約 364 MB）仍在部署包內，長期要再省需另做決定。
- SD 10 題解析正本標頭主副分類同步索引（使用者同日指示；非勘誤，內文不變），`audit_classification.py SD SD` 10 題 → 0，細目見 `SD/wiki/queries/log.md` HEADER-SYNC。

## 2026-12-20 複查後補修
- `scripts/prune_deploy.py`：`--apply` 只在 GitHub Actions（`GITHUB_ACTIONS=true`）執行，本機要刪須另加 `--force`；本機未追蹤的 `.work`、`_archive`、`解題過程影片` 不列入試算。
- SA-2022-1、SA-2022-4 題目頁頁首依索引重設（`render_problem_view.py --fix-header`）。
- 根目錄 `index.html` 頁尾與註解拿掉「SA、SM 仍用原 repo 格式」的過時說明（五科都已是 `KB_*`）。
- `SS/study/data/start-links.txt` 補 SS-U2-2 單元總覽、`SM/study/data/start-links.txt` 補 SM-U2-1 觀念講義，與 `start-links.json` 一致。

## 2026-12-21 SS 稽核報告修正
- 只動 SS：方法論 6 份、解析正本 4 題（文字修正，數值不變）、單元總覽資料 4 份、講義／教科書 HTML、說明文件 98→102 題；細目見 `SS/wiki/queries/log.md` AUDIT-FIX。
- 重跑 `build_kb_index.py`，`kb/kb-data.js` 重產。
- 未 commit；規範數值（工地銲接風速／溼度、$C_b$ 現行式、$G$、腹板寬厚比）待使用者核對原文。
- 同日續：使用者核定規範數值（工地銲接 85%／氣體遮護銲 2 m/s、$C_b$ 用台灣 §7.2 端彎矩比式、$G=810$、腹板 $68/\sqrt{F_y}$），已同步 SS 方法論、SS-2006-2、單元總覽、閃卡、教科書與講義，`kb/` 重產；細目見 `SS/wiki/queries/log.md` CODE-VALUES。

## 2026-12-21 卡關紀錄新增兩欄
- `skills/add-to-wiki/SKILL.md`：卡關紀錄格式加上「我當時假設了什麼」「追問到底的原因」兩欄與填寫規則（不可替使用者編造假設；原因要追到能直接改正為止），回報時集中詢問待補項目；已重新打包 `skills/add-to-wiki.skill`。
- 五科目前都還沒有卡關紀錄，沒有舊檔需要補欄。

## 2026-12-22 SM 科稽核報告 10 項修正
- 依使用者提供的唯讀稽核報告全部處理：方法論 5 檔、儀表板與題目頁導覽、講義與教科書同步 115 年、稽核帳本、說明文件、7 題補陷阱／L3、新增 U1-2 講義、U1-4 單元總覽與講義、U2-1 單元總覽；`SM/wiki/queries/_staging/` 移到 `SM/archive/_staging/`（未刪）。細目見 `SM/wiki/queries/log.md` 與 `SM/SUBJECT.md` §9。
- `kb/` 重產（只有 SM 資料變動）；`verificationStatus` 未動。未 commit。

## 2026-12-22 SM 複檢後補修（影響共用腳本）
- `scripts/build_kb_index.py` 的 `SAFE_EDIT` 補認「答案與計算未變」，修正 SM 7 題信任標章誤標「盲解後有修改」；其他四科標章不變。`kb/` 重產。
- `SM/study/data/start-links.txt` 補 4 份新教材；SM-2026-4 補 `codeClauses`。細目見 `SM/wiki/queries/log.md` AUDIT-FIX-2。未 commit。

## 2026-12-22 SD 科稽核報告 7 項修正
- 依使用者提供的唯讀稽核報告處理：7 份教科書補 115 年並重出 PDF、儀表板篩選與教材連結、起點頁、說明文件、索引 `number`、RC 殘留方法論移到 `SD/archive/`；細目見 `SD/wiki/queries/log.md` AUDIT-FIX。
- `kb/` 重產（SD 115 年 4 題入帳）；共用腳本未改，`verificationStatus` 未動。未 commit。

## 2026-12-22 耐震規範依據更新為 113 年 3 月 1 日修正版
- 依使用者指示，五科引用的《建築物耐震設計規範及解說》改以 113.3.1 修正版為現行版；`SD/SUBJECT.md`、`RC/SUBJECT.md`、`SM/SUBJECT.md` §7、`scripts/subject_profiles.json`、`CLAUDE-SPEC.md`（`TW-SEIS@113`）同步。
- 五科的數值答案都沒有改變；SD 有 20 題解析更新（其中 SD-2024-3、SD-2020-4 說明有誤已勘誤），講義、教科書、閃卡同步並重出 6 份 PDF。RC、SS、SM、SA 沒有受影響的題目，解析未動。細目見 `SD/wiki/queries/log.md` CODE-UPDATE。
- 新增 `SD/raw/codes/`（規範公報與來源）。`kb/` 重產。未 commit。

## 2026-12-23 SM 新增現行基礎規範原文
- 新增 `SM/raw/codes/`（建築物基礎構造設計規範 112 年版全文 PDF 與 `SOURCES.md`）；`SM/SUBJECT.md` §7、`SM/檔案架構索引表.md`、`scripts/subject_profiles.json` 指向原文。題解未改，核對結果見 `SM/wiki/queries/log.md` CODES。未 commit。
- 同日續：依規範原文勘誤 SM-2023-3 ㈡（1407.6 → 2313.0 kN，使用者核定），U2-2 教材同步，`kb/` 重產；細目見 `SM/wiki/queries/log.md` FIX-SM-2023-3。未 commit。

## 2026-12-23 RC 稽核報告與 study 檢視報告修正
- 新增 `RC/raw/codes/`（建築物混凝土結構設計規範 112 年版全文含 113 年勘誤、勘誤表、`SOURCES.md`）；`RC/SUBJECT.md` §7、`scripts/subject_profiles.json` 指向原文。
- 依原文勘誤 RC 題解與方法論：RC-2003-3 結論 不符合 → 符合、RC-2020-1 $A_s$ 58.92 → 57.17 cm²、RC-2007-1 有效翼寬、RC-2026-3 接頭強度；其餘勘誤答案不變。7 冊教科書同步 115 年並改用 `scripts/build_textbook.py`，21 份 PDF 重出；細目見 `RC/wiki/queries/log.md` AUDIT-FIX。
- `kb/` 重產；`verificationStatus` 未動。共用腳本未改。未 commit。

## 2026-12-23 五科共用教材腳本與 PDF 瘦身（SS/study 檢視報告）
- 新增 `scripts/build_textbook.py`（教科書共用組裝器，各科 `build.py` 改薄殼）、`scripts/print_pdf.py`（講義／單元總覽／教科書列印，改用 TrueType 中文字型）、`scripts/compress_pdf.py`（無損壓縮＋逐頁驗證）、`scripts/add_material_links.py`（講義補教科書／閃卡連結與手機樣式）。
- `scripts/render_problem_view.py`：返回按鈕依來源頁決定（`--fix-follow`、`--fix-empty-nav`）；`scripts/build_unit_page.py` 與樣板加教科書／閃卡連結、列印時頁首檔名可讀；`scripts/build_kb_index.py` 的 `SAFE_EDIT` 補認「答案不變」的寫法，誤標的「盲解後有修改」恢復。
- `scripts/prune_deploy.py`：部署時另排除 `study/practice` 沒有頁面連到的 HTML（PDF 保留），repo 不動。試算部署包約 474 MB（可排除 280 MB）。
- PDF 肥大主因是列印時用 CFF 格式的 Noto Sans CJK，Chrome 會拆成大量 Type 3 小字型；改用 TrueType 後五科 study 的 PDF 約 349 → 209 MB。
- SS 內容修正見 `SS/wiki/queries/log.md` STUDY-REVIEW；其他科的套用見各科 log。
- `skills/unit-textbook`、`unit-lecture`、`unit-overview` 改用上述共用腳本並重新打包 `.skill`。`kb/` 重產；`verificationStatus` 未動。未 commit。

## 2026-12-23 SD、SM study 檢視報告修正
- 新增 `unit-SM-U1-2` 單元總覽；兩科講義、教科書補起點頁、教科書、閃卡連結與手機版面；51 份教材 PDF 重出（108.7 → 47.9 MB），79 份練習卷 PDF 壓縮（47.0 → 35.8 MiB）。細目見 `SM/wiki/queries/log.md`、`SD/wiki/queries/log.md` STUDY-FIX。
- `kb/` 重產；`verificationStatus` 未動。未 commit。

## 2026-12-25 五科共用教材腳本第二輪（SS/study 第二輪檢視報告）
- 新增 `scripts/study_links.py`：教材、解題影片（`start-links.json` 為準）、練習卷 PDF、題號連結的共用對照，由下列產生器匯入。
- `build_textbook.py`、`add_material_links.py`：本文純文字題號自動連到題目頁。`build_unit_page.py`＋樣板：影片改讀 `start-links.json`，加 🖨️ 練習卷。`build_frequency.py`：教材欄加教科書／閃卡，影片同上。`build_start.py`＋`start.css`：加練習卷連結。
- `build_flashcards.py`＋樣板：進度計數、標籤篩選、清除紀錄、全部記住的提示、單元教材連結、列印樣式。
- `render_problem_view.py`：新增 `--fix-ui XX`（手機／列印樣式、頁首工具列）；`[[題號]]` 徽章可點。
- `build_kb_index.py`：§3 沒寫陷阱時，改讀「涉及陷阱」專節與 §2 的陷阱清單。陷阱字典 1840 條、491 題；SS 102 題全部有陷阱，SA-2016-3、SD-2004-5 一併受惠。信任標章不變，`kb/` 重產。
- 五科都已套用；RC、SA、SD、SM 依使用者決定於同日重建並重印 91 份 PDF，細目見各科 log STUDY-REVIEW-2。
- `build_textbook.py`：算式裡「<」後緊接字母時自動改成 `&lt;`，避免瀏覽器吃掉後文（RC、SA 共 16 處）。
- `kb/trust.html` 表格、講義標題算式在手機上可左右捲動。
- `.gitignore`：`*/study/practice/*.html`（練習卷 PDF 的中間檔，173 個、約 86 MB）不再進版控，PDF 照舊；使用者決定。
- `skills/unit-flashcards`、`exam-start-page`、`subject-frequency-map`、`unit-overview`、`unit-lecture` 同步並重新打包 `.skill`。`verificationStatus` 未動。未 commit。

## 2026-12-25 五科共用腳本：知識字典讀取、圖檔瘦身、概念徽章（SA/study 第二輪檢視報告）
- `build_kb_index.py`：認得「## §3」標題與縮排的 L3 標題；沒有陷阱段落時改讀 §1「常見誤讀」表；「知識點∣說明∣卡關」三欄表正確拆欄、不再把表頭當條目；題意改讀題目正本的考卷原文（原有 195 題只顯示「見題目正本」）。陷阱 1840 → 1909 條（491 → 509 題全有），L3 479 → 481 題；信任標章不變，`kb/` 重產。
- 新增 `scripts/svg_slim.py`：刪除內嵌 SVG 曲線上多餘的取樣點，外觀不變。教科書在 `textbook.json` 加 `"slimSvg": true` 才套用（目前只有 SA）；講義可直接對 HTML 執行。
- `render_problem_view.py`：舊概念代號 `[[CONCEPT-ID]]`（18 種）轉成全站搜尋連結；其他科的解析沒有這類代號，頁面不受影響。
- `build_unit_page.py`：新增選用欄位 `designMethodPrefix`（SA 用「指定解法：」）。
- `skills/unit-lecture`、`unit-overview`、`unit-textbook` 補上述用法並重新打包 `.skill`。未 commit。

## 2026-12-25 unit-lecture skill：講義附圖腳本位置與共用樣式（SM/study 第三輪檢視報告）
- `skills/unit-lecture`：附圖腳本統一放 `XX/study/figs-src/lecture-XX-Un-m/`；同頁多張圖的箭頭 id 要加前綴；SM 講義也改用共用 `lecture.css`。已重新打包 `.skill`。SM 的修改細目見 `SM/wiki/queries/log.md` STUDY-REVIEW-3。未 commit。

## 2026-12-25 五科共用腳本：圖檔瘦身、徽章連結、起點頁（SD/study 檢視報告）
- `svg_slim.py`：含箭頭標記的圖不再整張跳過，只保留帶標記的元素，其他曲線照樣簡化。
- `render_problem_view.py`：概念代號對照表加入 SD 的 15 個；`--fix-ui` 會把既有頁面中純文字的題號、概念徽章換成連結（這次只對 SD 執行）。
- `build_start.py`：單元同時有 `solutions`（影片）與 `practice`（精選題）時，把沒有影片的精選題接在影片後面；目前只影響 SD-U1-2。
- `skills/unit-lecture`：附圖腳本位置與共用 `lecture.css` 的說明加入 SD，已重新打包 `.skill`；`skills/README.md` 的腳本路徑同步。SD 細目見 `SD/wiki/queries/log.md` STUDY-REVIEW-3。未 commit。

## 2026-12-25 共用腳本：RC 省略科目碼的題號連結、反引號題號（RC/study 第三輪檢視報告）
- `study_links.py`：新增 `SHORT_ID`（目前只有 RC），本文「2007-3」這類省略科目碼的題號也連到題目頁；頁面不存在、年份區間、接在他科題號後的不連。其他四科輸出不變。
- `render_problem_view.py`：概念代號對照表加入 RC 的 5 個；正本用反引號寫的題號，題目頁存在就做成徽章連結（`--fix-ui` 這次只對 RC 執行；其他科下次重產才會反映）。
- `skills/unit-lecture`：附圖腳本位置與共用 `lecture.css` 的說明加入 RC，已重新打包 `.skill`。RC 細目見 `RC/wiki/queries/log.md` STUDY-REVIEW-3。未 commit。

## 2026-12-25 規範條文標註補齊與反查頁進度（使用者詢問 kb/concepts.html 條文是否只有這些）
- SS、RC、SD、SM 的 `codeClauses` 整批核對回填：由 23 題、59 條增為 261 題、288 條；SA 未做。各科細目見 `XX/wiki/queries/log.md` CODE-CLAUSES。
- `build_kb_index.py`：「規範條文反查」加上各科標註進度，條文依規範分組、依條號數字大小排序。
- `CLAUDE-SPEC.md`、`CLAUDE.md`：`TW-SS` 拆成 `TW-SS-LRFD`／`TW-SS-ASD`／`TW-SS-CONST`（三本條號重複）；補標註原則與空陣列的意義。`skills/exam-solve` 的範例代碼尚未同步。未 commit。

## 2026-12-25 RC、SS 規範依據勘誤，知識庫頁資料檔加版本
- 條文標註時發現的疑點經使用者指示更正：RC 16 題、SS 11 題（答案改變與下游見 `RC/wiki/queries/log.md`、`SS/wiki/queries/log.md` ERRATA）。
- `build_kb_index.py`：`kb/*.html` 改以 `kb-data.js?v=<內容雜湊>` 載入資料。原因：使用者重整後反查頁仍顯示舊進度，是瀏覽器快取了舊的 `kb-data.js`；內容一變網址就變，不會再拿到舊檔。直接開本機檔案、`prune_deploy.py` 不受影響。未 commit。

## 2026-12-25 規範條文反查加上條文標題與原文（使用者：「條號，少條文，希望能看到條文內容」）
- 新增 `clause_texts/`（6 檔、291 條）：由各科 `raw/codes/` 的現行規範照錄條文本文，附 PDF 頁碼；公式與表格對照頁面影像轉成 LaTeX。原文疑似誤植處照印並加〔編註〕。
- `build_kb_index.py`：讀 `clause_texts/` 產生 `kb/clause-data.js`（只有反查頁載入，點開才排版公式）；已標條號缺原文時列出「條文原文缺漏」，檔案格式錯誤則停止寫檔。
- `CLAUDE-SPEC.md` 新增「條文原文檔」一節，`CLAUDE.md` 目錄同步。未 commit。

## 2026-12-25 規範版本規則補例：考卷印的 Ec 舊式也改用現行式（使用者決定）
- `CLAUDE.md`「規範版本」加例：考卷印 $E_c=15{,}000\sqrt{f'_c}$ → 用 112 年版 §19.2.2.1(b) 的 $12{,}000\sqrt{f'_c}$；考卷直接給 $E_c$ 或 $n$ 的數值則照用。RC 7 題同步更正（5 題答案改變），見 `RC/wiki/queries/log.md` ERRATA。未 commit。

## 2026-12-27 五科閃卡複習功能升級（使用者貼上檢視報告，三批全做；FLASHCARD-REVIEW）
- `flashcards_template.html` 改版：題號連結、三段自評（忘了同輪再考、猶豫 1 天、秒答 1／3／7／14 天）、整卡點擊與滑動、手機底部操作列、清單速覽、速讀版與默寫卷列印、深淺色、接續上次、進度碼。
- 新增 `flashcards_store.js`（進度讀寫唯一正本，localStorage `ew_fc_v2`，以題目文字的代碼辨識卡片）與 `flashcards_legacy.json`（改版前卡序，只供換算舊紀錄，不可更新）。
- `build_flashcards.py`：新欄位 `hint`、`sec`、`id`；每科多產一頁 `flashcards-XX-review.html`；寫檔時整科一起重產；排版檢查加強。沒有另寫 `build_flashcards_review.py`，避免混考頁忘了重產。
- `build_start.py`：起點頁顯示每冊「已熟／到期」與全科混考入口。`study_links.py` 加閃卡清單與卡片代碼。
- 深淺色切換只在閃卡頁；其他教材圖檔顏色固定，維持淺色（使用者先前決定）。
- `skills/unit-flashcards` 同步並重新打包。未 commit。

## 2026-12-27 五科觀念講義閱讀功能升級（使用者貼上檢視報告；LECTURE-REVIEW）
- 37 份講義加入：左側目錄與閱讀進度、`§x.y` 可點、⚡ 急救版、手算範例遮罩、自測與精選題打卡、限時 25 分鐘計時、考點表篩選、點圖放大、接續上次、進度碼；導覽列加觀念影片，精選題加「🎬 解題影片」。
- 新增 `scripts/lecture.css`、`lecture_store.js`、`lecture_app.js` 為唯一正本，由 `add_material_links.py` 同步到各科 `study/assets/`（原本五科各一份 lecture.css，內容已有出入）。進度存 localStorage `ew_lec_v1`，與閃卡的 `ew_fc_v2` 分開。
- `RC-U1-1` 35 個指向舊閱讀器 `#md=` 的題號改連題目頁。`build_start.py`、`study_links.py`：起點頁顯示每份講義的進度與急救版入口。
- 講義不做深色模式（使用者決定）。內容文字與 PDF 不變，不必重印。
- `skills/unit-lecture`、`exam-start-page`、`unit-flashcards` 同步並重新打包。未 commit。

## 2026-12-27 五科教科書閱讀功能升級（使用者貼上檢視報告；TEXTBOOK-REVIEW）
- 38 冊加入：🧪 推導遮罩（只留第一步，逐步揭露）、🌱 種子／示範小抄側窗、精讀／🧩 重建卡總覽／🙈 重推道場三種視圖（可只列印目前視圖）、每題自評、章節讀完標記、目錄與閱讀進度、字級、點圖放大、接續上次、進度碼。
- 導覽列補上解說影片與公式記憶片（讀 `start-links.json`；SS 四個分冊單元在 `textbook.json` 加 `"videos"` 關鍵字）。正文「第 N 章」約 1,370 處自動連結，含跨冊與他單元；規範的章不連。
- 樣式由 `build_textbook.py` 抽出為 `scripts/textbook.css`，新增 `textbook_store.js`、`textbook_app.js`，三者為唯一正本，組裝時同步到各科 `study/assets/`。進度存 localStorage `ew_tb_v1`，與閃卡、講義分開。
- `build_textbook.py`：正文沒變時頁首日期沿用舊檔；題目代碼消失時提醒。`build_start.py`、`study_links.py`：起點頁顯示每冊進度與兩個考前視圖入口。
- 教科書比照講義不做深色模式。正文與 PDF 不變，不必重印。
- 順修 `scripts/lecture.css`：手機上講義的「🔍 放大」按鈕原本落在畫面外。
- `skills/unit-textbook`、`exam-start-page` 同步並重新打包。未 commit。

## 2026-12-27 五科單元總覽功能升級（使用者貼上檢視報告；UNIT-REVIEW）
- 39 頁加入：公式卡投報率標籤與排序、默寫標記與「只看未熟」、洗牌；考題總表預設新→舊，加快篩、題型、設計法、進度、關鍵字與每題三態打卡；頁首「我的戰況」與「⚡ 考前急救」；「↩ 回到」鈕；錨點不再被導覽列蓋住；年度圖改為可點的 SVG 且列印保留；按鈕列補觀念影片與公式記憶片。
- 公式卡連到推導的教科書章節與同一章的閃卡：`unit-*.json` 的公式新增選填欄位 `tb`（713 條；沒有教科書的單元與找不到對應章的不填）。`flashcards_template.html` 支援 `#c=代碼,代碼` 只刷指定的卡。
- 進度：考題打卡與講義精選題共用 `ew_lec_v1`；公式默寫新增 `scripts/unit_store.js`（`ew_un_v1`）。沒有把既有三份紀錄合併成一個鍵，避免搬移時遺失；改在起點頁提供一次匯出、匯入全部進度的備份碼。
- 儀表板（`XX/index.html`）的「已練習／需複習」維持獨立，語意與「獨立寫對」不同，沒有併入。
- 單元總覽不做深色模式。39 份 PDF 重印（年度圖、題目順序、標籤有變）。
- `skills/unit-overview`、`exam-start-page`、`unit-flashcards` 同步並重新打包。未 commit。

## 2026-12-27 五科出題頻率熱圖升級（使用者貼上檢視報告；FREQ-REVIEW）
- `scripts/build_frequency.py` v1.3，五頁 `frequency-XX.html` 重產：點年份看整份考卷（附考卷原檔 PDF）、題目列補練習卷與打卡、子項代號可點、手機保留子項名稱並先捲到最近年份、熱度排序、目前空窗與「久未出」、覆蓋率模擬器、盲點雷達、設計法走向；點選不再重繪熱圖。
- 進度只讀寫既有的 `ew_lec_v1`、`ew_un_v1`、`ew_fc_v2`，沒有新增儲存鍵；模擬器的勾選寫在網址。
- 與報告不同：「常考久未出」不寫成回鍋警戒，五科回測 60 次，隔年出現 37%，同一批子項平常 40%；命中率不換算成預估分數，改列命中題的實際配分並註明是上限；熱圖不做深色模式。
- `skills/subject-frequency-map` 同步，拿掉附錄裡的程式碼全文並重新打包。未 commit。

## 2026-12-27 四個 skill 同步過時內容（使用者同意；SKILL-SYNC）
- `exam-solve`：`codeClauses` 範例的舊代碼 `TW-SS@99:F2.1` 改為 `TW-SS-LRFD@99:7.2.2`，寫明鋼結構三本規範分開標；並註明新標條文要在 `clause_texts/` 有原文。`exam-errata` 補同樣兩點。
- `exam-wiki-audit`：內附的 `audit_classification.py` 改為與 `scripts/` 正本相同。舊副本不認得 SD 的 `analysisMethod`，會誤報 63 題。另更正兩處舊說明：五科題解都可依規則 1 勘誤（原寫 SD 唯讀）；電腦沒連線時改抓 `structural-exam-wiki`（原寫各科舊 repo）。
- `exam-wiki-pipeline`：內附的 `pipeline_status.py` 補上「考卷無附圖不需重繪」，與 `audit-tools/` 判定一致；舊副本會把無圖題卡在階段 A。
- 四個 `.skill` 重新打包，流程不變。未 commit。

## 2026-12-27 錯題重寫排程與儀表板紀錄備份（使用者同意優化清單第 3 項；REDO）
- 考題打卡改成選單：寫對，或寫錯並選原因（觀念不懂、公式忘了、計算錯誤、時間不夠、看錯題意）。講義、單元總覽、熱圖、起點頁共用 `scripts/redo_pick.js`。原本「點一下換下一個狀態」要標寫對得先經過卡關，會誤排，所以拿掉。
- 排程寫在 `scripts/lecture_store.js`：寫錯 3 天後重寫，到期寫對再隔 14 天確認一次，又對就不再排；又寫錯從頭排；沒到期就按寫對不算過關。沿用 `ew_lec_v1`，寫錯過的題多記 `r`／`b`／`d`／`w`；舊的「卡關」紀錄由打卡日推算，不必搬移，舊進度碼仍可匯入。
- 五科 `start.html` 新增「今天該重寫的題目」（`#redo`）：到期題、寫錯原因、重寫前建議、練習卷、打卡與復原、之後排定的題、其他科今天的題數；各單元解題清單可直接打卡。日後做每日任務排程時讀 `LC.redo()`。
- 五科 `XX/index.html` 的「已練習／需複習」改由 `scripts/dash_store.js`（同步成 `study/assets/dash.js`）讀寫，儲存鍵不變，另記更新時間 `ew_db_t_v1`；起點頁「💾 進度備份」一併匯出、匯入。意思與考題打卡不同，仍不合併。
- 重產五科 `start.html`、`frequency-XX.html`、39 頁單元總覽與 `study/assets/lecture.js`。列印內容不變，PDF 不必重印。
- `skills/exam-start-page`、`subject-frequency-map`、`unit-overview`、`unit-lecture` 同步並重新打包。未 commit。

## 2026-12-27 教材 PDF 改為累積後一次重印（使用者選優化清單第 4、7 項；PDF-BATCH）
- 起因：`.git` 約 3.3 GB，`study/` 的教材 PDF 有 821 個版本、共約 1.14 GB，現行版本只有約 173 MB。另有約 1.3 GB 是早已移除的影片講義。
- `CLAUDE.md` 新增規則 15：內容有錯才立刻重印，其餘記在新增的根目錄 `PDF待重印.md`，累積後一次印。`unit-lecture`、`unit-overview`、`unit-textbook`、`exam-errata`、`exam-wiki-pipeline` 同步並重新打包。
- `scripts/print_pdf.py`：新 PDF 的文字、連結、畫面與舊檔完全相同時保留舊檔（`--force` 可強制重寫）。實測同一份講義連印兩次不換檔，改一個標點就會換檔。
- git 歷史沒有改寫。`.work/` 裡被 RC 題解、方法論與報告引用的 21 個檔，複製到 `RC/scripts/fixes/work-2026-11/`。未 commit。

## 2026-12-27 題解與教材一致性掃描改版、部署前自動檢查（使用者選優化清單第 5 項；XCHECK）
- `scripts/xcheck.py` 改為比對現行 `study/`（講義、教科書、單元總覽、閃卡）與 `methods/`，不再掃封存的 `archive/wiki`。分 S 舊值殘留、K 公式係數、V 符號不符、N 近似值四類。五科約 2.6 萬個數字，約 10 秒。以 300 筆模擬的「題解改了、教材沒跟上」測試，抓到 244 筆。
- 新增 `scripts/xcheck_ignore.json`：已逐筆核對、確定沒問題的 21 筆與原因。
- 找到並更正 5 處不一致：RC 表列第二式係數 2.1 → 2.12、RC-U3-3 的 a 12.6 → 12.2 cm、SS-2005-1 塊狀剪力 100.2 → 98.8 tf、SM-2020-2 力矩 1363.88 → 1363.75、SS-2009-3 的 Ix 尾數說明。題目答案都不變。另修正 SD 三題題目頁的星號顯示。細目見各科 log。
- 新增 `scripts/check_site.py`，`.github/workflows/deploy-pages.yml` 在部署前執行。會擋：斷鏈（含大小寫）、空頁、JSON／JavaScript 語法錯誤、合併衝突標記。只提醒：頁面漏更新、教材與題解不一致、頁內錨點、Python 語法。誤報卡住時，在 Actions 手動執行並勾「略過檢查」。
- `scripts/prune_deploy.py`：加快檔名比對，刪除範圍不變。
- 重印 PDF 5 份：lecture-RC-U2-1、textbook-RC-U2-1、unit-RC-U2-1、lecture-RC-U3-3、lecture-SS-U1-1；textbook-SS-U2-1、textbook-SM-U2-3 記在 `PDF待重印.md`。
- `skills/exam-errata` 同步並重新打包。未 commit。
