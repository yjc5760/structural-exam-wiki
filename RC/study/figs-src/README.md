# figs-src：教科書講義的原始碼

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
