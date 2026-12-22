#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""compress_pdf.py — 無損壓縮 study/ 的 PDF（五科共用）

只做無損處理：合併重複的字型與圖形物件（PyMuPDF garbage=4）、物件串流與
Flate 最高壓縮（pikepdf）。不降圖片解析度、不重新編碼字型。
不用 Ghostscript：2026-12-23 實測，本庫多數 PDF 經 gs 反而變大（1.07～1.69 倍）。

寫回前逐份驗證，任一項不同就保留原檔並回報：
  1. 頁數、每頁文字（可搜尋、可複製）與原檔逐字相同
  2. 每頁使用的字型名稱相同
  3. 每頁以 60 dpi 轉圖後與原檔像素差在 2/255 以內

用法（在 repo 根目錄；需要 pip install pymupdf pikepdf）：
  python3 scripts/compress_pdf.py SS                 # SS/study 下全部 PDF（含 practice）
  python3 scripts/compress_pdf.py SS --check         # 只試算與驗證，不寫檔
  python3 scripts/compress_pdf.py a.pdf b.pdf        # 指定檔案
  選項：--min 3（省不到 3% 就不改）  --jobs 4

標「Type3」的檔案代表字型在列印時被拆成大量 Type 3 小字型，壓縮效果有限；
換成裝有 fonts-noto-cjk 的環境重新列印，體積會小得多。
"""
import argparse
import io
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[1]


def _mods():
    try:
        import pymupdf
    except ImportError:
        import fitz as pymupdf
    import pikepdf
    return pymupdf, pikepdf


def squeeze(data):
    pymupdf, pikepdf = _mods()
    doc = pymupdf.open(stream=data, filetype="pdf")
    mid = doc.tobytes(garbage=4, deflate=True)
    pikepdf.settings.set_flate_compression_level(9)
    best = data
    for src in (mid, data):
        out = io.BytesIO()
        with pikepdf.open(io.BytesIO(src)) as pdf:
            pdf.save(out, recompress_flate=True,
                     object_stream_mode=pikepdf.ObjectStreamMode.generate)
        if out.tell() < len(best):
            best = out.getvalue()
    return best


def fonts(page):
    return sorted({(f[2], f[3].split("+")[-1]) for f in page.get_fonts(full=True)})


def verify(a, b):
    """回傳 (錯誤訊息或 None, 是否含大量 Type3)。"""
    pymupdf, _ = _mods()
    A, B = (pymupdf.open(stream=x, filetype="pdf") for x in (a, b))
    if A.page_count != B.page_count:
        return "頁數不同", False
    t3 = 0
    for i, (p, q) in enumerate(zip(A, B), 1):
        if p.get_text() != q.get_text():
            return f"第 {i} 頁文字不同", False
        if fonts(p) != fonts(q):
            return f"第 {i} 頁字型不同", False
        t3 += sum(f[2] == "Type3" for f in p.get_fonts())
        x, y = (r.get_pixmap(dpi=60, colorspace=pymupdf.csGRAY).samples for r in (p, q))
        if x != y and (len(x) != len(y) or max(abs(m - n) for m, n in zip(x, y)) > 2):
            return f"第 {i} 頁畫面不同", False
    return None, t3 > 5 * A.page_count


def work(job):
    path, check, minimum = job
    try:
        old = path.read_bytes()
        new = squeeze(old)
        if len(new) > len(old) * (1 - minimum / 100):
            return path, len(old), len(old), "略過（已夠小）"
        err, t3 = verify(old, new)
        if err:
            return path, len(old), len(old), "✗ 保留原檔：" + err
        if not check:
            path.write_bytes(new)
            if path.read_bytes() != new:
                path.write_bytes(old)
                return path, len(old), len(old), "✗ 寫入後讀回不符，已還原"
        return path, len(old), len(new), ("可壓縮" if check else "已壓縮") + ("｜Type3，建議重印" if t3 else "")
    except Exception as e:  # noqa: BLE001 逐檔回報，不中斷整批
        return path, 0, 0, f"✗ 失敗：{type(e).__name__}: {e}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("targets", nargs="+", help="科目代號（SS…）、資料夾或 PDF 檔")
    ap.add_argument("--check", action="store_true", help="只試算，不寫檔")
    ap.add_argument("--min", type=float, default=3, help="至少省多少百分比才改（預設 3）")
    ap.add_argument("--jobs", type=int, default=4)
    a = ap.parse_args()
    files = []
    for t in a.targets:
        p = ROOT / t / "study" if (ROOT / t / "study").is_dir() else Path(t)
        files += sorted(p.rglob("*.pdf")) if p.is_dir() else [p]
    before = after = bad = 0
    with ProcessPoolExecutor(a.jobs) as ex:
        for path, o, n, msg in ex.map(work, [(f, a.check, a.min) for f in files]):
            before, after, bad = before + o, after + n, bad + msg.startswith("✗")
            print(f"{o/1048576:7.2f} → {n/1048576:6.2f} MB  {path.name}  {msg}", flush=True)
    print(f"共 {len(files)} 份：{before/1048576:.1f} → {after/1048576:.1f} MB"
          f"（省 {100*(1-after/max(before,1)):.0f}%）；異常 {bad}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
