# 結構技師考試知識庫 Skills（五科通用）

本目錄收錄與**結構技師考試知識庫（SS／RC／SA／SD／SM）**配套的 Cowork Skills（原放在 `SS/skills/`，2026-10-29 移至根目錄共用）。

> ⚠️ 這些 skill 以**科目資料夾**（例如 `RC/`）為工作目錄，讀 `raw/json/question_index.json` 與 `raw/json/syllabus_taxonomy.json`；
> 後者是根目錄正本的同步副本（`python scripts/sync_taxonomy.py`）。skill 說明中的 `exam-wiki-XX` 一律對應現在的 `XX/` 資料夾。
安裝後可在 Claude Cowork 中直接呼叫，無需重複貼上指令。

---

## 正本與安裝（2026-11-08 起）

- **本目錄是正本**：每個 skill 一個資料夾（原始碼）＋一個 `.skill`（打包檔）。
- **帳號安裝的 skill 是全域副本**：安裝後所有對話、所有科目都會用到；Cowork 實際執行的是帳號裡的版本，不是這個資料夾。
- **改 skill 的流程**：改 `skills/<name>/` → 重新打包 `<name>.skill` → 使用者重新安裝。在帳號端直接改過的，要同步寫回這裡（根目錄 CLAUDE.md 規則 12）。

| 類別 | skills |
|------|--------|
| 考卷與解題 | `exam-fetch`（下載新年度考古題）、`exam-solve`、`exam-problem-split` |
| 品質：盲解、勘誤、稽核 | `exam-wiki-pipeline`、`exam-errata`、`exam-wiki-audit` |
| 分析與教材 | `subject-frequency-map`、`unit-overview`、`unit-lecture`、`unit-textbook`、`unit-flashcards` |
| 練習與入口 | `exam-practice-sheet`、`add-to-wiki`（改卷、卡關紀錄）、`exam-start-page` |
| 圖與影片 | `struct-diagram`、`blackboard-solution-video`、`video-handout`、`youtube-upload` |
| 知識庫維護 | `exam-subject-migrate`（科目從原 repo 搬入） |

## 安裝方式

1. 在 Claude Cowork 中開啟知識庫根目錄作為工作資料夾
2. 點擊下方對應的 `.skill` 檔案
3. 點「**Save skill**」即完成安裝
4. 安裝後直接對 Claude 說觸發語句即可使用

---

## Skills 清單

### `exam-fetch.skill`

**功能：** 下載新年度考古題——確認範圍（必要時用內建瀏覽器看官網是否已公布）、在使用者電腦執行 `scripts/fetch_exams.py`（沙盒連不到 moex.gov.tw：有 computer use 時由 Claude 在檔案總管雙擊 `.work` 批次檔代跑，否則給使用者完整指令）、驗收檔案與 log 來源紀錄，再交給 exam-solve

**觸發語句：** `下載考古題`、`下載 YYYY 年考卷`、`有沒有新考題`、`檢查考卷是否和官網一致`

### `exam-solve.skill`

**功能：** 解題流程（五科通用）——從考卷擷取附圖（`scripts/extract_figure.py`）、判讀清單請使用者確認、struct-diagram 重繪題目圖、一次解一題寫成 `XX-YYYY-N.md`（三層掃描、VHA、LaTeX）、更新 `question_index.json`

**觸發語句：** 「解析 2024 年 RC 考卷」「判讀確認，請開始解題」「繼續下一題」

**依賴：** 根目錄 `CLAUDE.md`（規則）、`CLAUDE-SPEC.md`（格式）、`XX/SUBJECT.md`（科目設定與設計哲學框架）

---

### `exam-errata.skill`

**功能：** 解析勘誤與重新驗算——考卷轉圖目視判讀、程式獨立重算（MISMATCHES: 0）、修正正本、同步全部下游、狀態退回 unverified、寫 log；附 xcheck 分診（題解與 study/ 教材的數值一致性）

**觸發語句：** 「勘誤 SS-2013-2」「這題解析有錯」「重新驗算」「批次勘誤 SS-U1-3」「跑 xcheck」

**依賴：** 根目錄 `CLAUDE.md` 規則 1（勘誤例外的四個條件）、`scripts/xcheck.py`、`scripts/refresh_dashboard.py`

