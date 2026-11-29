# 交接與進度備忘（handoff.md）

> 更新時間：2026-11-29 18:06

---

## 一、本次工作完成概況

### 1. 115 年（2026）五科考卷全面解析完成（共 20 題，各科 4 題）
- **題目正本與解析建置**：
  - 完成 `RC/SA/SD/SM/SS` 五科 `2026-1～4` 共 20 題之題目正本（`*-problem.md`，`problemStatus: confirmed`）、深度解析（`*.md`）、驗算腳本（`verify_*.py`，全數 `MISMATCHES: 0`）與圖解（`figs/`）。
  - 五科 `*/raw/json/question_index.json` 已新增各科 2026 年 4 題條目（`verificationStatus` 目前皆為 `unverified`，待人工驗算後更新）。
  - 五科 `*/study/problems-view/*-2026-1～4.html`（共 20 頁）皆已產出，並記入五科 `*/wiki/queries/log.md`。
  - 根目錄 `kb/kb-data.js` 已重跑 `build_kb_index.py` 更新。
- **各科下游頁面同步狀況**：
  - **RC**：`SUBJECT.md`、`dashboard-data.js`、`study/frequency-RC.html` 與 7 份單元總覽（`study/data/unit-RC-*.json`、`study/unit-RC-*.html/.pdf`）皆已同步 2026 新題（並修正近 6 考年為 2021–2026、空窗年數 +1 及部分舊題數）。
  - **SD**：已同步 `dashboard-data.js`、`study/frequency-SD.html`；`SUBJECT.md`（收錄範圍仍寫 2002–2025）與單元總覽（`unit-SD-U1-2`／`U1-3`／`U2-2`）待補。
  - **SS**：已同步 `study/frequency-SS.html`；單元總覽（`unit-SS-U1-1`／`U1-3`）待補，儀表板依 `SUBJECT.md` §10 暫不跑 `refresh_dashboard.py`。
  - **SM**：已更新 `SUBJECT.md`；單元總覽、頻率熱圖待補，儀表板依 `SUBJECT.md` §10 暫不跑 `refresh_dashboard.py`。
  - **SA**：單元總覽、頻率熱圖、儀表板尚未重產。

---

## 二、本次變更檔案清單（2026-11-29）

1. **五科 2026 題目正本、解析、驗算與圖解**：
   - `RC/raw/solutions/RC-2026-1～4/`、`SA/raw/solutions/SA-2026-1～4/`、`SD/raw/solutions/SD-2026-1～4/`、`SM/raw/solutions/SM-2026-1～4/`、`SS/raw/solutions/SS-2026-1～4/`
   - 五科 `*/study/problems-view/*-2026-1～4.html`（20 檔）
2. **索引、儀表板、單元總覽與紀錄**：
   - 五科 `*/raw/json/question_index.json`、`*/wiki/queries/log.md`
   - `RC/SUBJECT.md`、`SM/SUBJECT.md`
   - `RC/dashboard-data.js`、`SD/dashboard-data.js`
   - `RC/study/frequency-RC.html`、`SD/study/frequency-SD.html`、`SS/study/frequency-SS.html`
   - `RC/study/data/unit-RC-*.json`（7 檔）、`RC/study/unit-RC-*.html/.pdf`（14 檔）
   - `kb/kb-data.js`、`handoff.md`

---

## 三、踩坑與注意事項
- **暫存目錄未納入 commit**：`SM/raw/solutions/_to_delete/_tmp2026/` 為盲讀截圖暫存 PNG，已排除於本次 stage 之外（可於確認後刪除）。
- **RC U2-1 敘述待複核**：`RC/study/unit-RC-U2-1` 敘述仍寫主考點 7 題（含 `RC-2023-3`），惟 `RC-2023-3` 已改歸 `U2-2`、現行主考點為 6 題，後續可一併修正。
- **GitHub Pages 容量與 CRLF**：延續前次紀錄，需留意 Pages 1 GB 上限；Windows Git CRLF/LF 提示屬正常現象。

---

## 四、下一步建議
1. **補齊各科下游頁面**：更新 SA／SD／SM／SS 單元總覽、SA／SM 頻率熱圖、SD `SUBJECT.md` 與 SA 儀表板。
2. **人工驗算 115 年新題**：逐題確認 `RC/SA/SD/SM/SS-2026-1～4`（共 20 題）後，將 `verificationStatus` 改為 `verified`。
3. **複審概念字典與跨科脈絡**：檢視 `concept_vocabulary.json`（167 項 `confirmed: false`）與 `cross_subject_links.json`（5 條）。
4. **既有教材進度延續**：`SM-U2-1` 單元總覽改版、SA／SS 教科書專題教材與起點頁建置，以及 RC `U2-1` 敘述題數更正。
