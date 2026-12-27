# 交接與進度備忘（handoff.md）

> 更新時間：2026-12-27（原 2026-12-05 21:58；2026-12-23 更新「三」的待補項目與「四」；2026-12-25 補充五科共用腳本第二輪升級、SA 第二輪與 SM／SD／RC 第三輪 `study/` 專屬優化、SM 補齊 8 份練習卷及 SA／SM 排版修正；2026-12-26 補充 SA 全科 100 題＋5 份 `methods/` 題解稽核與全數修正同步，以及 SM 全科 100 題＋8 份 `methods/` 題解稽核處理與 SD 全科 103 題題解稽核及覆核修正；2026-12-27 補充五科教材五大升級已提交 `fa7bac3`～`c2f1efb`，以及五科橘色標章複驗 `AUDIT-RECHECK` 75 題）

---

## 一、本次工作完成概況（2026-12-05）

### 1. 新增 `unit-flashcards` Skill 與共用建置管線
- 新增根目錄 `scripts/build_flashcards.py` 與 `scripts/flashcards_template.html`，將 `XX/study/data/flashcards-<名稱>.json` 編譯為單頁自足的 `XX/study/flashcards-<名稱>.html`（支援「記住了」瀏覽器本地紀錄、只看未記住、洗牌、`--check` 同步與格式檢查）。
- 新增 `skills/unit-flashcards/`（`SKILL.md`＋腳本與樣板備份）與 `skills/unit-flashcards.skill`；同步更新 `skills/README.md` 與根目錄 `CLAUDE.md`（資料流、scripts 清單、規則 7）。

### 2. 五科教科書講義純文字閃卡全面產出（38 份、616 張）
- 依各科 `study/textbook-*.html` 製作純文字閃卡（取材自各章 30 秒重建卡、蓋住重推、陷阱總表與總整理公式卡）：
  - **RC**（7 份、119 張）：`U1-1`、`U1-2`、`U2-1`、`U3-2`、`U3-3`、`U4-1`、`U4-2`
  - **SA**（6 份、98 張）：`U1-2`、`U1-3`、`U2-1`、`U2-3`、`U2-4`、`U3-2`
  - **SD**（7 份、106 張）：`U1-1`、`U1-2`、`U1-3`、`U2-2`、`U2-3`、`U3-1`、`U3-2`
  - **SM**（8 份、123 張）：`U1-1`、`U1-3`、`U1-5`、`U2-2`、`U2-3`、`U3-1`、`U3-2`、`U3-3`
  - **SS**（10 份、170 張）：`U1-1-tension`、`U1-1-compression`、`U1-2-flexure`、`U1-2-shear`、`U1-3-amplification`、`U1-3-interaction`、`U1-4-concept`、`U1-4-calc`、`U2-1`、`U2-3`
- 五科 `*/wiki/queries/log.md` 與 `CHANGELOG.md` 已補上完整紀錄。

### 3. 閃卡數學式改用 KaTeX LaTeX 渲染
- 改版 `scripts/build_flashcards.py`、`scripts/flashcards_template.html` 與 `skills/unit-flashcards`：頁面載入 `study/assets/katex/`（離線可用）以 auto-render 渲染 `$...$`，並新增 `$` 不成對（✗）與 `$` 外上下標（⚠）檢查。
- 38 份 `flashcards-*.json` 的 `q`／`a`／`why` 數學式全數改寫為 `$...$` LaTeX 並重產 HTML；執行 `python scripts/build_flashcards.py --repo <XX> --all --check` 五科皆通過（無 ✗、無 ⚠）。

### 4. 五科 `start.html` 加入閃卡入口
- `scripts/parse_links.py` 新增「閃卡」段落解析（寫入 `start-links.json` 之 `flashcards` 欄位）；`scripts/build_start.py` 於各單元「記公式」欄列出閃卡、頂部統計加「組閃卡」、STEP 4 說明提到閃卡；`skills/exam-start-page/` 腳本備份、`references/format.md` 與 `.skill` 同步更新。
- 五科 `XX/study/data/start-links.txt` 補齊 38 個閃卡連結，合併進 `start-links.json` 並重產五科 `start.html`（找不到的相對連結 0；順帶依現行 `question_index.json` 同步題數）。

---

## 二、本次變更檔案清單（2026-12-05）

