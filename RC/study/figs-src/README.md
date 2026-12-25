# figs-src：教科書與觀念講義附圖的原始碼

`study/textbook-RC-*.html` 是產生出來的，**不要直接改網頁**；改這裡的 `chN.html`（圖在 `figs_chN.py`、數值在 `calcs.py`），再到該資料夾執行 `python build.py all`。版面、導覽列與手機排版在根目錄 `scripts/build_textbook.py`。

| 資料夾 | 輸出 |
|---|---|
| `textbook-RC-U1-1/` | `textbook-RC-U1-1.html` |
| `textbook-RC-U1-2/` | `textbook-RC-U1-2.html` |
| `textbook-RC-U2-1/` | `textbook-RC-U2-1.html` |
| `textbook-RC-U3-2/` | `textbook-RC-U3-2.html` |
| `textbook-RC-U3-3/` | `textbook-RC-U3-3.html` |
| `textbook-RC-U4-1/` | `textbook-RC-U4-1.html`（上冊，ch0～ch7）**與 `textbook-RC-U4-2.html`（下冊，ch8～ch13）** |

`textbook-RC-U4-2` 沒有自己的資料夾：上下冊共用同一套章節編號與 `calcs.py`，由 `textbook-RC-U4-1/textbook.json` 的 `volumes` 一起輸出。

重建後要重出 PDF：`python scripts/print_pdf.py RC/study/textbook-RC-Un-m.html`。

## 觀念講義附圖

`lecture-RC-Un-m/gen_figs.py` 依公式與題目數值畫圖，就地換掉 `study/lecture-RC-Un-m.html` 裡 `<!--FIG:圖號-->` 後面的 `<svg>`（曲線自動瘦身、箭頭 id 自動加圖號前綴）。**只換圖，不動文字**；重跑兩次結果相同。

```
cd RC/study/figs-src/lecture-RC-U1-2 && python gen_figs.py
```

| 資料夾 | 內容 |
|---|---|
| `svglib.py` | 共用：`finish()` 加前綴並瘦身、`embed()` 換圖 |
| `lecture-RC-U1-1/` | 13 張；數值取自 `../textbook-RC-U1-1/calcs.py`（2026-12-25 補寫，與原圖逐一比對一致） |
| `lecture-RC-U1-2/`、`U2-1/`、`U3-3/`、`U4-1/` | 原 `RC/scripts/gen_lecture_RC-*_figs.py` |
| `lecture-RC-U3-2/`、`U4-2/` | 原 `RC/scripts/lecture-figs/`；數值在各自的 `calcs.py` |

不在這裡的圖：`rc11-*`、`rc12-*`、`rc21-*`、`rc33-*`、`rc41-*`、`rc42-*` 由根目錄 `scripts/fixes/lecture_added_figs_2026_12.py` 產生；`<img>` 圖取自 `raw/solutions/*/figs/`；U4-1 的解題流程圖（`flow`）是手寫 SVG，直接改 HTML。

直接在 HTML 改過圖中文字時，要同步改 `gen_figs.py`，否則重跑會蓋回舊內容。頁面共用樣式在 `study/assets/lecture.css`。
