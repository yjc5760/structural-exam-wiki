# archive/wiki — 已封存（2026-11-01）

這個資料夾是 2026-11-01 從 `wiki/` 搬來的舊內容，**不再維護、不再同步勘誤**，只留作參考。

| 目錄 | 原用途 |
|---|---|
| problems/ | 題解摘要（與 raw/solutions 正本重複） |
| concepts/、methods/、traps/、code-ref/ | 觀念、方法論、陷阱、規範條文整理 |
| diagnosis/、philosophy/、failure-modes/、materials/ | 題型診斷、設計哲學、破壞模式、材料 |
| index.md、by-year.md | 舊主導航、依年份瀏覽 |

**為什麼封存**
- 內容是早期由 AI 從正本編譯的摘要，未逐頁核對；同架構的 SS 科 2026-11-01 掃描觀念頁與方法頁 84 頁發現 45 項確定錯誤，本科未做同樣掃描。
- 與 `raw/solutions/`（正本）、`study/`（講義、題目瀏覽頁）重複，每次修正都要多同步一份。

**現在請用**
- 題解：`study/problems-view/`（由正本 `raw/solutions/` 產生）
- 觀念與公式：`study/lecture-SD-*.html`
- 方法論正本：`raw/solutions/methods/`
- 稽核紀錄與變更紀錄：`wiki/queries/`（含 `log.md`）

**注意**：搬移後目錄多了一層，頁內的相對連結與圖片路徑可能失效。

---

## 其他封存（2026-12-22 補記）

| 目錄 | 內容 |
|---|---|
| study/ | 舊命題分析、給／背分界頁（2026-11-24 改為單元總覽後封存） |
| methods-RC/ | 原 `raw/solutions/methods/` 的 8 份 RC 方法論，建庫時由 RC 複製的殘留，SD 沒有引用；RC 正本在 `RC/raw/solutions/methods/` |
| scripts/refresh-dashboard.ps1 | 停用的舊儀表板資料腳本，改用根目錄 `scripts/refresh_dashboard.py SD` |
| exam-wiki-SD-root/ | 搬入前原 repo 的規則檔 |