1. **根目錄文件、Skill 與共用腳本**：
   - `CLAUDE.md`、`CHANGELOG.md`、`handoff.md`
   - `scripts/build_flashcards.py`、`scripts/flashcards_template.html`
   - `scripts/build_start.py`、`scripts/parse_links.py`
   - `skills/README.md`、`skills/unit-flashcards/`、`skills/unit-flashcards.skill`
   - `skills/exam-start-page/`、`skills/exam-start-page.skill`
2. **五科閃卡、起點頁與紀錄**：
   - `RC/study/data/flashcards-*.json` & `RC/study/flashcards-*.html`（7 份）
   - `SA/study/data/flashcards-*.json` & `SA/study/flashcards-*.html`（6 份）
   - `SD/study/data/flashcards-*.json` & `SD/study/flashcards-*.html`（7 份）
   - `SM/study/data/flashcards-*.json` & `SM/study/flashcards-*.html`（8 份）
   - `SS/study/data/flashcards-*.json` & `SS/study/flashcards-*.html`（10 份）
   - 五科 `*/start.html`、`*/study/data/start-links.txt`、`*/study/data/start-links.json`
   - 五科 `*/wiki/queries/log.md`

---

## 三、踩坑與注意事項
- **（已解決 2026-12-21／23）SS 工地銲接風速門檻**：定案 85%／氣體遮護銲 2 m/s，教科書已同步。原紀錄：`SS-U2-3` 第 2 章（與 `SS-U1-4` 概念篇）工地銲接風速門檻教材數字不一致（題解 10 m/s、單元總覽 5 m/s／氣體遮護 2 m/s），講義標「待確認」，本次未做成閃卡。
- **既有待補與待複核項目（延續 2026-12-03）**：
  - `SM-U1-2` 觀念講義、單元總覽與 `SM-U1-4` 單元總覽：已完成（2026-12-22／23）。
  - `lecture-SS-U1-2` §5.1／§5.2：已補圖 5-1、5-2（2026-12-23）。
  - `RC/study/unit-RC-U2-1` 主考點題數：已改為 6 題（2026-12-23）。
  - 不補教材（使用者 2026-12-23 決定，不列待辦）：`SA-U2-2`、`SS-U2-2`、`RC-U2-2`、`RC-U3-1`、`SM-U1-4`、`SM-U2-1` 維持現有教材，不再加做閃卡、講義或教科書。
  - GitHub Pages 需持續留意 1 GB 容量上限；Windows Git CRLF/LF 提示屬正常現象。

---

## 四、2026-12-25 工作完成概況

### 1. 五科共用教材腳本第二輪升級（commit `9af84c7`）
- 升級五科共用教材建置管線（題號自動連結、影片與練習卷串接、題目頁手機／列印樣式、閃卡互動增強），完成 PDF 重印。
- 將 `*/study/practice/*.html` 中間檔移出版控（`.gitignore`），僅保留 PDF 進版控。

### 2. SA 第二輪 `study/` 專屬優化（`STUDY-REVIEW-3`）
- **SVG 瘦身與共用樣式**：新增 `scripts/svg_slim.py` 壓縮曲線多餘取樣點；抽出 `SA/study/assets/lecture.css`，降低講義重複內嵌 CSS。
- **補齊產圖腳本**：補寫 `SA/study/figs-src/lecture-SA-U2-3/gen_lecture_SA-U2-3_figs.py`（13 張圖）。
- **單元總覽與閃卡**：7 份單元總覽啟用 `designMethod`「指定解法：」；閃卡 `SA-U1-3`、`SA-U2-3`、`SA-U2-4` 共補 3 張。
- **勘誤與失效連結**：更正 `SA-2022-3` 影片副標「細長拉桿」→「X 形嵌板」；9 頁題目頁共 38 個失效 `[[CONCEPT-ID]]` 徽章改連全站搜尋。
- **Skill 與 PDF 同步**：更新 `unit-lecture`、`unit-overview`、`unit-textbook` 三份 `SKILL.md` 並重打包 `.skill`；重印 SA 19 份 PDF（講義 6、教科書 6、單元總覽 7）。

