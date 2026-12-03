# 交接與進度備忘（handoff.md）

> 更新時間：2026-12-03 21:18

---

## 一、本次工作完成概況（2026-12-03）

### 1. 五科觀念講義全面優化與補圖（35 份）
- **115 年新題同步與版面修正**：執行 `scripts/fixes/lecture_sync_2026.py` 將 115 年（2026）新題同步進講義對照表與題數敘述，修正 `.fig svg` CSS（避免圖說內 KaTeX 根號套成 block），並完成 35 份講義 KaTeX（0 錯誤）與 440 張圖文字出界／重疊機械對帳。
- **補圖與舊圖標籤修正**：執行 `scripts/fixes/lecture_added_figs_2026_12.py` 新增程式繪製圖（第一批 9 張；第二批 RC 7 張、SS 4 張），並修正 `RC-U1-2`、`SA-U1-2`、`SA-U2-1` 舊圖標籤重疊／出界問題；35 份講義 PDF 全部以 headless Chromium 重出。
- **SM-U2-1 觀念講義範圍改版**：`SM/study/lecture-SM-U2-1.html` 移除原滲流段落（已改歸 U1-2 等單元），改回只講「淺基礎之承載力與沉陷量」（16 頁），舊版全文封存於 `SM/archive/study/lecture-SM-U2-1_with-seepage_2026-12-03.html`。

### 2. 根目錄入口、五科儀表板與頻率熱圖同步 115 年
- **根目錄 `index.html`**：各科卡片新增「從這裡開始／出題頻率／題庫」入口，顯示五科合計 509 題（SS 102／RC 104／SA 100／SD 103／SM 100）與 2002–2026 考年範圍，修正 SA／SM 單元數顯示。
- **儀表板資料補齊**：`SS/dashboard-data.js`（`refresh_dashboard.py SS`，98→102 題）、`SA/dashboard-data.js` 與 `SM/dashboard-data.js`（沿用原格式補 2026-1～4，各 96→100 題）。
- **五科 `XX/index.html`**：將「原始考卷 PDF」標題年份改由題庫考年自動帶出（2002–2026）。
- **五科 `frequency-XX.html` 重產**：以根目錄 `scripts/build_frequency.py` v1.2 重產五科頻率熱圖，SA／SM 更新為 25 考年／100 題，五科對帳全數通過。

### 3. SA／SD／SM／SS 單元總覽全面同步 115 年（28 份）
- **SA（6 份）、SD（7 份）、SM（8 份）、SS（7 份）** 之 `study/data/unit-*.json` 與 `unit-*.html`/`.pdf` 全部重產並通過 `--check`（無 console／KaTeX 錯誤、無溢出）；連同 11-29 已同步的 RC（7 份），五科現有 35 份單元總覽已全數對齊 115 年考卷。
- 更新 `SA/SUBJECT.md`、`SD/SUBJECT.md`、`SM/SUBJECT.md`、`SS/SUBJECT.md`、`CHANGELOG.md` 與五科 `*/wiki/queries/log.md`。

---

## 二、本次變更檔案清單（2026-12-03）

1. **根目錄與共用腳本**：
   - `index.html`、`CHANGELOG.md`、`handoff.md`
   - `scripts/fixes/lecture_sync_2026.py`、`scripts/fixes/lecture_added_figs_2026_12.py`
2. **五科儀表板、說明與紀錄**：
   - 五科 `*/index.html`、`*/wiki/queries/log.md`
   - `SA/SUBJECT.md`、`SD/SUBJECT.md`、`SM/SUBJECT.md`、`SS/SUBJECT.md`
   - `SA/dashboard-data.js`、`SM/dashboard-data.js`、`SS/dashboard-data.js`
3. **頻率熱圖、觀念講義與單元總覽**：
   - 五科 `*/study/frequency-*.html`
   - 五科 `*/study/lecture-*.html` / `.pdf`
   - `RC/scripts/gen_lecture_RC-U1-2_figs.py`、`SA/scripts/gen_lecture_SA-U1-2_figs.py`、`SA/scripts/gen_lecture_SA-U2-1_figs.py`、`SM/scripts/lecture-figs/U2-1/gen_figs.py`
   - `SM/scripts/fixes/2026-12-03_rescope_lecture_SM-U2-1.py`、`SM/archive/study/lecture-SM-U2-1_with-seepage_2026-12-03.html`
   - `SA`／`SD`／`SM`／`SS` 之 `study/data/unit-*.json` 與 `study/unit-*.html` / `.pdf`

---

## 三、踩坑與注意事項
- **SM-U1-2／U1-4 缺頁待補**：`SM-U1-2` 尚無觀念講義（`SM-U2-1` 移出之滲流 §4–§6 可作底稿）；`SM-2026-3` 主考點 `SM-U1-4` 尚無單元總覽。
- **SS 講義仍無圖處**：`lecture-SS-U1-2` §5.1／§5.2（ASD 三段與 $L_c$、$L_u$，因係數為英制尚未繪製）。
- **RC U2-1 敘述待複核**：延續前次紀錄，`RC/study/unit-RC-U2-1` 敘述仍寫主考點 7 題（現行 6 題），後續可一併修正。
- **GitHub Pages 容量與 CRLF**：需持續留意 Pages 1 GB 上限；Windows Git CRLF/LF 提示屬正常現象。

---

## 四、下一步建議
1. **人工驗算 115 年新題**：逐題確認 `RC/SA/SD/SM/SS-2026-1～4`（共 20 題）後，將 `verificationStatus` 改為 `verified`。
2. **補齊缺口單元教材**：製作 `SM-U1-2` 觀念講義（可用 `SM-U2-1` 移出的滲流段落為底稿）、`SM-U1-4` 單元總覽，以及 SA／SS 教科書專題教材與起點頁。
3. **細節複核**：修正 `RC/study/unit-RC-U2-1` 敘述題數、複查 `SS-2026-2` 分群歸類與 `SM-2026-4` §5 規範條號（`codeClauses`），以及複審 `concept_vocabulary.json` 與 `cross_subject_links.json`。