---

### `exam-start-page.skill`

**功能：** 產生／更新五科（SS、SA、RC、SM、SD）的「從這裡開始」起點頁 `start.html`

**觸發語句：**
- 「根據上傳清單更新 start.html」
- 「幫 RC 做從這裡開始頁」

**做法：** 連結清單（純文字）→ `scripts/parse_links.py` 合併進 `study/data/start-links.json`（清單沒提到的欄位保留）→ `scripts/build_start.py` 讀 JSON＋`syllabus_taxonomy.json`＋`question_index.json` 產生頁面，並檢查相對連結是否存在

**輸出：** `start.html`、`study/data/start-links.json`、`study/data/start-links.txt`（清單底稿）

---


### `unit-overview.skill`

**功能：** 產生某子項的**單元總覽** `study/unit-XX-Un-m.html`／`.pdf`——命題分析＋公式給／背＋逐題公式表合一頁，取代舊的 `study-`（命題分析）與 `formula-given-`（給／背分界）兩頁

**觸發語句：** 「做 SS-U1-1 單元總覽」「這單元考什麼」「哪些公式要背」「索引改分類後同步單元頁」

**做法：** 維護資料檔 `study/data/unit-XX-Un-m.json`，執行根目錄 `python scripts/build_unit_page.py XX-Un-m`（`--check` 只檢查）；給／背判定須照 skill 內「公式卡證據流程」轉圖目視考卷

**已導入：** SS、SA。其他科第一次做時直接建 `study/data/unit-XX-Un-m.json` 導入（舊的 `unit-exam-intel`／`unit-formula-map` 已於 2026-11-11 停用刪除）

---

### `unit-lecture.skill`

**功能：** 為某個命題大綱單元產生「理解導向」觀念講義（HTML + 可列印 PDF）

**觸發語句：**
- 「生成 SS-U1-2 講義」
- 「幫我做這單元的觀念講義」
- 「我要在練這單元考題前先懂原理」
- 「不要死記公式的講義」

**輸出：** `study/lecture-XX-Un-m.html` ＋ `study/lecture-XX-Un-m.pdf`

**與既有 `study-XX-Un-m.html` 的分工：**

| | `study-*.html`（既有） | `lecture-*.html`（本 skill） |
|---|---|---|
| 定位 | **命題分析**（考什麼） | 練題**之前**的觀念建立 |
| 內容 | 出題頻率、考點結構、考點漂移、考題清單、命題風險 | 物理直覺、原理圖解、公式來源 |
| 時機 | 決定練題順序、考前押題 | 第一次接觸該單元 |

兩者並存，互不覆蓋。

**講義結構：** §0 全景對照 → 依標籤分群的主題章節 → 解題決策流程圖 →
歷屆題×觀念對照表 → 陷阱總表 → 自我檢測（摺疊答案）→ ★ 精選 N 題（預設 5 題）

**特色：**
- 每個規範常數都追溯來源（如 `0.6` ← von Mises 的 `1/√3`）
- 以「破壞有沒有預警」統一解釋所有 φ 值與安全係數的差異
- 全內嵌 SVG 圖解，**一律由程式依範例數值繪製**（腳本存 `study/figs-src/lecture-XX-Un-m/`，可重跑）+ 本機 KaTeX（`study/assets/katex/`，離線可讀）
- 兩種模式：新建講義／改版既有講義（Step 10：截圖盤點 → 勘誤對帳 → 重繪 → PDF 重出 → log）
- 精選題附覆蓋率分析，並**誠實列出未涵蓋的考點群**
- 閱讀功能（目錄、⚡急救版、範例遮罩、自測打卡、計時、點圖放大）由 `scripts/lecture.css`、`lecture_store.js`、`redo_pick.js`、`lecture_app.js` 提供，跑 `add_material_links.py XX` 即帶入，不必寫在頁面裡
- PDF 走 MathJax→SVG + WeasyPrint（沙盒無 Chromium，此為唯一可行路徑）

**跨科目：** 六科（SS/RC/SA/SD/SM/MM）結構相同，同一份 skill 通用。
使用前請先在 Cowork 開啟目標科目的資料夾。
科目全名以 `raw/json/syllabus_taxonomy.json` 為準
（**SM = 土壤力學與基礎設計、MM = 材料力學**，2026-08-07 前的版本把這兩科寫反了）。