### 3. SM 第三輪 `study/` 專屬優化（`STUDY-REVIEW-3`）
- **重複 ID 與共用樣式**：修正 `lecture-SM-U1-5` 3 組重複箭頭 `id`（改為各圖前綴）；抽出 `SM/study/assets/lecture.css`。
- **曲線瘦身與 PDF**：`lecture-SM-U1-3` 419 → 281 KB，8 本教科書啟用 `slimSvg`（2.09 → 1.80 MB）；重印 20 份 PDF（頁數不變）。
- **產圖腳本統一歸位**：`SM/scripts/lecture-figs/*`（15 檔）與 `SM/study/gen_lecture-SM-U1-5_figs.py` 移至 `SM/study/figs-src/lecture-SM-*/`，並補寫 U1-3／U2-3／U3-1 曲線腳本與 `curvekit.py`。
- **索引、起點頁、日期與 Skill**：精選題索引對齊 11 份講義（補 U1-2／U1-4、U2-1 改現行 6 題、`SM-2015-4` 練習卷納入 U1-4 候補）；起點頁補 U1-2／U1-4／U2-1 精選題；U2-2 閃卡與單元總覽日期改為 `2026-12-23`；`skills/unit-lecture` 同步並重打包 `.skill`。

### 4. SD 第三輪 `study/` 專屬優化（`STUDY-REVIEW-3`）
- **日期與起點頁**：`unit-SD-U2-2.json`、`flashcards-SD-U2-2.json` 日期同步 `2026-12-22` 並重產；`SD-U1-2` 起點頁補 `SD-2009-1` 解析頁＋練習卷為第 5 題（`build_start.py` 支援 `solutions` 後接無影片精選題）。
- **徽章與題號連結**：8 頁題目頁補齊 15 個舊概念徽章（改全站搜尋連結）與 7 個題號徽章連結；講義 U2-3／U3-1 補 18 處題號連結。
- **SVG 瘦身與共用樣式**：`svg_slim.py` 放寬含箭頭圖只保留標記元素；抽出 `SD/study/assets/lecture.css`；講義 1701 → 1355 KB、教科書 2053 → 1555 KB，重印 15 份 PDF（頁數不變）。
- **產圖腳本歸位與 Skill**：`SD/scripts/` 11 檔（5 支產生器、`lecture-figs/`、`structdraw.py`）統一移至 `SD/study/figs-src/`（含 U2-2 3 張圖文字同步）；`skills/unit-lecture`、`skills/README.md` 同步並重打包 `.skill`。

### 5. RC 第三輪 `study/` 專屬優化（`STUDY-REVIEW-3`，commit `512ef63`）
- **圖中勘誤與重複 ID**：`lecture-RC-U2-1` 間距區間圖的 `RC-2020-2` 標記更正為 `3.03Vc`（與內文、解析一致）；修正 `lecture-RC-U4-1`、`lecture-RC-U1-2` 重複箭頭 `id`（加上圖號前綴）。
- **共用樣式與曲線瘦身**：抽出 `RC/study/assets/lecture.css`；7 份講義套用 `svg_slim.py`、7 冊教科書啟用 `slimSvg`，並重印受影響 PDF。
- **產圖腳本歸位與補齊**：`RC/scripts/gen_lecture_RC-*_figs.py` 與 `lecture-figs/` 統一移至 `RC/study/figs-src/lecture-RC-*/`，並補寫 U1-1（13 張）。
- **連結、文案與日期同步**：講義與教科書省略「RC-」的短題號補齊連結；3 頁題目頁補齊 7 個純文字徽章與 11 處反引號題號連結；`unit-RC-U3-2`／`U4-2` 改為 25 份考卷文案、6 份單元總覽日期更新，並同步講義頁尾知識庫名稱、停用頁名與腳本路徑。

### 6. SM 補齊精選題 8 份練習卷與 SA／SM 3 題排版修正
- **SM 精選題練習卷**：補齊 8 份考卷原件影本 PDF（`SM-2004-2`、`2011-2`、`2018-3`、`2020-1`、`2020-4`、`2022-3`、`2025-4`、`2026-3`），11 份講義的精選題至此全具練習卷；同步更新 `SM/start.html`、3 份講義（`U1-2`、`U1-4`、`U2-1`）、5 份單元總覽 HTML＋PDF（`U1-1`、`U1-2`、`U1-4`、`U2-1`、`U2-3`，頁數不變）、12 頁題目頁與 `SM/study/practice/精選題索引.md`。
- **排版語法修正**：`SA-2003-1` 彎矩分配表表頭移除 `\multicolumn`（改為兩欄標 `B`），`SM-2012-4` 補齊 `$30^\circ$`、`SM-2015-2` 補齊 `$\boxed{\text{不恰當}}$`，並重建對應題目頁（內容、答案與 `verificationStatus` 未動）。

---

## 五、2026-12-26～2026-12-27 工作完成概況

### 1. SA 全科 100 題＋5 份 `methods/` 題解稽核與全數修正（`ERRATA-AUDIT`～`ERRATA-AUDIT-5`）
- **全科盲解稽核**：完成 `SA-2002-1`～`SA-2026-4` 共 100 題與 5 份 `methods/` 唯讀雙階段稽核（最終統計：1 ERROR、8 ISSUE、24 MINOR、67 PASS；`methods/` 3 MINOR、2 PASS）。
- **ERROR 修正**：`SA-2008-2` 更正 8 個端剪力數值（`5.368 / 4.632 / 4.445 / 2.755 kN`），`SA/wiki/queries/audit-ledger-SA.json` 狀態設為 `fixed`（待複驗）。
- **ISSUE 與圖檔修正（8 題）**：`SA-2009-3`、`SA-2014-3`、`SA-2026-3` 改用 `beamfig.frame_figure` 重繪（補入 `SA-2009-3`、`SA-2011-2`、`SA-2026-3` 之 `figs/_lib/beamfig.py`）；`SA-2007-1`、`SA-2013-1`、`SA-2014-1` 清除草稿獨白；`SA-2013-3`、`SA-2025-3` 修正完成。
- **MINOR 與下游同步**：24 題 MINOR、4 份 `methods/`（`compatibility`、`matrix-displacement`、`moment-distribution`、`slope-deflection`）及額外順手修補（`SA-2008-3`、`SA-2012-1`、`SA-2014-1` §5、`SA-2016-1` 積分上下限）全數落地，並同步重建受影響 `SA/study/problems-view/*.html`、講義／教材／單元總覽 HTML＋PDF、`SA/dashboard-data.js`、`SA/study/frequency-SA.html`、`SA/SUBJECT.md`、`SA/raw/json/question_index.json` 與 `kb/`（細目見 `SA/wiki/queries/log.md`）。

### 2. SM 全科 100 題＋8 份 `methods/` 題解稽核處理（`ERRATA-AUDIT`）
- 1 ERROR（`pile-capacity-method` 負摩擦力）、4 份 methods ISSUE、16 題 ISSUE 與 MINOR 全數處理；最終答案都不變，只有 `SM-2008-4`、`SM-2020-1` 的捨入更新。
- 重繪與補圖、6 支 `verify_SM-*.py`、題目頁、講義 U1-4／U3-3、教科書 U3-3、單元總覽 U1-5／U3-3、`SM/dashboard-data.js` 與 `kb/` 同步（細目見 `SM/wiki/queries/log.md`）。

### 3. SD 全科 103 題題解稽核處理（`ERRATA-AUDIT`、`ERRATA-AUDIT-2`）
- 43 題 MODERATE 與 MINOR 逐條核對後處理，共改 63 份題解與 1 份題目正本說明；只有 `SD-2016-4` 層剪力（25.7／91.4 kN）與 `SD-2013-2` 最大鋼筋量（47.95 cm²）的數值更新。
- 重繪 6 張圖、5 支 `verify_SD-*.py`、題目頁 64 頁、教科書與講義 U3-1、講義 U3-2、單元總覽 U2-2／U3-1、閃卡 U3-1、`SD/dashboard-data.js` 與 `kb/` 同步（細目見 `SD/wiki/queries/log.md`）。
- `ERRATA-AUDIT-2` 覆核修正 6 題（`SD-2003-1`、`SD-2004-2`、`SD-2008-4`、`SD-2009-1`、`SD-2017-1`、`SD-2025-1`），同步題目頁 6 頁、`textbook-SD-U1-2`（HTML／PDF）與 `kb/`。