**前置條件：** 該科需有 `raw/json/question_index.json`（且該單元有題目）

---

### `unit-textbook.skill`

**功能：** 為某個命題大綱單元產生「教科書等級」講義：全書只記 4～8 顆種子，每條公式附看圖 → 第一性原理 → 推導 → 極限檢查 → 30 秒重建卡；可分上下冊，輸出 HTML ＋ A4 PDF

**觸發語句：**
- 「把 SS-U1-1 寫成教科書」
- 「第一性原理講義」「向量圖解講義」
- 「不死背公式」「記不住公式但又要準備公式」

**輸出：** `study/textbook-XX-Un-m[-冊].html` ＋ `.pdf`；原始碼留在 `study/figs-src/textbook-XX-Un-m/`

**附帶檔案：** `unit-textbook/`（scripts、references、assets、examples/SS-U1-1）；`new_unit.py` 從這裡複製工作檔

**與 `unit-lecture` 的分工：** lecture 講物理直覺（較短）；textbook 講每條公式怎麼從種子推出來

---

### `unit-flashcards.skill`

**功能：** 把某單元的講義或教科書濃縮成**純文字閃卡**：挑 12～16 個必記重點，一卡一事（問題／一行答案／一兩句理由），不放圖

**觸發語句：** 「做 SS-U1-1 閃卡」「把這份講義做成閃卡」「必記重點做成閃卡保留到 study」

**做法：** 讀來源教材全文 → 選卡（只收來源有的內容，數字逐一對回原文）→ 寫 `study/data/flashcards-<名稱>.json` → 根目錄 `python scripts/build_flashcards.py XX/study/data/flashcards-<名稱>.json`（`--repo XX --all --check` 只檢查）

**輸出：** `study/flashcards-<名稱>.html`（單頁自足、離線可開；忘了／猶豫／秒答自評與間隔複習、清單速覽、默寫卷列印、進度碼）、`study/flashcards-XX-review.html`（全科混考）＋資料檔

**附帶檔案：** `unit-flashcards/`（`scripts/` 的 `build_flashcards.py`、`study_links.py`、`flashcards_store.js`、`flashcards_legacy.json` 與 `assets/flashcards_template.html`，與根目錄 `scripts/` 同一份的備份）

**跨科目：** 五科通用；科目名與單元名讀 `syllabus_taxonomy.json`。第一份：`SS/study/flashcards-SS-U1-1-tension.html`

---

## 相關 Skills（已內建於 Cowork，無需另外安裝）

| Skill | 功能 | 觸發語句 |
|-------|------|---------| 
| `vha` | 為解析 .md 加入 §3.5 VHA 區塊 | 「幫 SS-XXXX-N 做 VHA」 |
| `add-to-wiki` | 將知識點新增至六層知識庫 | 「把這個知識點加入知識庫」 |

---

## 新增 Skill 規範

如需新增 skill，請遵守以下格式規範：

### Skill 檔案格式（`.skill` 檔）

```yaml
name: "skill-name"
description: "一句話說明這個 skill 做什麼"
triggers:
  - "觸發語句 1"
  - "觸發語句 2"
instructions: |
  # Skill 指令說明
  
  ## 前置條件
  [列出執行前需滿足的條件]
  
  ## 執行步驟
  [步驟化說明]
  
  ## 輸出
  [說明產生哪些檔案、存放位置]
  
  ## 注意事項
  [邊界條件、常見錯誤]
```

### 加入本清單的步驟

1. 將 `.skill` 檔放入本目錄（`skills/`）
2. 在本 README 的「Skills 清單」補充說明（格式參考 `unit-lecture.skill` 的說明方式）
3. 在根目錄 `CHANGELOG.md` 追加一行說明此次新增

### 命名規則

| 規則 | 說明 |
|------|------|
| 全小寫連字號 | `unit-overview.skill`，不用底線或大寫 |
| 動詞開頭或名詞主題開頭 | 清楚表達功能，如 `generate-xxx`、`analyze-xxx` |
| 副檔名固定 `.skill` | 不可用 `.md`、`.txt` |

---

## 貢獻

歡迎 PR！新增 skill 請按照上方「新增 Skill 規範」格式操作。