### 4. RC 全科 104 題題解稽核處理（`ERRATA-AUDIT`，2026-12-27）
- 逐項核對後改 65 題題解；答案改變的主要是 `RC-2002-3`、`RC-2003-4`、`RC-2016-1`、`RC-2018-4`、`RC-2024-2`（改剪力控制 7.37 tf/m）、`RC-2025-2`（5 腳 D13@15）。`RC-2023-2` 退回 `unverified`，RC 目前 verified 0 題。
- 新增 21 支 `verify_RC-*.py`、題目頁 65 頁、講義 U1-1／U1-2／U3-2／U3-3、教科書與單元總覽 U1-1／U2-1／U3-2／U3-3、閃卡 U3-2／U3-3 與 `kb/` 同步（細目見 `RC/wiki/queries/log.md`）。

### 5. 五科閃卡複習功能升級（`FLASHCARD-REVIEW`，2026-12-27，commit `fa7bac3`）
- 38 份 619 張：題號連結、忘了／猶豫／秒答間隔複習、清單速覽、默寫卷列印、手機操作列、深淺色、進度碼；新增五份 `flashcards-XX-review.html` 全科混考頁，`start.html` 顯示已熟與到期。
- 新增 `scripts/flashcards_store.js`、`scripts/flashcards_legacy.json`（凍結，不可更新）；資料檔加 `sec`、`hint`。題目改字要加 `"id"` 保留進度，規則見 `skills/unit-flashcards/SKILL.md`。

### 6. 五科觀念講義閱讀功能升級（`LECTURE-REVIEW`，2026-12-27，commit `fa7bac3`）
- 37 份講義：目錄與進度、`§x.y` 可點、⚡ 急救版、範例遮罩、自測與精選題打卡、25 分鐘計時、考點表篩選、點圖放大、進度碼；影片連結補到導覽列與精選題；`start.html` 顯示講義進度。不做深色模式。PDF 不必重印。
- 樣式與功能只改 `scripts/lecture.css`、`lecture_store.js`、`lecture_app.js`，再跑 `add_material_links.py XX` 同步五科。自我檢測題目改字要保留 `data-k`，規則見 `skills/unit-lecture/SKILL.md`。

### 7. 五科教科書閱讀功能升級（`TEXTBOOK-REVIEW`，2026-12-27，commit `ccce3da`）
- 38 冊：推導遮罩、種子小抄、重建卡總覽與重推道場、自評與讀完標記、章節連結、字級、點圖放大、影片連結、進度碼；`start.html` 顯示各冊進度。不做深色模式。PDF 不必重印。
- 樣式與功能只改 `scripts/textbook.css`、`textbook_store.js`、`textbook_app.js`，任一冊重跑 `build.py` 會同步該科。題目改字要保留 `data-k`，規則見 `skills/unit-textbook/SKILL.md`。

### 8. 五科單元總覽功能升級（`UNIT-REVIEW`，2026-12-27，commit `ee68d91`／`c2f1efb`）
- 39 頁加入公式卡投報率標籤與排序、默寫標記與洗牌、考題總表新→舊與實戰快篩／三態打卡、頁首戰況與「⚡ 考前急救」、「↩ 回到」鈕、可點 SVG 年度圖與 39 份 PDF 重印、公式卡連結教科書章節（`tb` 欄位 713 條）與指定閃卡，並於起點頁提供全進度備份碼；新增 `scripts/unit_store.js`（`ew_un_v1`）。

### 9. 五科出題頻率熱圖升級（`FREQ-REVIEW`，2026-12-27，commit `c2f1efb`）
- 只改 `scripts/build_frequency.py`（v1.3）後五科重產：點年份看整份考卷、覆蓋率模擬器、盲點雷達、目前空窗、熱度排序、設計法走向、手機版面。「熱門」「熟度」「久未出」的定義見 `skills/subject-frequency-map/SKILL.md`。

### 10. 五科橘色標章複驗（`AUDIT-RECHECK`，2026-12-27，commit `df3c0c3`）
- 完成五科共 **75 題**橘標複驗（RC 36、SA 1 `SA-2008-2`、SD 3、SM 11、SS 24），均由題目正本與考卷原圖重新盲解比對，最終答案全部一致；產出 10 份 `盲解比對/盲解紀錄-XX-橘標複驗-2026-12-27.md`。
- 說明文字勘誤（答案不變）：RC 4 題（`2007-4`、`2008-4`、`2012-4`、`2014-2`）、SD 2 題（`2004-1`、`2011-4`）＋`lecture-SD-U3-2`（HTML／PDF）、SS 4 題（`2005-1`、`2009-1`、`2014-2`、`2017-1`）＋題目正本 2 題（`2005-3`、`2015-1`）。
- 同步重渲染受影響 `problems-view/*.html`、更新五科 `audit-ledger-*.json`（舊紀錄移入 `history`）、五科 `wiki/queries/log.md` 與 `kb/` 全站索引。

### 11. 四個 skill 同步過時內容（`SKILL-SYNC`，2026-12-27，commit `184d3bf`）
- `exam-solve`、`exam-errata`、`exam-wiki-audit`、`exam-wiki-pipeline` 同步規範代碼、SD `analysisMethod` 對照與無圖題判定，並重新打包 4 個 `.skill`（細目見根目錄 `CHANGELOG.md` 同日條目）。

### 12. 錯題重寫排程與儀表板紀錄備份（`REDO`，2026-12-27，commit `184d3bf`）
- 考題打卡改為選單並記寫錯原因；3 天後排回五科 `start.html#redo` 重寫，寫對再隔 14 天確認一次。規則只在 `scripts/lecture_store.js`，選單只在 `scripts/redo_pick.js`。
- 題庫儀表板紀錄改由 `scripts/dash_store.js` 讀寫，併入起點頁進度備份。改這三支後要對五科重跑 `add_material_links.py`、`build_unit_page.py --all`、`build_frequency.py`、`build_start.py`。
- 依考試日期排每日任務尚未做（使用者未決定），可直接讀 `LC.redo()`。

### 13. 教材 PDF 累積後一次重印（`PDF-BATCH`，2026-12-27，未 commit）
- `CLAUDE.md` 新增規則 15 與根目錄 `PDF待重印.md`（內容有錯才立刻重印，其餘累積後一次印）；`scripts/print_pdf.py` 支援文字／連結／畫面一致時保留舊檔（`--force` 強制重寫）。
- `.work/` 被 RC 引用的 21 個檔移存 `RC/scripts/fixes/work-2026-11/`；`unit-lecture`、`unit-overview`、`unit-textbook`、`exam-errata`、`exam-wiki-pipeline` 同步並重打包。

### 14. 題解與教材一致性掃描改版與部署前自動檢查（`XCHECK`，2026-12-27，未 commit）
- `scripts/xcheck.py` 改比對現行 `study/` 與 `methods/`，新增 `scripts/xcheck_ignore.json`（21 筆核對豁免）；修正 5 處教材不一致（RC 表列 `2.1`→`2.12`、RC-U3-3 `a` `12.6`→`12.2`、SS-2005-1 塊剪 `100.2`→`98.8`、SM-2020-2 `1363.88`→`1363.75`、SS-2009-3 `Ix` 尾數說明）與 SD 3 題星號顯示，重印 5 份 PDF（其餘 2 份記 `PDF待重印.md`）。
- 新增 `scripts/check_site.py` 並接入 `.github/workflows/deploy-pages.yml` 部署前檢查；加速 `scripts/prune_deploy.py`；同步 `kb/` 與 `skills/exam-errata`。

---

## 六、下一步建議
1. **複驗 `SA-2008-2`**：已於 2026-12-27 `AUDIT-RECHECK` 複驗完成（最終答案一致，詳見 `SA/wiki/queries/盲解比對-SA-橘標複驗-2026-12-27.md`）。
2. **RC 專屬項清理**：已於 2026-12-25 完成，細目見 `RC/wiki/queries/log.md` STUDY-REVIEW-3。
3. **人工驗算 115 年新題**：逐題確認 `RC/SA/SD/SM/SS-2026-1～4`（共 20 題）後，將 `verificationStatus` 改為 `verified`。
4. **信任標章**：8 題落實檢查與 8 題盲解比對已於 2026-12-23 完成，最終答案全部不變；內文勘誤的新舊值見 `SS/wiki/queries/落實檢查-SS-剩餘7題-2026-12-23.md` 與 `盲解比對-SS-2026-2026-12-23.md`。
5. **細節複核**：`SS-2026-2` 分群歸類、`concept_vocabulary.json` 與 `cross_subject_links.json` 複審。（`SM-2026-4` §5 規範條號已於 2026-12-22 對照 112 年版原文補上。）
